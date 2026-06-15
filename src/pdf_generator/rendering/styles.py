"""Shared ReportLab styles for consistent PDF appearance."""

from __future__ import annotations

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch, mm


def get_stylesheet() -> dict[str, ParagraphStyle]:
    """Return the complete set of paragraph styles for PDF generation.

    Returns:
        A dict mapping style names to ParagraphStyle objects.
    """
    base = getSampleStyleSheet()
    styles: dict[str, ParagraphStyle] = {}

    # --- Document title (cover page) ---
    styles["DocTitle"] = ParagraphStyle(
        "DocTitle",
        parent=base["Title"],
        fontSize=28,
        leading=34,
        alignment=TA_CENTER,
        spaceAfter=12 * mm,
        textColor=colors.HexColor("#1a1a2e"),
        fontName="Helvetica-Bold",
    )

    # --- Document subtitle ---
    styles["DocSubtitle"] = ParagraphStyle(
        "DocSubtitle",
        parent=base["Normal"],
        fontSize=16,
        leading=20,
        alignment=TA_CENTER,
        spaceAfter=8 * mm,
        textColor=colors.HexColor("#4a4a6a"),
        fontName="Helvetica",
    )

    # --- Section heading (H1) ---
    styles["SectionHeading"] = ParagraphStyle(
        "SectionHeading",
        parent=base["Heading1"],
        fontSize=20,
        leading=26,
        spaceBefore=10 * mm,
        spaceAfter=5 * mm,
        textColor=colors.HexColor("#16213e"),
        fontName="Helvetica-Bold",
        borderWidth=0,
        borderPadding=0,
        borderColor=None,
    )

    # --- Sub-heading (H2) ---
    styles["SubHeading"] = ParagraphStyle(
        "SubHeading",
        parent=base["Heading2"],
        fontSize=15,
        leading=20,
        spaceBefore=6 * mm,
        spaceAfter=3 * mm,
        textColor=colors.HexColor("#0f3460"),
        fontName="Helvetica-Bold",
    )

    # --- Body text ---
    styles["BodyText"] = ParagraphStyle(
        "BodyText",
        parent=base["Normal"],
        fontSize=11,
        leading=16,
        alignment=TA_JUSTIFY,
        spaceBefore=2 * mm,
        spaceAfter=3 * mm,
        textColor=colors.HexColor("#2d2d2d"),
        fontName="Helvetica",
    )

    # --- Fact box text ---
    styles["FactText"] = ParagraphStyle(
        "FactText",
        parent=base["Normal"],
        fontSize=11,
        leading=15,
        alignment=TA_LEFT,
        textColor=colors.HexColor("#1a5276"),
        fontName="Helvetica-Oblique",
    )

    # --- Fact box source ---
    styles["FactSource"] = ParagraphStyle(
        "FactSource",
        parent=base["Normal"],
        fontSize=8,
        leading=10,
        alignment=TA_LEFT,
        textColor=colors.HexColor("#7f8c8d"),
        fontName="Helvetica",
    )

    # --- Example title ---
    styles["ExampleTitle"] = ParagraphStyle(
        "ExampleTitle",
        parent=base["Heading3"],
        fontSize=13,
        leading=17,
        spaceBefore=4 * mm,
        spaceAfter=2 * mm,
        textColor=colors.HexColor("#2c3e50"),
        fontName="Helvetica-Bold",
    )

    # --- Example content ---
    styles["ExampleContent"] = ParagraphStyle(
        "ExampleContent",
        parent=base["Normal"],
        fontSize=10,
        leading=14,
        alignment=TA_LEFT,
        leftIndent=10 * mm,
        spaceBefore=1 * mm,
        spaceAfter=2 * mm,
        textColor=colors.HexColor("#34495e"),
        fontName="Courier",
    )

    # --- Example explanation ---
    styles["ExampleExplanation"] = ParagraphStyle(
        "ExampleExplanation",
        parent=base["Normal"],
        fontSize=10,
        leading=14,
        alignment=TA_JUSTIFY,
        leftIndent=10 * mm,
        spaceBefore=1 * mm,
        spaceAfter=3 * mm,
        textColor=colors.HexColor("#555555"),
        fontName="Helvetica",
    )

    # --- Table title ---
    styles["TableTitle"] = ParagraphStyle(
        "TableTitle",
        parent=base["Heading3"],
        fontSize=12,
        leading=16,
        spaceBefore=4 * mm,
        spaceAfter=2 * mm,
        textColor=colors.HexColor("#2c3e50"),
        fontName="Helvetica-Bold",
    )

    # --- Table cell ---
    styles["TableCell"] = ParagraphStyle(
        "TableCell",
        parent=base["Normal"],
        fontSize=9,
        leading=12,
        alignment=TA_LEFT,
        textColor=colors.HexColor("#2d2d2d"),
        fontName="Helvetica",
    )

    # --- Table header cell ---
    styles["TableHeader"] = ParagraphStyle(
        "TableHeader",
        parent=base["Normal"],
        fontSize=9,
        leading=12,
        alignment=TA_LEFT,
        textColor=colors.white,
        fontName="Helvetica-Bold",
    )

    # --- Question text ---
    styles["QuestionText"] = ParagraphStyle(
        "QuestionText",
        parent=base["Normal"],
        fontSize=11,
        leading=15,
        spaceBefore=3 * mm,
        spaceAfter=1 * mm,
        textColor=colors.HexColor("#2d2d2d"),
        fontName="Helvetica-Bold",
    )

    # --- Question choice ---
    styles["QuestionChoice"] = ParagraphStyle(
        "QuestionChoice",
        parent=base["Normal"],
        fontSize=10,
        leading=14,
        leftIndent=8 * mm,
        spaceBefore=0.5 * mm,
        textColor=colors.HexColor("#444444"),
        fontName="Helvetica",
    )

    # --- Callout text ---
    styles["CalloutText"] = ParagraphStyle(
        "CalloutText",
        parent=base["Normal"],
        fontSize=10,
        leading=14,
        alignment=TA_LEFT,
        textColor=colors.HexColor("#2d2d2d"),
        fontName="Helvetica",
    )

    # --- Callout label ---
    styles["CalloutLabel"] = ParagraphStyle(
        "CalloutLabel",
        parent=base["Normal"],
        fontSize=10,
        leading=14,
        alignment=TA_LEFT,
        fontName="Helvetica-Bold",
    )

    # --- Diagram caption ---
    styles["DiagramCaption"] = ParagraphStyle(
        "DiagramCaption",
        parent=base["Normal"],
        fontSize=9,
        leading=12,
        alignment=TA_CENTER,
        spaceBefore=2 * mm,
        spaceAfter=4 * mm,
        textColor=colors.HexColor("#666666"),
        fontName="Helvetica-Oblique",
    )

    # --- Footer ---
    styles["Footer"] = ParagraphStyle(
        "Footer",
        parent=base["Normal"],
        fontSize=8,
        leading=10,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#999999"),
        fontName="Helvetica",
    )

    return styles


# ---------------------------------------------------------------------------
# Colour palettes for styled elements
# ---------------------------------------------------------------------------

CALLOUT_COLORS = {
    "tip": {
        "background": colors.HexColor("#e8f8f5"),
        "border": colors.HexColor("#1abc9c"),
        "label_color": colors.HexColor("#148f77"),
        "icon": "💡",
    },
    "warning": {
        "background": colors.HexColor("#fef9e7"),
        "border": colors.HexColor("#f39c12"),
        "label_color": colors.HexColor("#d68910"),
        "icon": "⚠️",
    },
    "note": {
        "background": colors.HexColor("#eaf2f8"),
        "border": colors.HexColor("#2980b9"),
        "label_color": colors.HexColor("#1f618d"),
        "icon": "📝",
    },
    "important": {
        "background": colors.HexColor("#fdedec"),
        "border": colors.HexColor("#e74c3c"),
        "label_color": colors.HexColor("#c0392b"),
        "icon": "❗",
    },
}

FACT_BOX_COLORS = {
    "background": colors.HexColor("#f0f9ff"),
    "border": colors.HexColor("#3498db"),
    "icon": "🔬",
}

TABLE_COLORS = {
    "header_bg": colors.HexColor("#2c3e50"),
    "row_even": colors.HexColor("#f8f9fa"),
    "row_odd": colors.white,
    "grid": colors.HexColor("#dee2e6"),
}

TITLE_PAGE_COLORS = {
    "background": colors.HexColor("#1a1a2e"),
    "title": colors.white,
    "subtitle": colors.HexColor("#e0e0ff"),
    "accent": colors.HexColor("#e94560"),
}

# Page dimensions
PAGE_MARGIN = 20 * mm
CONTENT_WIDTH = 170 * mm  # A4 width minus margins
