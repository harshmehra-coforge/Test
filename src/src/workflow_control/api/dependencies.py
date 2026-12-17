"""FastAPI dependency wiring for settings and service boundaries."""

from workflow_control.core.config import Settings, get_settings
from workflow_control.services.orchestration import OrchestrationService


def settings() -> Settings:
    """Provide cached settings."""
    return get_settings()


def orchestration_service() -> OrchestrationService:
    """Provide orchestration service; production DI wiring is TODO."""
    return OrchestrationService()
