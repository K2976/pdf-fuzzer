"""Unit tests for DuplicateTracker repository."""

from __future__ import annotations

from pathlib import Path

import pytest

from pdf_generator.persistence.database import DatabaseConnection
from pdf_generator.persistence.models import DocumentRecord
from pdf_generator.persistence.repository import DuplicateTracker
from pdf_generator.core.config import AppConfig


class TestDuplicateTracker:
    """Tests for the DuplicateTracker repository."""

    def _make_tracker(self, tmp_path: Path) -> DuplicateTracker:
        """Create a tracker with a temporary database."""
        config = AppConfig(
            db_path=tmp_path / "test.db",
            migrations_dir=Path(__file__).parent.parent.parent / "migrations",
            data_dir=Path(__file__).parent.parent.parent / "data",
            output_dir=tmp_path / "output",
        )
        return DuplicateTracker(config=config)

    def _make_record(self, **kwargs) -> DocumentRecord:
        """Create a test document record."""
        defaults = dict(
            title="Test Document",
            subject="mathematics",
            content_hash="abc123def456",
            page_count=5,
            char_count=2500,
            quality_score=85.0,
            file_path="/tmp/test.pdf",
            file_size_bytes=10000,
        )
        defaults.update(kwargs)
        return DocumentRecord(**defaults)

    def test_is_duplicate_false_for_new_hash(self, tmp_path: Path):
        """is_duplicate returns False for a new hash."""
        tracker = self._make_tracker(tmp_path)
        assert tracker.is_duplicate("never_seen_hash") is False
        tracker.close()

    def test_is_duplicate_true_after_record(self, tmp_path: Path):
        """is_duplicate returns True after recording a document with that hash."""
        tracker = self._make_tracker(tmp_path)
        record = self._make_record(content_hash="unique_hash_123")
        tracker.record(record)
        assert tracker.is_duplicate("unique_hash_123") is True
        tracker.close()

    def test_record_and_retrieve(self, tmp_path: Path):
        """record() stores a document that can be retrieved."""
        tracker = self._make_tracker(tmp_path)
        record = self._make_record(title="My Test PDF")
        tracker.record(record)

        retrieved = tracker.get_document(record.id)
        assert retrieved is not None
        assert retrieved.title == "My Test PDF"
        assert retrieved.subject == "mathematics"
        tracker.close()

    def test_get_history(self, tmp_path: Path):
        """get_history returns documents ordered by creation date."""
        tracker = self._make_tracker(tmp_path)

        for i in range(5):
            tracker.record(self._make_record(
                content_hash=f"hash_{i}",
                title=f"Doc {i}",
            ))

        history = tracker.get_history(limit=3)
        assert len(history) == 3
        tracker.close()

    def test_get_history_filtered_by_subject(self, tmp_path: Path):
        """get_history with subject filter returns only matching documents."""
        tracker = self._make_tracker(tmp_path)

        tracker.record(self._make_record(content_hash="h1", subject="math"))
        tracker.record(self._make_record(content_hash="h2", subject="science"))
        tracker.record(self._make_record(content_hash="h3", subject="math"))

        math_docs = tracker.get_history(subject="math")
        assert len(math_docs) == 2
        assert all(d.subject == "math" for d in math_docs)
        tracker.close()

    def test_get_stats(self, tmp_path: Path):
        """get_stats returns correct aggregated statistics."""
        tracker = self._make_tracker(tmp_path)

        tracker.record(self._make_record(
            content_hash="s1", subject="math",
            quality_score=80.0, page_count=4, file_size_bytes=5000,
        ))
        tracker.record(self._make_record(
            content_hash="s2", subject="science",
            quality_score=90.0, page_count=6, file_size_bytes=7000,
        ))

        stats = tracker.get_stats()
        assert stats.total_documents == 2
        assert stats.documents_by_subject == {"math": 1, "science": 1}
        assert stats.avg_quality_score == 85.0
        assert stats.avg_page_count == 5.0
        assert stats.total_size_bytes == 12000
        tracker.close()

    def test_get_nonexistent_document_returns_none(self, tmp_path: Path):
        """get_document returns None for a nonexistent ID."""
        tracker = self._make_tracker(tmp_path)
        assert tracker.get_document("nonexistent-id") is None
        tracker.close()
