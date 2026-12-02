"""Pantallas operativas del trabajador."""

import gradio as gr

from ..components import (
    chart_panel, frontend_confirmation, metrics, page_header, warehouse_panel,
)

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
    with gr.Row(elem_classes=["dashboard-grid"]):
        gr.HTML(chart_panel(), scale=2)
        gr.HTML(warehouse_panel(), scale=1)
    gr.HTML(
        """
        <section class="panel task-panel"><header><div><span>MI JORNADA</span><h2>Tareas asignadas</h2></div><a>12 pendientes</a></header>
        <div class="task"><i></i><div><b>Recibir compra OC-10930</b><span>Almacén Central · 10:30</span></div><em>Alta</em></div>
        <div class="task"><i></i><div><b>Preparar transferencia TR-00222</b><span>Central → Norte · 12:00</span></div><em>Media</em></div>
        <div class="task"><i></i><div><b>Conteo físico zona B</b><span>Almacén Central · 15:00</span></div><em>Baja</em></div></section>
        """
    )


def incidents_page():
    page_header(
        "OPERACIÓN DE ALMACÉN",
        "Incidencias",
        "Reporta diferencias, daños o ubicaciones incorrectas.",
        "Nueva incidencia",
    )
    with gr.Accordion("Registrar incidencia", open=False):
        with gr.Row():
            gr.Dropdown(
                ["Diferencia de inventario", "Producto dañado", "Ubicación incorrecta"],
                label="Tipo",
            )
            gr.Dropdown(["Alta", "Media", "Baja"], label="Prioridad")
            gr.Textbox(label="Producto")
            gr.Dropdown(["Central", "Norte", "Sur"], label="Almacén")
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
