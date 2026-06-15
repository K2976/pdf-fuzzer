"""FastAPI routes for the PDF Generator REST API."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse

from pdf_generator import __version__
from pdf_generator.api.schemas import (
    DocumentSummary,
    GenerateRequest,
    GenerateResponse,
    HealthResponse,
    StatsResponse,
    SubjectInfo,
)
from pdf_generator.core.config import get_config
from pdf_generator.core.exceptions import (
    DatasetNotFoundError,
    DuplicateDocumentError,
    PDFGeneratorError,
)
from pdf_generator.core.orchestrator import GenerationOrchestrator, GenerationRequest
from pdf_generator.utils.ids import format_iso

router = APIRouter(prefix="/api/v1")


def _get_orchestrator() -> GenerationOrchestrator:
    """Create a fresh orchestrator instance."""
    return GenerationOrchestrator(get_config())


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(status="ok", version=__version__)


@router.post("/generate", response_model=GenerateResponse)
async def generate_pdf(body: GenerateRequest):
    """Generate a new educational PDF document."""
    orchestrator = _get_orchestrator()
    try:
        request = GenerationRequest(
            subject=body.subject,
            num_pages=body.num_pages,
            author_mode=body.author_mode,
            custom_author=body.custom_author,
            style_preset=body.style_preset,
            keywords=body.keywords,
        )
        result = orchestrator.generate(request)
        return GenerateResponse(
            document_id=result.document_id,
            file_path=str(result.file_path),
            title=result.title,
            subject=result.subject,
            author=result.author,
            page_count=result.page_count,
            char_count=result.char_count,
            quality_score=result.quality_score,
            content_hash=result.content_hash,
            file_size_bytes=result.file_size_bytes,
            created_at=result.created_at,
            validation_passed=result.validation.passed,
        )
    except DatasetNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except DuplicateDocumentError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except PDFGeneratorError as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        orchestrator.close()


@router.get("/subjects", response_model=list[SubjectInfo])
async def list_subjects():
    """List all available educational subjects."""
    orchestrator = _get_orchestrator()
    try:
        subjects = orchestrator.get_available_subjects()
        return [SubjectInfo(name=s) for s in subjects]
    finally:
        orchestrator.close()


@router.get("/documents", response_model=list[DocumentSummary])
async def list_documents(
    subject: str | None = Query(None, description="Filter by subject"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    """List generated documents with optional filtering."""
    orchestrator = _get_orchestrator()
    try:
        records = orchestrator.get_history(limit=limit, offset=offset, subject=subject)
        return [
            DocumentSummary(
                id=r.id,
                title=r.title,
                subject=r.subject,
                author=r.author,
                page_count=r.page_count,
                char_count=r.char_count,
                quality_score=r.quality_score,
                file_size_bytes=r.file_size_bytes,
                created_at=format_iso(r.created_at) if hasattr(r.created_at, 'strftime') else str(r.created_at),
            )
            for r in records
        ]
    finally:
        orchestrator.close()


@router.get("/documents/{document_id}")
async def get_document(document_id: str):
    """Get details of a specific generated document."""
    orchestrator = _get_orchestrator()
    try:
        from pdf_generator.persistence.repository import DuplicateTracker
        tracker = DuplicateTracker(config=get_config())
        doc = tracker.get_document(document_id)
        tracker.close()
        if doc is None:
            raise HTTPException(status_code=404, detail=f"Document not found: {document_id}")
        return DocumentSummary(
            id=doc.id,
            title=doc.title,
            subject=doc.subject,
            author=doc.author,
            page_count=doc.page_count,
            char_count=doc.char_count,
            quality_score=doc.quality_score,
            file_size_bytes=doc.file_size_bytes,
            created_at=format_iso(doc.created_at) if hasattr(doc.created_at, 'strftime') else str(doc.created_at),
        )
    finally:
        orchestrator.close()


@router.get("/documents/{document_id}/download")
async def download_document(document_id: str):
    """Download a generated PDF file."""
    tracker = __import__("pdf_generator.persistence.repository", fromlist=["DuplicateTracker"]).DuplicateTracker(config=get_config())
    doc = tracker.get_document(document_id)
    tracker.close()

    if doc is None:
        raise HTTPException(status_code=404, detail=f"Document not found: {document_id}")

    file_path = Path(doc.file_path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="PDF file not found on disk")

    return FileResponse(
        path=str(file_path),
        media_type="application/pdf",
        filename=file_path.name,
    )


@router.get("/stats", response_model=StatsResponse)
async def get_stats():
    """Get generation statistics."""
    orchestrator = _get_orchestrator()
    try:
        stats = orchestrator.get_stats()
        return StatsResponse(
            total_documents=stats.total_documents,
            documents_by_subject=stats.documents_by_subject,
            avg_quality_score=stats.avg_quality_score,
            avg_page_count=stats.avg_page_count,
            total_size_bytes=stats.total_size_bytes,
            duplicate_rejections=stats.duplicate_rejections,
        )
    finally:
        orchestrator.close()
