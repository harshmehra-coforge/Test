"""
Quote API endpoints: POST /quote, GET /quote/{id}
"""
from fastapi import APIRouter, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas import QuoteCreate, QuoteOut
from services.quote_service import create_quote, get_quote_by_id

router = APIRouter()

@router.post("/", response_model=QuoteOut)
def post_quote(quote: QuoteCreate):
    """Create a new quote with business rule validation and rating."""
    db: Session = SessionLocal()
    try:
        return create_quote(db, quote)
    finally:
        db.close()

@router.get("/{quote_id}", response_model=QuoteOut)
def get_quote(quote_id: int):
    """Retrieve a quote by ID."""
    db: Session = SessionLocal()
    try:
        quote = get_quote_by_id(db, quote_id)
        if not quote:
            raise HTTPException(status_code=404, detail="Quote not found")
        return quote
    finally:
        db.close()
