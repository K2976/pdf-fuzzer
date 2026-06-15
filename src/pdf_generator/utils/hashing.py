"""Content fingerprinting via SHA-256 hashing."""

from __future__ import annotations

import hashlib
import json
from typing import Any


def content_hash(content_ids: list[str], layout_id: str, style_id: str) -> str:
    """Compute a SHA-256 fingerprint of the content selection.

    The hash captures *what* content was selected and *how* it was arranged,
    ensuring true content-level uniqueness rather than cosmetic variation.

    Args:
        content_ids: Sorted list of all selected content item IDs.
        layout_id: The layout template identifier.
        style_id: The style preset identifier.

    Returns:
        Hex-encoded SHA-256 hash string.
    """
    payload = json.dumps(
        {
            "content_ids": sorted(content_ids),
            "layout_id": layout_id,
            "style_id": style_id,
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def file_checksum(file_path: str | bytes, *, chunk_size: int = 8192) -> str:
    """Compute the SHA-256 checksum of a file.

    Args:
        file_path: Path to the file.
        chunk_size: Read buffer size in bytes.

    Returns:
        Hex-encoded SHA-256 hash string.
    """
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def data_checksum(data: Any) -> str:
    """Compute the SHA-256 checksum of a JSON-serialisable Python object.

    Args:
        data: Any JSON-serialisable object.

    Returns:
        Hex-encoded SHA-256 hash string.
    """
    payload = json.dumps(data, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
