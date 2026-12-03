"""FastAPI entry point for the original React and the academic Gradio interfaces."""

from __future__ import annotations

import os
import secrets
from pathlib import Path

import uvicorn
import gradio as gr
from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from inventory_api import router
from inventory_ui.academic import ACADEMIC_CSS, ACADEMIC_THEME, build_academic_app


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


def academic_identity(request: Request) -> str | None:
    """Use the same signed, HttpOnly session as the original Figma interface."""
    user = request.session.get("user")
    if not isinstance(user, dict) or not user.get("id"):
        return None
    return str(user["id"])


@app.get("/gradio", include_in_schema=False)
def academic_entry(request: Request):
    return RedirectResponse("/gradio/" if academic_identity(request) else "/")


# Register the Gradio mount before the catch-all React static route.
app = gr.mount_gradio_app(
    app,
    build_academic_app(),
    path="/gradio",
    auth_dependency=academic_identity,
    css=ACADEMIC_CSS,
    theme=ACADEMIC_THEME,
    show_error=False,
)


if DIST_DIR.is_dir():
    app.mount("/", StaticFiles(directory=DIST_DIR, html=True), name="frontend")


if __name__ == "__main__":
    uvicorn.run(
        app,
        host=os.getenv("SERVER_HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "7860")),
        proxy_headers=True,
        forwarded_allow_ips="*",
    )
