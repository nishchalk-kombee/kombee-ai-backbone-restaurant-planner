from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from project.api.routes.chat import router as chat_router
from project.api.routes.healthcheck import router as health_router
from project.api.routes.inference import router as inference_router
from project.api.routes.logs import router as logs_router
from project.api.routes.ui import router as ui_router
from project.config.settings import get_settings
from project.handlers.error_handler import register_error_handlers

ROOT_DIR = Path(__file__).resolve().parents[3]
STATIC_DIR = ROOT_DIR / "app" / "static"

settings = get_settings()
app = FastAPI(
    title="Kombee AI Backbone and Restaurant Planner",
    version="0.1.0",
    description="Canonical FastAPI server exposed from src/project/api/server.py.",
)
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
app.include_router(ui_router)
app.include_router(inference_router)
app.include_router(chat_router)
app.include_router(logs_router)
app.include_router(health_router)
register_error_handlers(app)
