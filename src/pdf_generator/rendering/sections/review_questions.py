"""ReviewQuestionsBuilder — renders review/quiz questions."""

from __future__ import annotations

from typing import Any

from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Flowable, Paragraph, Spacer

from pdf_generator.rendering.sections.base import SectionBuilder


class ReviewQuestionsBuilder(SectionBuilder):
    """Renders a list of ReviewQuestion items as a numbered question set."""

    def build(
        self,
        data: Any,
        styles: dict[str, ParagraphStyle],
    ) -> list[Flowable]:
        flowables: list[Flowable] = []

        # Section header
        flowables.append(
            Paragraph("📝 Review Questions", styles["SubHeading"])
        )
        flowables.append(Spacer(1, 2 * mm))

        # Handle both single question and list of questions
        questions = data if isinstance(data, list) else [data]

        for i, q in enumerate(questions, 1):
            # Question text
            flowables.append(
                Paragraph(
                    f"<b>Q{i}.</b> {q.question}",
                    styles["QuestionText"],
                )
            )

            # Multiple-choice options (if any)
            if hasattr(q, "choices") and q.choices:
                labels = "abcdefghijklmnop"
                for j, choice in enumerate(q.choices):
                    label = labels[j] if j < len(labels) else str(j + 1)
                    flowables.append(
                        Paragraph(
                            f"({label}) {choice}",
                            styles["QuestionChoice"],
                        )
                    )

            flowables.append(Spacer(1, 2 * mm))

        flowables.append(Spacer(1, 4 * mm))
        return flowables
