"""
Entrypoint for FastAPI backend; wires routers and domain services.
"""
from fastapi import FastAPI
from app.core.config import settings
from app.core.logger import setup_logger
from app.api.routes import quotes, policies, claims, health

app = FastAPI()

setup_logger()

app.include_router(quotes.router)
app.include_router(policies.router)
app.include_router(claims.router)
app.include_router(health.router)

@app.on_event("startup")
def startup_event():
    """Startup hooks: DB/init, logging, etc."""
    # TODO: initialize DB, audit log, validate config
    pass

@app.on_event("shutdown")
def shutdown_event():
    """Shutdown hooks: DB cleanup/logging."""
    # TODO: cleanup DB connections, audit log flush
    pass
