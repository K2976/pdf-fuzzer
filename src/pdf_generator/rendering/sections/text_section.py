"""TextSectionBuilder — renders educational text sections."""

from __future__ import annotations

from typing import Any

from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Flowable, Paragraph, Spacer
from reportlab.lib.units import mm

from pdf_generator.rendering.sections.base import SectionBuilder


class TextSectionBuilder(SectionBuilder):
    """Renders a Section (heading + body text) into flowables."""

    def build(
        self,
        data: Any,
        styles: dict[str, ParagraphStyle],
    ) -> list[Flowable]:
        flowables: list[Flowable] = []

        # Section heading
        flowables.append(Paragraph(data.title, styles["SectionHeading"]))

        # Difficulty badge (if not beginner)
        if hasattr(data, "difficulty") and data.difficulty != "beginner":
            badge_text = f'<font color="#7f8c8d" size="8">Level: {data.difficulty.title()}</font>'
            flowables.append(Paragraph(badge_text, styles["BodyText"]))

        # Body paragraphs — split on double newlines for natural paragraph breaks
        paragraphs = data.body.split("\n\n") if "\n\n" in data.body else [data.body]
        for para in paragraphs:
            cleaned = para.strip().replace("\n", " ")
            if cleaned:
                flowables.append(Paragraph(cleaned, styles["BodyText"]))

        flowables.append(Spacer(1, 4 * mm))
        return flowables
