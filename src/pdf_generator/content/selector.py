"""ContentSelector — randomised, seeded content picking from datasets."""

from __future__ import annotations

import logging
import random
from dataclasses import dataclass, field

from pdf_generator.content.pool import (
    Callout,
    Dataset,
    DiagramSpec,
    Example,
    Fact,
    ReviewQuestion,
    Section,
    TableData,
)

logger = logging.getLogger(__name__)


@dataclass
class SelectedContent:
    """The result of content selection — items chosen for one document."""

    sections: list[Section] = field(default_factory=list)
    facts: list[Fact] = field(default_factory=list)
    examples: list[Example] = field(default_factory=list)
    tables: list[TableData] = field(default_factory=list)
    questions: list[ReviewQuestion] = field(default_factory=list)
    callouts: list[Callout] = field(default_factory=list)
    diagrams: list[DiagramSpec] = field(default_factory=list)

    def content_ids(self) -> list[str]:
        """Return a sorted list of all selected content IDs."""
        ids: list[str] = []
        ids.extend(s.id for s in self.sections)
        ids.extend(f.id for f in self.facts)
        ids.extend(e.id for e in self.examples)
        ids.extend(t.id for t in self.tables)
        ids.extend(q.id for q in self.questions)
        ids.extend(c.id for c in self.callouts)
        ids.extend(d.id for d in self.diagrams)
        return sorted(ids)

    @property
    def total_items(self) -> int:
        return (
            len(self.sections)
            + len(self.facts)
            + len(self.examples)
            + len(self.tables)
            + len(self.questions)
            + len(self.callouts)
            + len(self.diagrams)
        )

    @property
    def content_type_count(self) -> int:
        """Number of distinct content types present."""
        count = 0
        if self.sections:
            count += 1
        if self.facts:
            count += 1
        if self.examples:
            count += 1
        if self.tables:
            count += 1
        if self.questions:
            count += 1
        if self.callouts:
            count += 1
        if self.diagrams:
            count += 1
        return count


class ContentSelector:
    """Selects random content items from a dataset for document generation.

    Each call uses a fresh random seed to ensure unique selections.
    The selection scales with the target page count.
    """

    # Approximate items-per-page ratios for sizing the selection
    _ITEMS_PER_PAGE = {
        "sections": 0.6,
        "facts": 0.8,
        "examples": 0.4,
        "tables": 0.3,
        "questions": 1.0,
        "callouts": 0.4,
        "diagrams": 0.2,
    }

    def __init__(self, seed: int | str | None = None) -> None:
        """Initialise with an optional seed for reproducibility.

        Args:
            seed: Random seed. If None, a fresh random seed is used.
        """
        self._rng = random.Random(seed)

    def select(self, dataset: Dataset, target_pages: int = 5) -> SelectedContent:
        """Select content items scaled to the target page count.

        Args:
            dataset: Source dataset to pick from.
            target_pages: Desired number of PDF pages.

        Returns:
            SelectedContent with randomly chosen items.
        """
        def _pick(items: list, ratio: float) -> list:
            """Pick a random subset scaled by target_pages."""
            if not items:
                return []
            count = max(1, min(len(items), round(target_pages * ratio)))
            return self._rng.sample(items, k=count)

        selected = SelectedContent(
            sections=_pick(dataset.sections, self._ITEMS_PER_PAGE["sections"]),
            facts=_pick(dataset.facts, self._ITEMS_PER_PAGE["facts"]),
            examples=_pick(dataset.examples, self._ITEMS_PER_PAGE["examples"]),
            tables=_pick(dataset.tables, self._ITEMS_PER_PAGE["tables"]),
            questions=_pick(dataset.questions, self._ITEMS_PER_PAGE["questions"]),
            callouts=_pick(dataset.callouts, self._ITEMS_PER_PAGE["callouts"]),
            diagrams=_pick(dataset.diagrams, self._ITEMS_PER_PAGE["diagrams"]),
        )

        logger.info(
            "Selected %d items (%d types) for %d target pages",
            selected.total_items,
            selected.content_type_count,
            target_pages,
        )
        return selected

    def reseed(self, seed: int | str | None = None) -> None:
        """Re-seed the random number generator.

        Args:
            seed: New seed. If None, uses system entropy.
        """
        self._rng = random.Random(seed)
