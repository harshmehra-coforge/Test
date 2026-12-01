"""Environment-backed application settings for the trusted single-container deployment."""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration; no credentials are required by this application."""

    app_name: str = "P&C Insurance Broker Portal"
    database_path: str = "./data/portal.db"
    host: str = "0.0.0.0"
    port: int = 8000
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    """Return cached process settings."""
    return Settings()
