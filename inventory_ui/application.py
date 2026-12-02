"""Composición y cableado de la aplicación Gradio."""

from pathlib import Path

import gradio as gr

from .auth import login, logout
from .components import inventory_page, movement_page, page_visibility, settings_page, sidebar
from .config import ADMIN_PAGES, CLIENT_PAGES, WORKER_PAGES
from .views.admin import admin_overview, audit_page, catalogs_page, reports_page, transactions_page, users_page
from .views.client import client_overview, profile_page, requests_page
from .views.design_system import design_system_page
from .views.worker import incidents_page, worker_overview

BASE_DIR = Path(__file__).resolve().parent.parent
STYLE_SOURCE = (BASE_DIR / "static" / "styles.css").read_text(encoding="utf-8")
FONT_IMPORT, STYLE_BODY = STYLE_SOURCE.split("\n", 1)
TOKENS = (BASE_DIR / "static" / "tokens.css").read_text(encoding="utf-8")
CSS = f"{FONT_IMPORT}\n{TOKENS}\n{STYLE_BODY}"


def build_app() -> gr.Blocks:
    with gr.Blocks(
        title="Almacén · Sistema de inventarios",
        css=CSS,
        theme=gr.themes.Base(primary_hue="blue", neutral_hue="slate"),
    ) as app:
        with gr.Group(visible=True, elem_classes=["login-screen"]) as login_view:
            with gr.Row(elem_classes=["login-layout"]):
                with gr.Column(scale=6, elem_classes=["login-visual"]):
                    gr.HTML(
                        """
                        <div class="login-brand">A &nbsp; ALMACÉN</div>
                        <div class="login-copy"><span>INVENTARIO MULTI-ALMACÉN</span>
                        <h1>Control claro.<br>Decisiones precisas.</h1>
                        <p>Existencias, movimientos y reportes en una plataforma diseñada para tu operación.</p></div>
                        <div class="login-orb"></div>
                        """
                    )
                with gr.Column(scale=4, elem_classes=["login-form"]):
                    gr.HTML(
                        """
                        <div class="login-heading"><div>A</div><span>ACCESO SEGURO</span>
                        <h2>Bienvenido de nuevo</h2><p>Ingresa tus credenciales para continuar.</p></div>
                        """
                    )
                    email = gr.Textbox(
                        label="Correo electrónico", value="admin@almacen.com"
                    )
                    password = gr.Textbox(
                        label="Contraseña", value="Admin123!", type="password"
                    )
                    login_error = gr.Markdown(elem_classes=["login-error"])
                    login_button = gr.Button("Iniciar sesión", variant="primary")
                    gr.HTML(
                        """
                        <div class="demo-access"><strong>ACCESOS DE DEMOSTRACIÓN</strong>
                        <span>Administrador · admin@almacen.com / Admin123!</span>
                        <span>Trabajador · operador@almacen.com / Operador123!</span>
                        <span>Cliente · cliente@almacen.com / Cliente123!</span></div>
                        """
                    )

        with gr.Group(visible=False, elem_classes=["app-view"]) as admin_view:
            with gr.Row(elem_classes=["app-layout"]):
                with gr.Column(scale=1, min_width=230, elem_classes=["sidebar"]):
                    admin_nav, admin_logout = sidebar(
                        "Administrador", "Lucía Herrera", "LH", ADMIN_PAGES
                    )
                with gr.Column(scale=5, elem_classes=["main-content"]):
                    admin_groups = []
                    with gr.Group(visible=True) as page:
                        admin_overview()
                    admin_groups.append(page)
                    with gr.Group(visible=False) as page:
                        inventory_page("Administrador")
                    admin_groups.append(page)
                    with gr.Group(visible=False) as page:
                        movement_page()
                    admin_groups.append(page)
                    with gr.Group(visible=False) as page:
                        catalogs_page()
                    admin_groups.append(page)
                    with gr.Group(visible=False) as page:
                        transactions_page()
                    admin_groups.append(page)
                    with gr.Group(visible=False) as page:
                        reports_page()
                    admin_groups.append(page)
                    with gr.Group(visible=False) as page:
                        users_page()
                    admin_groups.append(page)
                    with gr.Group(visible=False) as page:
                        audit_page()
                    admin_groups.append(page)
                    with gr.Group(visible=False) as page:
                        design_system_page()
                    admin_groups.append(page)
                    with gr.Group(visible=False) as page:
                        settings_page("Administrador")
                    admin_groups.append(page)

        with gr.Group(visible=False, elem_classes=["app-view"]) as worker_view:
            with gr.Row(elem_classes=["app-layout"]):
                with gr.Column(scale=1, min_width=230, elem_classes=["sidebar"]):
                    worker_nav, worker_logout = sidebar(
                        "Trabajador", "Diego Santos", "DS", WORKER_PAGES
                    )
                with gr.Column(scale=5, elem_classes=["main-content"]):
                    worker_groups = []
                    with gr.Group(visible=True) as page:
                        worker_overview()
                    worker_groups.append(page)
                    with gr.Group(visible=False) as page:
                        movement_page("Entrada")
                    worker_groups.append(page)
                    with gr.Group(visible=False) as page:
                        movement_page("Salida")
                    worker_groups.append(page)
                    with gr.Group(visible=False) as page:
                        movement_page("Transferencia")
                    worker_groups.append(page)
                    with gr.Group(visible=False) as page:
                        inventory_page("Trabajador")
                    worker_groups.append(page)
                    with gr.Group(visible=False) as page:
                        incidents_page()
                    worker_groups.append(page)
                    with gr.Group(visible=False) as page:
                        settings_page("Trabajador")
                    worker_groups.append(page)

        with gr.Group(visible=False, elem_classes=["app-view"]) as client_view:
            with gr.Row(elem_classes=["app-layout"]):
                with gr.Column(scale=1, min_width=230, elem_classes=["sidebar"]):
                    client_nav, client_logout = sidebar(
                        "Cliente", "Sofía Moreno", "SM", CLIENT_PAGES
                    )
                with gr.Column(scale=5, elem_classes=["main-content"]):
                    client_groups = []
                    with gr.Group(visible=True) as page:
                        client_overview()
                    client_groups.append(page)
                    with gr.Group(visible=False) as page:
                        inventory_page("Cliente")
                    client_groups.append(page)
                    with gr.Group(visible=False) as page:
                        requests_page()
                    client_groups.append(page)
                    with gr.Group(visible=False) as page:
                        requests_page()
                    client_groups.append(page)
                    with gr.Group(visible=False) as page:
                        profile_page()
                    client_groups.append(page)
                    with gr.Group(visible=False) as page:
                        settings_page("Cliente")
                    client_groups.append(page)

        login_outputs = [
            login_view,
            admin_view,
            worker_view,
            client_view,
            login_error,
        ]
        login_button.click(login, inputs=[email, password], outputs=login_outputs)
        password.submit(login, inputs=[email, password], outputs=login_outputs)

        admin_nav.change(
            lambda selected: page_visibility(selected, ADMIN_PAGES),
            inputs=[admin_nav],
            outputs=admin_groups,
        )
        worker_nav.change(
            lambda selected: page_visibility(selected, WORKER_PAGES),
            inputs=[worker_nav],
            outputs=worker_groups,
        )
        client_nav.change(
            lambda selected: page_visibility(selected, CLIENT_PAGES),
            inputs=[client_nav],
            outputs=client_groups,
        )

        for button in (admin_logout, worker_logout, client_logout):
            button.click(logout, outputs=login_outputs)
    return app
