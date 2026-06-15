"""Dataclass models for database rows."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from pdf_generator.utils.ids import generate_id, utc_now


@dataclass
class DocumentRecord:
    """Represents a generated PDF document stored in the database."""

    title: str
    subject: str
    content_hash: str
    page_count: int
    char_count: int
    quality_score: float
    file_path: str
    file_size_bytes: int
    id: str = field(default_factory=generate_id)
    author: str = "PDF Generator"
    keywords: str = ""
    created_at: datetime = field(default_factory=utc_now)
    metadata_json: str | None = None


@dataclass
class GenerationLogEntry:
    """A log entry for a generation event."""

    document_id: str
    event: str  # 'CREATED' | 'DUPLICATE_REJECTED' | 'VALIDATION_FAILED'
    detail: str | None = None
    id: int | None = None
    occurred_at: datetime = field(default_factory=utc_now)


@dataclass
class DatasetVersion:
    """Tracks the version/checksum of a loaded dataset."""

    dataset_name: str
    checksum: str
    record_count: int
    last_loaded_at: datetime = field(default_factory=utc_now)


@dataclass
class TrackerStats:
    """Aggregated statistics from the duplicate tracker."""

    total_documents: int
    documents_by_subject: dict[str, int]
    avg_quality_score: float
    avg_page_count: float
    total_size_bytes: int
    duplicate_rejections: int
