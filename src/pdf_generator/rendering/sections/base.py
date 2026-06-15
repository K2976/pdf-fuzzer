"""Abstract base class for section builders."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Flowable


class SectionBuilder(ABC):
    """Abstract base for all section builders.

    Each builder knows how to convert one type of DocumentElement
    into a list of ReportLab Flowable objects.
    """

    @abstractmethod
    def build(
        self,
        data: Any,
        styles: dict[str, ParagraphStyle],
    ) -> list[Flowable]:
        """Render the element data into ReportLab flowables.

        Args:
            data: The content dataclass (Section, Fact, Example, etc.).
            styles: The shared stylesheet dict.

        Returns:
            A list of Flowable objects to be added to the PDF story.
        """
        ...


class SectionBuilderRegistry:
    """Registry of section builders, keyed by ElementType value.

    Usage::

        registry = SectionBuilderRegistry()
        registry.register("section", TextSectionBuilder())
        builder = registry.get("section")
        flowables = builder.build(data, styles)
    """

    def __init__(self) -> None:
        self._builders: dict[str, SectionBuilder] = {}

    def register(self, element_type: str, builder: SectionBuilder) -> None:
        """Register a builder for an element type.

        Args:
            element_type: The ElementType value string (e.g. ``'section'``).
            builder: The SectionBuilder instance.
        """
        self._builders[element_type] = builder

    def get(self, element_type: str) -> SectionBuilder | None:
        """Retrieve the builder for an element type.

        Args:
            element_type: The ElementType value string.

        Returns:
            The registered builder, or None if not found.
        """
        return self._builders.get(element_type)

    def has(self, element_type: str) -> bool:
        """Check if a builder is registered for this element type."""
        return element_type in self._builders

    @property
    def registered_types(self) -> list[str]:
        """Return all registered element type names."""
        return list(self._builders.keys())
