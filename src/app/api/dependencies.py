"""Dependency providers for route modules."""
from fastapi import Request
from app.services.workflows import WorkflowService


def get_service(request: Request) -> WorkflowService:
    """Resolve the application workflow service from FastAPI state."""
    return request.app.state.service
