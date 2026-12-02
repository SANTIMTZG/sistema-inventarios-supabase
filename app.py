"""Punto de entrada del frontend Gradio."""

import os

from inventory_ui import build_app

app = build_app()


if __name__ == "__main__":
    app.launch(
        server_name=os.getenv("GRADIO_SERVER_NAME", "0.0.0.0"),
        server_port=int(os.getenv("PORT", "7860")),
        show_error=False,
    )
