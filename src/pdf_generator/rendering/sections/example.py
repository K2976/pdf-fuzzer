"""ExampleBuilder — renders worked examples with content and explanation."""

from __future__ import annotations

from typing import Any

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Flowable, Paragraph, Spacer, Table, TableStyle

from pdf_generator.rendering.sections.base import SectionBuilder


class ExampleBuilder(SectionBuilder):
    """Renders an Example with a title, content block, and explanation."""

    _BG_COLOR = colors.HexColor("#f4f6f9")
    _BORDER_COLOR = colors.HexColor("#6c757d")

    def build(
        self,
        data: Any,
        styles: dict[str, ParagraphStyle],
    ) -> list[Flowable]:
        flowables: list[Flowable] = []

        # Example title
        flowables.append(
            Paragraph(f"📖 Example: {data.title}", styles["ExampleTitle"])
        )

        # Content in a lightly styled box
        inner: list[list] = []
        content_para = Paragraph(
            data.content.replace("\n", "<br/>"),
            styles["ExampleContent"],
        )
        inner.append([content_para])

        table = Table(inner, colWidths=[155 * mm])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), self._BG_COLOR),
            ("BOX", (0, 0), (-1, -1), 0.5, self._BORDER_COLOR),
            ("LEFTPADDING", (0, 0), (-1, -1), 6 * mm),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6 * mm),
            ("TOPPADDING", (0, 0), (-1, -1), 4 * mm),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4 * mm),
        ]))
        flowables.append(table)

        # Explanation (if present)
        if hasattr(data, "explanation") and data.explanation:
            flowables.append(Spacer(1, 2 * mm))
            flowables.append(
                Paragraph(
                    f"<i>Explanation:</i> {data.explanation}",
                    styles["ExampleExplanation"],
                )
            )

        flowables.append(Spacer(1, 4 * mm))
        return flowables
