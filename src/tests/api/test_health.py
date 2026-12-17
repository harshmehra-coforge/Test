"""Health endpoint tests."""


def test_liveness(client) -> None:
    """Liveness is available without external dependencies."""
    response = client.get("/health/live")
    assert response.status_code == 200
    assert response.json()["status"] == "live"
