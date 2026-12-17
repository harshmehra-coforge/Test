"""Deliverable registration service preserving immutable revisions."""

from workflow_control.domain.models import Deliverable


class DeliverableService:
    """Registers metadata and delegates bytes to the artifact store."""

    async def register(self, deliverable: Deliverable) -> Deliverable:
        """Validate required metadata and persist a revision."""
        # TODO: validate producer, status, location, hash, and trace links.
        raise NotImplementedError
