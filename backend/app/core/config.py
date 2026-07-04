from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import AnyHttpUrl, EmailStr, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Enterprise AI Resume Screening"
    environment: Literal["local", "test", "production"] = "local"
    debug: bool = True
    api_v1_prefix: str = "/api/v1"
    secret_key: str = "change-me-in-production"
    access_token_minutes: int = 30
    refresh_token_days: int = 14
    password_reset_minutes: int = 30
    email_verification_minutes: int = 1440
    database_url: str = "sqlite+aiosqlite:///./resume_ai.db"
    redis_url: str = "redis://redis:6379/0"
    cors_origins: list[AnyHttpUrl | str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    ai_provider: Literal["mock", "openai", "gemini", "ollama"] = "mock"
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-1.5-flash"
    ollama_base_url: str = "http://ollama:11434"
    ollama_model: str = "llama3.1"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    storage_backend: Literal["local", "s3"] = "local"
    upload_dir: Path = Path("uploads")
    s3_endpoint_url: str | None = None
    s3_bucket: str = "resumes"
    s3_access_key: str | None = None
    s3_secret_key: str | None = None
    smtp_host: str = "localhost"
    smtp_port: int = 1025
    smtp_username: str | None = None
    smtp_password: str | None = None
    smtp_from: EmailStr = Field(default="noreply@example.com")
    rate_limit: str = "200/minute"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    return settings
