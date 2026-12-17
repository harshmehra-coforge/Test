"""Persistence protocols used by services; implementations must be transactional."""

from typing import Protocol
from uuid import UUID

from workflow_control.domain.models import Deliverable, Handoff, Publication, Workflow


class WorkflowRepository(Protocol):
    """Metadata repository contract."""

    async def create(self, workflow: Workflow) -> Workflow: ...
    async def get(self, workflow_id: UUID) -> Workflow | None: ...


class DeliverableRepository(Protocol):
    """Deliverable metadata contract."""

    async def save(self, deliverable: Deliverable) -> Deliverable: ...


class HandoffRepository(Protocol):
    """Handoff package contract."""

    async def save(self, handoff: Handoff) -> Handoff: ...


class PublicationRepository(Protocol):
    """Publication result contract."""

    async def save(self, publication: Publication) -> Publication: ...
