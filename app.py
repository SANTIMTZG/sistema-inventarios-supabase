"""Punto de entrada ASGI para Render: FastAPI + Gradio."""

import os

import gradio as gr
import uvicorn
from fastapi import FastAPI

from inventory_ui.application import (
    DESIGN_SYSTEM_CSS,
    DESIGN_SYSTEM_THEME,
    build_app,
)


api = FastAPI(
    title="Almacén · Sistema de inventarios",
    docs_url=None,
    redoc_url=None,
)


@api.get("/healthz", include_in_schema=False)
def healthz():
    return {"status": "ok"}


gradio_ui = build_app(
    css=DESIGN_SYSTEM_CSS,
    theme=DESIGN_SYSTEM_THEME,
)

app = gr.mount_gradio_app(
    api,
    gradio_ui,
    path="/",
    show_error=False,
    css=DESIGN_SYSTEM_CSS,
    theme=DESIGN_SYSTEM_THEME,
)


if __name__ == "__main__":
    uvicorn.run(
        app,
        host=os.getenv("GRADIO_SERVER_NAME", "0.0.0.0"),
        port=int(os.getenv("PORT", "7860")),
        proxy_headers=True,
        forwarded_allow_ips="*",
    )
