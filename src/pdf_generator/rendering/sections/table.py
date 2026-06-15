"""TableBuilder — renders tabular data with headers and alternating row colours."""

from __future__ import annotations

from typing import Any

from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Flowable, Paragraph, Spacer, Table, TableStyle

from pdf_generator.rendering.sections.base import SectionBuilder
from pdf_generator.rendering.styles import CONTENT_WIDTH, TABLE_COLORS


class TableBuilder(SectionBuilder):
    """Renders a TableData into a styled ReportLab Table."""

    def build(
        self,
        data: Any,
        styles: dict[str, ParagraphStyle],
    ) -> list[Flowable]:
        flowables: list[Flowable] = []

        # Table title
        flowables.append(Paragraph(data.title, styles["TableTitle"]))

        if not data.headers and not data.rows:
            flowables.append(Paragraph("<i>(No data available)</i>", styles["BodyText"]))
            return flowables

        # Build table data
        table_data: list[list] = []

        # Header row
        if data.headers:
            header_row = [
                Paragraph(h, styles["TableHeader"])
                for h in data.headers
            ]
            table_data.append(header_row)

        # Data rows
        for row in data.rows:
            table_row = [
                Paragraph(str(cell), styles["TableCell"])
                for cell in row
            ]
            table_data.append(table_row)

        # Calculate column widths
        num_cols = len(data.headers) if data.headers else (len(data.rows[0]) if data.rows else 1)
        col_width = CONTENT_WIDTH / max(num_cols, 1)
        col_widths = [col_width] * num_cols

        table = Table(table_data, colWidths=col_widths)

        # Build style commands
        style_cmds: list = [
            # Grid
            ("GRID", (0, 0), (-1, -1), 0.5, TABLE_COLORS["grid"]),
            # Outer border
            ("BOX", (0, 0), (-1, -1), 1, TABLE_COLORS["border"]),
            # Padding
            ("LEFTPADDING", (0, 0), (-1, -1), 4 * mm),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4 * mm),
            ("TOPPADDING", (0, 0), (-1, -1), 3 * mm),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3 * mm),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]

        # Header styling
        if data.headers:
            style_cmds.append(
                ("BACKGROUND", (0, 0), (-1, 0), TABLE_COLORS["header_bg"])
            )

        # Alternating row colours
        start_row = 1 if data.headers else 0
        for i in range(start_row, len(table_data)):
            bg = TABLE_COLORS["row_even"] if (i - start_row) % 2 == 0 else TABLE_COLORS["row_odd"]
            style_cmds.append(("BACKGROUND", (0, i), (-1, i), bg))

        table.setStyle(TableStyle(style_cmds))

        flowables.append(table)
        
        # Caption below table
        flowables.append(Paragraph(f"Table: {data.title}", styles["TableCaption"]))
        flowables.append(Spacer(1, 2 * mm))
        
        return flowables
