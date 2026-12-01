"""
schemas.py
Pydantic schemas for API request/response validation.
"""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from datetime import date

class CustomerSchema(BaseModel):
    id: str
    name: str
    address: str
    email: EmailStr

class QuoteRequest(BaseModel):
    customer: CustomerSchema
    type: str
    requested_coverage: float

class QuoteResponse(BaseModel):
    quote_id: str
    rated_premium: float
    status: str
    message: str

class PolicyRequest(BaseModel):
    quote_id: str

class PolicyResponse(BaseModel):
    policy_id: str
    status: str
    message: str

class ClaimRequest(BaseModel):
    policy_id: str
    description: str
    amount_claimed: float
    date_of_loss: date

class ClaimResponse(BaseModel):
    claim_id: str
    status: str
    message: str

class ErrorResponse(BaseModel):
    error: str
