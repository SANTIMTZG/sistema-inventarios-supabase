"""Pantallas del portal de cliente."""

import gradio as gr

from ..components import frontend_confirmation, metrics, page_header
from ..data import PRODUCTS, REQUESTS

def client_overview():
    page_header(
        "PORTAL DE CLIENTE",
        "Hola, Sofía",
        "Consulta tus solicitudes y productos disponibles.",
        "Nueva solicitud",
    )
    metrics(
        [
            ("Solicitudes activas", "4", "2 listas", "para surtir"),
            ("Productos disponibles", "428", "+24", "este mes"),
            ("Último pedido", "#P-1084", "Entregado", "8 noviembre"),
            ("Favoritos", "16", "3 alertas", "de stock"),
        ]
    )
    gr.HTML(
        """
        <section class="panel order-hero"><div><span>SOLICITUD EN CURSO</span><h2>Pedido #P-1092</h2>
        <p>Tu pedido está siendo preparado en el Almacén Central.</p>
        <div class="steps"><b class="done">Solicitud</b><b class="done">Aprobación</b><b class="active">Preparación</b><b>Entrega</b></div></div>
        <div class="order-ring"><strong>72%</strong><span>completado</span></div></section>
        """
    )
    with gr.Row(elem_classes=["dashboard-grid"]):
        gr.HTML(
            """
            <section class="panel list-panel"><header><div><span>CATÁLOGO</span><h2>Categorías destacadas</h2></div><a>Ver productos</a></header>
            <div class="list-row"><i class="product blue">HE</i><div><b>Herramientas eléctricas</b><span>84 productos</span></div></div>
            <div class="list-row"><i class="product green">SE</i><div><b>Seguridad industrial</b><span>126 productos</span></div></div>
            <div class="list-row"><i class="product amber">MA</i><div><b>Materiales y consumibles</b><span>218 productos</span></div></div></section>
            """
        )
        gr.HTML(
            """
            <section class="panel list-panel"><header><div><span>ACTIVIDAD</span><h2>Solicitudes recientes</h2></div><a>Ver todas</a></header>
            <div class="list-row"><i class="badge blue">P</i><div><b>#P-1092</b><span>12 artículos</span></div><strong>En preparación</strong></div>
            <div class="list-row"><i class="badge green">P</i><div><b>#P-1084</b><span>8 artículos</span></div><strong>Entregado</strong></div>
            <div class="list-row"><i class="badge green">P</i><div><b>#P-1069</b><span>5 artículos</span></div><strong>Entregado</strong></div></section>
            """
        )


def requests_page():
    page_header(
        "PORTAL DE CLIENTE",
        "Mis solicitudes",
        "Crea solicitudes de material y consulta su avance.",
        "Nueva solicitud",
    )
    with gr.Accordion("Crear solicitud", open=False):
        with gr.Row():
            product = gr.Dropdown(
                [f"{row[0]} · {row[1]}" for row in PRODUCTS], label="Producto"
            )
            quantity = gr.Number(label="Cantidad", minimum=1)
            warehouse = gr.Dropdown(["Central", "Norte", "Sur"], label="Almacén")
        gr.Textbox(label="Notas para el almacén", lines=3)
        button = gr.Button("Enviar solicitud", variant="primary")
        message = gr.Markdown()
        button.click(lambda: frontend_confirmation("Solicitud"), outputs=[message])
    gr.Dataframe(
        value=REQUESTS,
        headers=["Folio", "Fecha", "Artículos", "Almacén", "Estado", "Avance"],
        interactive=False,
        elem_classes=["data-table"],
    )
    return gr.Button(
        "Ver detalle de la solicitud seleccionada",
        elem_classes=["detail-trigger"],
    )


def profile_page():
    page_header(
        "PORTAL DE CLIENTE",
        "Mi perfil",
        "Administra tus datos y preferencias de comunicación.",
    )
    with gr.Row(elem_classes=["profile-grid"]):
        gr.HTML(
            """
            <section class="panel profile-card"><div class="large-avatar">SM</div><h2>Sofía Moreno</h2>
            <p>Cliente desde enero de 2024</p><b>Cuenta activa</b>
            <div><span>Solicitudes</span><strong>38</strong></div>
            <div><span>Último acceso</span><strong>Hoy, 10:32</strong></div></section>
            """,
            scale=1,
        )
        with gr.Column(scale=2, elem_classes=["form-card"]):
            with gr.Row():
                gr.Textbox(label="Nombre completo", value="Sofía Moreno")
                gr.Textbox(label="Correo", value="cliente@almacen.com")
            with gr.Row():
                gr.Textbox(label="Teléfono", value="+52 55 1234 8890")
                gr.Textbox(label="Empresa", value="Industrias Moreno")
            gr.Checkbox(label="Actualizaciones de solicitudes", value=True)
            gr.Checkbox(label="Alertas de disponibilidad", value=True)
            button = gr.Button("Guardar cambios", variant="primary")
            message = gr.Markdown()
            button.click(lambda: frontend_confirmation("Perfil"), outputs=[message])
