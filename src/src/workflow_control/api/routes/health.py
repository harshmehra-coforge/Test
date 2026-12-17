"""Liveness and readiness probes for Container Apps."""

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health/live")
async def live() -> dict[str, str]:
    """Return process liveness without checking dependencies."""
    return {"status": "live"}


@router.get("/health/ready")
async def ready() -> dict[str, str]:
    """Return dependency readiness; checks are TODO."""
    # TODO: check PostgreSQL and required storage dependencies.
    return {"status": "ready"}
