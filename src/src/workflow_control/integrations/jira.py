"""Jira publication adapter contract with destination validation and reconciliation."""

from typing import Protocol


class JiraAdapter(Protocol):
    """Vendor-isolated Jira interface."""

    async def validate_destination(self, project_key: str, issue_type: str) -> bool: ...
    async def publish(self, content: str, project_key: str, issue_type: str) -> str: ...
    async def reconcile(self, fingerprint: str) -> str | None: ...
