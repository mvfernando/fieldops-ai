from functools import lru_cache
from pathlib import Path

from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    app_name: str = "FieldOps AI"
    api_prefix: str = "/api"
    database_url: str = "sqlite:///./fieldops.db"

    ai_provider: str = "mock"
    nvidia_api_key: str | None = None
    nvidia_base_url: str | None = None
    nvidia_model: str | None = None

    upload_dir: Path = Path("./private_uploads")
    max_upload_size_mb: int = 10
    allowed_image_types: str = "image/jpeg,image/png,image/webp"
    frontend_origin: str = "http://localhost:3000"
    log_level: str = "INFO"
    max_description_length: int = 2000
    nvidia_timeout_seconds: float = 60.0

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @computed_field
    @property
    def allowed_image_type_set(self) -> frozenset[str]:
        return frozenset(
            item.strip().lower() for item in self.allowed_image_types.split(",") if item.strip()
        )

    @computed_field
    @property
    def max_upload_size_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()
