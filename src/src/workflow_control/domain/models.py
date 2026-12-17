"""Typed domain records for workflow traceability; persistence mapping is TODO."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4

from .enums import (DeliverableStatus, HandoffStatus, PublicationDestination,
                    PublicationStatus, StepRole, StepStatus, WorkflowStatus)


def utc_now() -> datetime:
    """Return a timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)


@dataclass
class WorkflowStep:
    """One ordered agent step, including the unresolved fifth role."""

    sequence: int
    role: StepRole
    id: UUID = field(default_factory=uuid4)
    status: StepStatus = StepStatus.PENDING
    owner: str | None = None


@dataclass
class Workflow:
    """Workflow aggregate with exactly five ordered steps."""

    request: str
    id: UUID = field(default_factory=uuid4)
    status: WorkflowStatus = WorkflowStatus.INITIATED
    steps: list[WorkflowStep] = field(default_factory=list)
    created_at: datetime = field(default_factory=utc_now)


@dataclass
class Deliverable:
    """Immutable deliverable metadata and content-location reference."""

    workflow_id: UUID
    step_id: UUID
    type: str
    producer: str
    location: str
    revision: int
    id: UUID = field(default_factory=uuid4)
    status: DeliverableStatus = DeliverableStatus.DRAFT
    sha256: str | None = None


@dataclass
class Handoff:
    """Source-to-target package metadata with requirement trace links."""

    workflow_id: UUID
    source_step_id: UUID
    target_step_id: UUID
    source_deliverable_id: UUID
    requirement_ids: list[str]
    id: UUID = field(default_factory=uuid4)
    status: HandoffStatus = HandoffStatus.NOT_READY


@dataclass
class Publication:
    """Independent destination publication outcome."""

    workflow_id: UUID
    deliverable_id: UUID
    destination: PublicationDestination
    idempotency_key: str
    id: UUID = field(default_factory=uuid4)
    status: PublicationStatus = PublicationStatus.PENDING
    external_reference: str | None = None
