"""
Adjuster Pydantic schema: request/response model and validation.
"""
from pydantic import BaseModel

class AdjusterSchema(BaseModel):
    adjuster_id: int
    name: str
    country: str
    # TODO: Assignment and country validation
