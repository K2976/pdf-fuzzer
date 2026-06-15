"""MetadataInjector — sets PDF document information fields."""

from __future__ import annotations

from datetime import datetime

from reportlab.lib.pdfencrypt import StandardEncryption
from reportlab.platypus import SimpleDocTemplate

from pdf_generator.utils.ids import format_iso, utc_now


class MetadataInjector:
    """Injects document metadata (title, author, subject, keywords, date)
    into a ReportLab PDF document.

    ReportLab exposes metadata via the document's ``doc.title``, ``doc.author``,
    ``doc.subject``, and ``doc.keywords`` attributes, which map to the PDF
    ``/Info`` dictionary.
    """

    def inject(
        self,
        doc: SimpleDocTemplate,
        *,
        title: str,
        author: str = "PDF Generator",
        subject: str = "",
        keywords: str = "",
        created_at: datetime | None = None,
    ) -> None:
        """Set metadata fields on the document template.

        Args:
            doc: The SimpleDocTemplate to modify.
            title: Document title.
            author: Document author.
            subject: Document subject/category.
            keywords: Comma-separated keywords.
            created_at: Creation timestamp (defaults to now).
        """
        created = created_at or utc_now()

        doc.title = title
        doc.author = author
        doc.subject = subject
        doc.keywords = keywords
        doc.creator = f"Privacy-Safe Educational PDF Generator"

        # ReportLab doesn't have a direct creation-date setter on
        # SimpleDocTemplate, but we can use the _info dict on the canvas.
        # We store the date for the onFirstPage/onLaterPages callbacks.
        doc._custom_creation_date = format_iso(created)  # type: ignore[attr-defined]

    @staticmethod
    def build_metadata_dict(
        title: str,
        author: str,
        subject: str,
        keywords: str,
        created_at: datetime | None = None,
    ) -> dict[str, str]:
        """Build a metadata dictionary for storage/serialisation.

        Args:
            title: Document title.
            author: Author name.
            subject: Subject area.
            keywords: Comma-separated keywords.
            created_at: Creation timestamp.

        Returns:
            Dict with all metadata fields.
        """
        created = created_at or utc_now()
        return {
            "title": title,
            "author": author,
            "subject": subject,
            "keywords": keywords,
            "creator": "Privacy-Safe Educational PDF Generator",
            "created_at": format_iso(created),
        }
