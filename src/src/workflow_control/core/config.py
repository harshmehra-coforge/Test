"""Validated environment configuration loaded once at application startup."""

from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings; deployed secrets must come from managed secret storage."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    log_level: str = "INFO"
    database_url: str = Field(default="", description="PostgreSQL URL")
    blob_account_url: str = ""
    blob_container: str = ""
    azure_tenant_id: str = ""
    azure_audience: str = ""
    key_vault_url: str = ""
    jira_base_url: str = ""
    github_api_url: str = "https://api.github.com"
    request_timeout_seconds: float = 15.0
    cors_allowed_origins: str = ""


@lru_cache
def get_settings() -> Settings:
    """Return the process-wide settings object."""
    return Settings()
