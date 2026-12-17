"""Workflow control and status routes under /api/v1."""

from uuid import UUID
from fastapi import APIRouter, Depends, Header, status

from workflow_control.api.dependencies import orchestration_service
from workflow_control.domain.schemas import CreateWorkflowRequest, ExecuteStepRequest, WorkflowResponse
from workflow_control.services.orchestration import OrchestrationService

router = APIRouter(prefix="/api/v1/workflows", tags=["workflows"])


@router.post("", response_model=WorkflowResponse, status_code=status.HTTP_201_CREATED)
async def create_workflow(payload: CreateWorkflowRequest,
                          service: OrchestrationService = Depends(orchestration_service),
                          idempotency_key: str | None = Header(default=None, alias="Idempotency-Key")) -> WorkflowResponse:
    """Create a five-step workflow; idempotency enforcement is TODO."""
    workflow = await service.create_workflow(payload.request)
    return WorkflowResponse(workflow_id=workflow.id, status=workflow.status, step_count=len(workflow.steps))


@router.get("/{workflow_id}", response_model=WorkflowResponse)
async def get_workflow(workflow_id: UUID) -> WorkflowResponse:
    """Retrieve workflow status; repository wiring is TODO."""
    raise NotImplementedError


@router.post("/{workflow_id}/steps/{step_id}/execute", status_code=status.HTTP_202_ACCEPTED)
async def execute_step(workflow_id: UUID, step_id: UUID, payload: ExecuteStepRequest) -> dict[str, str]:
    """Start or resume an eligible step."""
    # TODO: inject orchestration service and return command status.
    return {"status": "accepted"}
