"""Customer management routes (BR-1.1, BR-1.2)."""
from fastapi import APIRouter, Depends
from app.api.dependencies import get_service
from app.models.schemas import CustomerIn
from app.services.workflows import WorkflowService
router = APIRouter(prefix="/customers", tags=["customers"])

@router.post("")
def create(data: CustomerIn, service: WorkflowService = Depends(get_service)):
    """Create a customer."""
    return service.create_customer(data)

@router.get("")
def list_all(search: str | None = None, service: WorkflowService = Depends(get_service)):
    """Search or list customers."""
    return service.list_customers(search)

@router.get("/{customer_id}")
def get(customer_id: int, service: WorkflowService = Depends(get_service)):
    """Retrieve one customer."""
    return service.get_customer(customer_id)

@router.put("/{customer_id}")
def update(customer_id: int, data: CustomerIn, service: WorkflowService = Depends(get_service)):
    """Update one customer."""
    return service.update_customer(customer_id, data)
