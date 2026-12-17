"""Shared pytest fixtures for API and service tests."""

import pytest
from fastapi.testclient import TestClient

from workflow_control.main import create_app


@pytest.fixture
def client() -> TestClient:
    """Create a test client without external integrations."""
    return TestClient(create_app())
