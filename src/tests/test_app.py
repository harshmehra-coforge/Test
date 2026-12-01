"""
Automated tests for API endpoints and business rules.
"""
import pytest
from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

def test_quote_eligibility():
    # Ineligible state
    resp = client.post("/quote/", json={
        "applicant_name": "Test",
        "state": "AK",
        "coverage_amount": 10000,
        "term_years": 1
    })
    assert resp.status_code == 400 or resp.status_code == 422

    # Invalid coverage amount
    resp = client.post("/quote/", json={
        "applicant_name": "Test",
        "state": "CA",
        "coverage_amount": 1000,
        "term_years": 1
    })
    assert resp.status_code == 400 or resp.status_code == 422

    # Invalid term
    resp = client.post("/quote/", json={
        "applicant_name": "Test",
        "state": "CA",
        "coverage_amount": 10000,
        "term_years": 5
    })
    assert resp.status_code == 400 or resp.status_code == 422

    # Valid quote
    resp = client.post("/quote/", json={
        "applicant_name": "Test",
        "state": "CA",
        "coverage_amount": 10000,
        "term_years": 1
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] in ("approved", "denied")

def test_policy_lifecycle():
    # Create valid quote
    resp = client.post("/quote/", json={
        "applicant_name": "Test",
        "state": "CA",
        "coverage_amount": 10000,
        "term_years": 1
    })
    quote_id = resp.json()["id"]
    # Issue policy
    resp = client.post("/policy/", json={"quote_id": quote_id})
    assert resp.status_code == 200
    policy_id = resp.json()["id"]
    # Cancel policy
    resp = client.post(f"/policy/{policy_id}/cancel")
    assert resp.status_code == 200
    assert resp.json()["status"] == "cancelled"

def test_fnol_claim_validation():
    # Create valid quote and policy
    resp = client.post("/quote/", json={
        "applicant_name": "Test",
        "state": "CA",
        "coverage_amount": 10000,
        "term_years": 1
    })
    quote_id = resp.json()["id"]
    resp = client.post("/policy/", json={"quote_id": quote_id})
    policy_id = resp.json()["id"]
    # Submit claim
    resp = client.post("/claim/", json={
        "policy_id": policy_id,
        "loss_type": "fire",
        "description": "Test loss"
    })
    assert resp.status_code in (200, 400, 422)
