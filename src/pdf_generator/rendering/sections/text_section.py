"""TextSectionBuilder — renders educational text sections with accent bar."""

from __future__ import annotations

from typing import Any

from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Flowable, Paragraph, Spacer
from reportlab.lib.units import mm

from pdf_generator.rendering.sections.base import SectionBuilder
from pdf_generator.rendering.styles import AccentBar, TEAL, TEXT_MUTED


class TextSectionBuilder(SectionBuilder):
    """Renders a Section with an accent bar, heading, difficulty badge, and body."""

    def build(
        self,
        data: Any,
        styles: dict[str, ParagraphStyle],
    ) -> list[Flowable]:
        flowables: list[Flowable] = []

        # Accent bar above heading
        flowables.append(AccentBar(width=28 * mm, color=TEAL))

        # Section heading
        flowables.append(Paragraph(data.title, styles["SectionHeading"]))

        # Difficulty badge (if not beginner)
        if hasattr(data, "difficulty") and data.difficulty != "beginner":
            badge = data.difficulty.upper()
            badge_text = (
                f'<font color="#98989d" size="8">\u25CF  LEVEL: {badge}</font>'
            )
            flowables.append(Paragraph(badge_text, styles["DifficultyBadge"]))

        # Body paragraphs — split on double newlines for natural breaks
        paragraphs = data.body.split("\n\n") if "\n\n" in data.body else [data.body]
        for para in paragraphs:
            cleaned = para.strip().replace("\n", " ")
            if cleaned:
                flowables.append(Paragraph(cleaned, styles["BodyText"]))

        flowables.append(Spacer(1, 3 * mm))
        return flowables
