from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Provider: "gemini", "huggingface", "openrouter", "ollama", or "nvidia"
    AI_PROVIDER: str = "gemini"

    # Gemini settings
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.0-flash"

    # Hugging Face settings
    HUGGINGFACE_API_KEY: str = ""
    HUGGINGFACE_MODEL: str = "Qwen/Qwen2.5-VL-7B-Instruct:hyperbolic"
    HUGGINGFACE_BASE_URL: str = "https://router.huggingface.co/v1"
    HUGGINGFACE_FALLBACK_MODELS: str = ""

    # OpenRouter settings
    OPENROUTER_API_KEY: str = ""
    OPENROUTER_MODEL: str = "google/gemini-2.5-flash"
    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"

    # Ollama settings
    OLLAMA_BASE_URL: str = "http://host.docker.internal:11434"
    OLLAMA_MODEL: str = "llava:13b"

    # NVIDIA NIM settings
    NVIDIA_API_KEY: str = ""
    NVIDIA_MODEL: str = "mistralai/mistral-small-4-119b-2603"
    NVIDIA_BASE_URL: str = "https://integrate.api.nvidia.com/v1"
    NVIDIA_TIMEOUT: int = 180  # reasoning model needs more time

    BACKEND_URL: str = "http://backend:8000"
    CORS_ORIGINS: str = "http://localhost:3000"
    REQUEST_TIMEOUT: int = 300  # 5 min — Ollama vision models are slow on CPU

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
