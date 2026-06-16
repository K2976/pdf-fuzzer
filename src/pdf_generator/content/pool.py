"""ContentPool — loads and manages JSON educational datasets."""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pdf_generator.core.config import AppConfig, get_config
from pdf_generator.core.exceptions import DatasetNotFoundError, DatasetValidationError
from pdf_generator.utils.hashing import data_checksum

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Content data models
# ---------------------------------------------------------------------------

@dataclass
class Section:
    """An educational text section."""
    id: str
    title: str
    body: str
    difficulty: str = "beginner"


@dataclass
class Fact:
    """A standalone educational fact."""
    id: str
    text: str
    source: str = ""


@dataclass
class Example:
    """A worked example or demonstration."""
    id: str
    title: str
    content: str
    explanation: str = ""


@dataclass
class TableData:
    """Tabular data for PDF table rendering."""
    id: str
    title: str
    headers: list[str] = field(default_factory=list)
    rows: list[list[str]] = field(default_factory=list)


@dataclass
class ReviewQuestion:
    """A review or quiz question."""
    id: str
    question: str
    choices: list[str] = field(default_factory=list)
    answer: str = ""


@dataclass
class Callout:
    """A callout box (tip, warning, note, important)."""
    id: str
    type: str  # tip | warning | note | important
    text: str


@dataclass
class DiagramSpec:
    """Specification for an SVG diagram."""
    id: str
    title: str
    svg_template: str
    parameters: dict[str, Any] = field(default_factory=dict)


@dataclass
class Dataset:
    """A complete educational dataset for one subject."""
    name: str
    version: str
    sections: list[Section] = field(default_factory=list)
    facts: list[Fact] = field(default_factory=list)
    examples: list[Example] = field(default_factory=list)
    tables: list[TableData] = field(default_factory=list)
    questions: list[ReviewQuestion] = field(default_factory=list)
    callouts: list[Callout] = field(default_factory=list)
    diagrams: list[DiagramSpec] = field(default_factory=list)

    @property
    def total_items(self) -> int:
        """Total number of content items across all types."""
        return (
            len(self.sections)
            + len(self.facts)
            + len(self.examples)
            + len(self.tables)
            + len(self.questions)
            + len(self.callouts)
            + len(self.diagrams)
        )


# ---------------------------------------------------------------------------
# ContentPool
# ---------------------------------------------------------------------------

class ContentPool:
    """Loads and caches JSON educational datasets from disk.

    Usage::

        pool = ContentPool()
        dataset = pool.load("mathematics")
        subjects = pool.available_subjects()
    """

    def __init__(self, config: AppConfig | None = None) -> None:
        self._config = config or get_config()
        self._cache: dict[str, Dataset] = {}

    @property
    def datasets_dir(self) -> Path:
        return self._config.datasets_dir

    def available_subjects(self) -> list[str]:
        """Return a sorted list of available subject names.

        Scans the datasets directory for ``*.json`` files (excluding
        files starting with ``_``).
        """
        if not self.datasets_dir.exists():
            return []
        return sorted(
            p.stem
            for p in self.datasets_dir.glob("*.json")
            if not p.name.startswith("_")
        )

    def load(self, subject: str) -> Dataset:
        """Load a dataset by subject name, with caching.

        Args:
            subject: Subject name (e.g. ``'mathematics'``).

        Returns:
            The parsed Dataset.

        Raises:
            DatasetNotFoundError: If the JSON file doesn't exist.
            DatasetValidationError: If the JSON structure is invalid.
        """
        if subject in self._cache:
            return self._cache[subject]

        dataset_path = self.datasets_dir / f"{subject}.json"
        if not dataset_path.exists():
            raise DatasetNotFoundError(subject)

        logger.info("Loading dataset: %s", dataset_path)
        try:
            raw = json.loads(dataset_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            raise DatasetValidationError(subject, [f"Invalid JSON: {e}"]) from e

        dataset = self._parse_dataset(subject, raw)
        self._cache[subject] = dataset
        logger.info(
            "Loaded %s: %d total items",
            subject,
            dataset.total_items,
        )
        return dataset

    def reload(self) -> None:
        """Clear the cache, forcing all datasets to reload on next access."""
        self._cache.clear()
        logger.info("Content pool cache cleared")

    def get_checksum(self, subject: str) -> str:
        """Compute the SHA-256 checksum of a dataset file.

        Args:
            subject: Subject name.

        Returns:
            Hex-encoded SHA-256 string.
        """
        dataset_path = self.datasets_dir / f"{subject}.json"
        if not dataset_path.exists():
            raise DatasetNotFoundError(subject)
        raw = json.loads(dataset_path.read_text(encoding="utf-8"))
        return data_checksum(raw)

    # ------------------------------------------------------------------
    # Internal parsing
    # ------------------------------------------------------------------

    def _parse_dataset(self, name: str, raw: dict[str, Any]) -> Dataset:
        """Parse a raw JSON dict into a Dataset, with basic validation.

        Malformed individual items are skipped with a warning rather than
        crashing the entire dataset load.
        """
        errors: list[str] = []

        if "subject" not in raw:
            errors.append("Missing required field: 'subject'")
        if "version" not in raw:
            errors.append("Missing required field: 'version'")

        if errors:
            raise DatasetValidationError(name, errors)

        def _safe_parse(items: list, parser, item_type: str) -> list:
            """Parse a list of raw dicts, skipping malformed entries."""
            parsed = []
            for i, item in enumerate(items):
                try:
                    parsed.append(parser(item))
                except (KeyError, TypeError, ValueError) as e:
                    logger.warning(
                        "Skipping malformed %s item #%d in dataset '%s': %s",
                        item_type, i, name, e,
                    )
            return parsed

        return Dataset(
            name=raw.get("subject", name),
            version=raw.get("version", "0.0.0"),
            sections=_safe_parse(
                raw.get("sections", []),
                lambda s: Section(
                    id=s["id"],
                    title=s["title"],
                    body=s["body"],
                    difficulty=s.get("difficulty", "beginner"),
                ),
                "section",
            ),
            facts=_safe_parse(
                raw.get("facts", []),
                lambda f: Fact(id=f["id"], text=f["text"], source=f.get("source", "")),
                "fact",
            ),
            examples=_safe_parse(
                raw.get("examples", []),
                lambda e: Example(
                    id=e["id"],
                    title=e["title"],
                    content=e["content"],
                    explanation=e.get("explanation", ""),
                ),
                "example",
            ),
            tables=_safe_parse(
                raw.get("tables", []),
                lambda t: TableData(
                    id=t["id"],
                    title=t["title"],
                    headers=t.get("headers", []),
                    rows=t.get("rows", []),
                ),
                "table",
            ),
            questions=_safe_parse(
                raw.get("questions", []),
                lambda q: ReviewQuestion(
                    id=q["id"],
                    question=q["question"],
                    choices=q.get("choices", []),
                    answer=q.get("answer", ""),
                ),
                "question",
            ),
            callouts=_safe_parse(
                raw.get("callouts", []),
                lambda c: Callout(id=c["id"], type=c["type"], text=c["text"]),
                "callout",
            ),
            diagrams=_safe_parse(
                raw.get("diagrams", []),
                lambda d: DiagramSpec(
                    id=d["id"],
                    title=d["title"],
                    svg_template=d["svg_template"],
                    parameters=d.get("parameters", {}),
                ),
                "diagram",
            ),
        )
