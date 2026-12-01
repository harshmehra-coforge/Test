"""
Claim (FNOL) API endpoints: POST /claim, GET /claim/{id}
"""
from fastapi import APIRouter, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas import ClaimCreate, ClaimOut
from services.claim_service import submit_claim, get_claim_by_id

router = APIRouter()

@router.post("/", response_model=ClaimOut)
def post_claim(claim: ClaimCreate):
    """Submit a new FNOL claim."""
    db: Session = SessionLocal()
    try:
        return submit_claim(db, claim)
    finally:
        db.close()

@router.get("/{claim_id}", response_model=ClaimOut)
def get_claim(claim_id: int):
    """Retrieve a claim by ID."""
    db: Session = SessionLocal()
    try:
        claim = get_claim_by_id(db, claim_id)
        if not claim:
            raise HTTPException(status_code=404, detail="Claim not found")
        return claim
    finally:
        db.close()
