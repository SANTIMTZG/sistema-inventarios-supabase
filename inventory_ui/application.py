"""Composición y cableado de la aplicación Gradio."""

from pathlib import Path

import gradio as gr

from .auth import login, logout
from .components import inventory_page, movement_page, page_visibility, settings_page
from .config import ADMIN_PAGES, CLIENT_PAGES, WORKER_PAGES
from .navigation import (
    breadcrumb,
    collapse_sidebar,
    collapsed_rail,
    expand_sidebar,
    logout_confirmation,
    mobile_navigation,
    quick_access_page,
    sidebar,
    toolbar,
)
from .views.admin import admin_overview, audit_page, catalogs_page, reports_page, transactions_page, users_page
from .views.client import client_overview, profile_page, requests_page
from .views.design_system import design_system_page
from .views.worker import incidents_page, worker_overview

BASE_DIR = Path(__file__).resolve().parent.parent
STYLE_SOURCE = (BASE_DIR / "static" / "styles.css").read_text(encoding="utf-8")
FONT_IMPORT, STYLE_BODY = STYLE_SOURCE.split("\n", 1)
TOKENS = (BASE_DIR / "static" / "tokens.css").read_text(encoding="utf-8")
CSS = f"{FONT_IMPORT}\n{TOKENS}\n{STYLE_BODY}"


def logout_and_hide_confirmation():
    return (*logout(), gr.update(visible=False))


def navigation_updates(selected: str | None, role: str, pages: list[str]):
    page = selected or pages[0]
    return (
        gr.update(value=page),
        gr.update(value=page),
        *page_visibility(page, pages),
        breadcrumb(role, page),
    )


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
                with gr.Column(
                    scale=1, min_width=230, elem_classes=["sidebar"]
                ) as admin_sidebar:
                    admin_side = sidebar(
                        "Administrador", "Lucía Herrera", "LH", ADMIN_PAGES
                    )
                with gr.Column(
                    scale=0,
                    min_width=58,
                    visible=False,
                    elem_classes=["collapsed-rail"],
                ) as admin_rail:
                    admin_expand = collapsed_rail("LH")
                with gr.Column(scale=5, elem_classes=["main-content"]):
                    admin_toolbar = toolbar(
                        "Administrador",
                        "Lucía Herrera",
                        "LH",
                        ADMIN_PAGES[0],
                        [
                            "Nuevo movimiento",
                            "Buscar producto",
                            "Generar reporte",
                            "Crear usuario",
                        ],
                    )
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
                    admin_mobile = mobile_navigation(ADMIN_PAGES)

        with gr.Group(visible=False, elem_classes=["app-view"]) as worker_view:
            with gr.Row(elem_classes=["app-layout"]):
                with gr.Column(
                    scale=1, min_width=230, elem_classes=["sidebar"]
                ) as worker_sidebar:
                    worker_side = sidebar(
                        "Trabajador", "Diego Santos", "DS", WORKER_PAGES
                    )
                with gr.Column(
                    scale=0,
                    min_width=58,
                    visible=False,
                    elem_classes=["collapsed-rail"],
                ) as worker_rail:
                    worker_expand = collapsed_rail("DS")
                with gr.Column(scale=5, elem_classes=["main-content"]):
                    worker_toolbar = toolbar(
                        "Trabajador",
                        "Diego Santos",
                        "DS",
                        WORKER_PAGES[0],
                        [
                            "Registrar entrada",
                            "Registrar salida",
                            "Nueva transferencia",
                            "Reportar incidencia",
                        ],
                    )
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
                    worker_mobile = mobile_navigation(WORKER_PAGES)

        with gr.Group(visible=False, elem_classes=["app-view"]) as client_view:
            with gr.Row(elem_classes=["app-layout"]):
                with gr.Column(
                    scale=1, min_width=230, elem_classes=["sidebar"]
                ) as client_sidebar:
                    client_side = sidebar(
                        "Cliente", "Sofía Moreno", "SM", CLIENT_PAGES
                    )
                with gr.Column(
                    scale=0,
                    min_width=58,
                    visible=False,
                    elem_classes=["collapsed-rail"],
                ) as client_rail:
                    client_expand = collapsed_rail("SM")
                with gr.Column(scale=5, elem_classes=["main-content"]):
                    client_toolbar = toolbar(
                        "Cliente",
                        "Sofía Moreno",
                        "SM",
                        CLIENT_PAGES[0],
                        [
                            "Nueva solicitud",
                            "Buscar producto",
                            "Ver historial",
                            "Editar perfil",
                        ],
                    )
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
                    client_mobile = mobile_navigation(CLIENT_PAGES)

        logout_modal, logout_cancel, logout_confirm = logout_confirmation()

        login_outputs = [
            login_view,
            admin_view,
            worker_view,
            client_view,
            login_error,
        ]
        login_button.click(login, inputs=[email, password], outputs=login_outputs)
        password.submit(login, inputs=[email, password], outputs=login_outputs)

        admin_side.navigation.input(
            lambda selected: (
                *page_visibility(selected, ADMIN_PAGES),
                breadcrumb("Administrador", selected),
                gr.update(value=selected),
            ),
            inputs=[admin_side.navigation],
            outputs=[
                *admin_groups,
                admin_toolbar.breadcrumb,
                admin_mobile,
            ],
        )
        admin_mobile.input(
            lambda selected: (
                *page_visibility(selected, ADMIN_PAGES),
                breadcrumb("Administrador", selected),
                gr.update(value=selected),
            ),
            inputs=[admin_mobile],
            outputs=[
                *admin_groups,
                admin_toolbar.breadcrumb,
                admin_side.navigation,
            ],
        )
        worker_side.navigation.input(
            lambda selected: (
                *page_visibility(selected, WORKER_PAGES),
                breadcrumb("Trabajador", selected),
                gr.update(value=selected),
            ),
            inputs=[worker_side.navigation],
            outputs=[
                *worker_groups,
                worker_toolbar.breadcrumb,
                worker_mobile,
            ],
        )
        worker_mobile.input(
            lambda selected: (
                *page_visibility(selected, WORKER_PAGES),
                breadcrumb("Trabajador", selected),
                gr.update(value=selected),
            ),
            inputs=[worker_mobile],
            outputs=[
                *worker_groups,
                worker_toolbar.breadcrumb,
                worker_side.navigation,
            ],
        )
        client_side.navigation.input(
            lambda selected: (
                *page_visibility(selected, CLIENT_PAGES),
                breadcrumb("Cliente", selected),
                gr.update(value=selected),
            ),
            inputs=[client_side.navigation],
            outputs=[
                *client_groups,
                client_toolbar.breadcrumb,
                client_mobile,
            ],
        )
        client_mobile.input(
            lambda selected: (
                *page_visibility(selected, CLIENT_PAGES),
                breadcrumb("Cliente", selected),
                gr.update(value=selected),
            ),
            inputs=[client_mobile],
            outputs=[
                *client_groups,
                client_toolbar.breadcrumb,
                client_side.navigation,
            ],
        )

        for role, toolbar_parts, side_parts, mobile, groups, pages in (
            (
                "Administrador",
                admin_toolbar,
                admin_side,
                admin_mobile,
                admin_groups,
                ADMIN_PAGES,
            ),
            (
                "Trabajador",
                worker_toolbar,
                worker_side,
                worker_mobile,
                worker_groups,
                WORKER_PAGES,
            ),
            (
                "Cliente",
                client_toolbar,
                client_side,
                client_mobile,
                client_groups,
                CLIENT_PAGES,
            ),
        ):
            toolbar_parts.quick_access.change(
                lambda value, current_role=role, current_pages=pages: navigation_updates(
                    quick_access_page(value, current_role),
                    current_role,
                    current_pages,
                ),
                inputs=[toolbar_parts.quick_access],
                outputs=[
                    side_parts.navigation,
                    mobile,
                    *groups,
                    toolbar_parts.breadcrumb,
                ],
            )
            toolbar_parts.user_settings.click(
                lambda current_role=role, current_pages=pages: navigation_updates(
                    "Configuración", current_role, current_pages
                ),
                outputs=[
                    side_parts.navigation,
                    mobile,
                    *groups,
                    toolbar_parts.breadcrumb,
                ],
            )

        for collapse, expand, sidebar_column, rail_column in (
            (admin_side.collapse, admin_expand, admin_sidebar, admin_rail),
            (worker_side.collapse, worker_expand, worker_sidebar, worker_rail),
            (client_side.collapse, client_expand, client_sidebar, client_rail),
        ):
            collapse.click(
                collapse_sidebar, outputs=[sidebar_column, rail_column]
            )
            expand.click(expand_sidebar, outputs=[sidebar_column, rail_column])

        logout_triggers = (
            admin_side.logout,
            worker_side.logout,
            client_side.logout,
            admin_toolbar.user_logout,
            worker_toolbar.user_logout,
            client_toolbar.user_logout,
        )
        for button in logout_triggers:
            button.click(
                lambda: gr.update(visible=True), outputs=[logout_modal]
            )
        logout_cancel.click(
            lambda: gr.update(visible=False), outputs=[logout_modal]
        )
        logout_confirm.click(
            logout_and_hide_confirmation,
            outputs=[*login_outputs, logout_modal],
        )
    return app
