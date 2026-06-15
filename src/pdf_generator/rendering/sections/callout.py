"""CalloutBuilder — renders styled callout boxes (tip, warning, note, important)."""

from __future__ import annotations

from typing import Any

from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Flowable, Paragraph, Spacer, Table, TableStyle

from pdf_generator.rendering.sections.base import SectionBuilder
from pdf_generator.rendering.styles import CALLOUT_COLORS, CONTENT_WIDTH


class CalloutBuilder(SectionBuilder):
    """Renders a Callout in a coloured box with a thick side accent border."""

    def build(
        self,
        data: Any,
        styles: dict[str, ParagraphStyle],
    ) -> list[Flowable]:
        flowables: list[Flowable] = []

        callout_type = data.type if hasattr(data, "type") else "note"
        colors_info = CALLOUT_COLORS.get(callout_type, CALLOUT_COLORS["note"])

        # Label with icon
        label_style = ParagraphStyle(
            "CalloutLabelDynamic",
            parent=styles["CalloutLabel"],
            textColor=colors_info["label_color"],
        )
        label = Paragraph(
            f'<b>{colors_info["icon"]}</b>',
            label_style,
        )

        # Callout text
        text_para = Paragraph(data.text, styles["CalloutText"])

        # Build as a bordered table
        inner = [[label], [text_para]]
        table = Table(inner, colWidths=[CONTENT_WIDTH])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors_info["background"]),
            # Left accent border (thick)
            ("LINEBEFORELEFT", (0, 0), (0, -1), 4, colors_info["border"]),
            # Top, right, bottom border (very subtle)
            ("LINEABOVE", (0, 0), (-1, 0), 0.5, colors_info["border"]),
            ("LINEBELOW", (0, -1), (-1, -1), 0.5, colors_info["border"]),
            ("LINEAFTER", (-1, 0), (-1, -1), 0.5, colors_info["border"]),
            
            ("LEFTPADDING", (0, 0), (-1, -1), 10 * mm),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8 * mm),
            ("TOPPADDING", (0, 0), (-1, 0), 4 * mm),
            ("BOTTOMPADDING", (0, -1), (-1, -1), 4 * mm),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))

        flowables.append(Spacer(1, 4 * mm))
        flowables.append(table)
        flowables.append(Spacer(1, 4 * mm))
        return flowables
