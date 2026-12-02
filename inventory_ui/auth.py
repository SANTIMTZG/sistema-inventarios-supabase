"""Autenticación demostrativa y visibilidad de shells por rol."""

import gradio as gr

from database import DatabaseUnavailable, authenticate_user

from .feedback import InterfaceState, inline_feedback


def login(email: str, password: str):
    try:
        account = authenticate_user(
            (email or "").strip().lower(),
            password or "",
        )
    except DatabaseUnavailable as error:
        return (
            gr.update(visible=True),
            gr.update(visible=False),
            gr.update(visible=False),
            gr.update(visible=False),
            inline_feedback(
                InterfaceState.CONNECTION_ERROR,
                "No fue posible conectar con la base de datos.",
                str(error),
            ),
            None,
        )
    except Exception:
        return (
            gr.update(visible=True),
            gr.update(visible=False),
            gr.update(visible=False),
            gr.update(visible=False),
            inline_feedback(
                InterfaceState.GENERAL_ERROR,
                "La autenticación no está disponible.",
                "Verifica que la migración de PostgreSQL haya sido aplicada.",
            ),
            None,
        )

    if not account:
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
            None,
        )
    role = account["role"]
    return (
        gr.update(visible=False),
        gr.update(visible=role == "Administrador"),
        gr.update(visible=role == "Trabajador"),
        gr.update(visible=role == "Cliente"),
        "",
        int(account["id"]),
    )


def logout():
    return (
        gr.update(visible=True),
        gr.update(visible=False),
        gr.update(visible=False),
        gr.update(visible=False),
        "",
        None,
    )
