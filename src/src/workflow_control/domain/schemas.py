"""Pydantic API contracts for control and status operations."""

from uuid import UUID
from pydantic import BaseModel, Field

from .enums import PublicationDestination


class CreateWorkflowRequest(BaseModel):
    """Originating application request."""

    request: str = Field(min_length=1)


class WorkflowResponse(BaseModel):
    """Workflow status response."""

    workflow_id: UUID
    status: str
    step_count: int


class ExecuteStepRequest(BaseModel):
    """Execution command metadata."""

    resume: bool = False


class HandoffRequest(BaseModel):
    """Handoff target and source references."""

    source_step_id: UUID
    target_step_id: UUID
    source_deliverable_id: UUID
    requirement_ids: list[str] = Field(default_factory=list)


class PublicationRequest(BaseModel):
    """Explicit destination publication command."""

    deliverable_id: UUID
    destination: PublicationDestination


class ProblemResponse(BaseModel):
    """RFC 9457-style safe error body."""

    type: str
    title: str
    status: int
    detail: str
    correlation_id: str
