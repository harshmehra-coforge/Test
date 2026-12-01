"""Submission intake and quote-generation routes (BR-2, BR-3)."""
from fastapi import APIRouter, Depends
from app.api.dependencies import get_service
from app.models.schemas import SubmissionIn
from app.services.workflows import WorkflowService
router = APIRouter(prefix="/submissions", tags=["submissions"])

@router.post("")
def create(data: SubmissionIn, service: WorkflowService = Depends(get_service)):
    """Create an in-progress submission."""
    return service.create_submission(data)

@router.get("")
def list_all(service: WorkflowService = Depends(get_service)):
    """List submissions."""
    return service.list_submissions()

@router.get("/{submission_id}")
def get(submission_id: int, service: WorkflowService = Depends(get_service)):
    """Retrieve a submission."""
    return service.get_submission(submission_id)

@router.put("/{submission_id}")
def update(submission_id: int, data: SubmissionIn, service: WorkflowService = Depends(get_service)):
    """Update an in-progress submission."""
    return service.update_submission(submission_id, data)

@router.post("/{submission_id}/generate-quotes")
def generate(submission_id: int, service: WorkflowService = Depends(get_service)):
    """Generate local quote options."""
    return service.generate_quotes(submission_id)
