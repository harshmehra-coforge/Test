"""GitHub publication adapter contract with repository and branch validation."""

from typing import Protocol


class GitHubAdapter(Protocol):
    """Vendor-isolated GitHub interface."""

    async def validate_destination(self, repository: str, branch: str, path: str) -> bool: ...
    async def publish(self, content: str, repository: str, branch: str, path: str) -> str: ...
    async def reconcile(self, fingerprint: str) -> str | None: ...
