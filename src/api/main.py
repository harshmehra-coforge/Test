"""
Entrypoint for FastAPI server. Registers routers, loads config.
"""
from fastapi import FastAPI
from .config import get_settings
from .routers import shorten, redirect, analytics, user, admin

app = FastAPI(title="URL Shortener API")
# TODO: Add OpenAPI description, version, security (JWT)

app.include_router(shorten.router)
app.include_router(redirect.router)
app.include_router(analytics.router)
app.include_router(user.router)
app.include_router(admin.router)

# TODO: Add middleware for CORS, logging, rate limiting
