"""Pytest fixtures for isolated FastAPI API tests."""
import tempfile
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from app.main import create_app
from app.core.config import get_settings

@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch):
    """Create an app backed by a temporary SQLite database."""
    with tempfile.TemporaryDirectory() as directory:
        monkeypatch.setenv("DATABASE_PATH", str(Path(directory) / "test.db"))
        get_settings.cache_clear()
        with TestClient(create_app()) as test_client:
            yield test_client
