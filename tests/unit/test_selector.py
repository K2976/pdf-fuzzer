"""Unit tests for ContentSelector."""

from __future__ import annotations

from pdf_generator.content.pool import Dataset, Section, Fact, Example, TableData, ReviewQuestion, Callout, DiagramSpec
from pdf_generator.content.selector import ContentSelector, SelectedContent


def _make_dataset() -> Dataset:
    """Create a test dataset with known content."""
    return Dataset(
        name="test",
        version="1.0.0",
        sections=[Section(id=f"s{i}", title=f"Section {i}", body=f"Body {i}") for i in range(10)],
        facts=[Fact(id=f"f{i}", text=f"Fact {i}") for i in range(8)],
        examples=[Example(id=f"e{i}", title=f"Example {i}", content=f"Content {i}") for i in range(6)],
        tables=[TableData(id=f"t{i}", title=f"Table {i}", headers=["A"], rows=[["1"]]) for i in range(4)],
        questions=[ReviewQuestion(id=f"q{i}", question=f"Question {i}?") for i in range(8)],
        callouts=[Callout(id=f"c{i}", type="tip", text=f"Callout {i}") for i in range(5)],
        diagrams=[DiagramSpec(id=f"d{i}", title=f"Diagram {i}", svg_template="<svg/>") for i in range(3)],
    )


class TestContentSelector:
    """Tests for the ContentSelector class."""

    def test_select_returns_selected_content(self):
        """select() returns a SelectedContent with items from each type."""
        selector = ContentSelector(seed=42)
        dataset = _make_dataset()
        selected = selector.select(dataset, target_pages=5)

        assert isinstance(selected, SelectedContent)
        assert len(selected.sections) > 0
        assert len(selected.facts) > 0
        assert len(selected.examples) > 0
        assert len(selected.tables) > 0
        assert len(selected.questions) > 0
        assert len(selected.callouts) > 0
        assert len(selected.diagrams) > 0

    def test_deterministic_with_same_seed(self):
        """Same seed produces same selection."""
        dataset = _make_dataset()

        s1 = ContentSelector(seed=123)
        selected1 = s1.select(dataset, target_pages=5)

        s2 = ContentSelector(seed=123)
        selected2 = s2.select(dataset, target_pages=5)

        assert selected1.content_ids() == selected2.content_ids()

    def test_different_seeds_produce_different_selections(self):
        """Different seeds produce different selections."""
        dataset = _make_dataset()

        s1 = ContentSelector(seed=42)
        selected1 = s1.select(dataset, target_pages=5)

        s2 = ContentSelector(seed=99)
        selected2 = s2.select(dataset, target_pages=5)

        # Very unlikely to be identical with different seeds
        assert selected1.content_ids() != selected2.content_ids()

    def test_content_ids_are_sorted(self):
        """content_ids() returns a sorted list."""
        selector = ContentSelector(seed=42)
        dataset = _make_dataset()
        selected = selector.select(dataset, target_pages=3)
        ids = selected.content_ids()
        assert ids == sorted(ids)

    def test_content_type_count(self):
        """content_type_count reflects how many content types are present."""
        selector = ContentSelector(seed=42)
        dataset = _make_dataset()
        selected = selector.select(dataset, target_pages=5)
        assert selected.content_type_count == 7  # All types present

    def test_selection_scales_with_pages(self):
        """More pages means more items selected."""
        dataset = _make_dataset()

        small = ContentSelector(seed=42).select(dataset, target_pages=2)
        large = ContentSelector(seed=42).select(dataset, target_pages=10)

        assert large.total_items >= small.total_items

    def test_reseed_changes_output(self):
        """reseed() changes subsequent selections."""
        selector = ContentSelector(seed=42)
        dataset = _make_dataset()

        sel1 = selector.select(dataset, target_pages=5)
        selector.reseed(99)
        sel2 = selector.select(dataset, target_pages=5)

        assert sel1.content_ids() != sel2.content_ids()
