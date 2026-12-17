"""Key Vault secret-provider boundary; values must never be logged or persisted."""

from typing import Protocol


class SecretProvider(Protocol):
    """Managed-identity backed secret lookup."""

    async def get_secret(self, name: str) -> str: ...
