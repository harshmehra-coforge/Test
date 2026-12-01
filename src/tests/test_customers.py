"""Customer contract test skeleton for BR-1."""
def test_customer_create_contract(client):
    """TODO: assert create, retrieve, update, search, and validation behavior."""
    response = client.post("/customers", json={"name": "Example Insured"})
    assert response.status_code == 200
    assert response.json()["name"] == "Example Insured"
