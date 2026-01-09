from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    google_api_key: str | None = None
    gemini_model: str = "gemini-3.1-flash-lite"
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/policy_analyzer"
    embedding_model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    max_upload_mb: int = 50
    backend_cors_origins: str = "http://localhost:5173"
    storage_dir: Path = Field(default=Path("storage"))

    model_config = SettingsConfigDict(env_file="../.env", env_file_encoding="utf-8", extra="ignore")

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.backend_cors_origins.split(",") if origin.strip()]


settings = Settings()

