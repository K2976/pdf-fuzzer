"""ContentMixer — assembles selected content into a document outline."""

from __future__ import annotations

import json
import logging
import random
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

from pdf_generator.content.pool import (
    Callout,
    DiagramSpec,
    Example,
    Fact,
    ReviewQuestion,
    Section,
    TableData,
)
from pdf_generator.content.selector import SelectedContent
from pdf_generator.core.config import AppConfig, get_config
from pdf_generator.utils.hashing import content_hash

logger = logging.getLogger(__name__)


class ElementType(str, Enum):
    """Types of elements in a document outline."""
    TITLE_PAGE = "title_page"
    SECTION = "section"
    FACT_BOX = "fact_box"
    EXAMPLE = "example"
    TABLE = "table"
    REVIEW_QUESTIONS = "review_questions"
    CALLOUT = "callout"
    SVG_DIAGRAM = "svg_diagram"


@dataclass
class DocumentElement:
    """A single element in the document outline."""
    element_type: ElementType
    data: Any  # The content dataclass (Section, Fact, etc.)
    order: int = 0


@dataclass
class DocumentOutline:
    """The complete structure of a document to be rendered."""
    title: str
    subject: str
    ordered_elements: list[DocumentElement] = field(default_factory=list)
    layout_template_id: str = "default"
    style_preset_id: str = "default"

    def content_hash_value(self) -> str:
        """Compute the content fingerprint hash."""
        ids: list[str] = []
        for elem in self.ordered_elements:
            if hasattr(elem.data, "id"):
                ids.append(elem.data.id)
            elif isinstance(elem.data, list):
                for item in elem.data:
                    if hasattr(item, "id"):
                        ids.append(item.id)
        return content_hash(ids, self.layout_template_id, self.style_preset_id)

    @property
    def element_count(self) -> int:
        return len(self.ordered_elements)


@dataclass
class LayoutTemplate:
    """Defines the ordering pattern of element types in a document."""
    id: str
    name: str
    pattern: list[str]  # List of ElementType values defining the sequence


class ContentMixer:
    """Assembles selected content into an ordered document outline.

    The mixer takes the randomly selected content and arranges it
    according to a layout template, producing a DocumentOutline ready
    for rendering.
    """

    # Default layout pattern if no templates are loaded
    _DEFAULT_PATTERN = [
        "title_page",
        "section",
        "fact_box",
        "example",
        "table",
        "callout",
        "section",
        "svg_diagram",
        "section",
        "fact_box",
        "example",
        "callout",
        "review_questions",
    ]

    # Title templates for combinatorial variety
    _TITLE_TEMPLATES = [
        "Exploring {subject}",
        "Foundations of {subject}",
        "A Guide to {subject}",
        "Understanding {subject}",
        "Key Concepts in {subject}",
        "Introduction to {subject}",
        "Essentials of {subject}",
        "Discovering {subject}",
        "Mastering {subject} Fundamentals",
        "The World of {subject}",
        "{subject}: Core Principles",
        "{subject}: A Comprehensive Overview",
    ]

    def __init__(self, config: AppConfig | None = None, seed: int | None = None) -> None:
        self._config = config or get_config()
        self._rng = random.Random(seed)
        self._layouts: dict[str, LayoutTemplate] = {}
        self._load_layouts()

    def _load_layouts(self) -> None:
        """Load layout templates from the templates directory."""
        layouts_path = self._config.templates_dir / "document_layouts.json"
        if layouts_path.exists():
            try:
                raw = json.loads(layouts_path.read_text(encoding="utf-8"))
                for lt in raw.get("layouts", []):
                    self._layouts[lt["id"]] = LayoutTemplate(
                        id=lt["id"],
                        name=lt["name"],
                        pattern=lt["pattern"],
                    )
                logger.info("Loaded %d layout templates", len(self._layouts))
            except (json.JSONDecodeError, KeyError) as e:
                logger.warning("Failed to load layout templates: %s", e)

    def assemble(
        self,
        content: SelectedContent,
        subject: str,
        layout_id: str = "default",
        style_preset_id: str = "default",
    ) -> DocumentOutline:
        """Assemble selected content into a document outline.

        Args:
            content: The selected content items.
            subject: Subject name for title generation.
            layout_id: Layout template to use.
            style_preset_id: Style preset identifier.

        Returns:
            A DocumentOutline ready for rendering.
        """
        # Generate title
        template = self._rng.choice(self._TITLE_TEMPLATES)
        title = template.format(subject=subject.replace("_", " ").title())

        # Get layout pattern
        if layout_id in self._layouts:
            pattern = self._layouts[layout_id].pattern
        else:
            pattern = self._DEFAULT_PATTERN

        # Build ordered elements by walking the pattern
        elements: list[DocumentElement] = []
        order = 0

        # Create iterators for each content type
        content_iters: dict[str, list] = {
            "section": list(content.sections),
            "fact_box": list(content.facts),
            "example": list(content.examples),
            "table": list(content.tables),
            "review_questions": [content.questions] if content.questions else [],
            "callout": list(content.callouts),
            "svg_diagram": list(content.diagrams),
        }

        # Shuffle each content list for variety
        for items in content_iters.values():
            self._rng.shuffle(items)

        # Walk the pattern and assign content
        for slot_type in pattern:
            if slot_type == "title_page":
                elements.append(DocumentElement(
                    element_type=ElementType.TITLE_PAGE,
                    data={"title": title, "subject": subject},
                    order=order,
                ))
                order += 1
                continue

            available = content_iters.get(slot_type, [])
            if available:
                item = available.pop(0)
                element_type = ElementType(slot_type)
                elements.append(DocumentElement(
                    element_type=element_type,
                    data=item,
                    order=order,
                ))
                order += 1

        # Append any remaining content that didn't fit the pattern
        for slot_type, remaining in content_iters.items():
            if slot_type == "review_questions":
                continue  # Already handled as a batch
            element_type = ElementType(slot_type)
            for item in remaining:
                elements.append(DocumentElement(
                    element_type=element_type,
                    data=item,
                    order=order,
                ))
                order += 1

        outline = DocumentOutline(
            title=title,
            subject=subject,
            ordered_elements=elements,
            layout_template_id=layout_id,
            style_preset_id=style_preset_id,
        )

        logger.info(
            "Assembled outline: '%s' with %d elements",
            title,
            outline.element_count,
        )
        return outline
