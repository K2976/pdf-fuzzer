"""SQLite database connection and migration management."""

from __future__ import annotations

import logging
import sqlite3
from pathlib import Path
from typing import Any

from pdf_generator.core.exceptions import DatabaseError

logger = logging.getLogger(__name__)


class DatabaseConnection:
    """Manages the SQLite connection and schema migrations.

    Usage::

        db = DatabaseConnection(Path("tracker.db"))
        db.migrate(Path("migrations"))
        cursor = db.execute("SELECT * FROM generated_documents")
        rows = cursor.fetchall()
        db.close()

    Can also be used as a context manager::

        with DatabaseConnection(Path("tracker.db")) as db:
            db.migrate(Path("migrations"))
            ...
    """

    def __init__(self, db_path: Path) -> None:
        self._db_path = db_path
        self._conn: sqlite3.Connection | None = None

    @property
    def connection(self) -> sqlite3.Connection:
        """Return the active connection, creating it if necessary."""
        if self._conn is None:
            self._db_path.parent.mkdir(parents=True, exist_ok=True)
            self._conn = sqlite3.connect(str(self._db_path))
            self._conn.row_factory = sqlite3.Row
            self._conn.execute("PRAGMA journal_mode=WAL")
            self._conn.execute("PRAGMA foreign_keys=ON")
            logger.debug("Opened SQLite connection: %s", self._db_path)
        return self._conn

    def execute(self, sql: str, params: tuple[Any, ...] = ()) -> sqlite3.Cursor:
        """Execute a SQL statement and return the cursor.

        Args:
            sql: SQL statement (may contain ``?`` placeholders).
            params: Parameter tuple for placeholders.

        Returns:
            The resulting cursor.

        Raises:
            DatabaseError: If the SQL execution fails.
        """
        try:
            return self.connection.execute(sql, params)
        except sqlite3.Error as e:
            raise DatabaseError(f"SQL execution failed: {e}") from e

    def executemany(self, sql: str, params_seq: list[tuple[Any, ...]]) -> sqlite3.Cursor:
        """Execute a SQL statement against multiple parameter sets.

        Args:
            sql: SQL statement with ``?`` placeholders.
            params_seq: List of parameter tuples.

        Returns:
            The resulting cursor.
        """
        try:
            return self.connection.executemany(sql, params_seq)
        except sqlite3.Error as e:
            raise DatabaseError(f"SQL executemany failed: {e}") from e

    def commit(self) -> None:
        """Commit the current transaction."""
        if self._conn is not None:
            self._conn.commit()

    def rollback(self) -> None:
        """Roll back the current transaction."""
        if self._conn is not None:
            self._conn.rollback()

    def migrate(self, migrations_dir: Path) -> None:
        """Apply all SQL migration files from the given directory.

        Migration files are applied in alphabetical order. Each file is
        executed as a script. Already-applied migrations are tracked in a
        ``_migrations`` meta-table.

        Args:
            migrations_dir: Directory containing ``*.sql`` files.
        """
        if not migrations_dir.exists():
            logger.warning("Migrations directory does not exist: %s", migrations_dir)
            return

        # Create migrations tracking table
        self.execute(
            """
            CREATE TABLE IF NOT EXISTS _migrations (
                filename    TEXT PRIMARY KEY,
                applied_at  TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
            )
            """
        )
        self.commit()

        # Find already-applied migrations
        cursor = self.execute("SELECT filename FROM _migrations")
        applied = {row["filename"] for row in cursor.fetchall()}

        # Apply new migrations in order
        migration_files = sorted(migrations_dir.glob("*.sql"))
        for mf in migration_files:
            if mf.name in applied:
                logger.debug("Skipping already-applied migration: %s", mf.name)
                continue

            logger.info("Applying migration: %s", mf.name)
            sql = mf.read_text(encoding="utf-8")
            try:
                self.connection.executescript(sql)
                self.execute(
                    "INSERT INTO _migrations (filename) VALUES (?)", (mf.name,)
                )
                self.commit()
                logger.info("Migration applied successfully: %s", mf.name)
            except sqlite3.Error as e:
                self.rollback()
                raise DatabaseError(
                    f"Migration '{mf.name}' failed: {e}"
                ) from e

    def close(self) -> None:
        """Close the database connection."""
        if self._conn is not None:
            self._conn.close()
            self._conn = None
            logger.debug("Closed SQLite connection: %s", self._db_path)

    def __enter__(self) -> DatabaseConnection:
        return self

    def __exit__(self, exc_type: type | None, exc_val: Exception | None, exc_tb: Any) -> None:
        if exc_type is not None:
            self.rollback()
        else:
            self.commit()
        self.close()
