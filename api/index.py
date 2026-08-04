"""Vercel entrypoint. Exposes the FastAPI app for the Python runtime.

Vercel looks for a module-level `app` at api/index.py. The package lives
under src/, so it isn't importable without extending sys.path first.
"""

from __future__ import annotations

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT / "src"))

from pdf_generator.api.app import create_app  # noqa: E402

app = create_app()
