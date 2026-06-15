"""PDFBuilder — orchestrates ReportLab rendering of a DocumentOutline into PDF bytes."""

from __future__ import annotations

import io
import logging
from datetime import datetime
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
)

from pdf_generator.content.mixer import DocumentOutline, ElementType
from pdf_generator.rendering.metadata import MetadataInjector
from pdf_generator.rendering.sections.base import SectionBuilder, SectionBuilderRegistry
from pdf_generator.rendering.sections.callout import CalloutBuilder
from pdf_generator.rendering.sections.example import ExampleBuilder
from pdf_generator.rendering.sections.fact_box import FactBoxBuilder
from pdf_generator.rendering.sections.review_questions import ReviewQuestionsBuilder
from pdf_generator.rendering.sections.svg_diagram import SVGDiagramBuilder
from pdf_generator.rendering.sections.table import TableBuilder
from pdf_generator.rendering.sections.text_section import TextSectionBuilder
from pdf_generator.rendering.styles import (
    PAGE_MARGIN,
    TITLE_PAGE_COLORS,
    get_stylesheet,
)
from pdf_generator.utils.ids import utc_now

logger = logging.getLogger(__name__)


def _build_default_registry() -> SectionBuilderRegistry:
    """Create and populate the default section builder registry."""
    registry = SectionBuilderRegistry()
    registry.register(ElementType.SECTION.value, TextSectionBuilder())
    registry.register(ElementType.FACT_BOX.value, FactBoxBuilder())
    registry.register(ElementType.EXAMPLE.value, ExampleBuilder())
    registry.register(ElementType.TABLE.value, TableBuilder())
    registry.register(ElementType.REVIEW_QUESTIONS.value, ReviewQuestionsBuilder())
    registry.register(ElementType.CALLOUT.value, CalloutBuilder())
    registry.register(ElementType.SVG_DIAGRAM.value, SVGDiagramBuilder())
    return registry


class PDFBuilder:
    """Converts a DocumentOutline into PDF bytes using ReportLab.

    Usage::

        builder = PDFBuilder()
        pdf_bytes = builder.build(outline, author="Dr. Smith")
    """

    def __init__(
        self,
        registry: SectionBuilderRegistry | None = None,
    ) -> None:
        self._registry = registry or _build_default_registry()
        self._styles = get_stylesheet()
        self._metadata_injector = MetadataInjector()

    def build(
        self,
        outline: DocumentOutline,
        author: str = "PDF Generator",
        keywords: str = "",
        created_at: datetime | None = None,
    ) -> bytes:
        """Render a DocumentOutline into PDF bytes.

        Args:
            outline: The document structure to render.
            author: Author name for metadata.
            keywords: Comma-separated keywords.
            created_at: Creation timestamp.

        Returns:
            The raw PDF content as bytes.
        """
        created = created_at or utc_now()
        buffer = io.BytesIO()

        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            leftMargin=PAGE_MARGIN,
            rightMargin=PAGE_MARGIN,
            topMargin=PAGE_MARGIN,
            bottomMargin=PAGE_MARGIN,
            title=outline.title,
            author=author,
        )

        # Inject metadata
        self._metadata_injector.inject(
            doc,
            title=outline.title,
            author=author,
            subject=outline.subject,
            keywords=keywords,
            created_at=created,
        )

        # Build the story (list of flowables)
        story = self._build_story(outline)

        # Build the PDF
        doc.build(
            story,
            onFirstPage=self._on_first_page,
            onLaterPages=self._on_later_pages,
        )

        pdf_bytes = buffer.getvalue()
        logger.info(
            "Built PDF: '%s' (%d bytes)",
            outline.title,
            len(pdf_bytes),
        )
        return pdf_bytes

    def build_to_file(
        self,
        outline: DocumentOutline,
        output_path: Path,
        author: str = "PDF Generator",
        keywords: str = "",
        created_at: datetime | None = None,
    ) -> int:
        """Render and write a PDF to a file.

        Args:
            outline: The document structure.
            output_path: Where to write the file.
            author: Author name.
            keywords: Keywords string.
            created_at: Creation timestamp.

        Returns:
            File size in bytes.
        """
        pdf_bytes = self.build(outline, author, keywords, created_at)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(pdf_bytes)
        logger.info("Written PDF to: %s", output_path)
        return len(pdf_bytes)

    def _build_story(self, outline: DocumentOutline) -> list:
        """Convert the document outline into a list of ReportLab flowables."""
        story: list = []

        for element in outline.ordered_elements:
            etype = element.element_type

            # Title page is handled specially
            if etype == ElementType.TITLE_PAGE:
                story.extend(self._build_title_page(element.data))
                story.append(PageBreak())
                continue

            # Delegate to the registered builder
            builder = self._registry.get(etype.value)
            if builder is not None:
                try:
                    flowables = builder.build(element.data, self._styles)
                    story.extend(flowables)
                except Exception as e:
                    logger.warning(
                        "Builder for '%s' failed: %s", etype.value, e
                    )
                    # Render a fallback placeholder
                    story.append(
                        Paragraph(
                            f"<i>[Content: {etype.value}]</i>",
                            self._styles["BodyText"],
                        )
                    )
            else:
                logger.warning("No builder registered for: %s", etype.value)

        return story

    def _build_title_page(self, data: dict) -> list:
        """Build the title page flowables."""
        title = data.get("title", "Untitled Document")
        subject = data.get("subject", "").replace("_", " ").title()

        flowables: list = []
        flowables.append(Spacer(1, 60 * mm))
        flowables.append(Paragraph(title, self._styles["DocTitle"]))
        flowables.append(Spacer(1, 10 * mm))
        flowables.append(
            Paragraph(f"Subject: {subject}", self._styles["DocSubtitle"])
        )
        flowables.append(Spacer(1, 6 * mm))
        flowables.append(
            Paragraph(
                '<font color="#999999" size="10">'
                "Generated by Privacy-Safe Educational PDF Generator"
                "</font>",
                self._styles["DocSubtitle"],
            )
        )
        return flowables

    @staticmethod
    def _on_first_page(canvas, doc) -> None:
        """Callback for the first page — draw header/footer."""
        canvas.saveState()
        # Footer with page number
        canvas.setFont("Helvetica", 8)
        canvas.setFillColorRGB(0.6, 0.6, 0.6)
        canvas.drawCentredString(
            A4[0] / 2,
            15 * mm,
            f"{doc.title} — Page 1",
        )
        canvas.restoreState()

    @staticmethod
    def _on_later_pages(canvas, doc) -> None:
        """Callback for subsequent pages — draw header/footer."""
        canvas.saveState()
        page_num = canvas.getPageNumber()

        # Header
        canvas.setFont("Helvetica", 8)
        canvas.setFillColorRGB(0.6, 0.6, 0.6)
        canvas.drawString(PAGE_MARGIN, A4[1] - 12 * mm, doc.title)
        canvas.drawRightString(
            A4[0] - PAGE_MARGIN,
            A4[1] - 12 * mm,
            doc.subject.replace("_", " ").title() if doc.subject else "",
        )

        # Footer
        canvas.drawCentredString(
            A4[0] / 2,
            15 * mm,
            f"Page {page_num}",
        )
        canvas.restoreState()
