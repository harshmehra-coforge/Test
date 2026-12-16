"""
Quotes API router: create, retrieve, update quote endpoints.
"""
from fastapi import APIRouter

router = APIRouter(prefix="/quotes", tags=["quotes"])

@router.post("/")
def create_quote():
    # TODO: validate, call QuoteService, return result
    raise NotImplementedError

@router.get("/{quote_id}")
def get_quote(quote_id: int):
    # TODO: fetch quote, return
    raise NotImplementedError

@router.patch("/{quote_id}")
def update_quote(quote_id: int):
    # TODO: update quote
    raise NotImplementedError
