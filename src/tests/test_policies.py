"""Policy binding and inquiry test skeleton for BR-5 and BR-6."""
def test_binding_requires_confirmation(client):
    """TODO: add atomic binding, idempotency, and inquiry cases."""
    response = client.post("/policies", json={"quote_id": 999, "effective_from": "2026-12-01T00:00:00Z"})
    assert response.status_code == 400
