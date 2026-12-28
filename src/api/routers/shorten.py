"""
Router for POST /api/shorten endpoint.
"""
from fastapi import APIRouter

router = APIRouter()

@router.post("/api/shorten")
def shorten_url():
    """Shorten URL API contract stub."""
    # TODO: Accept original_url, custom_alias?, expiration?
    pass
