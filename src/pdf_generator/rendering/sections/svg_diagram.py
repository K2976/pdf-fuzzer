"""SVGDiagramBuilder — renders SVG diagrams from templates with parameter substitution."""

from __future__ import annotations

import io
import logging
from typing import Any

from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Flowable, Paragraph, Spacer

from pdf_generator.rendering.sections.base import SectionBuilder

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
            Paragraph(f"📐 {data.title}", styles["SubHeading"])
        )

        # Substitute parameters into the SVG template
        svg_content = data.svg_template
        if hasattr(data, "parameters") and data.parameters:
            for key, value in data.parameters.items():
                svg_content = svg_content.replace(f"{{{{{key}}}}}", str(value))

        # Try to render the SVG
        try:
            from svglib.svglib import svg2rlg
            drawing = svg2rlg(io.BytesIO(svg_content.encode("utf-8")))
            if drawing is not None:
                # Scale to fit content width
                scale_x = 150 * mm / drawing.width if drawing.width > 150 * mm else 1
                scale_y = scale_x  # Maintain aspect ratio
                drawing.width *= scale_x
                drawing.height *= scale_y
                drawing.scale(scale_x, scale_y)
                flowables.append(drawing)
            else:
                logger.warning("SVG rendering returned None for: %s", data.title)
                flowables.append(
                    Paragraph(
                        f"<i>[Diagram: {data.title}]</i>",
                        styles["DiagramCaption"],
                    )
                )
        except Exception as e:
            logger.warning("SVG rendering failed for '%s': %s", data.title, e)
            # Fallback: render as a labelled placeholder
            flowables.append(
                Paragraph(
                    f"<i>[Diagram: {data.title}]</i>",
                    styles["DiagramCaption"],
                )
            )

        # Caption
        flowables.append(
            Paragraph(f"Figure: {data.title}", styles["DiagramCaption"])
        )
        flowables.append(Spacer(1, 4 * mm))
        return flowables
