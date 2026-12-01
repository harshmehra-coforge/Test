"""
Claim (FNOL) business logic: submission, validation.
"""
from sqlalchemy.orm import Session
from schemas import ClaimCreate
from models import Claim
import datetime

def submit_claim(db: Session, claim_in: ClaimCreate) -> Claim:
    """Submit a claim, enforcing all business rules."""
    # TODO: Implement business rule logic
    raise NotImplementedError

def get_claim_by_id(db: Session, claim_id: int) -> Claim:
    """Retrieve a claim by ID."""
    return db.query(Claim).filter(Claim.id == claim_id).first()
