"""Authenticated Gradio GUI backed by the same PostgreSQL inventory services."""

from html import escape
from pathlib import Path

import gradio as gr

from database import DatabaseUnavailable, transaction
from inventory_service import (
    AuthorizationError,
    ValidationError,
    create_product,
    dashboard_indicators,
    delete_product,
    list_products,
    update_product,
)
from report_service import category_chart, movement_trend_chart, warehouse_chart


_ROOT = Path(__file__).resolve().parent.parent
ACADEMIC_CSS = (
    '@import url("https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap");\n'
    + (_ROOT / "static" / "tokens.css").read_text(encoding="utf-8")
    + """
body, .gradio-container { background: var(--ds-color-bg-canvas) !important; color: #172137 !important; font-family: 'DM Sans', sans-serif !important; }
.gradio-container { max-width: 1440px !important; padding: 24px !important; }
.academic-header { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 18px; padding: 26px; border-radius: 18px; background: linear-gradient(145deg,#18356f,#2e6bdc 72%,#4182ec); color: white; }
.academic-header h1, .academic-header p, .academic-header a { color: white !important; margin: 0; }
.academic-header h1 { font-size: clamp(22px,4vw,34px); letter-spacing: -.035em; }
.academic-header .brand { display: flex; align-items: center; gap: 12px; }
.academic-header .brand-mark { display: grid; place-items: center; width: 44px; height: 44px; background: white; color: #2e6bdc; border-radius: 12px; font-weight: 700; }
.academic-header a { display: inline-block; padding: 10px 14px; border: 1px solid #dbe7ff; border-radius: 9px; text-decoration: none; font-weight: 600; }
.academic-metrics, .academic-charts { display: grid; gap: 14px; }
.academic-metrics { grid-template-columns: repeat(4, minmax(0,1fr)); }
.academic-charts { grid-template-columns: repeat(3, minmax(0,1fr)); }
.academic-card { background: #fff; color: #172137 !important; padding: 20px; border-radius: 16px; border: 1px solid #e5e8ed; box-shadow: 0 5px 20px #17213708; }
.academic-card h2, .academic-card p, .academic-card span, .academic-card strong { color: #172137 !important; }
.academic-card h2 { font-size: 16px; margin: 0 0 12px; }
.academic-card small { color: #5f6b7d !important; display: block; }
.academic-card strong.metric { font-size: 24px; letter-spacing: -.04em; display: block; margin: 9px 0; }
.academic-bar { display: grid; grid-template-columns: minmax(90px,1fr) 2fr; gap: 8px; align-items: center; margin: 10px 0; font-size: 12px; }
.academic-bar i { height: 8px; display: block; background: #edf3ff; border-radius: 9px; overflow: hidden; }
.academic-bar b { display: block; height: 100%; background: #2e6bdc; border-radius: 9px; }
.academic-form { border: 1px solid #e5e8ed !important; background: white !important; border-radius: 16px !important; padding: 14px !important; }
.academic-form label, .academic-form label span { color: #172137 !important; }
footer { display: none !important; }
@media (max-width: 900px) { .academic-metrics { grid-template-columns: repeat(2,minmax(0,1fr)); } .academic-charts { grid-template-columns: 1fr; } }
@media (max-width: 500px) { .gradio-container { padding: 12px !important; } .academic-metrics { grid-template-columns: 1fr; } }
"""
)
ACADEMIC_THEME = gr.themes.Base(primary_hue="blue", neutral_hue="slate").set(
    body_background_fill="#f3f2ed", body_background_fill_dark="#f3f2ed",
    body_text_color="#172137", body_text_color_dark="#172137",
    body_text_color_subdued="#5f6b7d", body_text_color_subdued_dark="#5f6b7d",
    background_fill_primary="#ffffff", background_fill_primary_dark="#ffffff",
    background_fill_secondary="#f5f6f8", background_fill_secondary_dark="#f5f6f8",
    block_background_fill="#ffffff", block_background_fill_dark="#ffffff",
    block_title_text_color="#172137", block_title_text_color_dark="#172137",
    block_label_text_color="#526074", block_label_text_color_dark="#526074",
    block_border_color="#e5e8ed", block_border_color_dark="#e5e8ed",
    input_background_fill="#f5f6f8", input_background_fill_dark="#f5f6f8",
    input_border_color="#d9dee6", input_border_color_dark="#d9dee6",
    table_text_color="#172137", table_text_color_dark="#172137",
)
ROLES = ("Administrador", "Trabajador", "Cliente")


def _actor(request: gr.Request, allowed=ROLES):
    """Only trust the identity assigned by the mounted server authentication."""
    if not getattr(request, "username", None):
        raise gr.Error("Inicia sesión en Almacén antes de continuar.")
    try:
        actor_id = int(request.username)
    except (TypeError, ValueError):
        raise gr.Error("Sesión inválida.") from None
    with transaction() as connection:
        row = connection.execute(
            """SELECT u.id, u.full_name, r.name FROM app_user u
               JOIN role r ON r.id = u.role_id WHERE u.id = %s AND u.active""",
            (actor_id,),
        ).fetchone()
    if not row or row[2] not in allowed:
        raise gr.Error("No tienes permiso para realizar esta operación.")
    return row


def _guard(callback):
    """Keep database errors and connection information out of the browser."""
    try:
        return callback()
    except gr.Error:
        raise
    except (ValidationError, AuthorizationError) as error:
        raise gr.Error(str(error)) from None
    except DatabaseUnavailable:
        raise gr.Error("No fue posible conectar con la base de datos.") from None
    except Exception:
        raise gr.Error("No fue posible completar la operación.") from None


def _card(label, value):
    return (f'<article class="academic-card"><small>{escape(str(label))}</small>'
            f'<strong class="metric">{escape(str(value))}</strong><small>Datos de PostgreSQL</small></article>')


def _bars(title, pairs):
    if not pairs:
        return f'<article class="academic-card"><h2>{escape(title)}</h2><small>Sin registros en el periodo.</small></article>'
    peak = max(1, *(float(value or 0) for _, value in pairs))
    rows = "".join(
        f'<div class="academic-bar"><span>{escape(str(label))} · {float(value or 0):,.0f}</span>'
        f'<i><b style="width:{max(0,min(100,float(value or 0)/peak*100)):.1f}%"></b></i></div>'
        for label, value in pairs
    )
    return f'<article class="academic-card"><h2>{escape(title)}</h2>{rows}</article>'


def _header(name, role):
    return f'''<header class="academic-header"><div><div class="brand"><span class="brand-mark">A</span>
      <div><p>ALMACÉN · GRADIO</p><h1>Control de inventario</h1></div></div>
      <p>{escape(name)} · {escape(role)}</p></div><a href="/">Volver al diseño original</a></header>'''


def _dashboard(request: gr.Request):
    def read():
        user_id, name, role = _actor(request)
        with transaction() as connection:
            warehouses = connection.execute("SELECT id, name FROM warehouse WHERE active ORDER BY name").fetchall()
            categories = connection.execute("SELECT id, name FROM category WHERE active ORDER BY name").fetchall()
            if role == "Cliente":
                counts = connection.execute("""SELECT count(*), count(*) FILTER (WHERE status = 'ENVIADA'),
                    count(*) FILTER (WHERE status = 'ENTREGADA'), count(*) FILTER (WHERE status = 'CANCELADA')
                    FROM material_request WHERE requested_by = %s""", (user_id,)).fetchone()
        if role == "Cliente":
            metrics = [_card(label, value) for label, value in zip(
                ("Mis solicitudes", "Enviadas", "Entregadas", "Canceladas"), counts)]
            charts = _bars("Mis solicitudes por estado", list(zip(("Enviadas", "Entregadas", "Canceladas"), counts[1:])))
        else:
            data = dashboard_indicators()
            metrics = [_card("Valor del inventario", f"${data['inventory_value']:,.2f}"),
                       _card("Unidades disponibles", f"{data['available_units']:,.0f}"),
                       _card("Stock crítico", data["low_stock"]), _card("Movimientos hoy", data["movements_today"])]
            trend = {}
            for day, kind, units in movement_trend_chart(30):
                trend[kind] = trend.get(kind, 0) + (units or 0)
            charts = "".join((_bars("Unidades por almacén", [(r[0], r[1]) for r in warehouse_chart()]),
                              _bars("Valor por categoría", category_chart()),
                              _bars("Movimientos del mes por tipo", list(trend.items()))))
        return (_header(name, role), '<div class="academic-metrics">' + ''.join(metrics) + '</div>',
                '<div class="academic-charts">' + charts + '</div>',
                gr.update(choices=[("Todos los almacenes", "")] + [(r[1], str(r[0])) for r in warehouses], value=""),
                gr.update(choices=[(r[1], str(r[0])) for r in categories]),
                gr.update(visible=role == "Administrador"))
    return _guard(read)


def _inventory(search, warehouse, low_stock, request: gr.Request):
    def read():
        _actor(request)
        rows = list_products(search or "", int(warehouse) if warehouse else None, bool(low_stock))
        return [[row[0], row[1], row[2], row[3], row[4], float(row[5]), row[6], row[8]] for row in rows]
    return _guard(read)


def _save(action, product_id, sku, name, category, unit, cost, minimum, confirm, request: gr.Request):
    def write():
        actor_id, _, _ = _actor(request, ("Administrador",))
        if action == "Eliminar":
            if not product_id or not confirm:
                raise ValidationError("Indica el ID de producto y confirma la eliminación lógica.")
            delete_product(actor_id, int(product_id))
            return "Producto desactivado correctamente."
        if action not in ("Crear", "Modificar") or not category:
            raise ValidationError("Selecciona una operación y una categoría.")
        if action == "Crear":
            saved_id = create_product(actor_id, sku, name, int(category), unit, cost, minimum)
            return f"Producto #{saved_id} creado correctamente."
        if not product_id:
            raise ValidationError("Indica el ID del producto que deseas modificar.")
        update_product(actor_id, int(product_id), sku, name, int(category), unit, cost, minimum)
        return "Producto actualizado correctamente."
    return _guard(write)


def build_academic_app():
    with gr.Blocks(title="Almacén · Gradio") as demo:
        header = gr.HTML(_header("Cargando sesión…", ""))
        with gr.Tabs():
            with gr.Tab("Resumen"):
                metrics = gr.HTML()
                charts = gr.HTML()
                refresh = gr.Button("Actualizar indicadores", variant="secondary")
            with gr.Tab("Inventario"):
                gr.Markdown("Consulta real de existencias. Los resultados se limitan a 500 filas; utiliza la búsqueda o los filtros para acotar la consulta.")
                with gr.Row():
                    search = gr.Textbox(label="Buscar producto, SKU o categoría")
                    warehouse = gr.Dropdown(label="Almacén", choices=[("Todos los almacenes", "")], value="")
                    low = gr.Checkbox(label="Solo existencias bajas")
                query = gr.Button("Consultar inventario", variant="primary")
                table = gr.Dataframe(headers=["ID", "SKU", "Producto", "Categoría", "Almacén", "Existencia", "Unidad", "Estado"], interactive=False, wrap=True)
                with gr.Group(visible=False, elem_classes=["academic-form"]) as admin:
                    gr.Markdown("### Administración de productos · Solo administrador")
                    with gr.Row():
                        action = gr.Dropdown(["Crear", "Modificar", "Eliminar"], label="Operación", value="Crear")
                        product_id = gr.Number(label="ID (modificación o eliminación)", precision=0)
                    with gr.Row():
                        sku = gr.Textbox(label="SKU")
                        name = gr.Textbox(label="Nombre")
                        category = gr.Dropdown(label="Categoría", choices=[])
                    with gr.Row():
                        unit = gr.Textbox(label="Unidad", value="Pieza")
                        cost = gr.Number(label="Costo unitario", value=0, minimum=0)
                        minimum = gr.Number(label="Stock mínimo", value=0, minimum=0)
                    confirm = gr.Checkbox(label="Confirmo la eliminación lógica, cuando corresponda")
                    save = gr.Button("Guardar operación", variant="primary")
                    message = gr.Markdown()
        outputs = [header, metrics, charts, warehouse, category, admin]
        demo.load(_dashboard, outputs=outputs, api_name=False).then(_inventory, [search, warehouse, low], table, api_name=False)
        refresh.click(_dashboard, outputs=outputs, api_name=False)
        query.click(_inventory, [search, warehouse, low], table, api_name=False)
        save.click(_save, [action, product_id, sku, name, category, unit, cost, minimum, confirm], message, api_name=False).success(_inventory, [search, warehouse, low], table, api_name=False)
    return demo
