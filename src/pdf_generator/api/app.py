"""FastAPI application factory."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from pdf_generator import __version__
from pdf_generator.api.routes import router
from pdf_generator.api.web_routes import web_router

_STATIC_DIR = Path(__file__).parent / "static"


def create_app() -> FastAPI:
    """Create and configure the FastAPI application.

    Returns:
        A configured FastAPI application instance.
    """
    app = FastAPI(
        title="Privacy-Safe Educational PDF Generator",
        description=(
            "Generate original, unique educational PDF documents — "
            "fully offline, with no AI, no user data, and no copyrighted content."
        ),
        version=__version__,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # Mount static files (CSS, JS)
    app.mount("/static", StaticFiles(directory=str(_STATIC_DIR)), name="static")

    # JSON API routes
    app.include_router(router)

    # HTML web routes (must come after API to avoid path conflicts)
    app.include_router(web_router)

    return app
