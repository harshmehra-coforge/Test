"""
Router for GET /api/analytics/{alias} endpoint.
"""
from fastapi import APIRouter

router = APIRouter()

@router.get("/api/analytics/{alias}")
def analytics(alias: str):
    """Analytics contract stub."""
    # TODO: Return stats for alias, owner/admin only
    pass
