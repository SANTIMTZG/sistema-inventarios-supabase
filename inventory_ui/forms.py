"""Formularios operativos unificados para movimientos y solicitudes."""

from html import escape
from typing import Any

import gradio as gr

from .components import frontend_confirmation
from .data import PRODUCTS


PRODUCT_CHOICES = [f"{row[0]} · {row[1]}" for row in PRODUCTS]
LINE_HEADERS = ["SKU / Producto", "Cantidad", "Unidad", "Disponibilidad"]


def character_counter(value: str | None, maximum: int = 240) -> str:
    length = len(value or "")
    tone = " warning" if length > maximum * 0.85 else ""
    return (
        f'<span class="form-counter{tone}">{length} / {maximum} caracteres</span>'
    )


def _normalize_rows(rows: Any) -> list[list[Any]]:
    if rows is None:
        return []
    if hasattr(rows, "values"):
        rows = rows.values.tolist()
    if isinstance(rows, dict):
        rows = list(rows.values())
    return [list(row) for row in rows if row and str(row[0]).strip()]


def add_product_line(
    rows: Any, product: str | None, quantity: float | None
) -> tuple[list[list[Any]], str]:
    current = _normalize_rows(rows)
    if not product:
        return current, '<span class="form-validation">Selecciona un producto.</span>'
    if not quantity or quantity <= 0:
        return current, '<span class="form-validation">La cantidad debe ser mayor que cero.</span>'
    if any(row[0] == product for row in current):
        return current, '<span class="form-validation">El producto ya está incluido en las partidas.</span>'
    current.append([product, int(quantity), "Pieza", "Disponible"])
    return current, '<span class="form-success">Partida agregada correctamente.</span>'


def remove_product_line(rows: Any) -> tuple[list[list[Any]], str]:
    current = _normalize_rows(rows)
    if not current:
        return current, '<span class="form-validation">No hay partidas para eliminar.</span>'
    current.pop()
    return current, '<span class="form-help">Se eliminó la última partida.</span>'


def stepper(labels: tuple[str, str, str], active: int) -> str:
    stages = "".join(
        f'<article class="{"done" if index < active else "active" if index == active else ""}">'
        f"<i>{index + 1}</i><span>{escape(label)}</span></article>"
        for index, label in enumerate(labels)
    )
    return f'<nav class="form-stepper" aria-label="Progreso del formulario">{stages}</nav>'


def _step_updates(active: int, labels: tuple[str, str, str]):
    return (
        gr.update(visible=active == 0),
        gr.update(visible=active == 1),
        gr.update(visible=active == 2),
        stepper(labels, active),
    )


def _validate_movement_header(
    folio: str | None,
    origin: str | None,
    destination: str | None,
    movement_kind: str,
):
    folio_error = (
        ""
        if (folio or "").strip()
        else '<span class="form-validation">El folio es obligatorio.</span>'
    )
    route_error = ""
    if not origin or not destination:
        route_error = '<span class="form-validation">Selecciona origen y destino.</span>'
    elif movement_kind == "TRANSFERENCIA" and origin == destination:
        route_error = '<span class="form-validation">Origen y destino deben ser distintos.</span>'
    if folio_error or route_error:
        return (
            gr.update(),
            gr.update(),
            gr.update(),
            stepper(("Datos", "Partidas", "Revisión"), 0),
            folio_error,
            route_error,
        )
    return (
        gr.update(visible=False),
        gr.update(visible=True),
        gr.update(visible=False),
        stepper(("Datos", "Partidas", "Revisión"), 1),
        "",
        "",
    )


def _validate_request_header(warehouse: str | None, cost_center: str | None):
    warehouse_error = (
        ""
        if warehouse
        else '<span class="form-validation">Selecciona el almacén de atención.</span>'
    )
    center_error = (
        ""
        if (cost_center or "").strip()
        else '<span class="form-validation">Indica el centro de costo.</span>'
    )
    if warehouse_error or center_error:
        return (
            gr.update(),
            gr.update(),
            gr.update(),
            stepper(("Datos", "Productos", "Revisión"), 0),
            warehouse_error,
            center_error,
        )
    return (
        gr.update(visible=False),
        gr.update(visible=True),
        gr.update(visible=False),
        stepper(("Datos", "Productos", "Revisión"), 1),
        "",
        "",
    )


def _movement_summary(
    movement_kind: str,
    folio: str,
    date: str,
    origin: str,
    destination: str,
    rows: Any,
    notes: str,
) -> str:
    items = _normalize_rows(rows)
    total = sum(float(row[1]) for row in items)
    lines = "".join(
        f"<div><span>{escape(str(row[0]))}</span><b>{row[1]} {escape(str(row[2]))}</b></div>"
        for row in items
    )
    return f"""
    <section class="form-review">
      <header><span>RESUMEN DEL MOVIMIENTO</span><b>{escape(movement_kind)} · {escape(folio or "Sin folio")}</b></header>
      <div class="form-review-metrics"><div><span>FECHA</span><b>{escape(str(date))}</b></div>
      <div><span>RUTA</span><b>{escape(origin)} → {escape(destination)}</b></div>
      <div><span>PARTIDAS</span><b>{len(items)}</b></div><div><span>UNIDADES</span><b>{total:g}</b></div></div>
      <div class="form-review-lines">{lines}</div>
      <p><b>Notas:</b> {escape(notes or "Sin notas adicionales")}</p>
    </section>
    """


def _request_summary(
    warehouse: str,
    date: str,
    cost_center: str,
    priority: str,
    rows: Any,
    notes: str,
) -> str:
    items = _normalize_rows(rows)
    total = sum(float(row[1]) for row in items)
    lines = "".join(
        f"<div><span>{escape(str(row[0]))}</span><b>{row[1]} {escape(str(row[2]))}</b></div>"
        for row in items
    )
    return f"""
    <section class="form-review">
      <header><span>RESUMEN DE LA SOLICITUD</span><b>{escape(priority)} · {escape(cost_center)}</b></header>
      <div class="form-review-metrics"><div><span>FECHA REQUERIDA</span><b>{escape(str(date))}</b></div>
      <div><span>ALMACÉN</span><b>{escape(warehouse)}</b></div>
      <div><span>PRODUCTOS</span><b>{len(items)}</b></div><div><span>UNIDADES</span><b>{total:g}</b></div></div>
      <div class="form-review-lines">{lines}</div>
      <p><b>Instrucciones:</b> {escape(notes or "Sin instrucciones adicionales")}</p>
    </section>
    """


def _movement_to_review(
    movement_kind: str,
    folio: str,
    date: str,
    origin: str,
    destination: str,
    rows: Any,
    notes: str,
):
    if not _normalize_rows(rows):
        return (
            gr.update(),
            gr.update(),
            gr.update(),
            stepper(("Datos", "Partidas", "Revisión"), 1),
            "",
            '<span class="form-validation">Agrega al menos una partida.</span>',
        )
    return (
        gr.update(visible=False),
        gr.update(visible=False),
        gr.update(visible=True),
        stepper(("Datos", "Partidas", "Revisión"), 2),
        _movement_summary(
            movement_kind, folio, date, origin, destination, rows, notes
        ),
        "",
    )


def _request_to_review(
    warehouse: str,
    date: str,
    cost_center: str,
    priority: str,
    rows: Any,
    notes: str,
):
    if not _normalize_rows(rows):
        return (
            gr.update(),
            gr.update(),
            gr.update(),
            stepper(("Datos", "Productos", "Revisión"), 1),
            "",
            '<span class="form-validation">Agrega al menos un producto.</span>',
        )
    return (
        gr.update(visible=False),
        gr.update(visible=False),
        gr.update(visible=True),
        stepper(("Datos", "Productos", "Revisión"), 2),
        _request_summary(
            warehouse, date, cost_center, priority, rows, notes
        ),
        "",
    )


def _line_item_editor(initial_rows: list[list[Any]]):
    gr.HTML(
        '<div class="form-section-heading"><span>PARTIDAS</span><h3>Productos y cantidades</h3>'
        "<p>Busca por SKU o nombre; cada producto puede agregarse una sola vez.</p></div>"
    )
    with gr.Row(elem_classes=["line-item-controls"]):
        product = gr.Dropdown(
            PRODUCT_CHOICES,
            label="Producto *",
            info="Escribe para filtrar el catálogo.",
            allow_custom_value=True,
            elem_classes=["form-required", "form-autocomplete"],
            scale=3,
        )
        quantity = gr.Number(
            label="Cantidad *",
            minimum=1,
            value=1,
            elem_classes=["form-required"],
        )
        add = gr.Button("Agregar partida", variant="secondary")
    line_feedback = gr.HTML()
    table = gr.Dataframe(
        value=initial_rows,
        headers=LINE_HEADERS,
        datatype=["str", "number", "str", "str"],
        type="array",
        interactive=False,
        elem_classes=["data-table", "form-lines-table"],
    )
    remove = gr.Button(
        "Eliminar última partida", elem_classes=["form-remove-line"]
    )
    add.click(
        add_product_line,
        inputs=[table, product, quantity],
        outputs=[table, line_feedback],
    )
    remove.click(
        remove_product_line,
        inputs=[table],
        outputs=[table, line_feedback],
    )
    return table, line_feedback


def movement_form(kind: str = "Todos"):
    initial_kind = "ENTRADA" if kind == "Todos" else kind.upper()
    defaults = {
        "ENTRADA": ("Proveedor externo", "Central"),
        "SALIDA": ("Central", "Producción"),
        "TRANSFERENCIA": ("Central", "Norte"),
        "AJUSTE": ("Central", "Central"),
    }
    default_origin, default_destination = defaults.get(
        initial_kind, ("Central", "Norte")
    )
    labels = ("Datos", "Partidas", "Revisión")

    with gr.Accordion("Capturar movimiento", open=False):
        with gr.Column(elem_classes=["form-shell", "form-card--comfortable"]):
            progress = gr.HTML(stepper(labels, 0))
            with gr.Group(visible=True, elem_classes=["form-step"]) as header_step:
                gr.HTML(
                    '<div class="form-section-heading"><span>PASO 1 DE 3</span><h3>Datos del movimiento</h3>'
                    "<p>Los campos marcados con * son obligatorios.</p></div>"
                )
                with gr.Row(elem_classes=["form-grid"]):
                    movement_kind = gr.Dropdown(
                        ["ENTRADA", "SALIDA", "AJUSTE", "TRANSFERENCIA"],
                        value=initial_kind,
                        label="Tipo de movimiento *",
                        info="Define cómo afectará las existencias.",
                        elem_classes=["form-required"],
                    )
                    with gr.Column():
                        folio = gr.Textbox(
                            label="Folio *",
                            placeholder="OC-10930",
                            info="Identificador del documento origen.",
                            elem_classes=["form-required"],
                        )
                        folio_error = gr.HTML()
                    date = gr.DateTime(
                        label="Fecha del movimiento *",
                        value="2025-11-14",
                        include_time=False,
                        type="string",
                        elem_classes=["form-required", "date-field"],
                    )
                    responsible = gr.Textbox(
                        label="Responsable",
                        value="Usuario de la sesión",
                        interactive=False,
                        info="Se asigna automáticamente.",
                        elem_classes=["form-disabled"],
                    )
                with gr.Row(elem_classes=["form-grid"]):
                    origin = gr.Dropdown(
                        ["Proveedor externo", "Central", "Norte", "Sur"],
                        value=default_origin,
                        label="Origen *",
                        elem_classes=["form-required"],
                    )
                    destination = gr.Dropdown(
                        ["Central", "Norte", "Sur", "Producción", "Cliente"],
                        value=default_destination,
                        label="Destino *",
                        elem_classes=["form-required"],
                    )
                route_error = gr.HTML()
                with gr.Row(elem_classes=["form-footer"]):
                    draft_one = gr.Button("Guardar borrador")
                    next_one = gr.Button("Continuar a partidas", variant="primary")

            with gr.Group(visible=False, elem_classes=["form-step"]) as items_step:
                table, line_feedback = _line_item_editor(
                    [
                        [PRODUCT_CHOICES[0], 20, "Pieza", "Disponible"],
                        [PRODUCT_CHOICES[1], 12, "Pieza", "Disponible"],
                    ]
                )
                notes = gr.Textbox(
                    label="Notas del movimiento",
                    lines=3,
                    max_lines=4,
                    info="Incluye referencias de factura, recepción o autorización.",
                    elem_classes=["form-with-counter"],
                )
                notes_counter = gr.HTML(character_counter(""))
                notes.input(
                    character_counter, inputs=[notes], outputs=[notes_counter]
                )
                with gr.Row(elem_classes=["form-footer"]):
                    back_two = gr.Button("Volver")
                    draft_two = gr.Button("Guardar borrador")
                    next_two = gr.Button("Revisar movimiento", variant="primary")

            with gr.Group(visible=False, elem_classes=["form-step"]) as review_step:
                gr.HTML(
                    '<div class="form-section-heading"><span>PASO 3 DE 3</span><h3>Revisa antes de confirmar</h3>'
                    "<p>La confirmación preparará la operación; no se guardará en backend.</p></div>"
                )
                summary = gr.HTML()
                gr.Checkbox(
                    label="Verifiqué productos, cantidades y almacenes",
                    value=True,
                    elem_classes=["form-confirm-check"],
                )
                with gr.Row(elem_classes=["form-footer"]):
                    back_three = gr.Button("Volver a partidas")
                    draft_three = gr.Button("Guardar borrador")
                    confirm = gr.Button("Confirmar movimiento", variant="primary")
            result = gr.Markdown(elem_classes=["form-result"])

            next_one.click(
                _validate_movement_header,
                inputs=[folio, origin, destination, movement_kind],
                outputs=[
                    header_step,
                    items_step,
                    review_step,
                    progress,
                    folio_error,
                    route_error,
                ],
            )
            back_two.click(
                lambda: _step_updates(0, labels),
                outputs=[header_step, items_step, review_step, progress],
            )
            next_two.click(
                _movement_to_review,
                inputs=[
                    movement_kind,
                    folio,
                    date,
                    origin,
                    destination,
                    table,
                    notes,
                ],
                outputs=[
                    header_step,
                    items_step,
                    review_step,
                    progress,
                    summary,
                    line_feedback,
                ],
            )
            back_three.click(
                lambda: _step_updates(1, labels),
                outputs=[header_step, items_step, review_step, progress],
            )
            for draft in (draft_one, draft_two, draft_three):
                draft.click(
                    lambda: frontend_confirmation("Borrador de movimiento"),
                    outputs=[result],
                )
            confirm.click(
                lambda: frontend_confirmation("Movimiento"),
                outputs=[result],
            )


def request_form():
    labels = ("Datos", "Productos", "Revisión")
    with gr.Accordion("Crear solicitud", open=False):
        with gr.Column(elem_classes=["form-shell", "form-card--comfortable"]):
            progress = gr.HTML(stepper(labels, 0))
            with gr.Group(visible=True, elem_classes=["form-step"]) as header_step:
                gr.HTML(
                    '<div class="form-section-heading"><span>PASO 1 DE 3</span><h3>Datos de la solicitud</h3>'
                    "<p>Define cuándo y dónde necesitas recibir el material.</p></div>"
                )
                with gr.Row(elem_classes=["form-grid"]):
                    requester = gr.Textbox(
                        label="Solicitante",
                        value="Sofía Moreno",
                        interactive=False,
                        info="Se obtiene de la sesión actual.",
                        elem_classes=["form-disabled"],
                    )
                    with gr.Column():
                        warehouse = gr.Dropdown(
                            ["Central", "Norte", "Sur"],
                            value=None,
                            label="Almacén de atención *",
                            info="Se mostrará disponibilidad por ubicación.",
                            elem_classes=["form-required"],
                        )
                        warehouse_error = gr.HTML()
                    date = gr.DateTime(
                        label="Fecha requerida *",
                        value="2025-11-18",
                        include_time=False,
                        type="string",
                        elem_classes=["form-required", "date-field"],
                    )
                with gr.Row(elem_classes=["form-grid"]):
                    with gr.Column():
                        cost_center = gr.Dropdown(
                            ["CC-100 · Operaciones", "CC-240 · Mantenimiento", "CC-310 · Proyecto Norte"],
                            label="Centro de costo *",
                            info="Escribe para buscar o capturar uno nuevo.",
                            allow_custom_value=True,
                            elem_classes=["form-required", "form-autocomplete"],
                        )
                        center_error = gr.HTML()
                    priority = gr.Dropdown(
                        ["Normal", "Alta", "Urgente"],
                        value="Normal",
                        label="Prioridad *",
                        elem_classes=["form-required"],
                    )
                with gr.Row(elem_classes=["form-footer"]):
                    draft_one = gr.Button("Guardar borrador")
                    next_one = gr.Button("Continuar a productos", variant="primary")

            with gr.Group(visible=False, elem_classes=["form-step"]) as items_step:
                table, line_feedback = _line_item_editor(
                    [
                        [PRODUCT_CHOICES[0], 2, "Pieza", "Disponible"],
                        [PRODUCT_CHOICES[2], 4, "Pieza", "Stock bajo"],
                    ]
                )
                notes = gr.Textbox(
                    label="Instrucciones para el almacén",
                    lines=3,
                    max_lines=4,
                    info="Máximo 240 caracteres. No incluyas datos sensibles.",
                    elem_classes=["form-with-counter"],
                )
                notes_counter = gr.HTML(character_counter(""))
                notes.input(
                    character_counter, inputs=[notes], outputs=[notes_counter]
                )
                with gr.Row(elem_classes=["form-footer"]):
                    back_two = gr.Button("Volver")
                    draft_two = gr.Button("Guardar borrador")
                    next_two = gr.Button("Revisar solicitud", variant="primary")

            with gr.Group(visible=False, elem_classes=["form-step"]) as review_step:
                gr.HTML(
                    '<div class="form-section-heading"><span>PASO 3 DE 3</span><h3>Resumen antes de enviar</h3>'
                    "<p>Comprueba productos, cantidades y fecha requerida.</p></div>"
                )
                summary = gr.HTML()
                gr.Checkbox(
                    label="Confirmo que la solicitud es correcta",
                    value=True,
                    elem_classes=["form-confirm-check"],
                )
                with gr.Row(elem_classes=["form-footer"]):
                    back_three = gr.Button("Volver a productos")
                    draft_three = gr.Button("Guardar borrador")
                    confirm = gr.Button("Enviar solicitud", variant="primary")
            result = gr.Markdown(elem_classes=["form-result"])

            next_one.click(
                _validate_request_header,
                inputs=[warehouse, cost_center],
                outputs=[
                    header_step,
                    items_step,
                    review_step,
                    progress,
                    warehouse_error,
                    center_error,
                ],
            )
            back_two.click(
                lambda: _step_updates(0, labels),
                outputs=[header_step, items_step, review_step, progress],
            )
            next_two.click(
                _request_to_review,
                inputs=[warehouse, date, cost_center, priority, table, notes],
                outputs=[
                    header_step,
                    items_step,
                    review_step,
                    progress,
                    summary,
                    line_feedback,
                ],
            )
            back_three.click(
                lambda: _step_updates(1, labels),
                outputs=[header_step, items_step, review_step, progress],
            )
            for draft in (draft_one, draft_two, draft_three):
                draft.click(
                    lambda: frontend_confirmation("Borrador de solicitud"),
                    outputs=[result],
                )
            confirm.click(
                lambda: frontend_confirmation("Solicitud"),
                outputs=[result],
            )
