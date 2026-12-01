"""
Policy API endpoints: POST /policy, GET /policy/{id}, POST /policy/{id}/cancel
"""
from fastapi import APIRouter, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas import PolicyCreate, PolicyOut
from services.policy_service import issue_policy, get_policy_by_id, cancel_policy

router = APIRouter()

@router.post("/", response_model=PolicyOut)
def post_policy(policy: PolicyCreate):
    """Issue a new policy from a valid quote."""
    db: Session = SessionLocal()
    try:
        return issue_policy(db, policy)
    finally:
        db.close()

@router.get("/{policy_id}", response_model=PolicyOut)
def get_policy(policy_id: int):
    """Retrieve a policy by ID."""
    db: Session = SessionLocal()
    try:
        policy = get_policy_by_id(db, policy_id)
        if not policy:
            raise HTTPException(status_code=404, detail="Policy not found")
        return policy
    finally:
        db.close()

@router.post("/{policy_id}/cancel", response_model=PolicyOut)
def post_cancel_policy(policy_id: int):
    """Cancel an active policy."""
    db: Session = SessionLocal()
    try:
        return cancel_policy(db, policy_id)
    finally:
        db.close()
