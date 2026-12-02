"""Navegación global reutilizable para los shells por rol."""

from dataclasses import dataclass
from html import escape

import gradio as gr

from .controls import dashboard_dropdown

from .design_system import IconName, icon, status_badge


SIDEBAR_UTILITY_PAGES = {"Ayuda", "Sistema UI"}


@dataclass
class SidebarParts:
    navigation: gr.Radio
    logout: gr.Button
    collapse: gr.Button
    search: gr.Textbox
    search_results: gr.HTML


@dataclass
class ToolbarParts:
    breadcrumb: gr.HTML
    quick_access: gr.Dropdown
    notification_button: gr.Button
    notification_panel: gr.Group
    notification_state: gr.State
    notification_close: gr.Button
    user_button: gr.Button
    user_menu: gr.Group
    user_menu_state: gr.State
    user_menu_close: gr.Button
    user_settings: gr.Button
    user_logout: gr.Button


def global_search_results(query: str):
    """Render deterministic frontend search suggestions."""
    value = (query or "").strip()
    if len(value) < 2:
        return gr.update(value="", visible=False)
    safe_query = escape(value)
    product_icon = icon(IconName.BOX, 15)
    movement_icon = icon(IconName.MOVEMENT, 15)
    user_icon = icon(IconName.USERS, 15)
    return gr.update(
        visible=True,
        value=f"""
        <div class="global-search-panel">
          <header><span>RESULTADOS PARA</span><strong>{safe_query}</strong></header>
          <button>{product_icon}<div><b>Taladro modelo X2</b><span>Producto · FER-2048</span></div></button>
          <button>{movement_icon}<div><b>Movimiento OC-10928</b><span>Entrada · Almacén Central</span></div></button>
          <button>{user_icon}<div><b>Diego Santos</b><span>Trabajador · Central</span></div></button>
          <footer>Ver todos los resultados</footer>
        </div>
        """,
    )


def breadcrumb(role: str, page: str) -> str:
    home = {
        "Administrador": "Resumen",
        "Trabajador": "Mi jornada",
        "Cliente": "Mi resumen",
    }[role]
    if page == home:
        return f'<nav class="breadcrumbs"><b>{role}</b><span>{page}</span></nav>'
    return (
        f'<nav class="breadcrumbs"><b>{role}</b><i>/</i><span>{home}</span>'
        f'<i>/</i><strong>{escape(page)}</strong></nav>'
    )


def toggle_panel(opened: bool):
    next_value = not opened
    return next_value, gr.update(visible=next_value)


def close_panel():
    return False, gr.update(visible=False)


def collapse_sidebar():
    return gr.update(visible=False), gr.update(visible=True)


def expand_sidebar():
    return gr.update(visible=True), gr.update(visible=False)


def quick_access_page(value: str, role: str) -> str | None:
    mappings = {
        "Administrador": {
            "Nuevo movimiento": "Movimientos",
            "Buscar producto": "Inventario",
            "Generar reporte": "Reportes",
            "Crear usuario": "Usuarios",
        },
        "Trabajador": {
            "Registrar entrada": "Entradas",
            "Registrar salida": "Salidas",
            "Nueva transferencia": "Transferencias",
            "Reportar incidencia": "Incidencias",
        },
        "Cliente": {
            "Nueva solicitud": "Solicitudes",
            "Buscar producto": "Productos",
            "Ver historial": "Historial",
            "Editar perfil": "Mi perfil",
        },
    }
    if not value:
        return None
    return mappings[role].get(value)


def sidebar(role: str, name: str, initials: str, choices: list[str]) -> SidebarParts:
    primary_choices = [
        choice for choice in choices if choice not in SIDEBAR_UTILITY_PAGES
    ]
    navigation_classes = ["side-navigation"]
    if role == "Administrador":
        navigation_classes.append("side-navigation--admin")
    with gr.Row(elem_classes=["sidebar-heading"]):
        gr.HTML(
            f"""
            <div class="brand"><div class="brand-mark">A</div>
            <div><strong>Almacén</strong><span>Control de inventario</span></div></div>
            """
        )
        collapse = gr.Button("‹", elem_classes=["sidebar-collapse"])
    search = gr.Textbox(
        placeholder="Buscar en el sistema",
        show_label=False,
        elem_classes=["global-search"],
    )
    search_results = gr.HTML(visible=False, elem_classes=["search-results-host"])
    with gr.Group(elem_classes=["sidebar-nav-scroll"]):
        gr.HTML('<span class="nav-title">MENÚ PRINCIPAL</span>')
        navigation = gr.Radio(
            primary_choices,
            value=primary_choices[0],
            show_label=False,
            elem_classes=navigation_classes,
        )
    with gr.Group(elem_classes=["sidebar-account"]):
        gr.HTML(
            f"""
            <div class="user-card"><div class="avatar">{initials}</div>
            <div><strong>{escape(name)}</strong><span>{role}</span></div><i></i></div>
            """
        )
        logout = gr.Button("Cerrar sesión", elem_classes=["logout-button"])
    search.input(global_search_results, inputs=[search], outputs=[search_results])
    return SidebarParts(navigation, logout, collapse, search, search_results)


def collapsed_rail(initials: str):
    gr.HTML(f'<div class="rail-brand">A</div><div class="rail-avatar">{initials}</div>')
    return gr.Button("›", elem_classes=["sidebar-expand"])


def toolbar(
    role: str,
    name: str,
    initials: str,
    home: str,
    quick_choices: list[str],
) -> ToolbarParts:
    with gr.Row(elem_classes=["global-toolbar"]):
        breadcrumb_component = gr.HTML(breadcrumb(role, home))
        with gr.Row(elem_classes=["global-toolbar-actions"]):
            quick_access = dashboard_dropdown(
                quick_choices,
                label="Accesos rápidos",
                elem_classes=["quick-access"],
            )
            notification_button = gr.Button(
                "3", elem_classes=["toolbar-icon-button", "notification-trigger"]
            )
            user_button = gr.Button(
                f"{initials}  {name}", elem_classes=["user-menu-trigger"]
            )
    notification_state = gr.State(False)
    with gr.Group(visible=False, elem_classes=["floating-panel"]) as notification_panel:
        with gr.Row(elem_classes=["floating-panel-title"]):
            gr.HTML("<div><strong>Notificaciones</strong><span>3 nuevas</span></div>")
            notification_close = gr.Button("×", elem_classes=["panel-close"])
        gr.HTML(
            f"""
            <div class="notification-list">
              <article><i class="warning"></i><div><b>Stock crítico</b><span>Taladro modelo X2 llegó a 4 unidades.</span><small>Hace 8 minutos</small></div></article>
              <article><i class="success"></i><div><b>Entrada completada</b><span>La compra OC-10928 fue registrada.</span><small>Hace 24 minutos</small></div></article>
              <article><i class="info"></i><div><b>Transferencia recibida</b><span>El almacén Sur recibió 36 unidades.</span><small>Hace 41 minutos</small></div></article>
            </div>
            <div class="notification-footer">{status_badge("Sistema saludable", "success")}<button>Marcar como leídas</button></div>
            """
        )
    user_menu_state = gr.State(False)
    with gr.Group(visible=False, elem_classes=["floating-panel", "user-menu-panel"]) as user_menu:
        with gr.Row(elem_classes=["floating-panel-title"]):
            gr.HTML(
                f"<div><strong>{escape(name)}</strong><span>{role}</span></div>"
            )
            user_menu_close = gr.Button("×", elem_classes=["panel-close"])
        user_settings = gr.Button(
            "Configuración", elem_classes=["menu-action-button"]
        )
        user_logout = gr.Button(
            "Cerrar sesión", elem_classes=["menu-action-button", "danger"]
        )
    notification_button.click(
        toggle_panel,
        inputs=[notification_state],
        outputs=[notification_state, notification_panel],
    )
    notification_close.click(
        close_panel, outputs=[notification_state, notification_panel]
    )
    user_button.click(
        toggle_panel,
        inputs=[user_menu_state],
        outputs=[user_menu_state, user_menu],
    )
    user_menu_close.click(close_panel, outputs=[user_menu_state, user_menu])
    return ToolbarParts(
        breadcrumb_component,
        quick_access,
        notification_button,
        notification_panel,
        notification_state,
        notification_close,
        user_button,
        user_menu,
        user_menu_state,
        user_menu_close,
        user_settings,
        user_logout,
    )


def mobile_navigation(choices: list[str]):
    return gr.Radio(
        choices,
        value=choices[0],
        show_label=False,
        elem_classes=["mobile-navigation"],
    )


def logout_confirmation():
    with gr.Group(visible=False, elem_classes=["modal-backdrop"]) as modal:
        with gr.Column(elem_classes=["confirmation-dialog"]):
            gr.HTML(
                f"""
                <div class="confirmation-icon">{icon(IconName.WARNING, 22)}</div>
                <h2>¿Cerrar sesión?</h2>
                <p>La sesión actual finalizará y volverás a la pantalla de acceso.</p>
                """
            )
            with gr.Row(elem_classes=["confirmation-actions"]):
                cancel = gr.Button("Cancelar")
                confirm = gr.Button("Cerrar sesión", variant="stop")
    return modal, cancel, confirm
