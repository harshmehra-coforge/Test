"""
Claim Pydantic schema: request/response model and validation.
"""
from pydantic import BaseModel

class ClaimSchema(BaseModel):
    claim_id: str
    policy_id: str
    loss_date: str
    report_date: str
    loss_type: str
    cause_of_loss: str
    estimated_amount: float
    description: str
    adjuster_id: int | None
    coverage_status: str
    financial_status: str
    # TODO: Business rule field validation for claim attributes
