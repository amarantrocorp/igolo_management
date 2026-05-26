import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .router import router

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="Floor Plan AI Analyzer",
    description="Analyzes floor plan images using AI vision models to extract room information",
    version="1.0.0",
)

# CORS
origins = [o.strip() for o in settings.CORS_ORIGINS.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/health")
async def health():
    provider = settings.AI_PROVIDER.lower()
    if provider == "gemini":
        model = settings.GEMINI_MODEL
        configured = bool(settings.GEMINI_API_KEY)
    elif provider == "nvidia":
        model = settings.NVIDIA_MODEL
        configured = bool(settings.NVIDIA_API_KEY)
    elif provider == "openrouter":
        model = settings.OPENROUTER_MODEL
        configured = bool(settings.OPENROUTER_API_KEY)
    elif provider == "huggingface":
        model = settings.HUGGINGFACE_MODEL
        configured = bool(settings.HUGGINGFACE_API_KEY)
    else:
        model = settings.OLLAMA_MODEL
        configured = bool(settings.OLLAMA_BASE_URL)

    return {
        "status": "ok",
        "provider": provider,
        "model": model,
        "configured": configured,
    }
