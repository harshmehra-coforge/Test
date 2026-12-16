"""
Policy domain model: represents issued policy data.
"""
from datetime import date

class Policy:
    def __init__(self, policy_id: str, holder_name: str, holder_address: str, coverage_limit: float, deductible: float, property_address: str, country: str, effective_date: date, expiration_date: date, status: str):
        # TODO: Implement fields, parse/validate policy_id format
        raise NotImplementedError
