from __future__ import annotations

import os
from pathlib import Path

import gradio as gr


BASE_DIR = Path(__file__).parent
CSS = (BASE_DIR / "static" / "styles.css").read_text(encoding="utf-8")

DEMO_USERS = {
    "admin@almacen.com": ("Admin123!", "Administrador"),
    "operador@almacen.com": ("Operador123!", "Trabajador"),
    "cliente@almacen.com": ("Cliente123!", "Cliente"),
}

PRODUCTS = [
    ["FER-2048", "Taladro modelo X2", "Herramientas", "Central", 4, "$2,480", "Crítico"],
    ["SEG-1140", "Guantes de carnaza", "Seguridad", "Norte", 12, "$185", "Bajo"],
    ["PIN-0093", "Pintura blanca 19 L", "Materiales", "Sur", 7, "$1,240", "Bajo"],
    ["ELE-0328", "Cable THW calibre 12", "Eléctrico", "Central", 184, "$22", "Disponible"],
    ["HER-1082", "Juego de llaves 12 pzas.", "Herramientas", "Norte", 68, "$890", "Disponible"],
    ["SEG-0451", "Casco industrial blanco", "Seguridad", "Sur", 92, "$340", "Disponible"],
]

MOVEMENTS = [
    ["ENTRADA", "OC-10928", "Compra a proveedor", "Central", "+240", "Lucía Herrera", "12 nov · 10:42"],
    ["SALIDA", "SAL-03841", "Salida a producción", "Norte", "-84", "Diego Santos", "12 nov · 10:18"],
    ["TRANSFERENCIA", "TR-00219", "Central → Sur", "Sur", "+36", "Carlos Méndez", "12 nov · 09:56"],
    ["AJUSTE", "AJ-00842", "Conteo físico", "Central", "-12", "Diego Santos", "12 nov · 08:32"],
]

USERS = [
    ["Lucía Herrera", "admin@almacen.com", "Administrador", "Todos", "Activo", "Hoy, 10:42"],
    ["Diego Santos", "operador@almacen.com", "Trabajador", "Central", "Activo", "Hoy, 10:18"],
    ["Ana Torres", "ana@almacen.com", "Trabajador", "Norte", "Activo", "11 nov, 16:20"],
    ["Sofía Moreno", "cliente@almacen.com", "Cliente", "Externo", "Activo", "Hoy, 10:32"],
]

REQUESTS = [
    ["#P-1092", "12 nov 2025", "12 artículos", "Central", "En preparación", "72%"],
    ["#P-1084", "8 nov 2025", "8 artículos", "Central", "Entregado", "100%"],
    ["#P-1069", "28 oct 2025", "5 artículos", "Norte", "Entregado", "100%"],
]


def login(email: str, password: str):
    account = DEMO_USERS.get((email or "").strip().lower())
    if not account or account[0] != (password or ""):
        return (
            gr.update(visible=True),
            gr.update(visible=False),
            gr.update(visible=False),
            gr.update(visible=False),
            "Correo o contraseña incorrectos.",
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


def page_visibility(selected: str, names: list[str]):
    return tuple(gr.update(visible=selected == name) for name in names)


def frontend_confirmation(label: str) -> str:
    return f"**{label} guardado en la maqueta frontend.** La persistencia se conectará en la etapa de backend."


def filter_products(query: str, warehouse: str, status: str):
    query = (query or "").strip().lower()
    rows = [
        row
        for row in PRODUCTS
        if (not query or query in " ".join(map(str, row[:3])).lower())
        and (warehouse == "Todos" or row[3] == warehouse)
        and (status == "Todos" or row[6] == status)
    ]
    return rows


def brand() -> str:
    return """
    <div class="brand">
      <div class="brand-mark">A</div>
      <div><strong>Almacén</strong><span>Control de inventario</span></div>
    </div>
    """


def user_card(initials: str, name: str, role: str) -> str:
    return f"""
    <div class="user-card">
      <div class="avatar">{initials}</div>
      <div><strong>{name}</strong><span>{role}</span></div>
      <i></i>
    </div>
    """


def page_header(eyebrow: str, title: str, description: str, action: str = ""):
    button = f"<button>{action}</button>" if action else ""
    gr.HTML(
        f"""
        <div class="page-heading">
          <div><span>{eyebrow}</span><h1>{title}</h1><p>{description}</p></div>
          {button}
        </div>
        """
    )


def metrics(items: list[tuple[str, str, str, str]]):
    cards = "".join(
        f"""
        <article class="metric-card">
          <i class="tone-{index}"></i><span>{label}</span><strong>{value}</strong>
          <small><b>{trend}</b> {note}</small>
        </article>
        """
        for index, (label, value, trend, note) in enumerate(items)
    )
    gr.HTML(f'<div class="metrics-grid">{cards}</div>')


def chart_panel() -> str:
    return """
    <section class="panel chart-panel">
      <header><div><span>ACTIVIDAD DE INVENTARIO</span><h2>Movimientos mensuales</h2></div>
      <small><i></i> Entradas &nbsp;&nbsp; <i class="gray"></i> Salidas</small></header>
      <div class="chart-wrap">
        <svg viewBox="0 0 760 260" role="img" aria-label="Movimientos mensuales">
          <defs><linearGradient id="areaFill" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#2e6bdc" stop-opacity=".22"/>
          <stop offset="100%" stop-color="#2e6bdc" stop-opacity="0"/></linearGradient></defs>
          <g class="grid"><path d="M0 20H760M0 75H760M0 130H760M0 185H760M0 240H760"/></g>
          <path class="area" d="M0 195C60 190 105 170 155 176S250 112 320 132s120 5 165-35 115-20 155-4 73-50 120-39v186H0Z"/>
          <path class="line primary" d="M0 195C60 190 105 170 155 176S250 112 320 132s120 5 165-35 115-20 155-4 73-50 120-39"/>
          <path class="line secondary" d="M0 211c82-7 113-19 170-14s94-40 155-31 107-30 169-21 102-28 158-18 72-15 108-13"/>
        </svg>
        <div class="chart-months"><span>Ene</span><span>Mar</span><span>May</span><span>Jul</span><span>Sep</span><span>Nov</span></div>
      </div>
    </section>
    """


def warehouse_panel() -> str:
    return """
    <section class="panel warehouse-panel">
      <header><div><span>CAPACIDAD</span><h2>Almacenes</h2></div><a>Administrar</a></header>
      <div class="ring"><div><strong>68%</strong><span>ocupación global</span></div></div>
      <div class="warehouse"><div><b>Central</b><span>12,480 unidades</span></div><strong>78%</strong></div><i class="bar"><em style="width:78%"></em></i>
      <div class="warehouse"><div><b>Norte</b><span>7,220 unidades</span></div><strong>64%</strong></div><i class="bar green"><em style="width:64%"></em></i>
      <div class="warehouse"><div><b>Sur</b><span>4,980 unidades</span></div><strong>46%</strong></div><i class="bar amber"><em style="width:46%"></em></i>
    </section>
    """


def sidebar(role: str, name: str, initials: str, choices: list[str]):
    gr.HTML(brand())
    gr.Textbox(
        placeholder="Buscar en el sistema",
        show_label=False,
        elem_classes=["global-search"],
    )
    gr.HTML('<span class="nav-title">MENÚ PRINCIPAL</span>')
    navigation = gr.Radio(
        choices,
        value=choices[0],
        show_label=False,
        elem_classes=["side-navigation"],
    )
    gr.HTML(user_card(initials, name, role))
    logout_button = gr.Button("Cerrar sesión", elem_classes=["logout-button"])
    return navigation, logout_button


def inventory_page(role: str):
    title = "Inventario" if role == "Administrador" else "Consulta de existencias"
    if role == "Cliente":
        title = "Catálogo de productos"
    page_header(
        "GESTIÓN DE INVENTARIO" if role != "Cliente" else "CATÁLOGO DISPONIBLE",
        title,
        "Busca, filtra y consulta productos por almacén y estado.",
        "Nuevo producto" if role == "Administrador" else "",
    )
    with gr.Row(elem_classes=["filter-row"]):
        search = gr.Textbox(
            placeholder="Buscar por nombre, SKU o categoría",
            show_label=False,
            scale=3,
        )
        warehouse = gr.Dropdown(
            ["Todos", "Central", "Norte", "Sur"], value="Todos", label="Almacén"
        )
        status = gr.Dropdown(
            ["Todos", "Disponible", "Bajo", "Crítico"], value="Todos", label="Estado"
        )
    table = gr.Dataframe(
        value=PRODUCTS,
        headers=[
            "SKU",
            "Producto",
            "Categoría",
            "Almacén",
            "Existencia",
            "Costo",
            "Estado",
        ],
        interactive=False,
        elem_classes=["data-table"],
    )
    for component in (search, warehouse, status):
        component.change(
            filter_products,
            inputs=[search, warehouse, status],
            outputs=[table],
        )
    if role == "Administrador":
        with gr.Accordion("Registrar nuevo producto", open=False):
            with gr.Row():
                sku = gr.Textbox(label="SKU", placeholder="FER-2049")
                name = gr.Textbox(label="Nombre del producto", scale=2)
                category = gr.Dropdown(
                    ["Herramientas", "Seguridad", "Materiales", "Eléctrico"],
                    label="Categoría",
                )
            with gr.Row():
                unit = gr.Dropdown(["Pieza", "Caja", "Litro"], label="Unidad")
                cost = gr.Number(label="Costo unitario", minimum=0)
                minimum = gr.Number(label="Stock mínimo", minimum=0)
            save = gr.Button("Guardar producto", variant="primary")
            product_message = gr.Markdown()
            save.click(
                lambda: frontend_confirmation("Producto"),
                outputs=[product_message],
            )


def movement_page(kind: str = "Todos"):
    page_header(
        "OPERACIÓN DE INVENTARIO",
        kind if kind != "Todos" else "Movimientos",
        "Registra operaciones y consulta su historial transaccional.",
        "Registrar movimiento",
    )
    with gr.Accordion("Capturar movimiento", open=False):
        with gr.Row():
            movement_kind = gr.Dropdown(
                ["ENTRADA", "SALIDA", "AJUSTE", "TRANSFERENCIA"],
                value="ENTRADA" if kind == "Todos" else kind.upper(),
                label="Tipo",
            )
            folio = gr.Textbox(label="Folio", placeholder="OC-10930")
            product = gr.Dropdown(
                [f"{row[0]} · {row[1]}" for row in PRODUCTS], label="Producto"
            )
        with gr.Row():
            origin = gr.Dropdown(["Central", "Norte", "Sur"], label="Origen")
            destination = gr.Dropdown(
                ["Central", "Norte", "Sur"], label="Destino"
            )
            quantity = gr.Number(label="Cantidad", minimum=1)
        notes = gr.Textbox(label="Notas", lines=2)
        confirm = gr.Button("Confirmar movimiento", variant="primary")
        movement_message = gr.Markdown()
        confirm.click(
            lambda: frontend_confirmation("Movimiento"),
            outputs=[movement_message],
        )
    gr.Dataframe(
        value=MOVEMENTS,
        headers=[
            "Tipo",
            "Folio",
            "Concepto",
            "Almacén",
            "Cantidad",
            "Responsable",
            "Fecha",
        ],
        interactive=False,
        elem_classes=["data-table"],
    )


def admin_overview():
    page_header(
        "PANEL ADMINISTRATIVO",
        "Buenos días, Lucía",
        "Este es el estado general de tu operación.",
        "Nuevo movimiento",
    )
    metrics(
        [
            ("Valor del inventario", "$1,284,920", "+8.4%", "vs. mes anterior"),
            ("Unidades disponibles", "24,680", "+5.2%", "en 3 almacenes"),
            ("Movimientos hoy", "146", "+12.8%", "92 entradas · 54 salidas"),
            ("Stock crítico", "18", "6 nuevos", "requieren atención"),
        ]
    )
    with gr.Row(elem_classes=["dashboard-grid"]):
        gr.HTML(chart_panel(), scale=2)
        gr.HTML(warehouse_panel(), scale=1)
    with gr.Row(elem_classes=["dashboard-grid"]):
        gr.HTML(
            """
            <section class="panel list-panel"><header><div><span>ALERTAS</span><h2>Stock bajo</h2></div><a>Ver catálogo</a></header>
            <div class="list-row"><i class="product blue">TM</i><div><b>Taladro modelo X2</b><span>FER-2048 · Central</span></div><strong>4 / 20</strong></div>
            <div class="list-row"><i class="product amber">GC</i><div><b>Guantes de carnaza</b><span>SEG-1140 · Norte</span></div><strong>12 / 50</strong></div>
            <div class="list-row"><i class="product green">PB</i><div><b>Pintura blanca 19 L</b><span>PIN-0093 · Sur</span></div><strong>7 / 25</strong></div></section>
            """
        )
        gr.HTML(
            """
            <section class="panel list-panel"><header><div><span>EN TIEMPO REAL</span><h2>Movimientos recientes</h2></div><a>Ver todos</a></header>
            <div class="list-row"><i class="badge green">E</i><div><b>Entrada por compra</b><span>OC-10928 · Central</span></div><strong>+240</strong></div>
            <div class="list-row"><i class="badge amber">S</i><div><b>Salida a producción</b><span>SAL-03841 · Norte</span></div><strong>-84</strong></div>
            <div class="list-row"><i class="badge blue">T</i><div><b>Transferencia recibida</b><span>TR-00219 · Sur</span></div><strong>+36</strong></div></section>
            """
        )


def catalogs_page():
    page_header(
        "INFORMACIÓN MAESTRA",
        "Administración de catálogos",
        "Gestiona los datos utilizados en todos los procesos.",
        "Nuevo registro",
    )
    with gr.Tabs():
        catalogs = {
            "Categorías": [
                ["CAT-001", "Herramientas", 142, "Activo"],
                ["CAT-002", "Seguridad", 126, "Activo"],
                ["CAT-003", "Materiales", 98, "Activo"],
            ],
            "Almacenes": [
                ["ALM-001", "Central", "12,480", "Activo"],
                ["ALM-002", "Norte", "7,220", "Activo"],
                ["ALM-003", "Sur", "4,980", "Activo"],
            ],
            "Proveedores": [
                ["PRV-018", "Suministros del Centro", 84, "Activo"],
                ["PRV-024", "Industrial del Norte", 46, "Activo"],
            ],
            "Unidades": [
                ["UNI-001", "Pieza", 286, "Activo"],
                ["UNI-002", "Caja", 74, "Activo"],
            ],
        }
        for label, rows in catalogs.items():
            with gr.Tab(label):
                gr.Dataframe(
                    value=rows,
                    headers=["Código", "Nombre", "Registros asociados", "Estado"],
                    interactive=False,
                    elem_classes=["data-table"],
                )
                with gr.Accordion(f"Agregar a {label.lower()}", open=False):
                    with gr.Row():
                        gr.Textbox(label="Código")
                        gr.Textbox(label="Nombre", scale=2)
                        gr.Dropdown(["Activo", "Inactivo"], label="Estado")
                    button = gr.Button("Guardar registro", variant="primary")
                    message = gr.Markdown()
                    button.click(
                        lambda label=label: frontend_confirmation(label),
                        outputs=[message],
                    )


def transactions_page():
    page_header(
        "CONTROL DE CONSISTENCIA",
        "Administración de transacciones",
        "Supervisa operaciones y controla su confirmación o reversión.",
    )
    metrics(
        [
            ("Confirmadas hoy", "142", "97.3%", "exitosas"),
            ("Pendientes", "3", "Revisión", "necesaria"),
            ("Revertidas", "4", "2.7%", "del total"),
            ("Tiempo promedio", "184 ms", "-12 ms", "vs. ayer"),
        ]
    )
    with gr.Row(elem_classes=["transaction-layout"]):
        with gr.Column(scale=2, elem_classes=["panel-column"]):
            gr.HTML('<div class="section-title"><span>TRANSACCIONES ACTIVAS</span><h2>Cola de operaciones</h2></div>')
            transaction_table = gr.Dataframe(
                value=[
                    ["TX-8F21", "Entrada OC-10930", "Lucía Herrera", "En curso"],
                    ["TX-7A94", "Transferencia TR-00221", "Diego Santos", "Pendiente"],
                    ["TX-6C18", "Ajuste AJ-00843", "Ana Torres", "Pendiente"],
                ],
                headers=["ID", "Operación", "Usuario", "Estado"],
                interactive=False,
            )
            with gr.Row():
                rollback = gr.Button("Rollback")
                commit = gr.Button("Commit", variant="primary")
        with gr.Column(scale=1, elem_classes=["console-column"]):
            gr.HTML(
                """
                <div class="console">
                  <header>CONSOLA <i>● conectada</i></header>
                  <pre>BEGIN
validar permisos
bloquear existencias
ejecutar operaciones
esperando confirmación...</pre>
                  <div><span>Aislamiento</span><b>READ COMMITTED</b></div>
                  <div><span>Bloqueos activos</span><b>3</b></div>
                </div>
                """
            )
            transaction_message = gr.Markdown()
    rollback.click(
        lambda: "**ROLLBACK preparado en la interfaz.**",
        outputs=[transaction_message],
    )
    commit.click(
        lambda: "**COMMIT preparado en la interfaz.**",
        outputs=[transaction_message],
    )


def reports_page():
    page_header(
        "ANÁLISIS EMPRESARIAL",
        "Consultas y reportes",
        "Analiza información consolidada mediante parámetros.",
        "Exportar reporte",
    )
    with gr.Row(elem_classes=["filter-row"]):
        gr.Dropdown(
            ["Noviembre 2025", "Octubre 2025", "Septiembre 2025"],
            value="Noviembre 2025",
            label="Periodo",
        )
        gr.Dropdown(
            ["Todos", "Central", "Norte", "Sur"], value="Todos", label="Almacén"
        )
        gr.Dropdown(
            ["Todas", "Herramientas", "Seguridad", "Materiales"],
            value="Todas",
            label="Categoría",
        )
        gr.Button("Aplicar parámetros", variant="primary")
    metrics(
        [
            ("Valor total", "$1,284,920", "+8.4%", "este periodo"),
            ("Rotación promedio", "4.8x", "Meta 5.2x", "mensual"),
            ("Cobertura", "42 días", "Óptimo", "inventario actual"),
            ("Bajo mínimo", "18", "-4", "vs. mes anterior"),
        ]
    )
    with gr.Row(elem_classes=["dashboard-grid"]):
        gr.HTML(chart_panel(), scale=2)
        with gr.Column(scale=1, elem_classes=["procedure-card"]):
            gr.HTML(
                '<div class="section-title"><span>PROCEDIMIENTOS Y FUNCIONES</span><h2>Ejecución parametrizada</h2></div>'
            )
            process = gr.Dropdown(
                [
                    "sp_generar_kardex",
                    "sp_transferir_existencias",
                    "fn_stock_disponible",
                    "fn_valor_inventario",
                ],
                label="Proceso",
            )
            gr.Textbox(label="Producto", placeholder="ID o SKU")
            gr.Dropdown(["Central", "Norte", "Sur"], label="Almacén")
            execute = gr.Button("Ejecutar proceso", variant="primary")
            result = gr.Markdown()
            execute.click(
                lambda value: f"**{value or 'Proceso'} preparado con parámetros seguros.**",
                inputs=[process],
                outputs=[result],
            )


def users_page():
    page_header(
        "CONTROL DE ACCESO",
        "Usuarios y permisos",
        "Administra cuentas, roles y alcance de acceso.",
        "Nuevo usuario",
    )
    metrics(
        [
            ("Administradores", "3", "Acceso", "completo"),
            ("Trabajadores", "18", "3 almacenes", "asignados"),
            ("Clientes", "126", "8 activos", "hoy"),
            ("Roles", "5", "24 permisos", "configurados"),
        ]
    )
    gr.Dataframe(
        value=USERS,
        headers=["Nombre", "Correo", "Rol", "Alcance", "Estado", "Último acceso"],
        interactive=False,
        elem_classes=["data-table"],
    )
    with gr.Accordion("Crear usuario", open=False):
        with gr.Row():
            gr.Textbox(label="Nombre completo")
            gr.Textbox(label="Correo electrónico")
            gr.Dropdown(["Administrador", "Trabajador", "Cliente"], label="Rol")
            gr.Dropdown(["Todos", "Central", "Norte", "Sur"], label="Alcance")
        button = gr.Button("Crear usuario", variant="primary")
        message = gr.Markdown()
        button.click(lambda: frontend_confirmation("Usuario"), outputs=[message])


def audit_page():
    page_header(
        "SEGURIDAD Y TRAZABILIDAD",
        "Auditoría",
        "Revisa accesos, cambios y operaciones del sistema.",
        "Exportar bitácora",
    )
    gr.Dataframe(
        value=[
            ["10:42", "Lucía Herrera", "Creó entrada", "OC-10928", "Transacción"],
            ["10:18", "Diego Santos", "Confirmó salida", "SAL-03841", "Transacción"],
            ["09:56", "Carlos Méndez", "Actualizó producto", "FER-2048", "Modificación"],
            ["09:32", "Sistema", "Ejecutó alerta", "18 productos", "Automático"],
            ["08:15", "Ana Torres", "Inició sesión", "Almacén Norte", "Acceso"],
        ],
        headers=["Hora", "Usuario", "Acción", "Entidad", "Tipo"],
        interactive=False,
        elem_classes=["data-table"],
    )


def settings_page(role: str):
    page_header(
        "PREFERENCIAS DEL SISTEMA",
        "Configuración",
        "Personaliza la experiencia y opciones de tu cuenta.",
    )
    with gr.Row(elem_classes=["settings-grid"]):
        with gr.Column(scale=2):
            gr.Dropdown(["Español", "English"], value="Español", label="Idioma")
            gr.Dropdown(
                ["Ciudad de México (GMT-6)", "Bogotá (GMT-5)"],
                value="Ciudad de México (GMT-6)",
                label="Zona horaria",
            )
            gr.Dropdown(
                ["DD / MM / AAAA", "MM / DD / AAAA"],
                value="DD / MM / AAAA",
                label="Formato de fecha",
            )
        with gr.Column(scale=2):
            gr.Checkbox(label="Vista compacta")
            gr.Checkbox(label="Confirmar operaciones críticas", value=True)
            gr.Checkbox(label="Recibir notificaciones", value=True)
            if role == "Administrador":
                gr.Checkbox(label="Alertas automáticas de stock", value=True)
        save = gr.Button("Guardar preferencias", variant="primary")
        message = gr.Markdown()
        save.click(lambda: frontend_confirmation("Preferencias"), outputs=[message])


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


ADMIN_PAGES = [
    "Resumen",
    "Inventario",
    "Movimientos",
    "Catálogos",
    "Transacciones",
    "Reportes",
    "Usuarios",
    "Auditoría",
    "Configuración",
]
WORKER_PAGES = [
    "Mi jornada",
    "Entradas",
    "Salidas",
    "Transferencias",
    "Existencias",
    "Incidencias",
    "Configuración",
]
CLIENT_PAGES = [
    "Mi resumen",
    "Productos",
    "Solicitudes",
    "Historial",
    "Mi perfil",
    "Configuración",
]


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


if __name__ == "__main__":
    app.launch(
        server_name=os.getenv("GRADIO_SERVER_NAME", "0.0.0.0"),
        server_port=int(os.getenv("PORT", "7860")),
        show_error=False,
    )
