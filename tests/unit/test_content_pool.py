"""Unit tests for ContentPool."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from pdf_generator.content.pool import ContentPool, Dataset
from pdf_generator.core.config import AppConfig
from pdf_generator.core.exceptions import DatasetNotFoundError, DatasetValidationError


class TestContentPool:
    """Tests for the ContentPool class."""

    def test_load_valid_dataset(self, sample_dataset_path: Path, test_config: AppConfig):
        """Loading a valid JSON dataset returns a populated Dataset."""
        config = AppConfig(
            data_dir=sample_dataset_path.parent,
            output_dir=test_config.output_dir,
            db_path=test_config.db_path,
            migrations_dir=test_config.migrations_dir,
        )
        pool = ContentPool(config)
        dataset = pool.load("test_subject")

        assert isinstance(dataset, Dataset)
        assert dataset.name == "test_subject"
        assert len(dataset.sections) == 1
        assert len(dataset.facts) == 1
        assert len(dataset.examples) == 1
        assert len(dataset.tables) == 1
        assert len(dataset.questions) == 1
        assert len(dataset.callouts) == 1
        assert len(dataset.diagrams) == 1
        assert dataset.total_items == 7

    def test_load_nonexistent_dataset_raises(self, test_config: AppConfig):
        """Loading a nonexistent dataset raises DatasetNotFoundError."""
        pool = ContentPool(test_config)
        with pytest.raises(DatasetNotFoundError):
            pool.load("nonexistent_subject")

    def test_load_caches_dataset(self, sample_dataset_path: Path, test_config: AppConfig):
        """Loading the same dataset twice returns the cached instance."""
        config = AppConfig(
            data_dir=sample_dataset_path.parent,
            output_dir=test_config.output_dir,
            db_path=test_config.db_path,
            migrations_dir=test_config.migrations_dir,
        )
        pool = ContentPool(config)
        ds1 = pool.load("test_subject")
        ds2 = pool.load("test_subject")
        assert ds1 is ds2

    def test_reload_clears_cache(self, sample_dataset_path: Path, test_config: AppConfig):
        """Reloading clears the cache, forcing fresh parsing."""
        config = AppConfig(
            data_dir=sample_dataset_path.parent,
            output_dir=test_config.output_dir,
            db_path=test_config.db_path,
            migrations_dir=test_config.migrations_dir,
        )
        pool = ContentPool(config)
        ds1 = pool.load("test_subject")
        pool.reload()
        ds2 = pool.load("test_subject")
        assert ds1 is not ds2

    def test_available_subjects(self, sample_dataset_path: Path, test_config: AppConfig):
        """available_subjects() returns subject names from the datasets directory."""
        config = AppConfig(
            data_dir=sample_dataset_path.parent,
            output_dir=test_config.output_dir,
            db_path=test_config.db_path,
            migrations_dir=test_config.migrations_dir,
        )
        pool = ContentPool(config)
        subjects = pool.available_subjects()
        assert "test_subject" in subjects

    def test_invalid_json_raises_validation_error(self, tmp_path: Path, test_config: AppConfig):
        """Invalid JSON raises DatasetValidationError."""
        datasets_dir = tmp_path / "datasets"
        datasets_dir.mkdir()
        bad_file = datasets_dir / "bad.json"
        bad_file.write_text("{ invalid json }", encoding="utf-8")

        config = AppConfig(
            data_dir=tmp_path,
            output_dir=test_config.output_dir,
            db_path=test_config.db_path,
            migrations_dir=test_config.migrations_dir,
        )
        pool = ContentPool(config)
        with pytest.raises(DatasetValidationError):
            pool.load("bad")

    def test_missing_required_fields_raises(self, tmp_path: Path, test_config: AppConfig):
        """A dataset missing 'subject' or 'version' raises DatasetValidationError."""
        datasets_dir = tmp_path / "datasets"
        datasets_dir.mkdir()
        incomplete = datasets_dir / "incomplete.json"
        incomplete.write_text(json.dumps({"sections": []}), encoding="utf-8")

        config = AppConfig(
            data_dir=tmp_path,
            output_dir=test_config.output_dir,
            db_path=test_config.db_path,
            migrations_dir=test_config.migrations_dir,
        )
        pool = ContentPool(config)
        with pytest.raises(DatasetValidationError):
            pool.load("incomplete")
