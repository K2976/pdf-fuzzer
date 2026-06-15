"""Unit tests for PDFValidator."""

from __future__ import annotations

import io

from reportlab.lib.pagesizes import A4
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm

from pdf_generator.validation.validator import PDFValidator, ValidationResult


def _build_test_pdf(text: str = "Hello World " * 100, pages: int = 1) -> bytes:
    """Build a minimal PDF with the given text for testing."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        title="Test Document",
        author="Test Author",
        subject="Test Subject",
    )
    styles = getSampleStyleSheet()
    story = []
    for _ in range(pages):
        story.append(Paragraph(text, styles["Normal"]))
        story.append(Spacer(1, 200 * mm))  # Force page break

    doc.build(story)
    return buf.getvalue()


class TestPDFValidator:
    """Tests for the PDFValidator class."""

    def test_valid_pdf_passes(self):
        """A well-formed PDF with metadata passes all checks."""
        pdf_bytes = _build_test_pdf()
        validator = PDFValidator(min_chars_per_page=50)
        result = validator.validate(pdf_bytes)

        assert isinstance(result, ValidationResult)
        assert result.passed is True
        assert result.pass_rate == 1.0

    def test_readable_check_fails_for_garbage(self):
        """Non-PDF bytes fail the readability check."""
        validator = PDFValidator()
        result = validator.validate(b"not a pdf at all")

        assert result.passed is False
        readable_check = next(c for c in result.checks if c.name == "readable")
        assert readable_check.passed is False

    def test_page_count_reported(self):
        """Validator reports the correct page count."""
        pdf_bytes = _build_test_pdf(pages=3)
        validator = PDFValidator(min_chars_per_page=10)
        result = validator.validate(pdf_bytes, expected_min_pages=2)

        assert result.page_count >= 2

    def test_char_count_reported(self):
        """Validator reports a non-zero character count."""
        pdf_bytes = _build_test_pdf()
        validator = PDFValidator(min_chars_per_page=10)
        result = validator.validate(pdf_bytes)

        assert result.char_count > 0

    def test_metadata_check(self):
        """Metadata check passes when title/author/subject are set."""
        pdf_bytes = _build_test_pdf()
        validator = PDFValidator(min_chars_per_page=10)
        result = validator.validate(pdf_bytes)

        meta_check = next(c for c in result.checks if c.name == "metadata")
        assert meta_check.passed is True

    def test_summary_contains_check_results(self):
        """summary() returns a readable string with all check names."""
        pdf_bytes = _build_test_pdf()
        validator = PDFValidator(min_chars_per_page=10)
        result = validator.validate(pdf_bytes)

        summary = result.summary()
        assert "readable" in summary
        assert "page_count" in summary
        assert "char_count" in summary
