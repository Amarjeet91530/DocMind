"""Application settings loaded from environment variables."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for the API and retrieval pipeline."""

    app_name: str = "DocMind"
    app_env: str = "development"
    log_level: str = "INFO"
    data_dir: Path = Path("./data")
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    max_upload_mb: int = Field(default=20, ge=1, le=100)
    chunk_size: int = Field(default=180, ge=50, le=500)
    chunk_overlap: int = Field(default=30, ge=0, le=100)
    top_k: int = Field(default=5, ge=1, le=20)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """Return one cached settings instance."""
    return Settings()
