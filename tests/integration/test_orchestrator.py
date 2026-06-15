"""Integration test for the full GenerationOrchestrator pipeline."""

from __future__ import annotations

from pathlib import Path

import pytest

from pdf_generator.core.config import AppConfig
from pdf_generator.core.orchestrator import GenerationOrchestrator, GenerationRequest, GenerationResult


class TestOrchestrator:
    """Integration tests for the generation pipeline."""

    def _make_orchestrator(self, tmp_path: Path) -> GenerationOrchestrator:
        """Create an orchestrator with test config."""
        config = AppConfig(
            data_dir=Path(__file__).parent.parent.parent / "data",
            output_dir=tmp_path / "output",
            db_path=tmp_path / "test.db",
            migrations_dir=Path(__file__).parent.parent.parent / "migrations",
            default_pages=3,
        )
        return GenerationOrchestrator(config)

    def test_generate_produces_pdf(self, tmp_path: Path):
        """Full pipeline generates a PDF file that exists on disk."""
        orchestrator = self._make_orchestrator(tmp_path)
        request = GenerationRequest(
            subject="mathematics",
            num_pages=3,
            author_mode="anonymous",
        )
        result = orchestrator.generate(request)
        orchestrator.close()

        assert isinstance(result, GenerationResult)
        assert result.file_path.exists()
        assert result.file_path.suffix == ".pdf"
        assert result.author in ["Educational Content Team", "Knowledge Archive", "Study Materials Collection", "Learning Resources Group", "Academic Resource Foundation", "Curriculum Development Initiative", "Open Learning Collective", "Instructional Design Group"]
        assert result.page_count >= 1
        assert result.char_count > 0
        assert 0 <= result.quality_score <= 100
        assert result.content_hash
        assert result.document_id

    def test_generate_unique_documents(self, tmp_path: Path):
        """Generating twice produces two unique documents."""
        orchestrator = self._make_orchestrator(tmp_path)

        r1 = orchestrator.generate(GenerationRequest(subject="mathematics", num_pages=3))
        r2 = orchestrator.generate(GenerationRequest(subject="mathematics", num_pages=3))
        orchestrator.close()

        assert r1.content_hash != r2.content_hash
        assert r1.document_id != r2.document_id
        assert r1.file_path != r2.file_path

    def test_generate_science_subject(self, tmp_path: Path):
        """Generation works for the science subject."""
        orchestrator = self._make_orchestrator(tmp_path)
        result = orchestrator.generate(GenerationRequest(
            subject="science", num_pages=3,
        ))
        orchestrator.close()

        assert result.file_path.exists()
        assert result.quality_score > 0

    def test_history_after_generation(self, tmp_path: Path):
        """History contains the generated document."""
        orchestrator = self._make_orchestrator(tmp_path)
        result = orchestrator.generate(GenerationRequest(subject="mathematics", num_pages=3))

        history = orchestrator.get_history(limit=10)
        orchestrator.close()

        assert len(history) >= 1
        assert any(d.id == result.document_id for d in history)

    def test_stats_after_generation(self, tmp_path: Path):
        """Stats reflect the generated document."""
        orchestrator = self._make_orchestrator(tmp_path)
        orchestrator.generate(GenerationRequest(subject="mathematics", num_pages=3))

        stats = orchestrator.get_stats()
        orchestrator.close()

        assert stats.total_documents >= 1

    def test_available_subjects(self, tmp_path: Path):
        """available_subjects returns the installed datasets."""
        orchestrator = self._make_orchestrator(tmp_path)
        subjects = orchestrator.get_available_subjects()
        orchestrator.close()

        assert "mathematics" in subjects
        assert "science" in subjects
