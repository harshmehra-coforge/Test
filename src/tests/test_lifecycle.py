"""End-to-end broker journey skeleton for STORY 15."""
def test_customer_to_fnol_lifecycle(client):
    """TODO: implement customer -> submission -> quotes -> compare -> bind -> FNOL."""
    health = client.get("/health")
    assert health.json() == {"status": "ok"}
