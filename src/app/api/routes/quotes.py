"""Quote, comparison, and selection routes (BR-3, BR-4)."""
from fastapi import APIRouter, Depends
from app.api.dependencies import get_service
from app.models.schemas import ComparisonRequest
from app.services.workflows import WorkflowService
router = APIRouter(prefix="/quotes", tags=["quotes"])

@router.get("")
def list_all(submission_id: int, service: WorkflowService = Depends(get_service)):
    """List quotes for a submission."""
    return service.list_quotes(submission_id)

@router.get("/{quote_id}")
def get(quote_id: int, service: WorkflowService = Depends(get_service)):
    """Retrieve quote details."""
    return service.get_quote(quote_id)

@router.post("/compare")
def compare(data: ComparisonRequest, service: WorkflowService = Depends(get_service)):
    """Compare at least two same-submission quotes."""
    return service.compare_quotes(data.quote_ids)

@router.post("/{quote_id}/select")
def select(quote_id: int, service: WorkflowService = Depends(get_service)):
    """Select an available quote for binding."""
    return service.select_quote(quote_id)
