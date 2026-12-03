"""Composición y cableado de la aplicación Gradio."""

from pathlib import Path

import gradio as gr

from .auth import login, logout
from .components import inventory_page, movement_page, page_visibility, settings_page
from .config import (
    ADMIN_PAGES,
    ADMIN_ROUTES,
    CLIENT_PAGES,
    CLIENT_ROUTES,
    WORKER_PAGES,
    WORKER_ROUTES,
)
from .feedback import screen_state_host
from .help import help_center_page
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
from .views.details import (
    incident_detail_page,
    movement_detail_page,
    product_detail_page,
    product_edit_page,
    request_detail_page,
    user_detail_page,
)
from .views.worker import incidents_page, worker_overview

BASE_DIR = Path(__file__).resolve().parent.parent
STYLE_SOURCE = (BASE_DIR / "static" / "styles.css").read_text(encoding="utf-8")
FONT_IMPORT, STYLE_BODY = STYLE_SOURCE.split("\n", 1)
TOKENS = (BASE_DIR / "static" / "tokens.css").read_text(encoding="utf-8")
DESIGN_SYSTEM_CSS = f"{FONT_IMPORT}\n{TOKENS}\n{STYLE_BODY}"
DESIGN_SYSTEM_THEME = gr.themes.Base(
    primary_hue="blue",
    neutral_hue="slate",
)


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


def deep_navigation_updates(
    route: str, parent: str, role: str, routes: list[str]
):
    return (
        gr.update(value=parent),
        gr.update(value=parent),
        *page_visibility(route, routes),
        breadcrumb(role, route),
    )


def build_app(
    *,
    css: str = DESIGN_SYSTEM_CSS,
    theme=DESIGN_SYSTEM_THEME,
) -> gr.Blocks:
    with gr.Blocks(
        title="Almacén · Sistema de inventarios",
        css=css,
        theme=theme,
    ) as app:
        current_user_id = gr.State(None)
        with gr.Group(visible=True, elem_classes=["login-screen"]) as login_view:
            gr.HTML(
                '<a class="skip-link" href="#login-main">Saltar al formulario de acceso</a>'
            )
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
                        '<span id="login-main" tabindex="-1" class="sr-only">Formulario de acceso</span>'
                    )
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
            gr.HTML(
                '<a class="skip-link" href="#admin-main">Saltar al contenido principal</a>'
            )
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
                    gr.HTML(
                        '<span id="admin-main" tabindex="-1" class="sr-only">Contenido principal de administración</span>'
                    )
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
                    admin_state_host = screen_state_host()
                    admin_groups = []
                    with gr.Group(visible=True) as page:
                        admin_overview()
                    admin_groups.append(page)
                    with gr.Group(visible=False) as page:
                        admin_product_open = inventory_page(
                            "Administrador", current_user_id
                        )
                    admin_groups.append(page)
                    with gr.Group(visible=False) as page:
                        admin_movement_open = movement_page()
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
                        admin_user_open = users_page()
                    admin_groups.append(page)
                    with gr.Group(visible=False) as page:
                        audit_page()
                    admin_groups.append(page)
                    with gr.Group(visible=False) as page:
                        design_system_page()
                    admin_groups.append(page)
                    with gr.Group(visible=False) as page:
                        help_center_page("Administrador")
                    admin_groups.append(page)
                    with gr.Group(visible=False) as page:
                        settings_page("Administrador")
                    admin_groups.append(page)
                    with gr.Group(visible=False) as page:
                        admin_product_actions = product_detail_page(
                            "Administrador"
                        )
                    admin_groups.append(page)
                    with gr.Group(visible=False) as page:
                        admin_product_edit_actions = product_edit_page()
                    admin_groups.append(page)
                    with gr.Group(visible=False) as page:
                        admin_movement_actions = movement_detail_page(
                            "Administrador"
                        )
                    admin_groups.append(page)
                    with gr.Group(visible=False) as page:
                        admin_user_actions = user_detail_page()
                    admin_groups.append(page)
                    admin_mobile = mobile_navigation(ADMIN_PAGES)

        with gr.Group(visible=False, elem_classes=["app-view"]) as worker_view:
            gr.HTML(
                '<a class="skip-link" href="#worker-main">Saltar al contenido principal</a>'
            )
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
                    gr.HTML(
                        '<span id="worker-main" tabindex="-1" class="sr-only">Contenido principal de operación</span>'
                    )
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
                    worker_state_host = screen_state_host()
                    worker_groups = []
                    with gr.Group(visible=True) as page:
                        worker_overview()
                    worker_groups.append(page)
                    with gr.Group(visible=False) as page:
                        worker_entry_open = movement_page("Entrada")
                    worker_groups.append(page)
                    with gr.Group(visible=False) as page:
                        worker_exit_open = movement_page("Salida")
                    worker_groups.append(page)
                    with gr.Group(visible=False) as page:
                        worker_transfer_open = movement_page("Transferencia")
                    worker_groups.append(page)
                    with gr.Group(visible=False) as page:
                        worker_product_open = inventory_page("Trabajador")
                    worker_groups.append(page)
                    with gr.Group(visible=False) as page:
                        worker_incident_open = incidents_page()
                    worker_groups.append(page)
                    with gr.Group(visible=False) as page:
                        help_center_page("Trabajador")
                    worker_groups.append(page)
                    with gr.Group(visible=False) as page:
                        settings_page("Trabajador")
                    worker_groups.append(page)
                    with gr.Group(visible=False) as page:
                        worker_product_actions = product_detail_page(
                            "Trabajador"
                        )
                    worker_groups.append(page)
                    with gr.Group(visible=False) as page:
                        worker_movement_actions = movement_detail_page(
                            "Trabajador"
                        )
                    worker_groups.append(page)
                    with gr.Group(visible=False) as page:
                        worker_incident_actions = incident_detail_page()
                    worker_groups.append(page)
                    worker_mobile = mobile_navigation(WORKER_PAGES)

        with gr.Group(visible=False, elem_classes=["app-view"]) as client_view:
            gr.HTML(
                '<a class="skip-link" href="#client-main">Saltar al contenido principal</a>'
            )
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
                    gr.HTML(
                        '<span id="client-main" tabindex="-1" class="sr-only">Contenido principal del portal</span>'
                    )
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
                    client_state_host = screen_state_host()
                    client_groups = []
                    with gr.Group(visible=True) as page:
                        client_overview()
                    client_groups.append(page)
                    with gr.Group(visible=False) as page:
                        client_product_open = inventory_page("Cliente")
                    client_groups.append(page)
                    with gr.Group(visible=False) as page:
                        client_request_open = requests_page()
                    client_groups.append(page)
                    with gr.Group(visible=False) as page:
                        client_history_open = requests_page()
                    client_groups.append(page)
                    with gr.Group(visible=False) as page:
                        profile_page()
                    client_groups.append(page)
                    with gr.Group(visible=False) as page:
                        help_center_page("Cliente")
                    client_groups.append(page)
                    with gr.Group(visible=False) as page:
                        settings_page("Cliente")
                    client_groups.append(page)
                    with gr.Group(visible=False) as page:
                        client_product_actions = product_detail_page("Cliente")
                    client_groups.append(page)
                    with gr.Group(visible=False) as page:
                        client_request_actions = request_detail_page()
                    client_groups.append(page)
                    client_mobile = mobile_navigation(CLIENT_PAGES)

        logout_modal, logout_cancel, logout_confirm = logout_confirmation()

        login_outputs = [
            login_view,
            admin_view,
            worker_view,
            client_view,
            login_error,
            current_user_id,
        ]
        login_button.click(login, inputs=[email, password], outputs=login_outputs)
        password.submit(login, inputs=[email, password], outputs=login_outputs)

        admin_side.navigation.input(
            lambda selected: (
                *page_visibility(selected, ADMIN_ROUTES),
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
                *page_visibility(selected, ADMIN_ROUTES),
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
                *page_visibility(selected, WORKER_ROUTES),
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
                *page_visibility(selected, WORKER_ROUTES),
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
                *page_visibility(selected, CLIENT_ROUTES),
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
                *page_visibility(selected, CLIENT_ROUTES),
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

        admin_detail_outputs = [
            admin_side.navigation,
            admin_mobile,
            *admin_groups,
            admin_toolbar.breadcrumb,
        ]
        admin_product_open.click(
            lambda: deep_navigation_updates(
                "Detalle producto", "Inventario", "Administrador", ADMIN_ROUTES
            ),
            outputs=admin_detail_outputs,
        )
        admin_product_actions.back.click(
            lambda: navigation_updates(
                "Inventario", "Administrador", ADMIN_ROUTES
            ),
            outputs=admin_detail_outputs,
        )
        admin_product_actions.primary.click(
            lambda: deep_navigation_updates(
                "Editar producto", "Inventario", "Administrador", ADMIN_ROUTES
            ),
            outputs=admin_detail_outputs,
        )
        admin_product_edit_actions.back.click(
            lambda: deep_navigation_updates(
                "Detalle producto", "Inventario", "Administrador", ADMIN_ROUTES
            ),
            outputs=admin_detail_outputs,
        )
        admin_movement_open.click(
            lambda: deep_navigation_updates(
                "Detalle movimiento",
                "Movimientos",
                "Administrador",
                ADMIN_ROUTES,
            ),
            outputs=admin_detail_outputs,
        )
        admin_movement_actions.back.click(
            lambda: navigation_updates(
                "Movimientos", "Administrador", ADMIN_ROUTES
            ),
            outputs=admin_detail_outputs,
        )
        admin_user_open.click(
            lambda: deep_navigation_updates(
                "Detalle usuario", "Usuarios", "Administrador", ADMIN_ROUTES
            ),
            outputs=admin_detail_outputs,
        )
        admin_user_actions.back.click(
            lambda: navigation_updates(
                "Usuarios", "Administrador", ADMIN_ROUTES
            ),
            outputs=admin_detail_outputs,
        )

        worker_detail_outputs = [
            worker_side.navigation,
            worker_mobile,
            *worker_groups,
            worker_toolbar.breadcrumb,
        ]
        worker_movement_parent = gr.State("Entradas")
        worker_product_open.click(
            lambda: deep_navigation_updates(
                "Detalle producto", "Existencias", "Trabajador", WORKER_ROUTES
            ),
            outputs=worker_detail_outputs,
        )
        worker_product_actions.back.click(
            lambda: navigation_updates(
                "Existencias", "Trabajador", WORKER_ROUTES
            ),
            outputs=worker_detail_outputs,
        )
        for movement_trigger, parent in (
            (worker_entry_open, "Entradas"),
            (worker_exit_open, "Salidas"),
            (worker_transfer_open, "Transferencias"),
        ):
            movement_trigger.click(
                lambda current_parent=parent: (
                    *deep_navigation_updates(
                        "Detalle movimiento",
                        current_parent,
                        "Trabajador",
                        WORKER_ROUTES,
                    ),
                    current_parent,
                ),
                outputs=[*worker_detail_outputs, worker_movement_parent],
            )
        worker_movement_actions.back.click(
            lambda parent: navigation_updates(
                parent, "Trabajador", WORKER_ROUTES
            ),
            inputs=[worker_movement_parent],
            outputs=worker_detail_outputs,
        )
        worker_incident_open.click(
            lambda: deep_navigation_updates(
                "Detalle incidencia",
                "Incidencias",
                "Trabajador",
                WORKER_ROUTES,
            ),
            outputs=worker_detail_outputs,
        )
        worker_incident_actions.back.click(
            lambda: navigation_updates(
                "Incidencias", "Trabajador", WORKER_ROUTES
            ),
            outputs=worker_detail_outputs,
        )

        client_detail_outputs = [
            client_side.navigation,
            client_mobile,
            *client_groups,
            client_toolbar.breadcrumb,
        ]
        client_product_open.click(
            lambda: deep_navigation_updates(
                "Detalle producto", "Productos", "Cliente", CLIENT_ROUTES
            ),
            outputs=client_detail_outputs,
        )
        client_product_actions.back.click(
            lambda: navigation_updates("Productos", "Cliente", CLIENT_ROUTES),
            outputs=client_detail_outputs,
        )
        for request_trigger in (client_request_open, client_history_open):
            request_trigger.click(
                lambda: deep_navigation_updates(
                    "Detalle solicitud",
                    "Solicitudes",
                    "Cliente",
                    CLIENT_ROUTES,
                ),
                outputs=client_detail_outputs,
            )
        client_request_actions.back.click(
            lambda: navigation_updates(
                "Solicitudes", "Cliente", CLIENT_ROUTES
            ),
            outputs=client_detail_outputs,
        )

        for role, toolbar_parts, side_parts, mobile, groups, pages, routes in (
            (
                "Administrador",
                admin_toolbar,
                admin_side,
                admin_mobile,
                admin_groups,
                ADMIN_PAGES,
                ADMIN_ROUTES,
            ),
            (
                "Trabajador",
                worker_toolbar,
                worker_side,
                worker_mobile,
                worker_groups,
                WORKER_PAGES,
                WORKER_ROUTES,
            ),
            (
                "Cliente",
                client_toolbar,
                client_side,
                client_mobile,
                client_groups,
                CLIENT_PAGES,
                CLIENT_ROUTES,
            ),
        ):
            toolbar_parts.quick_access.change(
                lambda value, current_role=role, current_routes=routes: navigation_updates(
                    quick_access_page(value, current_role),
                    current_role,
                    current_routes,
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
                lambda current_role=role, current_routes=routes: navigation_updates(
                    "Configuración", current_role, current_routes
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
