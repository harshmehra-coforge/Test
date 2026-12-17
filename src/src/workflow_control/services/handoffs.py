"""Handoff service validating completed source deliverables and trace links."""

from uuid import UUID

from workflow_control.domain.models import Handoff


class HandoffService:
    """Builds read-only source-to-target handoff packages."""

    async def create(self, workflow_id: UUID, source_step_id: UUID, target_step_id: UUID,
                    source_deliverable_id: UUID, requirement_ids: list[str]) -> Handoff:
        """Create a handoff; source completion/access checks are TODO."""
        # TODO: reject incomplete or inaccessible sources and persist audit event.
        raise NotImplementedError
