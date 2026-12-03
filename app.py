"""Python API and the single Gradio dashboard with its Figma custom HTML."""

from __future__ import annotations

import os
import secrets
from pathlib import Path

import uvicorn
import gradio as gr
from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from inventory_api import router
from inventory_ui.unified import UNIFIED_CSS, build_unified_app


BASE_DIR = Path(__file__).resolve().parent
DIST_DIR = BASE_DIR / "dist"

app = FastAPI(
    title="Almacén · Sistema de inventarios",
    docs_url=None,
    redoc_url=None,
)
app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SESSION_SECRET") or secrets.token_urlsafe(48),
    session_cookie="almacen_session",
    same_site="lax",
    https_only=bool(os.getenv("RENDER")),
    max_age=60 * 60 * 12,
)
app.include_router(router)


@app.get("/healthz", include_in_schema=False)
def healthz():
    return {"status": "ok"}


@app.get("/gradio", include_in_schema=False)
@app.get("/gradio/", include_in_schema=False)
def academic_entry():
    return RedirectResponse("/")


if (DIST_DIR / "assets").is_dir():
    app.mount("/figma-assets", StaticFiles(directory=DIST_DIR / "assets"), name="figma-assets")

# Gradio is the only application page; the design is its custom HTML component.
app = gr.mount_gradio_app(
    app,
    build_unified_app(DIST_DIR),
    path="/",
    css=UNIFIED_CSS,
    footer_links=[],
    show_error=False,
)


if __name__ == "__main__":
    uvicorn.run(
        app,
        host=os.getenv("SERVER_HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "7860")),
        proxy_headers=True,
        forwarded_allow_ips="*",
    )
