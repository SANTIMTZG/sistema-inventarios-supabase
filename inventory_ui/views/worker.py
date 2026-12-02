"""Pantallas operativas del trabajador."""

import gradio as gr

from ..controls import dashboard_dropdown

from ..components import frontend_confirmation, metrics, page_header
from ..dashboards import worker_dashboard

def worker_overview():
    page_header(
        "OPERACIÓN DE ALMACÉN",
        "Buenos días, Diego",
        "Estas son tus tareas y movimientos de hoy.",
        "Nuevo movimiento",
    )
    metrics(
        [
            ("Tareas pendientes", "12", "4 urgentes", "para hoy"),
            ("Entradas registradas", "28", "+640", "unidades"),
            ("Salidas registradas", "19", "-382", "unidades"),
            ("Transferencias", "6", "2 en ruta", "por recibir"),
        ]
    )
    worker_dashboard()


def incidents_page():
    page_header(
        "OPERACIÓN DE ALMACÉN",
        "Incidencias",
        "Reporta diferencias, daños o ubicaciones incorrectas.",
        "Nueva incidencia",
    )
    with gr.Accordion("Registrar incidencia", open=False):
        with gr.Row():
            dashboard_dropdown(
                ["Diferencia de inventario", "Producto dañado", "Ubicación incorrecta"],
                label="Tipo",
            )
            dashboard_dropdown(["Alta", "Media", "Baja"], label="Prioridad")
            gr.Textbox(label="Producto")
            dashboard_dropdown(["Central", "Norte", "Sur"], label="Almacén")
        gr.Textbox(label="Descripción", lines=3)
        button = gr.Button("Enviar reporte", variant="primary")
        message = gr.Markdown()
        button.click(lambda: frontend_confirmation("Incidencia"), outputs=[message])
    gr.Dataframe(
        value=[
            ["INC-204", "Diferencia en conteo", "Taladro X2", "Alta", "En revisión"],
            ["INC-201", "Empaque dañado", "Pintura 19 L", "Media", "Asignada"],
            ["INC-198", "Ubicación incorrecta", "Cable THW", "Baja", "Resuelta"],
        ],
        headers=["Folio", "Incidencia", "Producto", "Prioridad", "Estado"],
        interactive=False,
        elem_classes=["data-table"],
    )
    return gr.Button(
        "Ver detalle de la incidencia seleccionada",
        elem_classes=["detail-trigger"],
    )
