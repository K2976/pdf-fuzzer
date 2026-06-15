"""PDFBuilder — orchestrates ReportLab rendering of a DocumentOutline into PDF bytes."""

from __future__ import annotations

import io
import logging
from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import (
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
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
    ACCENT_CORAL,
    BOTTOM_MARGIN,
    CONTENT_WIDTH,
    FOOTER_Y,
    HEADER_Y,
    LEFT_MARGIN,
    MID_BLUE,
    NAVY,
    PAGE_HEIGHT,
    PAGE_MARGIN,
    PAGE_WIDTH,
    RIGHT_MARGIN,
    RULE_COLOR,
    TEAL,
    TEXT_LIGHT,
    TEXT_MUTED,
    TITLE_PAGE_COLORS,
    TOP_MARGIN,
    WHITE,
    AccentBar,
    HorizontalRule,
    SectionDivider,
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
        pdf_bytes = builder.build(outline, author="Knowledge Archive")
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
            leftMargin=LEFT_MARGIN,
            rightMargin=RIGHT_MARGIN,
            topMargin=TOP_MARGIN,
            bottomMargin=BOTTOM_MARGIN,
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
        story = self._build_story(outline, author, created)

        # Store context for header/footer callbacks
        doc._outline_subject = outline.subject  # type: ignore[attr-defined]

        # Build the PDF
        doc.build(
            story,
            onFirstPage=self._on_cover_page,
            onLaterPages=self._on_content_page,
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

    # ──────────────────────────────────────────────────────────────────
    # Story construction
    # ──────────────────────────────────────────────────────────────────

    def _build_story(
        self,
        outline: DocumentOutline,
        author: str,
        created: datetime,
    ) -> list:
        """Convert the document outline into a list of ReportLab flowables."""
        story: list = []

        # Gather section titles for the TOC
        section_titles: list[str] = []
        for elem in outline.ordered_elements:
            if elem.element_type == ElementType.SECTION:
                section_titles.append(elem.data.title)
            elif elem.element_type == ElementType.REVIEW_QUESTIONS:
                section_titles.append("Review Questions")

        first_content = True

        for element in outline.ordered_elements:
            etype = element.element_type

            # ── Cover page ──
            if etype == ElementType.TITLE_PAGE:
                story.extend(
                    self._build_cover_page(element.data, author, created)
                )
                story.append(PageBreak())

                # ── Table of Contents (immediately after cover) ──
                if section_titles:
                    story.extend(self._build_toc(section_titles))
                    story.append(PageBreak())
                continue

            # ── Section divider before each major section ──
            if etype == ElementType.SECTION:
                if not first_content:
                    story.append(SectionDivider())
                else:
                    first_content = False

            # ── Delegate to registered builder ──
            builder = self._registry.get(etype.value)
            if builder is not None:
                try:
                    flowables = builder.build(element.data, self._styles)
                    # Wrap smaller elements in KeepTogether to avoid orphans
                    if etype in (
                        ElementType.FACT_BOX,
                        ElementType.CALLOUT,
                        ElementType.EXAMPLE,
                        ElementType.SVG_DIAGRAM,
                    ):
                        story.append(KeepTogether(flowables))
                    else:
                        story.extend(flowables)
                except Exception as e:
                    logger.warning(
                        "Builder for '%s' failed: %s", etype.value, e
                    )
                    story.append(
                        Paragraph(
                            f"<i>[Content: {etype.value}]</i>",
                            self._styles["BodyText"],
                        )
                    )
            else:
                logger.warning("No builder registered for: %s", etype.value)

        return story

    # ──────────────────────────────────────────────────────────────────
    # Cover page
    # ──────────────────────────────────────────────────────────────────

    def _build_cover_page(
        self,
        data: dict,
        author: str,
        created: datetime,
    ) -> list:
        """Build a professionally designed cover page.

        The cover uses a full-bleed dark background drawn by the
        _on_cover_page canvas callback.  The flowables here are
        centred white text sitting on top of that background.
        """
        title = data.get("title", "Untitled Document")
        subject = data.get("subject", "").replace("_", " ").title()

        flowables: list = []

        # Push title down to visual centre of the page
        flowables.append(Spacer(1, 68 * mm))

        # Title
        flowables.append(Paragraph(title, self._styles["DocTitle"]))
        flowables.append(Spacer(1, 4 * mm))

        # Decorative accent rule (white)
        flowables.append(_CentredRule(width=50 * mm, color=ACCENT_CORAL, thickness=2))
        flowables.append(Spacer(1, 6 * mm))

        # Subject line
        flowables.append(
            Paragraph(subject, self._styles["DocSubtitle"])
        )
        flowables.append(Spacer(1, 20 * mm))

        # Author + date
        date_str = created.strftime("%B %d, %Y")
        meta_lines = f"Prepared by {author}<br/>{date_str}"
        flowables.append(Paragraph(meta_lines, self._styles["DocMeta"]))
        flowables.append(Spacer(1, 30 * mm))

        # Generator attribution (small)
        flowables.append(
            Paragraph(
                '<font size="7.5" color="#667788">'
                "Privacy-Safe Educational PDF Generator"
                "</font>",
                self._styles["DocMeta"],
            )
        )

        return flowables

    # ──────────────────────────────────────────────────────────────────
    # Table of Contents
    # ──────────────────────────────────────────────────────────────────

    def _build_toc(self, section_titles: list[str]) -> list:
        """Build a clean table of contents page."""
        flowables: list = []

        # TOC heading with accent bar
        flowables.append(AccentBar(width=25 * mm, color=TEAL))
        flowables.append(Paragraph("Contents", self._styles["TOCTitle"]))

        flowables.append(Spacer(1, 2 * mm))

        for i, title in enumerate(section_titles, 1):
            # dotted leader line via table
            num_text = Paragraph(
                f'<font color="#1a936f"><b>{i}.</b></font>&nbsp;&nbsp;{title}',
                self._styles["TOCEntry"],
            )
            flowables.append(num_text)
            # Light separator between entries
            if i < len(section_titles):
                flowables.append(
                    HorizontalRule(
                        width=CONTENT_WIDTH,
                        thickness=0.25,
                        color=colors.HexColor("#e8e8e8"),
                        space_before=1 * mm,
                        space_after=1 * mm,
                    )
                )

        flowables.append(Spacer(1, 8 * mm))
        return flowables

    # ──────────────────────────────────────────────────────────────────
    # Canvas callbacks for headers / footers / cover background
    # ──────────────────────────────────────────────────────────────────

    @staticmethod
    def _on_cover_page(canvas, doc) -> None:
        """Draw the full-bleed dark background for the cover page."""
        canvas.saveState()

        # Full page dark background
        canvas.setFillColor(NAVY)
        canvas.rect(0, 0, PAGE_WIDTH, PAGE_HEIGHT, fill=1, stroke=0)

        # Subtle geometric accent — diagonal stripe at bottom-right
        canvas.setFillColor(colors.HexColor("#142436"))
        path = canvas.beginPath()
        path.moveTo(PAGE_WIDTH * 0.55, 0)
        path.lineTo(PAGE_WIDTH, 0)
        path.lineTo(PAGE_WIDTH, PAGE_HEIGHT * 0.35)
        path.close()
        canvas.drawPath(path, fill=1, stroke=0)

        # Top accent line
        canvas.setStrokeColor(TEAL)
        canvas.setLineWidth(3)
        canvas.line(0, PAGE_HEIGHT - 6, PAGE_WIDTH, PAGE_HEIGHT - 6)

        # Bottom accent line
        canvas.setStrokeColor(ACCENT_CORAL)
        canvas.setLineWidth(2)
        canvas.line(0, 6, PAGE_WIDTH, 6)

        canvas.restoreState()

    @staticmethod
    def _on_content_page(canvas, doc) -> None:
        """Draw refined header and footer on content pages."""
        canvas.saveState()
        page_num = canvas.getPageNumber()

        subject = ""
        if hasattr(doc, "_outline_subject") and doc._outline_subject:
            subject = doc._outline_subject.replace("_", " ").title()

        # ── Header ──
        # Thin rule line
        canvas.setStrokeColor(RULE_COLOR)
        canvas.setLineWidth(0.4)
        canvas.line(LEFT_MARGIN, HEADER_Y - 2, PAGE_WIDTH - RIGHT_MARGIN, HEADER_Y - 2)

        # Title on left, subject on right
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(TEXT_MUTED)
        canvas.drawString(LEFT_MARGIN, HEADER_Y + 2, doc.title or "")
        if subject:
            canvas.drawRightString(
                PAGE_WIDTH - RIGHT_MARGIN,
                HEADER_Y + 2,
                subject,
            )

        # ── Footer ──
        # Thin rule line
        canvas.setStrokeColor(RULE_COLOR)
        canvas.setLineWidth(0.4)
        footer_rule_y = FOOTER_Y + 6 * mm
        canvas.line(LEFT_MARGIN, footer_rule_y, PAGE_WIDTH - RIGHT_MARGIN, footer_rule_y)

        # Page number — centred, with en-dashes
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(TEXT_MUTED)
        canvas.drawCentredString(
            PAGE_WIDTH / 2,
            FOOTER_Y + 1.5 * mm,
            f"\u2013  {page_num}  \u2013",
        )

        # Attribution — right-aligned, very subtle
        canvas.setFont("Helvetica", 6)
        canvas.setFillColor(TEXT_LIGHT)
        canvas.drawRightString(
            PAGE_WIDTH - RIGHT_MARGIN,
            FOOTER_Y + 1.5 * mm,
            "Privacy-Safe PDF Generator",
        )

        canvas.restoreState()


# ──────────────────────────────────────────────────────────────────────
# Helper flowables used only by the builder
# ──────────────────────────────────────────────────────────────────────

class _CentredRule(Spacer):
    """A thin centred horizontal rule drawn as a flowable."""

    def __init__(self, width: float = 50 * mm, color=ACCENT_CORAL, thickness: float = 2):
        super().__init__(CONTENT_WIDTH, thickness + 2 * mm)
        self._rule_width = width
        self._color = color
        self._thickness = thickness

    def draw(self) -> None:
        self.canv.saveState()
        self.canv.setStrokeColor(self._color)
        self.canv.setLineWidth(self._thickness)
        self.canv.setLineCap(1)
        x_start = (CONTENT_WIDTH - self._rule_width) / 2
        y = 1 * mm
        self.canv.line(x_start, y, x_start + self._rule_width, y)
        self.canv.restoreState()
