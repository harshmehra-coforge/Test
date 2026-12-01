"""SQLite connection lifecycle and schema initialization."""
from pathlib import Path
import sqlite3
from app.core.config import Settings


def connect(settings: Settings) -> sqlite3.Connection:
    """Open a foreign-key-enabled SQLite connection."""
    Path(settings.database_path).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(settings.database_path, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database(connection: sqlite3.Connection) -> None:
    """Apply the bundled schema once at startup."""
    schema_path = Path(__file__).parents[1] / "db" / "schema.sql"
    connection.executescript(schema_path.read_text(encoding="utf-8"))
    connection.commit()
