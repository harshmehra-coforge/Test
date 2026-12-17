"""Publication coordinator for independent Jira and GitHub outcomes."""

from uuid import UUID

from workflow_control.domain.enums import PublicationDestination
from workflow_control.domain.models import Publication


class PublicationService:
    """Validates approval/destination and delegates to one adapter at a time."""

    async def publish(self, workflow_id: UUID, deliverable_id: UUID,
                      destination: PublicationDestination, idempotency_key: str) -> Publication:
        """Start publication with truthful outcome handling; adapter calls are TODO."""
        # TODO: verify completed/approved artifact and destination preflight.
        raise NotImplementedError
