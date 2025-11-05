from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    APP_NAME: str = "smart-knowledge-assistant"
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    ENV: str = "dev"
    UPLOAD_DIR: str = "uploads"
    FAISS_DIR: str = "storage/faiss"
    VECTOR_BACKEND: str = "faiss"
    REDIS_URL: str = "redis://localhost:6379/0"
    GOOGLE_CLIENT_ID: str
    GEMINI_API_KEY: str
    GEMINI_MODEL: str = "gemini-1.5-flash"
    EMBEDDING_MODEL: str = "models/text-embedding-004"
    google_allowed_audiences: list[str] = []
    class Config: env_file = ".env"

settings = Settings()
Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
Path(settings.FAISS_DIR).mkdir(parents=True, exist_ok=True)
