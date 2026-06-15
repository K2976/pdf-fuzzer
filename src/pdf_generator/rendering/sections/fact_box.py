"""FactBoxBuilder — renders educational facts in styled bordered boxes."""

from __future__ import annotations

from typing import Any

from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Flowable, Paragraph, Spacer, Table, TableStyle

from pdf_generator.rendering.sections.base import SectionBuilder
from pdf_generator.rendering.styles import CONTENT_WIDTH, FACT_BOX_COLORS


class FactBoxBuilder(SectionBuilder):
    """Renders a Fact in a professional box with a coloured title header."""

    def build(
        self,
        data: Any,
        styles: dict[str, ParagraphStyle],
    ) -> list[Flowable]:
        flowables: list[Flowable] = []

        # ── Title header row ──
        icon = FACT_BOX_COLORS["icon"]
        title_para = Paragraph(icon, styles["FactTitle"])

        # ── Content row ──
        content_para = Paragraph(data.text, styles["FactText"])
        content_cell = [content_para]

        # Source attribution (if present)
        if hasattr(data, "source") and data.source:
            content_cell.append(Spacer(1, 2 * mm))
            content_cell.append(Paragraph(f"Source: {data.source}", styles["FactSource"]))

        # ── Build Table ──
        table_data = [
            [title_para],
            [content_cell],
        ]

        table = Table(table_data, colWidths=[CONTENT_WIDTH])
        
        # Style the table to have a distinct header and content area
        table.setStyle(TableStyle([
            # Header styling
            ("BACKGROUND", (0, 0), (0, 0), FACT_BOX_COLORS["title_bg"]),
            ("LEFTPADDING", (0, 0), (0, 0), 6 * mm),
            ("RIGHTPADDING", (0, 0), (0, 0), 6 * mm),
            ("TOPPADDING", (0, 0), (0, 0), 3 * mm),
            ("BOTTOMPADDING", (0, 0), (0, 0), 3 * mm),
            ("VALIGN", (0, 0), (0, 0), "MIDDLE"),
            
            # Content styling
            ("BACKGROUND", (0, 1), (0, 1), FACT_BOX_COLORS["background"]),
            ("LEFTPADDING", (0, 1), (0, 1), 6 * mm),
            ("RIGHTPADDING", (0, 1), (0, 1), 6 * mm),
            ("TOPPADDING", (0, 1), (0, 1), 5 * mm),
            ("BOTTOMPADDING", (0, 1), (0, 1), 5 * mm),
            ("VALIGN", (0, 1), (0, 1), "TOP"),
            
            # Outer border
            ("BOX", (0, 0), (-1, -1), 1, FACT_BOX_COLORS["border"]),
        ]))

        flowables.append(Spacer(1, 4 * mm))
        flowables.append(table)
        flowables.append(Spacer(1, 4 * mm))
        return flowables
