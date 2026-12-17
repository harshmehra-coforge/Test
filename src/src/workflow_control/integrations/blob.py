"""Immutable artifact-store contract for Azure Blob Storage."""

from typing import Protocol


class BlobStore(Protocol):
    """Content boundary; objects must be private and immutable after upload."""

    async def put_immutable(self, path: str, content: bytes, sha256: str) -> str: ...
    async def get(self, uri: str) -> bytes: ...
