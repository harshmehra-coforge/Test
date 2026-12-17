"""PostgreSQL repository placeholder; SQLAlchemy mappings and transactions are TODO."""

from uuid import UUID

from workflow_control.domain.models import Workflow


class PostgresWorkflowRepository:
    """Repository boundary for workflow metadata."""

    async def create(self, workflow: Workflow) -> Workflow:
        """Persist a workflow in a transaction."""
        # TODO: implement parameterized SQLAlchemy query and audit event.
        raise NotImplementedError

    async def get(self, workflow_id: UUID) -> Workflow | None:
        """Load a workflow aggregate by identifier."""
        # TODO: implement indexed read and mapping.
        raise NotImplementedError
