"""ExampleBuilder — renders worked examples with content and explanation."""

from __future__ import annotations

from typing import Any

from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Flowable, Paragraph, Spacer, Table, TableStyle

from pdf_generator.rendering.sections.base import SectionBuilder
from pdf_generator.rendering.styles import CONTENT_WIDTH, EXAMPLE_COLORS


class ExampleBuilder(SectionBuilder):
    """Renders an Example with a title, content block, and explanation."""

    def build(
        self,
        data: Any,
        styles: dict[str, ParagraphStyle],
    ) -> list[Flowable]:
        flowables: list[Flowable] = []

        # Example title (rendered outside the box now, with the label)
        label_text = f'<font color="{EXAMPLE_COLORS["title_bg"].hexval()}"><b>{EXAMPLE_COLORS["label"]}</b></font>'
        flowables.append(Paragraph(f"{label_text} | {data.title}", styles["ExampleTitle"]))

        # Content in a styled box
        inner: list[list] = []
        content_para = Paragraph(
            data.content.replace("\n", "<br/>"),
            styles["ExampleContent"],
        )
        inner.append([content_para])

        # Explanation inside the box if present
        if hasattr(data, "explanation") and data.explanation:
            inner.append([Spacer(1, 2 * mm)])
            inner.append([
                Paragraph(
                    f"<i>Explanation:</i> {data.explanation}",
                    styles["ExampleExplanation"],
                )
            ])

        table = Table(inner, colWidths=[CONTENT_WIDTH])
        
        # We define borders to look like a modern callout block for examples
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), EXAMPLE_COLORS["background"]),
            ("LINEBEFORELEFT", (0, 0), (0, -1), 3, EXAMPLE_COLORS["border"]),
            ("LEFTPADDING", (0, 0), (-1, -1), 8 * mm),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6 * mm),
            ("TOPPADDING", (0, 0), (-1, -1), 4 * mm),
            ("BOTTOMPADDING", (0, -1), (-1, -1), 4 * mm),
            # remove spacing between inner rows
            ("TOPPADDING", (0, 1), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 0),
        ]))
        flowables.append(table)

        flowables.append(Spacer(1, 4 * mm))
        return flowables
