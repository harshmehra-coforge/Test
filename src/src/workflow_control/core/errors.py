"""Domain errors and problem-response helpers."""

from dataclasses import dataclass


@dataclass
class DomainError(Exception):
    """Safe, requester-facing domain failure without vendor payloads."""

    title: str
    detail: str
    status_code: int = 400


class NotFoundError(DomainError):
    """Raised when a requested workflow resource is absent."""

    def __init__(self, detail: str) -> None:
        super().__init__("Resource not found", detail, 404)
