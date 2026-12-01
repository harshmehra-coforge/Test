"""
Pydantic schemas for Quote, Policy, Coverage, Claim APIs.
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class QuoteCreate(BaseModel):
    applicant_name: str
    state: str
    coverage_amount: float
    term_years: int

class QuoteOut(BaseModel):
    id: int
    applicant_name: str
    state: str
    coverage_amount: float
    term_years: int
    rate: float
    status: str
    created_at: datetime
    class Config:
        orm_mode = True

class PolicyCreate(BaseModel):
    quote_id: int

class PolicyOut(BaseModel):
    id: int
    quote_id: int
    policy_number: str
    status: str
    issued_at: datetime
    cancelled_at: Optional[datetime]
    class Config:
        orm_mode = True

class CoverageOut(BaseModel):
    id: int
    policy_id: int
    type: str
    amount: float
    deductible: Optional[float]
    is_active: bool
    class Config:
        orm_mode = True

class ClaimCreate(BaseModel):
    policy_id: int
    loss_type: str
    description: Optional[str]

class ClaimOut(BaseModel):
    id: int
    policy_id: int
    loss_type: str
    description: Optional[str]
    submitted_at: datetime
    status: str
    class Config:
        orm_mode = True
