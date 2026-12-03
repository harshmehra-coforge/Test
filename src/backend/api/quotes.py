"""
Quote API endpoints.
"""
from fastapi import APIRouter

router = APIRouter(prefix="/api/v1/quotes", tags=["quotes"])

# TODO: Implement POST (create quote), GET (fetch quote) endpoints
