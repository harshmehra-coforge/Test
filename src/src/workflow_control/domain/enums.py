"""Enumerations for workflow, deliverable, handoff, and publication lifecycle."""

from enum import StrEnum


class WorkflowStatus(StrEnum):
    INITIATED = "initiated"
    IN_PROGRESS = "in_progress"
    BLOCKED = "blocked"
    FAILED = "failed"
    PUBLISHED = "published"


class StepRole(StrEnum):
    BA = "BA"
    PO = "PO"
    ARCHITECT = "ARCHITECT"
    DEVELOPER = "DEVELOPER"
    UNRESOLVED = "UNRESOLVED"


class StepStatus(StrEnum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    AWAITING_HANDOFF = "awaiting_handoff"
    COMPLETED = "completed"
    BLOCKED = "blocked"
    FAILED = "failed"


class DeliverableStatus(StrEnum):
    DRAFT = "draft"
    COMPLETED = "completed"
    BLOCKED = "blocked"
    FAILED = "failed"


class HandoffStatus(StrEnum):
    NOT_READY = "not_ready"
    READY = "ready"
    ACCEPTED = "accepted"
    REJECTED = "rejected"


class PublicationDestination(StrEnum):
    JIRA = "jira"
    GITHUB = "github"


class PublicationStatus(StrEnum):
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    UNKNOWN = "unknown"
    REVIEW_REQUIRED = "review_required"
