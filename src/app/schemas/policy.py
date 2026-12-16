"""
Policy Pydantic schema: request/response model and validation.
"""
from pydantic import BaseModel

class PolicySchema(BaseModel):
    policy_id: str
    holder_name: str
    holder_address: str
    coverage_limit: float
    deductible: float
    property_address: str
    country: str
    effective_date: str
    expiration_date: str
    status: str
    # TODO: Business rules for policy_id format and field validation
