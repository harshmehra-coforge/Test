"""Application workflows for BR-1 through BR-7.

The methods provide contracts and transaction boundaries. Replace deterministic MVP rules
with approved product/rating rules when OQ-03/OQ-06 are resolved.
"""
from datetime import datetime, timezone
import json
from typing import Any
from app.core.errors import DomainError
from app.models.schemas import CustomerIn, SubmissionIn, PolicyIn, ClaimIn
from app.repositories.sqlite import SQLiteRepository


def now() -> str:
    """Return a UTC timestamp suitable for SQLite text storage."""
    return datetime.now(timezone.utc).isoformat()


class WorkflowService:
    """Coordinates validation, repository calls, and atomic policy/claim writes."""

    def __init__(self, repository: SQLiteRepository) -> None:
        self.repo = repository

    def create_customer(self, data: CustomerIn) -> dict[str, Any]:
        """Create a customer (BR-1.1.1)."""
        timestamp = now()
        identifier = self.repo.execute("INSERT INTO customers(name, customer_type, email, phone, address, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?, 'active', ?, ?)", (data.name, data.customer_type, data.email, data.phone, data.address, timestamp, timestamp))
        return self.get_customer(identifier)

    def list_customers(self, search: str | None = None) -> list[dict[str, Any]]:
        """Search customers by name, email, or phone (BR-1.1.3)."""
        if search:
            value = f"%{search}%"
            return self.repo.fetch_all("SELECT * FROM customers WHERE name LIKE ? OR email LIKE ? OR phone LIKE ? ORDER BY customer_id DESC", (value, value, value))
        return self.repo.fetch_all("SELECT * FROM customers ORDER BY customer_id DESC")

    def get_customer(self, customer_id: int) -> dict[str, Any]:
        """Retrieve a customer or raise a traceable not-found error."""
        record = self.repo.fetch_one("SELECT * FROM customers WHERE customer_id = ?", (customer_id,))
        if not record:
            raise DomainError("Customer not found", {"customer_id": customer_id}, "BR-1.1.3", 404)
        return record

    def update_customer(self, customer_id: int, data: CustomerIn) -> dict[str, Any]:
        """Update permitted customer fields while preserving relationships."""
        self.get_customer(customer_id)
        self.repo.execute("UPDATE customers SET name=?, customer_type=?, email=?, phone=?, address=?, updated_at=? WHERE customer_id=?", (data.name, data.customer_type, data.email, data.phone, data.address, now(), customer_id))
        return self.get_customer(customer_id)

    def create_submission(self, data: SubmissionIn) -> dict[str, Any]:
        """Persist an in-progress customer-linked submission (BR-2.1.1)."""
        self.get_customer(data.customer_id)
        timestamp = now()
        identifier = self.repo.execute("INSERT INTO submissions(customer_id, products, risk_details, coverage_needs, claims_history, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?, 'in_progress', ?, ?)", (data.customer_id, json.dumps(data.products), json.dumps(data.risk_details), json.dumps(data.coverage_needs), json.dumps(data.claims_history), timestamp, timestamp))
        return self.get_submission(identifier)

    def get_submission(self, submission_id: int) -> dict[str, Any]:
        """Retrieve and decode a submission."""
        record = self.repo.fetch_one("SELECT * FROM submissions WHERE submission_id=?", (submission_id,))
        if not record:
            raise DomainError("Submission not found", {"submission_id": submission_id}, "BR-2.1.1", 404)
        for key in ("products", "risk_details", "coverage_needs", "claims_history"):
            record[key] = json.loads(record[key])
        return record

    def update_submission(self, submission_id: int, data: SubmissionIn) -> dict[str, Any]:
        """Update an in-progress submission (BR-2.1.2)."""
        self.get_submission(submission_id)
        self.get_customer(data.customer_id)
        self.repo.execute("UPDATE submissions SET customer_id=?, products=?, risk_details=?, coverage_needs=?, claims_history=?, updated_at=? WHERE submission_id=?", (data.customer_id, json.dumps(data.products), json.dumps(data.risk_details), json.dumps(data.coverage_needs), json.dumps(data.claims_history), now(), submission_id))
        return self.get_submission(submission_id)

    def list_submissions(self) -> list[dict[str, Any]]:
        """List submissions for operational inquiry."""
        return self.repo.fetch_all("SELECT * FROM submissions ORDER BY submission_id DESC")

    def generate_quotes(self, submission_id: int) -> list[dict[str, Any]]:
        """Generate deterministic local options for each selected product (BR-3.1.1)."""
        submission = self.get_submission(submission_id)
        if not submission["products"]:
            raise DomainError("Submission has no products", None, "BR-2.2.1")
        timestamp = now()
        self.repo.execute("UPDATE submissions SET status='ready_for_quote', updated_at=? WHERE submission_id=?", (timestamp, submission_id))
        output = []
        for product in submission["products"]:
            premium = 1000.0 + (len(product) * 100.0)
            quote_id = self.repo.execute("INSERT INTO quotes(submission_id, product, premium, status, created_at, updated_at) VALUES (?, ?, ?, 'available', ?, ?)", (submission_id, product, premium, timestamp, timestamp))
            term = {"coverage": "standard", "limit": 100000, "deductible": 1000, "exclusions": [], "endorsements": []}
            self.repo.execute("INSERT INTO coverage_terms(quote_id, term_type, term_value) VALUES (?, ?, ?)", (quote_id, "standard", json.dumps(term)))
            output.append(self.get_quote(quote_id))
        return output

    def get_quote(self, quote_id: int) -> dict[str, Any]:
        """Retrieve quote plus coverage terms."""
        quote = self.repo.fetch_one("SELECT * FROM quotes WHERE quote_id=?", (quote_id,))
        if not quote:
            raise DomainError("Quote not found", {"quote_id": quote_id}, "BR-3.1.2", 404)
        terms = self.repo.fetch_all("SELECT term_type, term_value FROM coverage_terms WHERE quote_id=?", (quote_id,))
        quote["terms"] = [json.loads(item["term_value"]) | {"type": item["term_type"]} for item in terms]
        return quote

    def list_quotes(self, submission_id: int) -> list[dict[str, Any]]:
        """List quote options for a submission."""
        return [self.get_quote(row["quote_id"]) for row in self.repo.fetch_all("SELECT quote_id FROM quotes WHERE submission_id=? ORDER BY quote_id", (submission_id,))]

    def compare_quotes(self, quote_ids: list[int]) -> list[dict[str, Any]]:
        """Validate same-submission quote comparison (BR-4.1.1)."""
        quotes = [self.get_quote(identifier) for identifier in quote_ids]
        submissions = {quote["submission_id"] for quote in quotes}
        if len(quote_ids) < 2 or len(submissions) != 1:
            raise DomainError("At least two quotes from the same submission are required", {"quote_ids": quote_ids}, "BR-4.1.1")
        return quotes

    def select_quote(self, quote_id: int) -> dict[str, Any]:
        """Mark an available quote as selected for binding (BR-4.2.1)."""
        quote = self.get_quote(quote_id)
        if quote["status"] != "available":
            raise DomainError("Quote is not available", None, "BR-4.2.1")
        self.repo.execute("UPDATE quotes SET selected=0 WHERE submission_id=?", (quote["submission_id"],))
        self.repo.execute("UPDATE quotes SET selected=1, updated_at=? WHERE quote_id=?", (now(), quote_id))
        return self.get_quote(quote_id)

    def bind_policy(self, data: PolicyIn) -> dict[str, Any]:
        """Atomically bind a selected quote into one policy (BR-5.1.1)."""
        if not data.confirmation:
            raise DomainError("Binding confirmation is required", None, "BR-5.1.3")
        quote = self.get_quote(data.quote_id)
        if quote["status"] != "available":
            raise DomainError("Quote is unavailable", None, "BR-5.1.1")
        existing = self.repo.fetch_one("SELECT * FROM policies WHERE quote_id=?", (data.quote_id,))
        if existing:
            return existing
        submission = self.get_submission(quote["submission_id"])
        timestamp = now()
        connection = self.repo.transaction()
        try:
            cursor = connection.execute("INSERT INTO policies(customer_id, submission_id, quote_id, premium, status, effective_from, effective_to, created_at, updated_at) VALUES (?, ?, ?, ?, 'bound', ?, ?, ?, ?)", (submission["customer_id"], quote["submission_id"], data.quote_id, quote["premium"], data.effective_from.isoformat(), data.effective_to.isoformat() if data.effective_to else None, timestamp, timestamp))
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        return self.get_policy(int(cursor.lastrowid))

    def get_policy(self, policy_id: int) -> dict[str, Any]:
        """Retrieve policy by identifier (BR-6.1.1)."""
        record = self.repo.fetch_one("SELECT * FROM policies WHERE policy_id=?", (policy_id,))
        if not record:
            raise DomainError("Policy not found", {"policy_id": policy_id}, "BR-6.1.1", 404)
        return record

    def list_policies(self) -> list[dict[str, Any]]:
        """List policies for inquiry."""
        return self.repo.fetch_all("SELECT * FROM policies ORDER BY policy_id DESC")

    def register_claim(self, data: ClaimIn) -> dict[str, Any]:
        """Atomically register FNOL against an existing policy (BR-7.1.1)."""
        policy = self.get_policy(data.policy_id)
        timestamp = now()
        identifier = self.repo.execute("INSERT INTO claims(policy_id, customer_id, claimant_name, incident_at, location, description, cause, involved_parties, loss_details, initial_estimate, official_report_reference, witnesses, status, registered_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'registered', ?, ?)", (data.policy_id, policy["customer_id"], data.claimant_name, data.incident_at.isoformat(), data.location, data.description, data.cause, json.dumps(data.involved_parties), json.dumps(data.loss_details), data.initial_estimate, data.official_report_reference, json.dumps(data.witnesses), timestamp, timestamp))
        return self.get_claim(identifier)

    def get_claim(self, claim_id: int) -> dict[str, Any]:
        """Retrieve a registered FNOL claim."""
        claim = self.repo.fetch_one("SELECT * FROM claims WHERE claim_id=?", (claim_id,))
        if not claim:
            raise DomainError("Claim not found", {"claim_id": claim_id}, "BR-7.2.1", 404)
        for key in ("involved_parties", "loss_details", "witnesses"):
            claim[key] = json.loads(claim[key])
        return claim

    def list_claims(self) -> list[dict[str, Any]]:
        """List claims for inquiry."""
        return self.repo.fetch_all("SELECT * FROM claims ORDER BY claim_id DESC")
