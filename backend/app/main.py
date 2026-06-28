"""Aplicação FastAPI do Cronos."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.routes import router
from app.mining.loader import get_historical_dataset
from app.prediction.model import get_trained_model

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"

app = FastAPI(
    title="Cronos",
    description=(
        "Ciência de Dados aplicada ao futebol de seleções — mineração de padrões "
        "e predição ponderada para Copas do Mundo."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")


@app.on_event("startup")
def bootstrap():
    """Carrega dados e treina/carrega modelo na inicialização."""
    try:
        get_historical_dataset()
        get_trained_model()
    except FileNotFoundError:
        pass


if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")
    templates = Jinja2Templates(directory=str(FRONTEND_DIR))

    @app.get("/", response_class=HTMLResponse)
    def serve_frontend(request: Request):
        return templates.TemplateResponse("index.html", {"request": request})
        
    @app.get("/analytics", response_class=HTMLResponse)
    def serve_analytics(request: Request):
        return templates.TemplateResponse("analytics.html", {"request": request})
