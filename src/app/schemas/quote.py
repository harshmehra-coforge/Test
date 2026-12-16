"""
Quote Pydantic schema: request/response model and validation.
"""
from pydantic import BaseModel

class QuoteSchema(BaseModel):
    property_address: str
    coverage_selection: str
    rating_factor: float
    status: str
    # TODO: Add quote_id, timestamps
