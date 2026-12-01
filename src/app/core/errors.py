"""Structured domain errors and FastAPI exception mapping."""
from dataclasses import dataclass
from typing import Any
from fastapi import Request
from fastapi.responses import JSONResponse


@dataclass
class DomainError(Exception):
    """Business validation failure with upstream BR traceability."""
    message: str
    details: Any = None
    br_ref: str = "NFR-DATA-01"
    status_code: int = 400


async def domain_error_handler(request: Request, exc: DomainError) -> JSONResponse:
    """Serialize domain errors into the common API envelope."""
    return JSONResponse(status_code=exc.status_code, content={"error": exc.message, "details": exc.details, "br_ref": exc.br_ref})
