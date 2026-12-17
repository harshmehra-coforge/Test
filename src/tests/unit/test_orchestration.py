"""Unit test skeleton for five-step workflow initialization."""

import pytest

from workflow_control.domain.enums import StepRole
from workflow_control.services.orchestration import OrchestrationService


@pytest.mark.asyncio
async def test_creates_unresolved_fifth_step() -> None:
    """The fifth role remains explicit and unassigned."""
    workflow = await OrchestrationService().create_workflow("request")
    assert len(workflow.steps) == 5
    assert workflow.steps[-1].role is StepRole.UNRESOLVED
