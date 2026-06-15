"""UUID and slug generation utilities."""

from __future__ import annotations

import re
import uuid
from datetime import datetime, timezone


def generate_id() -> str:
    """Generate a new UUID v4 string.

    Returns:
        Lowercase hex UUID string (e.g. ``'a1b2c3d4-...'``).
    """
    return str(uuid.uuid4())


def generate_slug(title: str, max_length: int = 60) -> str:
    """Convert a title into a filesystem-safe slug.

    Args:
        title: Human-readable title string.
        max_length: Maximum slug length.

    Returns:
        Lowercase, hyphen-separated slug safe for filenames.

    Examples:
        >>> generate_slug("Introduction to Algebra")
        'introduction-to-algebra'
        >>> generate_slug("What is 2 + 2?  Let's find out!")
        'what-is-2-2-lets-find-out'
    """
    slug = title.lower().strip()
    slug = re.sub(r"[^\w\s-]", "", slug)  # Remove non-word chars (except hyphens)
    slug = re.sub(r"[\s_]+", "-", slug)  # Replace whitespace/underscores with hyphens
    slug = re.sub(r"-+", "-", slug)  # Collapse consecutive hyphens
    slug = slug.strip("-")
    return slug[:max_length]


def generate_filename(title: str, extension: str = ".pdf") -> str:
    """Generate a unique filename from a title.

    Combines a slug of the title with a short UUID suffix to guarantee uniqueness.

    Args:
        title: Human-readable title.
        extension: File extension (including dot).

    Returns:
        Filename string like ``'introduction-to-algebra-a1b2c3d4.pdf'``.
    """
    slug = generate_slug(title, max_length=40)
    short_id = uuid.uuid4().hex[:8]
    return f"{slug}-{short_id}{extension}"


def utc_now() -> datetime:
    """Return the current UTC datetime (timezone-aware)."""
    return datetime.now(timezone.utc)


def format_iso(dt: datetime) -> str:
    """Format a datetime as an ISO 8601 string with Z suffix.

    Args:
        dt: A datetime object (timezone-aware or naive).

    Returns:
        ISO 8601 string, e.g. ``'2024-01-15T10:30:00.000Z'``.
    """
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.strftime("%Y-%m-%dT%H:%M:%S.") + f"{dt.microsecond // 1000:03d}Z"
