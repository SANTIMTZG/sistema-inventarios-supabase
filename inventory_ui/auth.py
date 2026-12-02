"""Autenticación demostrativa y visibilidad de shells por rol."""

import gradio as gr

from .data import DEMO_USERS
from .feedback import InterfaceState, inline_feedback

def login(email: str, password: str):
    account = DEMO_USERS.get((email or "").strip().lower())
    if not account or account[0] != (password or ""):
        return (
            gr.update(visible=True),
            gr.update(visible=False),
            gr.update(visible=False),
            gr.update(visible=False),
            inline_feedback(
                InterfaceState.VALIDATION_ERROR,
                "Correo o contraseña incorrectos.",
                "Revisa las credenciales e intenta nuevamente.",
            ),
        )
    role = account[1]
    return (
        gr.update(visible=False),
        gr.update(visible=role == "Administrador"),
        gr.update(visible=role == "Trabajador"),
        gr.update(visible=role == "Cliente"),
        "",
    )


def logout():
    return (
        gr.update(visible=True),
        gr.update(visible=False),
        gr.update(visible=False),
        gr.update(visible=False),
        "",
    )
