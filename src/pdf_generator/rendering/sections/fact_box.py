"""FactBoxBuilder — renders educational facts in styled bordered boxes."""

from __future__ import annotations

from typing import Any

from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Flowable, Paragraph, Spacer, Table, TableStyle

from pdf_generator.rendering.sections.base import SectionBuilder
from pdf_generator.rendering.styles import FACT_BOX_COLORS


class FactBoxBuilder(SectionBuilder):
    """Renders a Fact in a coloured bordered box with an icon."""

    def build(
        self,
        data: Any,
        styles: dict[str, ParagraphStyle],
    ) -> list[Flowable]:
        flowables: list[Flowable] = []

        # Build inner content
        inner: list[list] = []

        # Fact icon + label row
        label = Paragraph(
            f'{FACT_BOX_COLORS["icon"]} <b>Did You Know?</b>',
            styles["FactText"],
        )
        inner.append([label])

        # Fact text
        fact_para = Paragraph(data.text, styles["FactText"])
        inner.append([fact_para])

        # Source attribution (if present)
        if hasattr(data, "source") and data.source:
            source_para = Paragraph(f"— {data.source}", styles["FactSource"])
            inner.append([source_para])

        # Create bordered table
        table = Table(inner, colWidths=[150 * mm])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), FACT_BOX_COLORS["background"]),
            ("BOX", (0, 0), (-1, -1), 1.5, FACT_BOX_COLORS["border"]),
            ("LEFTPADDING", (0, 0), (-1, -1), 8 * mm),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6 * mm),
            ("TOPPADDING", (0, 0), (-1, -1), 4 * mm),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4 * mm),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))

        flowables.append(Spacer(1, 3 * mm))
        flowables.append(table)
        flowables.append(Spacer(1, 3 * mm))
        return flowables
