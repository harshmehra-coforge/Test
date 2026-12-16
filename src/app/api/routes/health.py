"""
Health endpoints for live and readiness checks.
"""
from fastapi import APIRouter

router = APIRouter(prefix="/health", tags=["health"])

@router.get("/live")
def live():
    # TODO: simple healthcheck
    return {"status": "live"}

@router.get("/ready")
def ready():
    # TODO: check DB readiness
    return {"status": "ready"}
