"""Pydantic contracts for portal resources and workflow actions."""
from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field


class CustomerIn(BaseModel):
    name: str = Field(min_length=1)
    customer_type: str = "individual"
    email: str | None = None
    phone: str | None = None
    address: str | None = None


class Customer(CustomerIn):
    customer_id: int
    status: str
    created_at: datetime
    updated_at: datetime


class SubmissionIn(BaseModel):
    customer_id: int
    products: list[str] = Field(min_length=1)
    risk_details: dict[str, Any] = Field(default_factory=dict)
    coverage_needs: dict[str, Any] = Field(default_factory=dict)
    claims_history: list[dict[str, Any]] = Field(default_factory=list)


class Submission(SubmissionIn):
    submission_id: int
    status: str
    created_at: datetime
    updated_at: datetime


class Quote( BaseModel):
    quote_id: int
    submission_id: int
    product: str
    premium: float
    status: str
    terms: list[dict[str, Any]]
    created_at: datetime
    updated_at: datetime


class ComparisonRequest(BaseModel):
    quote_ids: list[int] = Field(min_length=2)


class QuoteSelection(BaseModel):
    quote_id: int


class PolicyIn(BaseModel):
    quote_id: int
    effective_from: datetime
    effective_to: datetime | None = None
    confirmation: bool = False


class Policy(BaseModel):
    policy_id: int
    customer_id: int
    submission_id: int
    quote_id: int
    premium: float
    status: str
    effective_from: datetime
    effective_to: datetime | None
    created_at: datetime
    updated_at: datetime


class ClaimIn(BaseModel):
    policy_id: int
    claimant_name: str = Field(min_length=1)
    incident_at: datetime
    location: str = Field(min_length=1)
    description: str = Field(min_length=1)
    cause: str = Field(min_length=1)
    involved_parties: list[dict[str, Any]] = Field(default_factory=list)
    loss_details: dict[str, Any] = Field(default_factory=dict)
    initial_estimate: float | None = None
    official_report_reference: str | None = None
    witnesses: list[dict[str, Any]] = Field(default_factory=list)


class Claim(ClaimIn):
    claim_id: int
    customer_id: int
    status: str
    registered_at: datetime
    updated_at: datetime
