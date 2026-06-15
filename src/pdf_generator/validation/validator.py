"""PDFValidator — validates generated PDFs against quality criteria."""

from __future__ import annotations

import io
import logging
from dataclasses import dataclass, field
from typing import Any

from PyPDF2 import PdfReader

logger = logging.getLogger(__name__)


@dataclass
class CheckResult:
    """Result of a single validation check."""
    name: str
    passed: bool
    expected: Any = None
    actual: Any = None
    message: str = ""


@dataclass
class ValidationResult:
    """Aggregated validation result across all checks."""
    checks: list[CheckResult] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        """True if all checks passed."""
        return all(c.passed for c in self.checks)

    @property
    def pass_rate(self) -> float:
        """Fraction of checks that passed (0.0 – 1.0)."""
        if not self.checks:
            return 1.0
        return sum(1 for c in self.checks if c.passed) / len(self.checks)

    @property
    def page_count(self) -> int:
        """Extracted page count from checks, or 0."""
        for c in self.checks:
            if c.name == "page_count" and c.actual is not None:
                return int(c.actual)
        return 0

    @property
    def char_count(self) -> int:
        """Extracted character count from checks, or 0."""
        for c in self.checks:
            if c.name == "char_count" and c.actual is not None:
                return int(c.actual)
        return 0

    def summary(self) -> str:
        """Human-readable summary of all checks."""
        lines = []
        for c in self.checks:
            status = "✅" if c.passed else "❌"
            lines.append(f"  {status} {c.name}: {c.message}")
        overall = "PASSED" if self.passed else "FAILED"
        return f"Validation {overall} ({self.pass_rate:.0%})\n" + "\n".join(lines)


class PDFValidator:
    """Validates a PDF against structural and content criteria.

    Checks:
        - Page count (must be >= 1)
        - Character count (must meet minimum threshold)
        - Extractable text (at least some text must be extractable)
        - Metadata presence (title, author, subject)
    """

    def __init__(
        self,
        min_chars_per_page: int = 200,
        max_chars_per_page: int = 4000,
    ) -> None:
        self._min_chars_per_page = min_chars_per_page
        self._max_chars_per_page = max_chars_per_page

    def validate(
        self,
        pdf_bytes: bytes,
        expected_min_pages: int = 1,
    ) -> ValidationResult:
        """Run all validation checks against PDF bytes.

        Args:
            pdf_bytes: Raw PDF content.
            expected_min_pages: Minimum expected page count.

        Returns:
            ValidationResult with all check outcomes.
        """
        result = ValidationResult()

        try:
            reader = PdfReader(io.BytesIO(pdf_bytes))
        except Exception as e:
            result.checks.append(CheckResult(
                name="readable",
                passed=False,
                message=f"Failed to read PDF: {e}",
            ))
            return result

        result.checks.append(CheckResult(
            name="readable",
            passed=True,
            message="PDF is readable",
        ))

        # 1. Page count
        result.checks.append(self._check_page_count(reader, expected_min_pages))

        # 2. Text extraction + character count
        text, char_count = self._extract_text(reader)
        result.checks.append(self._check_char_count(reader, char_count))

        # 3. Extractable text quality
        result.checks.append(self._check_extractable_text(text, char_count))

        # 4. Metadata
        result.checks.append(self._check_metadata(reader))

        # 5. Privacy Check
        result.checks.append(self._check_privacy(reader, text))

        logger.info("Validation: %s", "PASSED" if result.passed else "FAILED")
        return result

    def _check_page_count(
        self,
        reader: PdfReader,
        expected_min: int,
    ) -> CheckResult:
        """Check that the PDF has at least the expected number of pages."""
        actual = len(reader.pages)
        passed = actual >= expected_min
        return CheckResult(
            name="page_count",
            passed=passed,
            expected=f">= {expected_min}",
            actual=actual,
            message=f"{actual} pages (expected >= {expected_min})",
        )

    def _extract_text(self, reader: PdfReader) -> tuple[str, int]:
        """Extract all text from the PDF and count characters."""
        full_text = ""
        for page in reader.pages:
            text = page.extract_text() or ""
            full_text += text
        return full_text, len(full_text)

    def _check_char_count(
        self,
        reader: PdfReader,
        char_count: int,
    ) -> CheckResult:
        """Check character count is within reasonable bounds."""
        num_pages = len(reader.pages)
        min_total = self._min_chars_per_page * max(num_pages - 1, 1)  # Exclude title page
        passed = char_count >= min_total
        return CheckResult(
            name="char_count",
            passed=passed,
            expected=f">= {min_total}",
            actual=char_count,
            message=f"{char_count} chars (minimum: {min_total})",
        )

    def _check_extractable_text(
        self,
        text: str,
        char_count: int,
    ) -> CheckResult:
        """Check that meaningful text can be extracted."""
        # At least 50 chars of actual text content
        has_text = char_count >= 50
        # Check for word-like content (not just whitespace/garbage)
        word_count = len(text.split())
        has_words = word_count >= 10
        passed = has_text and has_words
        return CheckResult(
            name="extractable_text",
            passed=passed,
            expected="meaningful text content",
            actual=f"{word_count} words, {char_count} chars",
            message=f"{word_count} words extractable" if passed else "Insufficient extractable text",
        )

    def _check_metadata(self, reader: PdfReader) -> CheckResult:
        """Check that essential metadata fields are present."""
        meta = reader.metadata
        if meta is None:
            return CheckResult(
                name="metadata",
                passed=False,
                message="No metadata found",
            )

        fields_present: list[str] = []
        fields_missing: list[str] = []

        for field_name in ["title", "author", "subject"]:
            value = getattr(meta, field_name, None)
            if value and str(value).strip():
                fields_present.append(field_name)
            else:
                fields_missing.append(field_name)

        passed = len(fields_missing) == 0
        return CheckResult(
            name="metadata",
            passed=passed,
            expected="title, author, subject",
            actual=", ".join(fields_present) if fields_present else "none",
            message=(
                f"All metadata present: {', '.join(fields_present)}"
                if passed
                else f"Missing metadata: {', '.join(fields_missing)}"
            ),
        )

    def _check_privacy(self, reader: PdfReader, text: str) -> CheckResult:
        """Check for leaked personal information."""
        import getpass
        import socket
        
        violations = []
        
        lower_text = text.lower()
        
        # 1. Check OS username
        username = getpass.getuser().lower()
        if username and username in lower_text:
            violations.append(f"OS username '{username}' found in text")
            
        # 2. Check local paths
        if "/users/" in lower_text or "c:\\" in lower_text or "/home/" in lower_text:
            violations.append("Local file path found in text")
            
        # 3. Check hostname
        hostname = socket.gethostname().lower()
        if hostname and hostname != "localhost" and hostname in lower_text:
            violations.append("Machine hostname found in text")
            
        # 4. Check metadata
        meta = reader.metadata
        if meta:
            meta_str = str(meta).lower()
            if username and username in meta_str:
                violations.append("OS username found in metadata")
            if "/users/" in meta_str or "c:\\" in meta_str or "/home/" in meta_str:
                violations.append("Local file path found in metadata")

        passed = len(violations) == 0
        return CheckResult(
            name="privacy",
            passed=passed,
            expected="No personal info",
            actual=", ".join(violations) if not passed else "Clean",
            message=f"Privacy violations: {', '.join(violations)}" if not passed else "No personal info detected",
        )

