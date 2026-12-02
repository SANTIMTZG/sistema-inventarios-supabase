"""Pantallas exclusivas del administrador."""

import gradio as gr

from ..components import (
    chart_panel, frontend_confirmation, metrics, page_header, warehouse_panel,
)
from ..data import USERS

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
    detail = gr.Button(
        "Ver perfil del usuario seleccionado",
        elem_classes=["detail-trigger"],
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
    return detail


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
