"""Estados visuales reutilizables para carga, vacío, error y permisos."""

import gradio as gr


def empty_state(title: str = "Sin resultados", detail: str = "No encontramos registros con los filtros actuales."):
    return gr.HTML(f'<div class="feedback-state empty"><strong>{title}</strong><span>{detail}</span></div>')


def loading_state(detail: str = "Cargando información..."):
    return gr.HTML(f'<div class="feedback-state loading"><i></i><span>{detail}</span></div>')


def error_state(detail: str = "No fue posible completar la operación."):
    return gr.HTML(f'<div class="feedback-state error"><strong>Ocurrió un problema</strong><span>{detail}</span></div>')


def access_denied_state():
    return gr.HTML('<div class="feedback-state denied"><strong>Acceso restringido</strong><span>Tu rol no tiene permiso para consultar este módulo.</span></div>')
