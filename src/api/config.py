"""
Settings loader for environment/config values.
"""
import os
from pydantic import BaseSettings

class Settings(BaseSettings):
    COSMOS_DB_URI: str = ''
    PG_CONN: str = ''
    REDIS_URI: str = ''
    JWT_SECRET: str = ''
    EVENT_HUB_CONN: str = ''
    FRONTEND_URL: str = 'http://localhost:3000'
    CORS_ORIGINS: str = 'http://localhost:3000'
    RATE_LIMIT_CREATE_PER_MIN: int = 20
    RATE_LIMIT_REDIRECT_PER_MIN: int = 100
    ADMIN_USER_EMAIL: str = ''
    ADMIN_USER_PASSWORD_HASH: str = ''
    DEBUG: bool = False

    class Config:
        env_file = ".env"

def get_settings():
    return Settings()
