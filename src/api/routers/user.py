"""
Router for GET /api/user/urls and user authentication flows.
"""
from fastapi import APIRouter

router = APIRouter()

@router.get("/api/user/urls")
def user_urls():
    """List user’s URLs, authenticated only."""
    # TODO: Auth required, dashboard contract
    pass
