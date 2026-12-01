"""
Health check endpoint: GET /health
"""
from fastapi import APIRouter

router = APIRouter()

@router.get("/", tags=["Health"])
def health():
    """Health check endpoint."""
    return {"status": "ok"}
