"""ReviewQuestionsBuilder — renders review/quiz questions."""

from __future__ import annotations

from typing import Any

from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Flowable, Paragraph, Spacer, Table, TableStyle

from pdf_generator.rendering.sections.base import SectionBuilder
from pdf_generator.rendering.styles import AccentBar, CONTENT_WIDTH, REVIEW_COLORS, MID_BLUE


class ReviewQuestionsBuilder(SectionBuilder):
    """Renders a list of ReviewQuestion items as a numbered question set."""

    def build(
        self,
        data: Any,
        styles: dict[str, ParagraphStyle],
    ) -> list[Flowable]:
        flowables: list[Flowable] = []

        # Section header
        flowables.append(AccentBar(width=28 * mm, color=MID_BLUE))
        flowables.append(
            Paragraph("Review Questions", styles["SubHeading"])
        )
        flowables.append(Spacer(1, 2 * mm))

        # Handle both single question and list of questions
        questions = data if isinstance(data, list) else [data]

        for i, q in enumerate(questions, 1):
            
            # Put question and choices in a light blue rounded box
            q_flowables: list[Flowable] = []
            
            # Question text
            q_flowables.append(
                Paragraph(
                    f"<b>{i}.</b> {q.question}",
                    styles["QuestionText"],
                )
            )

            # Multiple-choice options (if any)
            if hasattr(q, "choices") and q.choices:
                labels = "abcdefghijklmnop"
                for j, choice in enumerate(q.choices):
                    label = labels[j] if j < len(labels) else str(j + 1)
                    q_flowables.append(
                        Paragraph(
                            f"<b>{label}.</b> {choice}",
                            styles["QuestionChoice"],
                        )
                    )

            # Build a table wrapper for the question block
            table = Table([[q_flowables]], colWidths=[CONTENT_WIDTH])
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), REVIEW_COLORS["background"]),
                ("BOX", (0, 0), (-1, -1), 0.5, REVIEW_COLORS["border"]),
                ("LEFTPADDING", (0, 0), (-1, -1), 6 * mm),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6 * mm),
                ("TOPPADDING", (0, 0), (-1, -1), 3 * mm),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4 * mm),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]))
            
            flowables.append(table)
            flowables.append(Spacer(1, 3 * mm))

        flowables.append(Spacer(1, 4 * mm))
        return flowables
