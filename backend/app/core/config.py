from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # App
    PROJECT_NAME: str = "IntDesignERP"
    API_V1_PREFIX: str = "/api/v1"
    DEBUG: bool = False

    # Database
    # Set individual components OR override with SUPABASE_DATABASE_URL directly
    DB_USER: str = "postgres"
    DB_PASSWORD: str = "changeme"
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "postgres"
    DB_SSL: bool = False  # Set True for Supabase / remote Postgres
    SUPABASE_DATABASE_URL: str = ""  # Overrides individual DB_* vars when set

    @property
    def DATABASE_URL(self) -> str:
        if self.SUPABASE_DATABASE_URL:
            return self.SUPABASE_DATABASE_URL
        url = f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        if self.DB_SSL:
            url += "?ssl=require"
        return url

    @property
    def DATABASE_URL_SYNC(self) -> str:
        if self.SUPABASE_DATABASE_URL:
            # Convert asyncpg URL to sync psycopg2-compatible URL
            return self.SUPABASE_DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://")
        url = f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        if self.DB_SSL:
            url += "?sslmode=require"
        return url

    # JWT
    SECRET_KEY: str = "changeme_generate_a_real_secret_key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS
    CORS_ORIGINS: str = "http://localhost:3000,http://*.localhost:3000"

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    # Email
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = ""  # Sender address (e.g. noreply@yourdomain.com or onboarding@resend.dev)
    EMAILS_FROM_NAME: str = "IntDesignERP"
    RESEND_API_KEY: str = ""  # Resend SDK API key

    # Frontend
    FRONTEND_URL: str = "http://localhost:3000"

    # Environment
    ENVIRONMENT: str = "development"

    # Multi-tenancy
    BASE_DOMAIN: str = "localhost"
    USE_SUBDOMAINS: bool = False  # Set True in production for subdomain routing

    # File Uploads
    UPLOAD_MAX_IMAGE_SIZE: int = 10 * 1024 * 1024  # 10 MB
    UPLOAD_MAX_DOC_SIZE: int = 25 * 1024 * 1024  # 25 MB
    UPLOAD_DIR: str = "uploads"

    # S3
    S3_BUCKET_NAME: str = "int-design-erp"
    S3_REGION: str = "ap-south-1"
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""

    # Razorpay
    RAZORPAY_KEY_ID: str = ""
    RAZORPAY_KEY_SECRET: str = ""

    # Sentry
    SENTRY_DSN: str = ""

    # WhatsApp Business API (Meta Cloud API)
    WHATSAPP_API_URL: str = "https://graph.facebook.com/v18.0"
    WHATSAPP_PHONE_NUMBER_ID: str = ""
    WHATSAPP_ACCESS_TOKEN: str = ""
    WHATSAPP_ENABLED: bool = False

    # Standard Project Sprints Configuration
    DEFAULT_SPRINTS: list = [
        {"name": "Sprint 1: Design & Approvals", "days": 10},
        {"name": "Sprint 2: Civil & Demolition", "days": 15},
        {"name": "Sprint 3: MEP (Mech, Elec, Plumb)", "days": 10},
        {"name": "Sprint 4: Woodwork & Carpentry", "days": 25},
        {"name": "Sprint 5: Finishing & Painting", "days": 12},
        {"name": "Sprint 6: Handover & Snag List", "days": 5},
    ]

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
