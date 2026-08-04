"""Application configuration via pydantic-settings."""

from __future__ import annotations

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


def _find_project_root() -> Path | None:
    """Walk up from this file to find the project root (contains pyproject.toml)."""
    current = Path(__file__).resolve().parent
    for _ in range(5):
        if (current / "pyproject.toml").exists():
            return current
        current = current.parent
    return None


def _default_data_dir() -> Path:
    """Return the default data directory (relative to project root)."""
    root = _find_project_root()
    return (root / "data") if root else Path("data")


def _default_migrations_dir() -> Path:
    """Return the default migrations directory (relative to project root)."""
    root = _find_project_root()
    return (root / "migrations") if root else Path("migrations")


def _default_db_path() -> Path:
    """Return the default database path."""
    home = Path.home()
    db_dir = home / ".pdf_generator"
    db_dir.mkdir(parents=True, exist_ok=True)
    return db_dir / "tracker.db"


class AppConfig(BaseSettings):
    """Central configuration for the PDF Generator application.

    Values can be overridden via environment variables prefixed with ``PDFGEN_``,
    or via a ``.env`` file.
    """

    model_config = SettingsConfigDict(
        env_prefix="PDFGEN_",
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # --- Paths ---
    data_dir: Path = Field(default_factory=_default_data_dir)
    output_dir: Path = Field(default=Path("output"))
    db_path: Path = Field(default_factory=_default_db_path)
    migrations_dir: Path = Field(default_factory=_default_migrations_dir)

    # --- Generation ---
    default_subject: str = "mathematics"
    default_pages: int = Field(default=5, ge=1, le=50)
    default_author: str = "PDF Generator"
    default_style_preset: str = "default"
    max_duplicate_retries: int = Field(default=5, ge=1, le=20)

    # --- Validation ---
    min_chars_per_page: int = Field(default=200, ge=50)
    max_chars_per_page: int = Field(default=4000, ge=500)

    # --- Quality scoring weights (must sum to 1.0) ---
    weight_content_diversity: float = 0.25
    weight_structural_completeness: float = 0.25
    weight_text_density: float = 0.20
    weight_metadata_completeness: float = 0.15
    weight_validation_pass_rate: float = 0.15

    # --- API ---
    api_host: str = "127.0.0.1"
    api_port: int = Field(default=8000, ge=1024, le=65535)

    @property
    def datasets_dir(self) -> Path:
        return self.data_dir / "datasets"

    @property
    def templates_dir(self) -> Path:
        return self.data_dir / "templates"

    @property
    def assets_dir(self) -> Path:
        return self.data_dir / "assets"

    @property
    def fonts_dir(self) -> Path:
        return self.assets_dir / "fonts"

    @property
    def svg_parts_dir(self) -> Path:
        return self.assets_dir / "svg_parts"


# Singleton-ish: import and use directly
_config: AppConfig | None = None


def get_config() -> AppConfig:
    """Return the application config, creating it on first access."""
    global _config  # noqa: PLW0603
    if _config is None:
        _config = AppConfig()
    return _config


def reset_config() -> None:
    """Reset the cached config (useful for testing)."""
    global _config  # noqa: PLW0603
    _config = None
