"""
Claims API router: FNOL submission, retrieve, update claim endpoints.
"""
from fastapi import APIRouter

router = APIRouter(prefix="/claims", tags=["claims"])

@router.post("/")
def submit_claim():
    # TODO: validate, call ClaimService
    raise NotImplementedError

@router.get("/{claim_id}")
def get_claim(claim_id: str):
    # TODO: fetch claim
    raise NotImplementedError

@router.patch("/{claim_id}")
def update_claim(claim_id: str):
    # TODO: update claim
    raise NotImplementedError
