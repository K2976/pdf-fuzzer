"""Shared test fixtures for pdf_generator tests."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

import pytest

from pdf_generator.core.config import AppConfig, reset_config
from pdf_generator.persistence.database import DatabaseConnection


@pytest.fixture
def tmp_dir(tmp_path: Path) -> Path:
    """Provide a temporary directory."""
    return tmp_path


@pytest.fixture
def test_config(tmp_path: Path) -> AppConfig:
    """Provide a test AppConfig with temporary paths."""
    reset_config()
    config = AppConfig(
        data_dir=Path(__file__).parent.parent / "data",
        output_dir=tmp_path / "output",
        db_path=tmp_path / "test_tracker.db",
        migrations_dir=Path(__file__).parent.parent / "migrations",
        default_subject="mathematics",
        default_pages=3,
    )
    return config


@pytest.fixture
def test_db(tmp_path: Path) -> DatabaseConnection:
    """Provide a temporary database connection with migrations applied."""
    db_path = tmp_path / "test.db"
    db = DatabaseConnection(db_path)
    migrations_dir = Path(__file__).parent.parent / "migrations"
    if migrations_dir.exists():
        db.migrate(migrations_dir)
    yield db
    db.close()


@pytest.fixture
def sample_dataset_path(tmp_path: Path) -> Path:
    """Create a minimal sample dataset JSON file for testing."""
    dataset = {
        "subject": "test_subject",
        "version": "1.0.0",
        "sections": [
            {
                "id": "test-sec-001",
                "title": "Test Section",
                "body": "This is a test section with enough content to be meaningful for testing purposes. It contains multiple sentences to ensure adequate text length.",
                "difficulty": "beginner",
            }
        ],
        "facts": [
            {
                "id": "test-fact-001",
                "text": "This is a test fact for unit testing purposes.",
                "source": "Test Source",
            }
        ],
        "examples": [
            {
                "id": "test-ex-001",
                "title": "Test Example",
                "content": "Step 1: Do this\nStep 2: Do that\nResult: Success",
                "explanation": "This demonstrates the test example.",
            }
        ],
        "tables": [
            {
                "id": "test-tbl-001",
                "title": "Test Table",
                "headers": ["Column A", "Column B"],
                "rows": [["Value 1", "Value 2"], ["Value 3", "Value 4"]],
            }
        ],
        "questions": [
            {
                "id": "test-q-001",
                "question": "What is the test question?",
                "choices": ["A", "B", "C", "D"],
                "answer": "A",
            }
        ],
        "callouts": [
            {
                "id": "test-call-001",
                "type": "tip",
                "text": "This is a test callout tip.",
            }
        ],
        "diagrams": [
            {
                "id": "test-diag-001",
                "title": "Test Diagram",
                "svg_template": "<svg xmlns='http://www.w3.org/2000/svg' width='100' height='100'><circle cx='50' cy='50' r='40' fill='blue'/></svg>",
                "parameters": {},
            }
        ],
    }

    datasets_dir = tmp_path / "datasets"
    datasets_dir.mkdir()
    dataset_path = datasets_dir / "test_subject.json"
    dataset_path.write_text(json.dumps(dataset, indent=2), encoding="utf-8")
    return datasets_dir
