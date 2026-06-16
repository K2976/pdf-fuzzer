"""DuplicateTracker — CRUD repository for generated documents."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from pdf_generator.core.config import AppConfig, get_config
from pdf_generator.core.exceptions import DatabaseError
from pdf_generator.persistence.database import DatabaseConnection
from pdf_generator.persistence.models import (
    DocumentRecord,
    GenerationLogEntry,
    TrackerStats,
)
from pdf_generator.utils.ids import format_iso

logger = logging.getLogger(__name__)


class DuplicateTracker:
    """Tracks generated documents and prevents duplicate content.

    This is the primary repository for all generated-document metadata.
    It uses the ``content_hash`` field to detect duplicate content selections.
    """

    def __init__(self, db: DatabaseConnection | None = None, config: AppConfig | None = None):
        self._config = config or get_config()
        if db is not None:
            self._db = db
            self._owns_db = False
        else:
            self._db = DatabaseConnection(self._config.db_path)
            self._owns_db = True

        # Ensure schema is up to date
        migrations_dir = self._resolve_migrations_dir()
        if migrations_dir.exists():
            self._db.migrate(migrations_dir)

    def _resolve_migrations_dir(self) -> Path:
        """Resolve the migrations directory path."""
        mdir = self._config.migrations_dir
        if mdir.is_absolute():
            return mdir
        # Try relative to project root
        current = Path(__file__).resolve().parent
        for _ in range(5):
            candidate = current / mdir
            if candidate.exists():
                return candidate
            current = current.parent
        return mdir

    def is_duplicate(self, content_hash: str) -> bool:
        """Check whether a document with this content hash already exists.

        Args:
            content_hash: SHA-256 hex string.

        Returns:
            True if a document with this hash exists.
        """
        cursor = self._db.execute(
            "SELECT 1 FROM generated_documents WHERE content_hash = ?",
            (content_hash,),
        )
        return cursor.fetchone() is not None

    def record(self, doc: DocumentRecord) -> None:
        """Insert a new document record and a CREATED log entry.

        Args:
            doc: The document to record.

        Raises:
            DatabaseError: If the insert fails (e.g. duplicate hash).
        """
        try:
            self._db.execute(
                """
                INSERT INTO generated_documents
                    (id, content_hash, title, subject, author, keywords,
                     page_count, char_count, quality_score, file_path,
                     file_size_bytes, created_at, metadata_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    doc.id,
                    doc.content_hash,
                    doc.title,
                    doc.subject,
                    doc.author,
                    doc.keywords,
                    doc.page_count,
                    doc.char_count,
                    doc.quality_score,
                    doc.file_path,
                    doc.file_size_bytes,
                    format_iso(doc.created_at),
                    doc.metadata_json,
                ),
            )
            self._db.execute(
                """
                INSERT INTO generation_log (document_id, event, detail)
                VALUES (?, 'CREATED', ?)
                """,
                (doc.id, f"Quality score: {doc.quality_score:.1f}"),
            )
            self._db.commit()
            logger.info("Recorded document %s (hash: %s…)", doc.id, doc.content_hash[:16])
        except Exception as e:
            self._db.rollback()
            raise DatabaseError(f"Failed to record document: {e}") from e

    def log_event(self, document_id: str, event: str, detail: str | None = None) -> None:
        """Record a generation event in the log.

        Args:
            document_id: The document ID (may not exist yet for rejections).
            event: Event type string.
            detail: Optional detail message.
        """
        try:
            self._db.execute(
                "INSERT INTO generation_log (document_id, event, detail) VALUES (?, ?, ?)",
                (document_id, event, detail),
            )
            self._db.commit()
        except Exception as e:
            logger.warning("Failed to log event '%s' for document %s: %s", event, document_id, e)

    def get_document(self, document_id: str) -> DocumentRecord | None:
        """Retrieve a single document by ID.

        Args:
            document_id: UUID of the document.

        Returns:
            DocumentRecord or None if not found.
        """
        cursor = self._db.execute(
            "SELECT * FROM generated_documents WHERE id = ?",
            (document_id,),
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return self._row_to_record(row)

    def get_history(
        self,
        limit: int = 20,
        offset: int = 0,
        subject: str | None = None,
    ) -> list[DocumentRecord]:
        """Retrieve generation history, newest first.

        Args:
            limit: Maximum number of records.
            offset: Pagination offset.
            subject: Optional subject filter.

        Returns:
            List of DocumentRecord objects.
        """
        if subject:
            cursor = self._db.execute(
                """
                SELECT * FROM generated_documents
                WHERE subject = ?
                ORDER BY created_at DESC
                LIMIT ? OFFSET ?
                """,
                (subject, limit, offset),
            )
        else:
            cursor = self._db.execute(
                """
                SELECT * FROM generated_documents
                ORDER BY created_at DESC
                LIMIT ? OFFSET ?
                """,
                (limit, offset),
            )
        return [self._row_to_record(row) for row in cursor.fetchall()]

    def get_stats(self) -> TrackerStats:
        """Compute aggregated generation statistics.

        Returns:
            TrackerStats with totals, averages, and per-subject counts.
        """
        # Total documents
        cursor = self._db.execute("SELECT COUNT(*) as cnt FROM generated_documents")
        total = cursor.fetchone()["cnt"]

        # Per-subject counts
        cursor = self._db.execute(
            "SELECT subject, COUNT(*) as cnt FROM generated_documents GROUP BY subject"
        )
        by_subject = {row["subject"]: row["cnt"] for row in cursor.fetchall()}

        # Averages
        cursor = self._db.execute(
            """
            SELECT
                COALESCE(AVG(quality_score), 0) as avg_qs,
                COALESCE(AVG(page_count), 0) as avg_pc,
                COALESCE(SUM(file_size_bytes), 0) as total_size
            FROM generated_documents
            """
        )
        agg = cursor.fetchone()

        # Duplicate rejections
        cursor = self._db.execute(
            "SELECT COUNT(*) as cnt FROM generation_log WHERE event = 'DUPLICATE_REJECTED'"
        )
        dup_count = cursor.fetchone()["cnt"]

        return TrackerStats(
            total_documents=total,
            documents_by_subject=by_subject,
            avg_quality_score=round(float(agg["avg_qs"]), 2),
            avg_page_count=round(float(agg["avg_pc"]), 1),
            total_size_bytes=int(agg["total_size"]),
            duplicate_rejections=dup_count,
        )

    def close(self) -> None:
        """Close the underlying database connection (only if we own it)."""
        if self._owns_db:
            self._db.close()

    @staticmethod
    def _row_to_record(row: dict) -> DocumentRecord:
        """Convert a sqlite3.Row to a DocumentRecord."""
        return DocumentRecord(
            id=row["id"],
            content_hash=row["content_hash"],
            title=row["title"],
            subject=row["subject"],
            author=row["author"],
            keywords=row["keywords"] or "",
            page_count=row["page_count"],
            char_count=row["char_count"],
            quality_score=row["quality_score"],
            file_path=row["file_path"],
            file_size_bytes=row["file_size_bytes"],
            metadata_json=row["metadata_json"],
        )
