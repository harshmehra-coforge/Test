"""Quote and comparison test skeleton for BR-3 and BR-4."""
def test_quote_generation_requires_submission(client):
    """TODO: add multi-product generation, unavailable terms, compare, and select cases."""
    assert client.post("/submissions/999/generate-quotes").status_code == 400
