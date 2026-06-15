"""Pydantic schemas for API request/response models."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class GenerateRequest(BaseModel):
    """Request body for PDF generation."""
    subject: str = Field(default="mathematics", description="Subject area")
    num_pages: int = Field(default=5, ge=1, le=50, description="Target pages")
    author_mode: str = Field(default="anonymous", description="Author generation mode")
    custom_author: str | None = Field(default=None, description="Custom author name (if mode is custom)")
    style_preset: str = Field(default="default", description="Style preset")
    keywords: str = Field(default="", description="Comma-separated keywords")


class GenerateResponse(BaseModel):
    """Response body for PDF generation."""
    document_id: str
    file_path: str
    title: str
    subject: str
    author: str
    page_count: int
    char_count: int
    quality_score: float
    content_hash: str
    file_size_bytes: int
    created_at: datetime
    validation_passed: bool


class SubjectInfo(BaseModel):
    """Information about an available subject."""
    name: str


class DocumentSummary(BaseModel):
    """Summary of a generated document."""
    id: str
    title: str
    subject: str
    author: str
    page_count: int
    char_count: int
    quality_score: float
    file_size_bytes: int
    created_at: str


class StatsResponse(BaseModel):
    """Generation statistics."""
    total_documents: int
    documents_by_subject: dict[str, int]
    avg_quality_score: float
    avg_page_count: float
    total_size_bytes: int
    duplicate_rejections: int


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = "ok"
    version: str
