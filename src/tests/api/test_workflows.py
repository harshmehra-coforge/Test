"""Workflow API route test skeleton."""


def test_create_workflow(client) -> None:
    """Workflow creation returns five registered steps."""
    response = client.post("/api/v1/workflows", json={"request": "delivery request"})
    assert response.status_code == 201
    assert response.json()["step_count"] == 5
