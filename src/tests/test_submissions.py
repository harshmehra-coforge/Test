"""Submission contract test skeleton for BR-2."""
def test_submission_requires_existing_customer(client):
    """TODO: expand missing-customer and draft lifecycle assertions."""
    response = client.post("/submissions", json={"customer_id": 999, "products": ["property"]})
    assert response.status_code == 400
