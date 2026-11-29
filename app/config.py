from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """App settings. Every field can be overridden with an env var, e.g. APP_LOG_LEVEL=DEBUG."""

    app_name: str = "House Price Prediction API"
    app_version: str = "1.0.0"
    model_path: Path = Path("models/model.joblib")
    metadata_path: Path = Path("models/metadata.json")
    log_level: str = "INFO"
    max_batch_size: int = 100

    model_config = SettingsConfigDict(env_prefix="APP_", env_file=".env", protected_namespaces=())


@lru_cache
def get_settings() -> Settings:
    return Settings()
