"""FastAPI application factory with startup and shutdown hooks."""

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI

from workflow_control.api.routes.health import router as health_router
from workflow_control.api.routes.workflows import router as workflow_router
from workflow_control.core.config import get_settings
from workflow_control.core.logging import configure_logging


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Validate configuration and release resources on shutdown."""
    settings = get_settings()
    configure_logging(settings.log_level)
    # TODO: initialize database/blob clients and close them after yield.
    yield


def create_app() -> FastAPI:
    """Create and wire the FastAPI application."""
    app = FastAPI(title="Workflow Control", version="0.1.0", lifespan=lifespan)
    app.include_router(health_router)
    app.include_router(workflow_router)
    return app


app = create_app()
