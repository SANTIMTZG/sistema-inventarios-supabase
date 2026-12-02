"""Componentes y páginas compartidas entre los tres roles."""

import gradio as gr

from .data import MOVEMENTS, PRODUCTS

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
    detail = gr.Button(
        "Ver ficha del producto seleccionado",
        elem_classes=["detail-trigger"],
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
    return detail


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
    return gr.Button(
        "Ver detalle del movimiento seleccionado",
        elem_classes=["detail-trigger"],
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
