"""SQLite repository gateway. SQL is intentionally centralized for future migration."""
import sqlite3
from typing import Any


class SQLiteRepository:
    """Small persistence gateway used by workflow services."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        self.connection = connection

    def fetch_one(self, sql: str, params: tuple[Any, ...] = ()) -> dict[str, Any] | None:
        """Fetch one row as a dictionary."""
        row = self.connection.execute(sql, params).fetchone()
        return dict(row) if row else None

    def fetch_all(self, sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
        """Fetch rows as dictionaries."""
        return [dict(row) for row in self.connection.execute(sql, params).fetchall()]

    def execute(self, sql: str, params: tuple[Any, ...] = ()) -> int:
        """Execute a write and return its generated row id."""
        cursor = self.connection.execute(sql, params)
        self.connection.commit()
        return int(cursor.lastrowid)

    def transaction(self) -> sqlite3.Connection:
        """Expose connection for multi-write atomic workflows."""
        return self.connection
