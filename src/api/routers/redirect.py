"""
Router for GET /{alias} endpoint (redirection).
"""
from fastapi import APIRouter

router = APIRouter()

@router.get("/{alias}")
def redirect(alias: str):
    """Redirection contract stub."""
    # TODO: Lookup alias, redirect or error, handle expired/deactivated
    pass
