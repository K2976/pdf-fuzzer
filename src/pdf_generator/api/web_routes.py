"""Web routes — serves Jinja2 HTML pages for the frontend."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from pdf_generator import __version__
from pdf_generator.content.pool import ContentPool
from pdf_generator.core.config import get_config

_TEMPLATES_DIR = Path(__file__).parent / "templates"
templates = Jinja2Templates(directory=str(_TEMPLATES_DIR))

web_router = APIRouter()


def _common_context(request: Request, active_page: str) -> dict:
    """Build the shared template context."""
    config = get_config()
    pool = ContentPool(config)
    subjects = pool.available_subjects()
    return {
        "request": request,
        "active_page": active_page,
        "version": __version__,
        "subjects": subjects,
    }


@web_router.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    ctx = _common_context(request, "dashboard")
    return templates.TemplateResponse("dashboard.html", ctx)


@web_router.get("/generate", response_class=HTMLResponse)
async def generate_page(request: Request):
    ctx = _common_context(request, "generate")
    return templates.TemplateResponse("generate.html", ctx)


@web_router.get("/history", response_class=HTMLResponse)
async def history_page(request: Request):
    ctx = _common_context(request, "history")
    return templates.TemplateResponse("history.html", ctx)


@web_router.get("/analytics", response_class=HTMLResponse)
async def analytics_page(request: Request):
    ctx = _common_context(request, "analytics")
    return templates.TemplateResponse("analytics.html", ctx)


@web_router.get("/datasets", response_class=HTMLResponse)
async def datasets_page(request: Request):
    ctx = _common_context(request, "datasets")
    return templates.TemplateResponse("datasets.html", ctx)


@web_router.get("/settings", response_class=HTMLResponse)
async def settings_page(request: Request):
    ctx = _common_context(request, "settings")
    return templates.TemplateResponse("settings.html", ctx)


# ── Lightweight API endpoint for dataset explorer ──
@web_router.get("/web/api/datasets")
async def api_datasets():
    """Return dataset statistics for the Dataset Explorer page."""
    config = get_config()
    pool = ContentPool(config)
    subjects = pool.available_subjects()
    result = []
    for name in subjects:
        try:
            ds = pool.load(name)
            result.append({
                "name": name,
                "sections": len(ds.sections),
                "facts": len(ds.facts),
                "examples": len(ds.examples),
                "tables": len(ds.tables),
                "questions": len(ds.questions),
                "callouts": len(ds.callouts),
                "diagrams": len(ds.diagrams),
                "total": ds.total_items,
            })
        except Exception:
            result.append({"name": name, "sections": 0, "facts": 0, "examples": 0,
                           "tables": 0, "questions": 0, "callouts": 0, "diagrams": 0, "total": 0})
    return result
