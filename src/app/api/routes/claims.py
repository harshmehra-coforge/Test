"""FNOL claim registration and inquiry routes (BR-7)."""
from fastapi import APIRouter, Depends
from app.api.dependencies import get_service
from app.models.schemas import ClaimIn
from app.services.workflows import WorkflowService
router = APIRouter(prefix="/claims", tags=["claims"])

@router.post("")
def register(data: ClaimIn, service: WorkflowService = Depends(get_service)):
    """Register an FNOL claim."""
    return service.register_claim(data)

@router.get("")
def list_all(service: WorkflowService = Depends(get_service)):
    """List registered claims."""
    return service.list_claims()

@router.get("/{claim_id}")
def get(claim_id: int, service: WorkflowService = Depends(get_service)):
    """Retrieve a claim."""
    return service.get_claim(claim_id)
