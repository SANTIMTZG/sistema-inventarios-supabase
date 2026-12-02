from __future__ import annotations

import hashlib
import hmac
import os
from dataclasses import dataclass
from pathlib import Path

import gradio as gr

from database import authenticate_user
from inventory_service import (
    AuthorizationError,
    ValidationError,
    create_product,
    list_products,
    register_movement,
)


BASE_DIR = Path(__file__).parent
CSS = (BASE_DIR / "static" / "styles.css").read_text(encoding="utf-8")


@dataclass(frozen=True)
class DemoUser:
    name: str
    role: str
    salt: str
    password_hash: str


def _hash_password(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt.encode(), 120_000
    ).hex()


DEMO_USERS = {
    "admin@almacen.com": DemoUser(
        "Lucía Herrera",
        "Administrador",
        "admin-demo",
        _hash_password("Admin123!", "admin-demo"),
    ),
    "operador@almacen.com": DemoUser(
        "Diego Santos",
        "Trabajador",
        "worker-demo",
        _hash_password("Operador123!", "worker-demo"),
    ),
    "cliente@almacen.com": DemoUser(
        "Sofía Moreno",
        "Cliente",
        "client-demo",
        _hash_password("Cliente123!", "client-demo"),
    ),
}


def login(email: str, password: str):
    email = (email or "").strip().lower()
    password = password or ""
    user = authenticate_user(email, password)

    if user is None and not os.getenv("DATABASE_URL"):
        demo_user = DEMO_USERS.get(email)
        if demo_user and hmac.compare_digest(
            demo_user.password_hash, _hash_password(password, demo_user.salt)
        ):
            user = {"name": demo_user.name, "role": demo_user.role}

    if not user:
        return (
            gr.update(visible=True),
            gr.update(visible=False),
            gr.update(visible=False),
            gr.update(visible=False),
            "Correo o contraseña incorrectos.",
            None,
        )

    role = user["role"].lower()
    return (
        gr.update(visible=False),
        gr.update(visible=role == "administrador"),
        gr.update(visible=role == "trabajador"),
        gr.update(visible=role == "cliente"),
        "",
        user,
    )


def logout():
    return (
        gr.update(visible=True),
        gr.update(visible=False),
        gr.update(visible=False),
        gr.update(visible=False),
        "",
        None,
    )


def load_products_for_ui(search: str):
    try:
        rows = list_products(search or "")
        return rows, f"{len(rows)} registros encontrados."
    except Exception as error:
        return [], f"No fue posible consultar PostgreSQL: {error}"


def create_product_for_ui(
    session: dict | None,
    sku: str,
    name: str,
    category_id: float,
    unit: str,
    unit_cost: float,
    minimum_stock: float,
):
    if not session or not session.get("id"):
        return "Configura PostgreSQL e inicia sesión con un usuario persistido.", []
    try:
        product_id = create_product(
            int(session["id"]),
            sku,
            name,
            int(category_id),
            unit,
            unit_cost,
            minimum_stock,
        )
        return f"Producto #{product_id} registrado correctamente.", list_products()
    except (ValidationError, AuthorizationError, ValueError) as error:
        return str(error), []
    except Exception as error:
        return f"No fue posible guardar el producto: {error}", []


def register_movement_for_ui(
    session: dict | None,
    folio: str,
    kind: str,
    source_warehouse_id: float,
    target_warehouse_id: float,
    product_id: float,
    quantity: float,
    unit_cost: float,
    notes: str,
):
    if not session or not session.get("id"):
        return "Configura PostgreSQL e inicia sesión con un usuario persistido."
    source = int(source_warehouse_id) if source_warehouse_id else None
    target = int(target_warehouse_id) if target_warehouse_id else None
    try:
        movement_id = register_movement(
            int(session["id"]),
            folio,
            kind,
            source,
            target,
            [{"product_id": int(product_id), "quantity": quantity, "unit_cost": unit_cost}],
            notes,
        )
        return f"Movimiento #{movement_id} confirmado. La transacción fue aplicada."
    except (ValidationError, AuthorizationError, ValueError) as error:
        return str(error)
    except Exception as error:
        return f"No fue posible registrar el movimiento: {error}"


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
      <div class="status-dot"></div>
    </div>
    """


def metric_card(label: str, value: str, trend: str, tone: str = "blue") -> str:
    return f"""
    <article class="metric-card">
      <div class="metric-icon {tone}"></div>
      <span>{label}</span>
      <strong>{value}</strong>
      <small>{trend}</small>
    </article>
    """


def activity_chart() -> str:
    return """
    <section class="panel chart-panel">
      <div class="panel-heading">
        <div><span class="eyebrow">ACTIVIDAD DE INVENTARIO</span>
        <h2>Movimientos mensuales</h2></div>
        <div class="chart-legend"><i class="in"></i> Entradas <i class="out"></i> Salidas</div>
      </div>
      <div class="chart-wrap">
        <div class="chart-labels"><span>1,200</span><span>900</span><span>600</span><span>300</span><span>0</span></div>
        <svg viewBox="0 0 760 260" role="img" aria-label="Gráfica de movimientos mensuales">
          <defs>
            <linearGradient id="areaFill" x1="0" x2="0" y1="0" y2="1">
              <stop offset="0%" stop-color="#2b65d9" stop-opacity=".22"/>
              <stop offset="100%" stop-color="#2b65d9" stop-opacity="0"/>
            </linearGradient>
          </defs>
          <g class="grid">
            <path d="M0 20H760M0 75H760M0 130H760M0 185H760M0 240H760"/>
          </g>
          <path class="area" d="M0 190 C65 184 95 165 150 172 S250 110 320 126 S420 142 470 95 S570 72 620 88 S700 42 760 54 L760 240 L0 240Z"/>
          <path class="line primary" d="M0 190 C65 184 95 165 150 172 S250 110 320 126 S420 142 470 95 S570 72 620 88 S700 42 760 54"/>
          <path class="line secondary" d="M0 205 C80 200 115 187 170 191 S270 150 330 160 S425 125 490 138 S585 112 650 120 S715 97 760 108"/>
          <circle cx="620" cy="88" r="6" class="point"/>
        </svg>
        <div class="chart-months"><span>Ene</span><span>Mar</span><span>May</span><span>Jul</span><span>Sep</span><span>Nov</span></div>
      </div>
    </section>
    """


ADMIN_METRICS = (
    metric_card("Valor del inventario", "$ 1,284,920", "+8.4% este mes", "blue")
    + metric_card("Unidades disponibles", "24,680", "+1,240 esta semana", "green")
    + metric_card("Stock crítico", "18", "6 requieren atención", "amber")
    + metric_card("Movimientos hoy", "146", "92 entradas · 54 salidas", "violet")
)


LOW_STOCK = """
<section class="panel list-panel">
  <div class="panel-heading"><div><span class="eyebrow">ALERTAS</span><h2>Stock bajo</h2></div><a>Ver catálogo</a></div>
  <div class="stock-row"><div class="product-icon blue">TM</div><div><strong>Taladro modelo X2</strong><span>SKU FER-2048 · Central</span></div><div class="stock-level"><b>4 / 20</b><i><em style="width:20%"></em></i></div></div>
  <div class="stock-row"><div class="product-icon amber">GC</div><div><strong>Guantes de carnaza</strong><span>SKU SEG-1140 · Norte</span></div><div class="stock-level"><b>12 / 50</b><i><em style="width:24%"></em></i></div></div>
  <div class="stock-row"><div class="product-icon green">PT</div><div><strong>Pintura blanca 19 L</strong><span>SKU PIN-0093 · Sur</span></div><div class="stock-level"><b>7 / 25</b><i><em style="width:28%"></em></i></div></div>
</section>
"""


RECENT_MOVES = """
<section class="panel list-panel">
  <div class="panel-heading"><div><span class="eyebrow">EN TIEMPO REAL</span><h2>Movimientos recientes</h2></div><a>Ver todos</a></div>
  <div class="move-row"><span class="move-badge inbound">E</span><div><strong>Entrada por compra</strong><span>OC-10928 · Almacén Central</span></div><div><b>+240</b><span>Hace 8 min</span></div></div>
  <div class="move-row"><span class="move-badge outbound">S</span><div><strong>Salida a producción</strong><span>SAL-03841 · Almacén Norte</span></div><div><b>-84</b><span>Hace 24 min</span></div></div>
  <div class="move-row"><span class="move-badge transfer">T</span><div><strong>Transferencia recibida</strong><span>TR-00219 · Almacén Sur</span></div><div><b>+36</b><span>Hace 41 min</span></div></div>
</section>
"""


WAREHOUSE_PANEL = """
<section class="panel warehouse-panel">
  <div class="panel-heading"><div><span class="eyebrow">CAPACIDAD</span><h2>Almacenes</h2></div><a>Administrar</a></div>
  <div class="warehouse-stat"><div><strong>Central</strong><span>12,480 unidades</span></div><b>78%</b></div><i class="capacity"><em style="width:78%"></em></i>
  <div class="warehouse-stat"><div><strong>Norte</strong><span>7,220 unidades</span></div><b>64%</b></div><i class="capacity"><em style="width:64%"></em></i>
  <div class="warehouse-stat"><div><strong>Sur</strong><span>4,980 unidades</span></div><b>46%</b></div><i class="capacity"><em style="width:46%"></em></i>
</section>
"""


def sidebar(role: str, items: list[str], initials: str, name: str):
    gr.HTML(brand())
    gr.Textbox(
        placeholder="Buscar en el sistema",
        show_label=False,
        elem_classes=["search-box"],
    )
    gr.HTML('<span class="nav-label">MENÚ PRINCIPAL</span>')
    navigation = gr.Radio(
        items,
        value=items[0],
        show_label=False,
        elem_classes=["side-nav"],
    )
    gr.HTML(user_card(initials, name, role))
    return navigation


def page_header(title: str, subtitle: str):
    with gr.Row(elem_classes=["topbar"]):
        gr.HTML(
            f'<div class="page-title"><span>{subtitle}</span><h1>{title}</h1></div>'
        )
        gr.HTML(
            '<div class="header-actions"><button aria-label="Notificaciones">3</button><div class="date-pill">12 NOV · 2025</div></div>'
        )


with gr.Blocks(
    title="Almacén · Sistema de inventarios",
    css=CSS,
    theme=gr.themes.Base(primary_hue="blue", neutral_hue="slate"),
) as app:
    session_state = gr.State(None)
    with gr.Group(visible=True, elem_classes=["login-screen"]) as login_view:
        with gr.Row(elem_classes=["login-layout"]):
            with gr.Column(elem_classes=["login-visual"]):
                gr.HTML(
                    """
                    <div class="login-brand">ALMACÉN</div>
                    <div class="login-copy">
                      <span class="eyebrow">INVENTARIO MULTI-ALMACÉN</span>
                      <h1>Control claro.<br/>Decisiones precisas.</h1>
                      <p>Existencias, movimientos y reportes en una sola plataforma.</p>
                    </div>
                    <div class="login-decoration"><i></i><i></i><i></i></div>
                    """
                )
            with gr.Column(elem_classes=["login-form"]):
                gr.HTML(
                    """
                    <div class="login-heading">
                      <div class="brand-mark">A</div>
                      <span>ACCESO SEGURO</span>
                      <h2>Bienvenido de nuevo</h2>
                      <p>Ingresa tus credenciales para continuar.</p>
                    </div>
                    """
                )
                email = gr.Textbox(
                    label="Correo electrónico",
                    placeholder="nombre@empresa.com",
                )
                password = gr.Textbox(
                    label="Contraseña",
                    placeholder="Ingresa tu contraseña",
                    type="password",
                )
                login_error = gr.Markdown(elem_classes=["login-error"])
                login_button = gr.Button(
                    "Iniciar sesión", variant="primary", elem_classes=["primary-action"]
                )
                gr.HTML(
                    """
                    <div class="demo-access">
                      <strong>Accesos de demostración</strong>
                      <span>admin@almacen.com · Admin123!</span>
                      <span>operador@almacen.com · Operador123!</span>
                      <span>cliente@almacen.com · Cliente123!</span>
                    </div>
                    """
                )

    with gr.Group(visible=False, elem_classes=["dashboard-shell"]) as admin_view:
        with gr.Row(elem_classes=["dashboard-layout"]):
            with gr.Column(scale=1, min_width=238, elem_classes=["sidebar"]):
                sidebar(
                    "Administrador",
                    ["Resumen", "Inventario", "Movimientos", "Catálogos", "Reportes", "Usuarios"],
                    "LH",
                    "Lucía Herrera",
                )
                admin_logout = gr.Button("Cerrar sesión", elem_classes=["logout"])
            with gr.Column(scale=5, elem_classes=["main-content"]):
                page_header("Buenos días, Lucía", "Panel administrativo")
                gr.HTML(f'<div class="metrics-grid">{ADMIN_METRICS}</div>')
                with gr.Row(elem_classes=["content-grid top-grid"]):
                    gr.HTML(activity_chart(), elem_classes=["chart-column"])
                    gr.HTML(WAREHOUSE_PANEL, elem_classes=["side-column"])
                with gr.Row(elem_classes=["content-grid"]):
                    gr.HTML(LOW_STOCK)
                    gr.HTML(RECENT_MOVES)
                with gr.Accordion("Operaciones conectadas a PostgreSQL", open=False):
                    gr.Markdown(
                        "Estas operaciones usan transacciones, permisos y consultas parametrizadas."
                    )
                    with gr.Tab("Productos"):
                        with gr.Row():
                            product_search = gr.Textbox(
                                label="Buscar", placeholder="SKU, nombre o categoría"
                            )
                            product_refresh = gr.Button("Consultar")
                        product_table = gr.Dataframe(
                            headers=[
                                "ID",
                                "SKU",
                                "Producto",
                                "Categoría",
                                "Almacén",
                                "Existencia",
                                "Unidad",
                                "Costo",
                                "Estado",
                            ],
                            interactive=False,
                        )
                        product_status = gr.Markdown()
                        with gr.Row():
                            new_sku = gr.Textbox(label="SKU")
                            new_name = gr.Textbox(label="Nombre")
                            new_category = gr.Number(label="ID categoría", value=1)
                        with gr.Row():
                            new_unit = gr.Textbox(label="Unidad", value="pieza")
                            new_cost = gr.Number(label="Costo unitario", value=0)
                            new_minimum = gr.Number(label="Stock mínimo", value=0)
                        product_create = gr.Button(
                            "Guardar producto", variant="primary"
                        )
                    with gr.Tab("Movimiento"):
                        with gr.Row():
                            movement_folio = gr.Textbox(
                                label="Folio", placeholder="OC-10930"
                            )
                            movement_kind = gr.Dropdown(
                                ["ENTRADA", "SALIDA", "AJUSTE", "TRANSFERENCIA"],
                                value="ENTRADA",
                                label="Tipo",
                            )
                        with gr.Row():
                            source_warehouse = gr.Number(
                                label="ID almacén origen", value=0
                            )
                            target_warehouse = gr.Number(
                                label="ID almacén destino", value=1
                            )
                            movement_product = gr.Number(
                                label="ID producto", value=1
                            )
                        with gr.Row():
                            movement_quantity = gr.Number(
                                label="Cantidad", value=1
                            )
                            movement_cost = gr.Number(
                                label="Costo unitario", value=0
                            )
                        movement_notes = gr.Textbox(label="Notas", lines=2)
                        movement_create = gr.Button(
                            "Confirmar transacción", variant="primary"
                        )
                        movement_status = gr.Markdown()

    with gr.Group(visible=False, elem_classes=["dashboard-shell"]) as worker_view:
        with gr.Row(elem_classes=["dashboard-layout"]):
            with gr.Column(scale=1, min_width=238, elem_classes=["sidebar"]):
                sidebar(
                    "Trabajador",
                    ["Mi jornada", "Entradas", "Salidas", "Transferencias", "Existencias"],
                    "DS",
                    "Diego Santos",
                )
                worker_logout = gr.Button("Cerrar sesión", elem_classes=["logout"])
            with gr.Column(scale=5, elem_classes=["main-content"]):
                page_header("Buenos días, Diego", "Operación de almacén")
                gr.HTML(
                    '<div class="metrics-grid">'
                    + metric_card("Tareas pendientes", "12", "4 de prioridad alta", "amber")
                    + metric_card("Entradas registradas", "28", "640 unidades hoy", "green")
                    + metric_card("Salidas registradas", "19", "382 unidades hoy", "blue")
                    + metric_card("Transferencias", "6", "2 por recibir", "violet")
                    + "</div>"
                )
                with gr.Row(elem_classes=["content-grid top-grid"]):
                    gr.HTML(activity_chart(), elem_classes=["chart-column"])
                    gr.HTML(WAREHOUSE_PANEL, elem_classes=["side-column"])
                with gr.Row(elem_classes=["content-grid"]):
                    gr.HTML(RECENT_MOVES)
                    gr.HTML(LOW_STOCK)
                with gr.Accordion("Registro transaccional", open=False):
                    gr.Markdown(
                        "Registra entradas, salidas o transferencias con validación de existencias."
                    )
                    worker_folio = gr.Textbox(label="Folio")
                    worker_kind = gr.Dropdown(
                        ["ENTRADA", "SALIDA", "TRANSFERENCIA"],
                        value="ENTRADA",
                        label="Tipo",
                    )
                    with gr.Row():
                        worker_source = gr.Number(label="ID almacén origen", value=0)
                        worker_target = gr.Number(label="ID almacén destino", value=1)
                        worker_product = gr.Number(label="ID producto", value=1)
                        worker_quantity = gr.Number(label="Cantidad", value=1)
                    worker_cost = gr.Number(value=0, visible=False)
                    worker_notes = gr.Textbox(label="Notas")
                    worker_movement_create = gr.Button(
                        "Registrar movimiento", variant="primary"
                    )
                    worker_movement_status = gr.Markdown()

    with gr.Group(visible=False, elem_classes=["dashboard-shell"]) as client_view:
        with gr.Row(elem_classes=["dashboard-layout"]):
            with gr.Column(scale=1, min_width=238, elem_classes=["sidebar"]):
                sidebar(
                    "Cliente",
                    ["Mi resumen", "Productos", "Solicitudes", "Historial", "Mi perfil"],
                    "SM",
                    "Sofía Moreno",
                )
                client_logout = gr.Button("Cerrar sesión", elem_classes=["logout"])
            with gr.Column(scale=5, elem_classes=["main-content"]):
                page_header("Hola, Sofía", "Portal de cliente")
                gr.HTML(
                    '<div class="metrics-grid client-metrics">'
                    + metric_card("Solicitudes activas", "4", "2 en preparación", "blue")
                    + metric_card("Listas para entrega", "2", "Disponibles hoy", "green")
                    + metric_card("Productos favoritos", "16", "3 con stock bajo", "amber")
                    + metric_card("Último pedido", "#P-1084", "Entregado el 8 nov", "violet")
                    + "</div>"
                )
                gr.HTML(
                    """
                    <section class="panel client-hero">
                      <div><span class="eyebrow">SOLICITUD EN CURSO</span><h2>Pedido #P-1092</h2>
                      <p>Tu pedido está siendo preparado en el Almacén Central.</p>
                      <div class="order-steps"><span class="done">Solicitud</span><span class="done">Aprobación</span><span class="active">Preparación</span><span>Entrega</span></div></div>
                      <div class="order-score"><strong>72%</strong><span>completado</span></div>
                    </section>
                    """
                )
                with gr.Row(elem_classes=["content-grid"]):
                    gr.HTML(
                        """
                        <section class="panel list-panel"><div class="panel-heading"><div><span class="eyebrow">CATÁLOGO</span><h2>Disponibles para solicitar</h2></div><a>Ver productos</a></div>
                        <div class="stock-row"><div class="product-icon blue">HE</div><div><strong>Herramientas eléctricas</strong><span>84 productos disponibles</span></div><b>Explorar</b></div>
                        <div class="stock-row"><div class="product-icon green">SE</div><div><strong>Seguridad industrial</strong><span>126 productos disponibles</span></div><b>Explorar</b></div>
                        <div class="stock-row"><div class="product-icon amber">MA</div><div><strong>Materiales y consumibles</strong><span>218 productos disponibles</span></div><b>Explorar</b></div></section>
                        """
                    )
                    gr.HTML(
                        """
                        <section class="panel list-panel"><div class="panel-heading"><div><span class="eyebrow">HISTORIAL</span><h2>Solicitudes recientes</h2></div><a>Ver historial</a></div>
                        <div class="move-row"><span class="move-badge inbound">P</span><div><strong>Pedido #P-1092</strong><span>12 artículos · En preparación</span></div><b class="status pending">En curso</b></div>
                        <div class="move-row"><span class="move-badge transfer">P</span><div><strong>Pedido #P-1084</strong><span>8 artículos · 8 noviembre</span></div><b class="status complete">Entregado</b></div>
                        <div class="move-row"><span class="move-badge outbound">P</span><div><strong>Pedido #P-1069</strong><span>5 artículos · 28 octubre</span></div><b class="status complete">Entregado</b></div></section>
                        """
                    )

    login_button.click(
        login,
        inputs=[email, password],
        outputs=[
            login_view,
            admin_view,
            worker_view,
            client_view,
            login_error,
            session_state,
        ],
    )
    password.submit(
        login,
        inputs=[email, password],
        outputs=[
            login_view,
            admin_view,
            worker_view,
            client_view,
            login_error,
            session_state,
        ],
    )

    product_refresh.click(
        load_products_for_ui,
        inputs=[product_search],
        outputs=[product_table, product_status],
    )
    product_search.submit(
        load_products_for_ui,
        inputs=[product_search],
        outputs=[product_table, product_status],
    )
    product_create.click(
        create_product_for_ui,
        inputs=[
            session_state,
            new_sku,
            new_name,
            new_category,
            new_unit,
            new_cost,
            new_minimum,
        ],
        outputs=[product_status, product_table],
    )
    movement_create.click(
        register_movement_for_ui,
        inputs=[
            session_state,
            movement_folio,
            movement_kind,
            source_warehouse,
            target_warehouse,
            movement_product,
            movement_quantity,
            movement_cost,
            movement_notes,
        ],
        outputs=[movement_status],
    )
    worker_movement_create.click(
        register_movement_for_ui,
        inputs=[
            session_state,
            worker_folio,
            worker_kind,
            worker_source,
            worker_target,
            worker_product,
            worker_quantity,
            worker_cost,
            worker_notes,
        ],
        outputs=[worker_movement_status],
    )

    for button in (admin_logout, worker_logout, client_logout):
        button.click(
            logout,
            outputs=[
                login_view,
                admin_view,
                worker_view,
                client_view,
                login_error,
                session_state,
            ],
        )


if __name__ == "__main__":
    app.launch(
        server_name=os.getenv("GRADIO_SERVER_NAME", "0.0.0.0"),
        server_port=int(os.getenv("PORT", "7860")),
        show_error=False,
    )
