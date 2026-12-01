"""FNOL registration test skeleton for BR-7."""
def test_claim_requires_known_policy(client):
    """TODO: add complete FNOL, optional context, duplicate, and no-policy cases."""
    response = client.post("/claims", json={"policy_id": 999, "claimant_name": "Claimant", "incident_at": "2026-12-01T00:00:00Z", "location": "Unknown", "description": "Loss", "cause": "Unknown"})
    assert response.status_code == 400
