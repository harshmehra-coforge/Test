"""Policy binding and inquiry routes (BR-5, BR-6)."""
from fastapi import APIRouter, Depends
from app.api.dependencies import get_service
from app.models.schemas import PolicyIn
from app.services.workflows import WorkflowService
router = APIRouter(prefix="/policies", tags=["policies"])

@router.post("")
def bind(data: PolicyIn, service: WorkflowService = Depends(get_service)):
    """Bind a confirmed quote into a policy."""
    return service.bind_policy(data)

@router.get("")
def list_all(service: WorkflowService = Depends(get_service)):
    """List policies for inquiry."""
    return service.list_policies()

@router.get("/{policy_id}")
def get(policy_id: int, service: WorkflowService = Depends(get_service)):
    """Retrieve policy details."""
    return service.get_policy(policy_id)
