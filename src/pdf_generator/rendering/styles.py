"""Shared ReportLab styles for professional educational PDF appearance.

This module defines the complete visual design system:
  - Typography hierarchy (title → H1 → H2 → H3 → body → caption)
  - Colour palettes for every element type
  - Page geometry constants
  - Custom flowable components (horizontal rules, section dividers)
"""

from __future__ import annotations

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch, mm
from reportlab.platypus import Flowable


# ═══════════════════════════════════════════════════════════════════════════
# Page Geometry
# ═══════════════════════════════════════════════════════════════════════════

PAGE_WIDTH, PAGE_HEIGHT = 595.27, 841.89  # A4 in points
LEFT_MARGIN = 24 * mm
RIGHT_MARGIN = 20 * mm
TOP_MARGIN = 22 * mm
BOTTOM_MARGIN = 22 * mm
PAGE_MARGIN = LEFT_MARGIN  # kept for backward compat with builder imports
CONTENT_WIDTH = PAGE_WIDTH - LEFT_MARGIN - RIGHT_MARGIN  # ~155 mm usable
HEADER_Y = PAGE_HEIGHT - 14 * mm
FOOTER_Y = 12 * mm


# ═══════════════════════════════════════════════════════════════════════════
# Colour Palette  —  cohesive "deep navy / teal / warm accent" scheme
# ═══════════════════════════════════════════════════════════════════════════

# Primary palette
NAVY = colors.HexColor("#0d1b2a")
DARK_BLUE = colors.HexColor("#1b2838")
MID_BLUE = colors.HexColor("#1f4068")
TEAL = colors.HexColor("#1a936f")
TEAL_LIGHT = colors.HexColor("#88d498")
ACCENT_CORAL = colors.HexColor("#e07a5f")
WARM_GOLD = colors.HexColor("#d4a373")
TEXT_PRIMARY = colors.HexColor("#1d1d1f")
TEXT_SECONDARY = colors.HexColor("#494949")
TEXT_MUTED = colors.HexColor("#6e6e73")
TEXT_LIGHT = colors.HexColor("#98989d")
BG_LIGHT = colors.HexColor("#f5f5f7")
BG_WARM = colors.HexColor("#faf8f5")
RULE_COLOR = colors.HexColor("#d2d2d7")
WHITE = colors.white


# ═══════════════════════════════════════════════════════════════════════════
# Element-specific colour palettes
# ═══════════════════════════════════════════════════════════════════════════

TITLE_PAGE_COLORS = {
    "background": NAVY,
    "title": WHITE,
    "subtitle": colors.HexColor("#c8d6e5"),
    "accent": ACCENT_CORAL,
    "secondary_accent": TEAL,
    "rule": colors.HexColor("#ffffff30"),
}

CALLOUT_COLORS = {
    "tip": {
        "background": colors.HexColor("#e6f7ef"),
        "border": colors.HexColor("#1a936f"),
        "label_color": colors.HexColor("#14734f"),
        "icon": "TIP",
    },
    "warning": {
        "background": colors.HexColor("#fff8e6"),
        "border": colors.HexColor("#e0a32e"),
        "label_color": colors.HexColor("#b88318"),
        "icon": "WARNING",
    },
    "note": {
        "background": colors.HexColor("#e8f0fe"),
        "border": colors.HexColor("#3574c4"),
        "label_color": colors.HexColor("#1e5aa8"),
        "icon": "NOTE",
    },
    "important": {
        "background": colors.HexColor("#fde8e8"),
        "border": colors.HexColor("#c0392b"),
        "label_color": colors.HexColor("#a93226"),
        "icon": "IMPORTANT",
    },
}

FACT_BOX_COLORS = {
    "background": colors.HexColor("#eef6fc"),
    "border": TEAL,
    "title_bg": colors.HexColor("#1a936f"),
    "title_text": WHITE,
    "icon": "DID YOU KNOW?",
}

TABLE_COLORS = {
    "header_bg": MID_BLUE,
    "header_text": WHITE,
    "row_even": colors.HexColor("#f8f9fb"),
    "row_odd": WHITE,
    "grid": colors.HexColor("#e0e0e0"),
    "border": colors.HexColor("#c8cdd3"),
    "caption": TEXT_MUTED,
}

EXAMPLE_COLORS = {
    "background": colors.HexColor("#f9f7f4"),
    "border": WARM_GOLD,
    "title_bg": colors.HexColor("#d4a373"),
    "title_text": WHITE,
    "label": "WORKED EXAMPLE",
}

REVIEW_COLORS = {
    "background": colors.HexColor("#f0f4f8"),
    "border": MID_BLUE,
    "number_bg": MID_BLUE,
    "number_text": WHITE,
}

DIAGRAM_COLORS = {
    "border": RULE_COLOR,
    "background": colors.HexColor("#fafbfc"),
    "caption": TEXT_MUTED,
}


# ═══════════════════════════════════════════════════════════════════════════
# Custom Flowable Components
# ═══════════════════════════════════════════════════════════════════════════

class HorizontalRule(Flowable):
    """A thin horizontal line used as a visual separator."""

    def __init__(
        self,
        width: float = CONTENT_WIDTH,
        thickness: float = 0.5,
        color: colors.Color = RULE_COLOR,
        space_before: float = 4 * mm,
        space_after: float = 4 * mm,
        dash: tuple | None = None,
    ):
        super().__init__()
        self._width = width
        self._thickness = thickness
        self._color = color
        self._space_before = space_before
        self._space_after = space_after
        self._dash = dash
        self.width = width
        self.height = space_before + thickness + space_after

    def draw(self) -> None:
        self.canv.saveState()
        self.canv.setStrokeColor(self._color)
        self.canv.setLineWidth(self._thickness)
        if self._dash:
            self.canv.setDash(*self._dash)
        y = self._space_after
        self.canv.line(0, y, self._width, y)
        self.canv.restoreState()


class SectionDivider(Flowable):
    """A decorative section divider: thin rule with centred dot."""

    def __init__(self, width: float = CONTENT_WIDTH):
        super().__init__()
        self._width = width
        self.width = width
        self.height = 12 * mm

    def draw(self) -> None:
        self.canv.saveState()
        mid_y = self.height / 2
        mid_x = self._width / 2

        # Left rule
        self.canv.setStrokeColor(RULE_COLOR)
        self.canv.setLineWidth(0.4)
        self.canv.line(mid_x - 60 * mm, mid_y, mid_x - 4 * mm, mid_y)
        # Right rule
        self.canv.line(mid_x + 4 * mm, mid_y, mid_x + 60 * mm, mid_y)
        # Centre dot
        self.canv.setFillColor(TEAL)
        self.canv.circle(mid_x, mid_y, 1.5, fill=1, stroke=0)
        self.canv.restoreState()


class AccentBar(Flowable):
    """A short coloured accent bar placed above headings."""

    def __init__(
        self,
        width: float = 30 * mm,
        thickness: float = 2.5,
        color: colors.Color = TEAL,
    ):
        super().__init__()
        self._bar_width = width
        self._thickness = thickness
        self._color = color
        self.width = CONTENT_WIDTH
        self.height = thickness + 3 * mm

    def draw(self) -> None:
        self.canv.saveState()
        self.canv.setStrokeColor(self._color)
        self.canv.setLineWidth(self._thickness)
        self.canv.setLineCap(1)  # round cap
        self.canv.line(0, 0, self._bar_width, 0)
        self.canv.restoreState()


# ═══════════════════════════════════════════════════════════════════════════
# Typography  —  paragraph styles
# ═══════════════════════════════════════════════════════════════════════════

def get_stylesheet() -> dict[str, ParagraphStyle]:
    """Return the complete set of paragraph styles for PDF generation.

    The hierarchy is designed for professional educational documents:
      DocTitle  →  36 pt bold
      DocSubtitle  →  16 pt regular
      SectionHeading (H1)  →  18 pt bold
      SubHeading (H2)  →  14 pt bold
      H3  →  12 pt bold
      BodyText  →  10.5 pt justified
      Caption / Footer  →  8 pt

    Returns:
        A dict mapping style names to ParagraphStyle objects.
    """
    base = getSampleStyleSheet()
    styles: dict[str, ParagraphStyle] = {}

    # ── Cover page ────────────────────────────────────────────────────

    styles["DocTitle"] = ParagraphStyle(
        "DocTitle",
        parent=base["Title"],
        fontSize=36,
        leading=43,
        alignment=TA_CENTER,
        spaceAfter=6 * mm,
        textColor=WHITE,
        fontName="Helvetica-Bold",
    )

    styles["DocSubtitle"] = ParagraphStyle(
        "DocSubtitle",
        parent=base["Normal"],
        fontSize=16,
        leading=22,
        alignment=TA_CENTER,
        spaceAfter=4 * mm,
        textColor=colors.HexColor("#c8d6e5"),
        fontName="Helvetica",
    )

    styles["DocMeta"] = ParagraphStyle(
        "DocMeta",
        parent=base["Normal"],
        fontSize=10,
        leading=14,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#8899aa"),
        fontName="Helvetica",
    )

    # ── Table of Contents ─────────────────────────────────────────────

    styles["TOCTitle"] = ParagraphStyle(
        "TOCTitle",
        parent=base["Normal"],
        fontSize=20,
        leading=26,
        alignment=TA_LEFT,
        spaceBefore=6 * mm,
        spaceAfter=8 * mm,
        textColor=NAVY,
        fontName="Helvetica-Bold",
    )

    styles["TOCEntry"] = ParagraphStyle(
        "TOCEntry",
        parent=base["Normal"],
        fontSize=11,
        leading=20,
        alignment=TA_LEFT,
        leftIndent=0,
        textColor=TEXT_PRIMARY,
        fontName="Helvetica",
    )

    styles["TOCPageNum"] = ParagraphStyle(
        "TOCPageNum",
        parent=base["Normal"],
        fontSize=11,
        leading=20,
        alignment=TA_RIGHT,
        textColor=TEXT_MUTED,
        fontName="Helvetica",
    )

    # ── Section heading (H1) ──────────────────────────────────────────

    styles["SectionHeading"] = ParagraphStyle(
        "SectionHeading",
        parent=base["Heading1"],
        fontSize=18,
        leading=24,
        spaceBefore=2 * mm,  # most space comes from the divider above
        spaceAfter=4 * mm,
        textColor=NAVY,
        fontName="Helvetica-Bold",
        borderWidth=0,
        borderPadding=0,
        borderColor=None,
    )

    # ── Sub-heading (H2) ──────────────────────────────────────────────

    styles["SubHeading"] = ParagraphStyle(
        "SubHeading",
        parent=base["Heading2"],
        fontSize=14,
        leading=19,
        spaceBefore=7 * mm,
        spaceAfter=3 * mm,
        textColor=MID_BLUE,
        fontName="Helvetica-Bold",
    )

    # ── H3 heading ────────────────────────────────────────────────────

    styles["H3"] = ParagraphStyle(
        "H3",
        parent=base["Heading3"],
        fontSize=12,
        leading=16,
        spaceBefore=5 * mm,
        spaceAfter=2 * mm,
        textColor=TEXT_PRIMARY,
        fontName="Helvetica-Bold",
    )

    # ── Body text ─────────────────────────────────────────────────────

    styles["BodyText"] = ParagraphStyle(
        "BodyText",
        parent=base["Normal"],
        fontSize=10.5,
        leading=16,
        alignment=TA_JUSTIFY,
        spaceBefore=1 * mm,
        spaceAfter=2.5 * mm,
        textColor=TEXT_SECONDARY,
        fontName="Helvetica",
    )

    # ── Difficulty badge ──────────────────────────────────────────────

    styles["DifficultyBadge"] = ParagraphStyle(
        "DifficultyBadge",
        parent=base["Normal"],
        fontSize=8,
        leading=10,
        alignment=TA_LEFT,
        spaceAfter=3 * mm,
        textColor=TEXT_MUTED,
        fontName="Helvetica-Bold",
    )

    # ── Fact box ──────────────────────────────────────────────────────

    styles["FactTitle"] = ParagraphStyle(
        "FactTitle",
        parent=base["Normal"],
        fontSize=9,
        leading=12,
        alignment=TA_LEFT,
        textColor=WHITE,
        fontName="Helvetica-Bold",
    )

    styles["FactText"] = ParagraphStyle(
        "FactText",
        parent=base["Normal"],
        fontSize=10.5,
        leading=15.5,
        alignment=TA_LEFT,
        textColor=colors.HexColor("#1a4a5a"),
        fontName="Helvetica",
    )

    styles["FactSource"] = ParagraphStyle(
        "FactSource",
        parent=base["Normal"],
        fontSize=8,
        leading=11,
        alignment=TA_RIGHT,
        textColor=TEXT_MUTED,
        fontName="Helvetica-Oblique",
    )

    # ── Example ───────────────────────────────────────────────────────

    styles["ExampleLabel"] = ParagraphStyle(
        "ExampleLabel",
        parent=base["Normal"],
        fontSize=9,
        leading=12,
        alignment=TA_LEFT,
        textColor=WHITE,
        fontName="Helvetica-Bold",
    )

    styles["ExampleTitle"] = ParagraphStyle(
        "ExampleTitle",
        parent=base["Heading3"],
        fontSize=12,
        leading=16,
        spaceBefore=2 * mm,
        spaceAfter=2 * mm,
        textColor=colors.HexColor("#5a3e28"),
        fontName="Helvetica-Bold",
    )

    styles["ExampleContent"] = ParagraphStyle(
        "ExampleContent",
        parent=base["Normal"],
        fontSize=10,
        leading=15,
        alignment=TA_LEFT,
        spaceBefore=1 * mm,
        spaceAfter=2 * mm,
        textColor=TEXT_SECONDARY,
        fontName="Courier",
    )

    styles["ExampleExplanation"] = ParagraphStyle(
        "ExampleExplanation",
        parent=base["Normal"],
        fontSize=10,
        leading=14.5,
        alignment=TA_JUSTIFY,
        spaceBefore=2 * mm,
        spaceAfter=2 * mm,
        textColor=TEXT_SECONDARY,
        fontName="Helvetica-Oblique",
    )

    # ── Table ─────────────────────────────────────────────────────────

    styles["TableTitle"] = ParagraphStyle(
        "TableTitle",
        parent=base["Heading3"],
        fontSize=11,
        leading=15,
        spaceBefore=5 * mm,
        spaceAfter=2.5 * mm,
        textColor=TEXT_PRIMARY,
        fontName="Helvetica-Bold",
    )

    styles["TableCaption"] = ParagraphStyle(
        "TableCaption",
        parent=base["Normal"],
        fontSize=8,
        leading=11,
        alignment=TA_LEFT,
        spaceBefore=1.5 * mm,
        spaceAfter=4 * mm,
        textColor=TEXT_MUTED,
        fontName="Helvetica-Oblique",
    )

    styles["TableCell"] = ParagraphStyle(
        "TableCell",
        parent=base["Normal"],
        fontSize=9,
        leading=13,
        alignment=TA_LEFT,
        textColor=TEXT_SECONDARY,
        fontName="Helvetica",
    )

    styles["TableHeader"] = ParagraphStyle(
        "TableHeader",
        parent=base["Normal"],
        fontSize=8.5,
        leading=12,
        alignment=TA_LEFT,
        textColor=WHITE,
        fontName="Helvetica-Bold",
    )

    # ── Questions ─────────────────────────────────────────────────────

    styles["QuestionText"] = ParagraphStyle(
        "QuestionText",
        parent=base["Normal"],
        fontSize=10.5,
        leading=15,
        spaceBefore=3 * mm,
        spaceAfter=1.5 * mm,
        textColor=TEXT_PRIMARY,
        fontName="Helvetica",
    )

    styles["QuestionChoice"] = ParagraphStyle(
        "QuestionChoice",
        parent=base["Normal"],
        fontSize=10,
        leading=14.5,
        leftIndent=10 * mm,
        spaceBefore=0.5 * mm,
        textColor=TEXT_SECONDARY,
        fontName="Helvetica",
    )

    # ── Callout ───────────────────────────────────────────────────────

    styles["CalloutLabel"] = ParagraphStyle(
        "CalloutLabel",
        parent=base["Normal"],
        fontSize=8.5,
        leading=12,
        alignment=TA_LEFT,
        spaceAfter=1.5 * mm,
        fontName="Helvetica-Bold",
    )

    styles["CalloutText"] = ParagraphStyle(
        "CalloutText",
        parent=base["Normal"],
        fontSize=10,
        leading=14.5,
        alignment=TA_LEFT,
        textColor=TEXT_SECONDARY,
        fontName="Helvetica",
    )

    # ── Diagram ───────────────────────────────────────────────────────

    styles["DiagramCaption"] = ParagraphStyle(
        "DiagramCaption",
        parent=base["Normal"],
        fontSize=8.5,
        leading=12,
        alignment=TA_CENTER,
        spaceBefore=2 * mm,
        spaceAfter=5 * mm,
        textColor=TEXT_MUTED,
        fontName="Helvetica-Oblique",
    )

    # ── Footer / Header ───────────────────────────────────────────────

    styles["Footer"] = ParagraphStyle(
        "Footer",
        parent=base["Normal"],
        fontSize=7.5,
        leading=10,
        alignment=TA_CENTER,
        textColor=TEXT_LIGHT,
        fontName="Helvetica",
    )

    return styles
