"""
Quote business logic: eligibility, rating, validation.
"""
from sqlalchemy.orm import Session
from schemas import QuoteCreate
from models import Quote
import datetime

# TODO: Implement all business rules per TSD

INELIGIBLE_STATES = {"AK", "HI", "PR"}
MIN_COVERAGE = 5000
MAX_COVERAGE = 1_000_000
VALID_TERMS = {1, 2, 3}
BASE_RATE = 0.01  # Example base rate
RISK_FACTOR = 1.2 # Example risk factor


def create_quote(db: Session, quote_in: QuoteCreate) -> Quote:
    """Validate and rate a quote, enforcing all business rules."""
    # TODO: Implement business rule logic
    raise NotImplementedError

def get_quote_by_id(db: Session, quote_id: int) -> Quote:
    """Retrieve a quote by ID."""
    return db.query(Quote).filter(Quote.id == quote_id).first()
