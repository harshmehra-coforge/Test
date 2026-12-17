"""Workflow orchestration service for ordered five-step execution."""

from uuid import UUID

from workflow_control.domain.enums import StepRole, StepStatus
from workflow_control.domain.models import Workflow, WorkflowStep


class OrchestrationService:
    """Creates workflow state and enforces prerequisite boundaries."""

    async def create_workflow(self, request: str) -> Workflow:
        """Create exactly five ordered steps with an unresolved fifth role."""
        roles = [StepRole.BA, StepRole.PO, StepRole.ARCHITECT, StepRole.DEVELOPER, StepRole.UNRESOLVED]
        return Workflow(request=request, steps=[WorkflowStep(sequence=i + 1, role=role) for i, role in enumerate(roles)])

    async def execute_step(self, workflow_id: UUID, step_id: UUID, resume: bool = False) -> None:
        """Start or resume an eligible step; persistence and checks are TODO."""
        # TODO: load workflow, verify predecessor completion, and block UNRESOLVED.
        raise NotImplementedError
