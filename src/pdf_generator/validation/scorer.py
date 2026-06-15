"""QualityScorer — computes a composite document quality score (0–100)."""

from __future__ import annotations

import logging
from dataclasses import dataclass

from pdf_generator.content.mixer import DocumentOutline, ElementType
from pdf_generator.core.config import AppConfig, get_config
from pdf_generator.validation.validator import ValidationResult

logger = logging.getLogger(__name__)


@dataclass
class ScoreBreakdown:
    """Detailed breakdown of the quality sub-scores."""
    content_diversity: float
    structural_completeness: float
    text_density: float
    metadata_completeness: float
    validation_pass_rate: float
    total: float

    def summary(self) -> str:
        return (
            f"Quality Score: {self.total:.1f}/100\n"
            f"  Content Diversity:        {self.content_diversity:.1f}\n"
            f"  Structural Completeness:  {self.structural_completeness:.1f}\n"
            f"  Text Density:             {self.text_density:.1f}\n"
            f"  Metadata Completeness:    {self.metadata_completeness:.1f}\n"
            f"  Validation Pass Rate:     {self.validation_pass_rate:.1f}"
        )


class QualityScorer:
    """Computes a weighted quality score from validation results and document structure.

    Sub-scores (each 0–100, then weighted):
        - Content Diversity (25%): How many distinct content types appear
        - Structural Completeness (25%): Has title page, sections, review section
        - Text Density (20%): Characters per page within ideal range
        - Metadata Completeness (15%): All metadata fields present
        - Validation Pass Rate (15%): Percentage of validation checks passed
    """

    _ALL_CONTENT_TYPES = {
        ElementType.SECTION,
        ElementType.FACT_BOX,
        ElementType.EXAMPLE,
        ElementType.TABLE,
        ElementType.REVIEW_QUESTIONS,
        ElementType.CALLOUT,
        ElementType.SVG_DIAGRAM,
    }

    _STRUCTURAL_ELEMENTS = {
        "title_page": ElementType.TITLE_PAGE,
        "sections": ElementType.SECTION,
        "review": ElementType.REVIEW_QUESTIONS,
        "tables": ElementType.TABLE,
        "examples": ElementType.EXAMPLE,
    }

    def __init__(self, config: AppConfig | None = None) -> None:
        self._config = config or get_config()

    def score(
        self,
        validation: ValidationResult,
        outline: DocumentOutline,
    ) -> ScoreBreakdown:
        """Compute the composite quality score.

        Args:
            validation: The validation result from PDFValidator.
            outline: The document outline used for generation.

        Returns:
            ScoreBreakdown with sub-scores and total.
        """
        cd = self._content_diversity_score(outline)
        sc = self._structural_completeness_score(outline)
        td = self._text_density_score(validation)
        mc = self._metadata_completeness_score(validation)
        vp = validation.pass_rate * 100.0

        total = (
            cd * self._config.weight_content_diversity
            + sc * self._config.weight_structural_completeness
            + td * self._config.weight_text_density
            + mc * self._config.weight_metadata_completeness
            + vp * self._config.weight_validation_pass_rate
        )

        breakdown = ScoreBreakdown(
            content_diversity=round(cd, 2),
            structural_completeness=round(sc, 2),
            text_density=round(td, 2),
            metadata_completeness=round(mc, 2),
            validation_pass_rate=round(vp, 2),
            total=round(total, 2),
        )

        logger.info("Quality score: %.1f/100", breakdown.total)
        return breakdown

    def _content_diversity_score(self, outline: DocumentOutline) -> float:
        """Score based on how many distinct content types are used (0–100)."""
        present_types = {
            elem.element_type
            for elem in outline.ordered_elements
            if elem.element_type != ElementType.TITLE_PAGE
        }
        diversity = len(present_types) / max(len(self._ALL_CONTENT_TYPES), 1)
        return min(diversity * 100.0, 100.0)

    def _structural_completeness_score(self, outline: DocumentOutline) -> float:
        """Score based on presence of key structural elements (0–100)."""
        present_types = {elem.element_type for elem in outline.ordered_elements}
        found = sum(
            1 for etype in self._STRUCTURAL_ELEMENTS.values()
            if etype in present_types
        )
        completeness = found / max(len(self._STRUCTURAL_ELEMENTS), 1)
        return completeness * 100.0

    def _text_density_score(self, validation: ValidationResult) -> float:
        """Score based on characters per page being in the ideal range (0–100).

        Ideal: between min_chars_per_page and max_chars_per_page.
        """
        page_count = validation.page_count
        char_count = validation.char_count

        if page_count <= 0:
            return 0.0

        # Exclude title page from density calc
        content_pages = max(page_count - 1, 1)
        chars_per_page = char_count / content_pages

        min_c = self._config.min_chars_per_page
        max_c = self._config.max_chars_per_page
        ideal_mid = (min_c + max_c) / 2

        if min_c <= chars_per_page <= max_c:
            # Within range — score based on distance from ideal midpoint
            distance_from_ideal = abs(chars_per_page - ideal_mid) / ideal_mid
            return max(100.0 - (distance_from_ideal * 30), 70.0)
        elif chars_per_page < min_c:
            # Too sparse
            ratio = chars_per_page / min_c
            return max(ratio * 60.0, 0.0)
        else:
            # Too dense
            ratio = max_c / chars_per_page
            return max(ratio * 60.0, 0.0)

    def _metadata_completeness_score(self, validation: ValidationResult) -> float:
        """Score based on metadata check results (0–100)."""
        for check in validation.checks:
            if check.name == "metadata":
                return 100.0 if check.passed else 40.0
        return 0.0
