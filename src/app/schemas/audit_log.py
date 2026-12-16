"""
AuditLog schema: request/response validation.
"""
from pydantic import BaseModel

class AuditLogSchema(BaseModel):
    transaction_id: int
    entity_type: str
    entity_id: str
    operation: str
    timestamp: str
