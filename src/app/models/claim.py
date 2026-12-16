"""
Claim domain model: represents FNOL claim record.
"""
from datetime import date

class Claim:
    def __init__(self, claim_id: str, policy_id: str, loss_date: date, report_date: date, loss_type: str, cause_of_loss: str, estimated_amount: float, description: str, adjuster_id: int, coverage_status: str, financial_status: str):
        # TODO: Business rule validations, field initialization
        raise NotImplementedError
