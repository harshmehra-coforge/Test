"""
App configuration and settings (env, secrets, etc.)
"""
from pydantic import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    env: str = "development"
    database_url: str = "sqlite:///workerscomp.db"
    jwt_secret_key: str = "CHANGEME"
    admin_email: str = "admin@example.com"
    admin_password: str = "changeme"

    class Config:
        env_file = ".env"

settings = Settings()
