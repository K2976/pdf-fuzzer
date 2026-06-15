"""SVGDiagramBuilder — renders SVG diagrams from templates with parameter substitution."""

from __future__ import annotations

import io
import logging
from typing import Any

from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Flowable, Paragraph, Spacer, Table, TableStyle

from pdf_generator.rendering.sections.base import SectionBuilder
from pdf_generator.rendering.styles import CONTENT_WIDTH, DIAGRAM_COLORS

logger = logging.getLogger(__name__)


class SVGDiagramBuilder(SectionBuilder):
    """Renders an SVG diagram from a template with parameter substitution.

    If svglib is available, the SVG is converted to a ReportLab drawing.
    Otherwise, a placeholder caption is rendered.
    """

    def build(
        self,
        data: Any,
        styles: dict[str, ParagraphStyle],
    ) -> list[Flowable]:
        flowables: list[Flowable] = []

        # Diagram title
        flowables.append(
            Paragraph(data.title, styles["H3"])
        )
        flowables.append(Spacer(1, 2 * mm))

        # Substitute parameters into the SVG template
        svg_content = data.svg_template
        if hasattr(data, "parameters") and data.parameters:
            for key, value in data.parameters.items():
                svg_content = svg_content.replace(f"{{{{{key}}}}}", str(value))

        # Try to render the SVG
        drawing = None
        try:
            from svglib.svglib import svg2rlg
            drawing = svg2rlg(io.BytesIO(svg_content.encode("utf-8")))
            if drawing is not None:
                # Scale to fit comfortably inside the box
                target_width = 140 * mm
                scale_x = target_width / drawing.width if drawing.width > target_width else 1
                scale_y = scale_x  # Maintain aspect ratio
                drawing.width *= scale_x
                drawing.height *= scale_y
                drawing.scale(scale_x, scale_y)
        except Exception as e:
            logger.warning("SVG rendering failed for '%s': %s", data.title, e)

        # Build content cell
        if drawing is not None:
            content = drawing
        else:
            logger.warning("SVG rendering returned None for: %s", data.title)
            content = Paragraph(
                f"<i>[Diagram: {data.title}]</i>",
                styles["DiagramCaption"],
            )

        # Wrap diagram in a styled container table
        table = Table([[content]], colWidths=[CONTENT_WIDTH])
        table.setStyle(TableStyle([
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("BACKGROUND", (0, 0), (-1, -1), DIAGRAM_COLORS["background"]),
            ("BOX", (0, 0), (-1, -1), 0.5, DIAGRAM_COLORS["border"]),
            ("TOPPADDING", (0, 0), (-1, -1), 8 * mm),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8 * mm),
        ]))
        
        flowables.append(table)

        # Caption
        flowables.append(
            Paragraph(f"Figure: {data.title}", styles["DiagramCaption"])
        )
        flowables.append(Spacer(1, 4 * mm))
        return flowables
