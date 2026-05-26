import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.middleware.gzip import GZipMiddleware

from app.core.config import settings

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup — ensure local uploads directory exists
    Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)

    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# GZip compression for responses >= 1KB
app.add_middleware(GZipMiddleware, minimum_size=1000)

# Trial / subscription enforcement (applied after CORS)
from app.core.trial_middleware import TrialEnforcementMiddleware  # noqa: E402

app.add_middleware(TrialEnforcementMiddleware)

# Tenant schema resolution middleware
from app.core.tenant_middleware import TenantMiddleware  # noqa: E402

app.add_middleware(TenantMiddleware)

# CORS — keep this outermost so preflight and error responses also get CORS headers.
_cors_kwargs = {
    "allow_credentials": True,
    "allow_methods": ["*"],
    "allow_headers": ["*"],
    "allow_origins": settings.cors_origins_list,
}
# If any origin contains a wildcard, use regex matching for subdomains
_wildcard_origins = [o for o in settings.cors_origins_list if "*" in o]
if _wildcard_origins:
    import re as _re

    # Convert "https://*.igolohomes.com" to regex "https://[a-z0-9-]+\.igolohomes\.com"
    _patterns = []
    for o in _wildcard_origins:
        escaped = _re.escape(o).replace(r"\*", r"[a-z0-9\-]+")
        _patterns.append(escaped)
    # Also allow the exact origins (non-wildcard)
    _exact = [o for o in settings.cors_origins_list if "*" not in o]
    for o in _exact:
        _patterns.append(_re.escape(o))
    _cors_kwargs["allow_origin_regex"] = f"^({'|'.join(_patterns)})$"
    _cors_kwargs.pop(
        "allow_origins"
    )  # Can't use both allow_origins and allow_origin_regex

app.add_middleware(CORSMiddleware, **_cors_kwargs)

# Sentry (optional)
if settings.SENTRY_DSN:
    import sentry_sdk

    sentry_sdk.init(dsn=settings.SENTRY_DSN, traces_sample_rate=0.2)

# Include API routers
from app.api.v1.router import api_router  # noqa: E402

app.include_router(api_router, prefix=settings.API_V1_PREFIX)


# Serve uploaded files locally in non-production environments
if settings.ENVIRONMENT == "local":
    _upload_path = Path(settings.UPLOAD_DIR)
    _upload_path.mkdir(parents=True, exist_ok=True)
    app.mount("/uploads", StaticFiles(directory=str(_upload_path)), name="uploads")


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy", "service": settings.PROJECT_NAME}
