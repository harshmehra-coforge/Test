"""
Configuration loader; reads environment variables and sets settings.
"""
import os
from pydantic import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = os.environ.get('DATABASE_URL', 'sqlite:///./pnc.db')
    LOG_LEVEL: str = os.environ.get('LOG_LEVEL', 'INFO')

settings = Settings()

# TODO: validate settings on startup
