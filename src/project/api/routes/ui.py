from pathlib import Path
from urllib.parse import urlparse

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from project.config.settings import get_settings

ROOT_DIR = Path(__file__).resolve().parents[4]
TEMPLATE_DIR = ROOT_DIR / "app" / "templates"
templates = Jinja2Templates(directory=str(TEMPLATE_DIR))
router = APIRouter(include_in_schema=False)
settings = get_settings()


def _database_label(database_url: str) -> str:
    parsed = urlparse(database_url)
    database_name = parsed.path.lstrip("/") or "postgres"
    host = parsed.hostname or "localhost"
    port = parsed.port or 5432
    return f"{host}:{port}/{database_name}"


@router.get("/", response_class=HTMLResponse)
async def index(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "app_name": settings.app_name,
            "default_model": settings.default_model,
            "reasoning_model": settings.reasoning_model,
            "coding_model": settings.coding_model,
            "lightweight_model": settings.lightweight_model,
            "rag_enabled": settings.enable_rag,
        },
    )


@router.get("/restaurant", response_class=HTMLResponse)
async def restaurant_planner(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="restaurant.html",
        context={
            "app_name": settings.app_name,
            "restaurant_database_label": _database_label(settings.restaurant_database_url),
            "menu_store_path": str(settings.restaurant_menu_store_path),
        },
    )
