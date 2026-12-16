"""
Policies API router: issue, retrieve, update policy endpoints.
"""
from fastapi import APIRouter

router = APIRouter(prefix="/policies", tags=["policies"])

@router.post("/")
def issue_policy():
    # TODO: validate, call PolicyService
    raise NotImplementedError

@router.get("/{policy_id}")
def get_policy(policy_id: str):
    # TODO: fetch policy
    raise NotImplementedError

@router.patch("/{policy_id}")
def update_policy(policy_id: str):
    # TODO: renew/update policy
    raise NotImplementedError
