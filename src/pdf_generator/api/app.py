"""FastAPI application factory."""

from __future__ import annotations

from fastapi import FastAPI

from pdf_generator import __version__
from pdf_generator.api.routes import router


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

    app.include_router(router)

    @app.get("/", include_in_schema=False)
    async def root():
        return {
            "name": "Privacy-Safe Educational PDF Generator",
            "version": __version__,
            "docs": "/docs",
        }

    return app
