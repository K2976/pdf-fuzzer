"""GenerationOrchestrator — end-to-end PDF generation pipeline."""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from pdf_generator.content.mixer import ContentMixer, DocumentOutline
from pdf_generator.content.pool import ContentPool
from pdf_generator.content.selector import ContentSelector
from pdf_generator.core.config import AppConfig, get_config
from pdf_generator.core.exceptions import (
    DuplicateDocumentError,
    RenderingError,
    ValidationError,
)
from pdf_generator.persistence.models import DocumentRecord
from pdf_generator.persistence.repository import DuplicateTracker
from pdf_generator.rendering.builder import PDFBuilder
from pdf_generator.rendering.metadata import MetadataInjector
from pdf_generator.utils.ids import generate_filename, generate_id, utc_now
from pdf_generator.validation.scorer import QualityScorer, ScoreBreakdown
from pdf_generator.validation.validator import PDFValidator, ValidationResult
from pdf_generator.core.author import AuthorProvider

logger = logging.getLogger(__name__)


@dataclass
class GenerationRequest:
    """Parameters for a single PDF generation request."""
    subject: str = "mathematics"
    num_pages: int = 5
    author_mode: str = "anonymous"
    custom_author: str | None = None
    style_preset: str = "default"
    output_dir: Path | None = None
    keywords: str = ""


@dataclass
class GenerationResult:
    """The result of a successful PDF generation."""
    document_id: str
    file_path: Path
    title: str
    subject: str
    author: str
    page_count: int
    char_count: int
    quality_score: float
    score_breakdown: ScoreBreakdown
    content_hash: str
    file_size_bytes: int
    created_at: datetime
    validation: ValidationResult


class GenerationOrchestrator:
    """Orchestrates the complete PDF generation pipeline.

    Pipeline steps:
        1. Load dataset from ContentPool
        2. Select random content via ContentSelector
        3. Assemble into DocumentOutline via ContentMixer
        4. Check uniqueness against DuplicateTracker (retry if duplicate)
        5. Render PDF via PDFBuilder
        6. Validate PDF via PDFValidator
        7. Score quality via QualityScorer
        8. Save to filesystem and record in database

    Usage::

        orchestrator = GenerationOrchestrator()
        result = orchestrator.generate(GenerationRequest(subject="mathematics"))
        print(f"Generated: {result.file_path} (score: {result.quality_score})")
    """

    def __init__(
        self,
        config: AppConfig | None = None,
        content_pool: ContentPool | None = None,
        tracker: DuplicateTracker | None = None,
    ) -> None:
        self._config = config or get_config()
        self._pool = content_pool or ContentPool(self._config)
        self._selector = ContentSelector()
        self._mixer = ContentMixer(self._config)
        self._builder = PDFBuilder()
        self._validator = PDFValidator(
            min_chars_per_page=self._config.min_chars_per_page,
            max_chars_per_page=self._config.max_chars_per_page,
        )
        self._scorer = QualityScorer(self._config)
        self._tracker = tracker or DuplicateTracker(config=self._config)

    def generate(self, request: GenerationRequest | None = None) -> GenerationResult:
        """Execute the full generation pipeline.

        Args:
            request: Generation parameters. Defaults to config values if None.

        Returns:
            GenerationResult with all document details.

        Raises:
            DatasetNotFoundError: If the subject dataset doesn't exist.
            DuplicateDocumentError: If a unique document can't be generated.
            RenderingError: If PDF rendering fails.
            ValidationError: If the PDF fails validation.
        """
        if request is None:
            request = GenerationRequest(
                subject=self._config.default_subject,
                num_pages=self._config.default_pages,
                author_mode="anonymous",
                style_preset=self._config.default_style_preset,
            )

        output_dir = request.output_dir or self._config.output_dir
        created_at = utc_now()
        doc_id = generate_id()

        # Generate author name based on mode
        author_name = AuthorProvider.get_author(
            mode=request.author_mode,  # type: ignore
            custom_name=request.custom_author,
        )

        logger.info(
            "Starting generation: subject=%s, pages=%d, author=%s (mode=%s)",
            request.subject,
            request.num_pages,
            author_name,
            request.author_mode,
        )

        # Step 1: Load dataset
        dataset = self._pool.load(request.subject)

        # Steps 2–4: Select, assemble, ensure uniqueness
        outline = self._ensure_unique(
            dataset=dataset,
            request=request,
        )

        # Step 5: Render PDF
        try:
            keywords = request.keywords or request.subject
            pdf_bytes = self._builder.build(
                outline,
                author=author_name,
                keywords=keywords,
                created_at=created_at,
            )
        except Exception as e:
            raise RenderingError(f"PDF rendering failed: {e}") from e

        # Step 6: Validate
        validation = self._validator.validate(pdf_bytes, expected_min_pages=1)

        if not validation.passed:
            failures = [c.message for c in validation.checks if not c.passed]
            logger.warning("Validation failed: %s", failures)
            # Log the failure but don't hard-fail; let quality score reflect it

        # Step 7: Score quality
        score_breakdown = self._scorer.score(validation, outline)

        # Step 8: Save to filesystem
        filename = generate_filename(outline.title)
        output_dir = Path(output_dir)
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            raise RenderingError(f"Cannot create output directory '{output_dir}': {e}") from e

        file_path = output_dir / filename
        try:
            file_path.write_bytes(pdf_bytes)
        except OSError as e:
            raise RenderingError(
                f"Failed to write PDF to '{file_path}': {e}"
            ) from e
        file_size = len(pdf_bytes)

        # Step 9: Record in database
        content_hash = outline.content_hash_value()
        metadata_dict = MetadataInjector.build_metadata_dict(
            title=outline.title,
            author=author_name,
            subject=request.subject,
            keywords=keywords,
            created_at=created_at,
        )

        record = DocumentRecord(
            id=doc_id,
            title=outline.title,
            subject=request.subject,
            content_hash=content_hash,
            page_count=validation.page_count,
            char_count=validation.char_count,
            quality_score=score_breakdown.total,
            file_path=str(file_path.resolve()),
            file_size_bytes=file_size,
            author=author_name,
            keywords=keywords,
            created_at=created_at,
            metadata_json=json.dumps(metadata_dict),
        )
        try:
            self._tracker.record(record)
        except Exception as e:
            logger.error(
                "Database record failed for document %s: %s. "
                "PDF was written to '%s' but is not tracked.",
                doc_id, e, file_path,
            )

        result = GenerationResult(
            document_id=doc_id,
            file_path=file_path,
            title=outline.title,
            subject=request.subject,
            author=author_name,
            page_count=validation.page_count,
            char_count=validation.char_count,
            quality_score=score_breakdown.total,
            score_breakdown=score_breakdown,
            content_hash=content_hash,
            file_size_bytes=file_size,
            created_at=created_at,
            validation=validation,
        )

        logger.info(
            "Generation complete: %s (score: %.1f, pages: %d, size: %d bytes)",
            result.file_path,
            result.quality_score,
            result.page_count,
            result.file_size_bytes,
        )
        return result

    def _ensure_unique(
        self,
        dataset,
        request: GenerationRequest,
    ) -> DocumentOutline:
        """Select and assemble content, retrying if duplicate is detected.

        Args:
            dataset: The loaded dataset.
            request: The generation request.

        Returns:
            A unique DocumentOutline.

        Raises:
            DuplicateDocumentError: If uniqueness can't be achieved.
        """
        max_retries = self._config.max_duplicate_retries

        for attempt in range(1, max_retries + 1):
            # Fresh seed each attempt
            self._selector.reseed()
            selected = self._selector.select(dataset, request.num_pages)

            outline = self._mixer.assemble(
                content=selected,
                subject=request.subject,
                layout_id="default",
                style_preset_id=request.style_preset,
            )

            content_hash = outline.content_hash_value()

            if not self._tracker.is_duplicate(content_hash):
                logger.info(
                    "Unique content found on attempt %d/%d",
                    attempt,
                    max_retries,
                )
                return outline

            logger.info(
                "Duplicate detected on attempt %d/%d (hash: %s…)",
                attempt,
                max_retries,
                content_hash[:16],
            )

        raise DuplicateDocumentError(content_hash, max_retries)

    def get_available_subjects(self) -> list[str]:
        """Return available subject names."""
        return self._pool.available_subjects()

    def get_history(
        self,
        limit: int = 20,
        offset: int = 0,
        subject: str | None = None,
    ) -> list[DocumentRecord]:
        """Return generation history."""
        return self._tracker.get_history(limit, offset, subject)

    def get_stats(self):
        """Return generation statistics."""
        return self._tracker.get_stats()

    def close(self) -> None:
        """Release resources."""
        self._tracker.close()
