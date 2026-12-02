"""Patrón de tabla administrada para datos operativos."""

from html import escape
from math import ceil
from typing import Any

import gradio as gr

from database import DatabaseUnavailable
from inventory_service import list_products

from .controls import dashboard_dropdown

from .feedback import InterfaceState, inline_feedback, state_markup


PRODUCT_HEADERS = [
    "SKU",
    "Producto",
    "Categoría",
    "Almacén",
    "Existencia",
    "Costo",
    "Estado",
]
SORT_OPTIONS = {
    "SKU · A–Z": (0, False),
    "SKU · Z–A": (0, True),
    "Producto · A–Z": (1, False),
    "Producto · Z–A": (1, True),
    "Existencia · menor primero": (4, False),
    "Existencia · mayor primero": (4, True),
}


def _active_filter_markup(query: str, warehouse: str, status: str) -> str:
    filters = []
    if (query or "").strip():
        filters.append(f'Búsqueda: “{escape(query.strip())}”')
    if warehouse != "Todos":
        filters.append(f"Almacén: {escape(warehouse)}")
    if status != "Todos":
        filters.append(f"Estado: {escape(status)}")
    if not filters:
        return '<div class="active-filters"><span>Sin filtros activos</span></div>'
    chips = "".join(
        f'<b>{label}<i aria-hidden="true">×</i></b>' for label in filters
    )
    return (
        '<div class="active-filters"><span>Filtros activos</span>'
        f"{chips}</div>"
    )


def _mobile_rows(rows: list[list[Any]]) -> str:
    cards = "".join(
        f"""
        <article><header><div><b>{escape(str(row[1]))}</b><span>{escape(str(row[0]))}</span></div>
        <strong class="table-status table-status--{escape(str(row[6]).lower())}">{escape(str(row[6]))}</strong></header>
        <dl><div><dt>Almacén</dt><dd>{escape(str(row[3]))}</dd></div>
        <div><dt>Existencia</dt><dd>{escape(str(row[4]))}</dd></div>
        <div><dt>Costo</dt><dd>{escape(str(row[5]))}</dd></div></dl>
        <button>Seleccionar registro</button></article>
        """
        for row in rows
    )
    return f'<div class="managed-mobile-list">{cards}</div>'


def _inventory_rows(
    query: str,
    warehouse: str,
    status: str,
    sort: str,
) -> list[list[Any]]:
    try:
        database_rows = list_products(search=query or "")
    except DatabaseUnavailable:
        return []
    rows = []
    for row in database_rows:
        row_status = "Crítico" if row[8] == "Agotado" else row[8]
        projected = [
            row[1],
            row[2],
            row[3],
            row[4],
            row[5],
            f"${row[7]:,.2f}",
            row_status,
        ]
        if warehouse != "Todos" and projected[3] != warehouse:
            continue
        if status != "Todos" and projected[6] != status:
            continue
        rows.append(projected)
    index, reverse = SORT_OPTIONS.get(sort, SORT_OPTIONS["SKU · A–Z"])
    return sorted(rows, key=lambda row: row[index], reverse=reverse)


def inventory_table_updates(
    query: str,
    warehouse: str,
    status: str,
    sort: str,
    page_size: int,
    columns: list[str] | None,
    page: int,
    density: str,
    direction: int = 0,
):
    rows = _inventory_rows(query, warehouse, status, sort)
    size = int(page_size or 3)
    total_pages = max(1, ceil(len(rows) / size))
    requested_page = 1 if direction == 0 else int(page or 1) + direction
    current_page = max(1, min(requested_page, total_pages))
    start = (current_page - 1) * size
    page_rows = rows[start : start + size]
    chosen = columns or ["SKU", "Producto", "Almacén", "Existencia", "Estado"]
    chosen = [header for header in PRODUCT_HEADERS if header in chosen]
    if not chosen:
        chosen = ["SKU", "Producto"]
    indices = [PRODUCT_HEADERS.index(header) for header in chosen]
    projected = [[row[index] for index in indices] for row in page_rows]
    has_rows = bool(page_rows)
    comfortable = density == "Cómoda" and has_rows
    compact = density == "Compacta" and has_rows
    shown_from = start + 1 if rows else 0
    shown_to = min(start + size, len(rows))
    page_label = (
        f'<span class="page-counter">Mostrando <b>{shown_from}–{shown_to}</b> '
        f"de <b>{len(rows)}</b> · Página {current_page} de {total_pages}</span>"
    )
    return (
        gr.update(value=projected, headers=chosen, visible=comfortable),
        gr.update(value=projected, headers=chosen, visible=compact),
        current_page,
        page_rows,
        has_rows,
        page_label,
        gr.update(interactive=current_page > 1),
        gr.update(interactive=current_page < total_pages),
        _active_filter_markup(query, warehouse, status),
        gr.update(value=_mobile_rows(page_rows), visible=has_rows),
        gr.update(
            choices=[
                (f"{row[0]} · {row[1]}", str(row[0]))
                for row in page_rows
            ],
            value=None,
            visible=has_rows,
        ),
        gr.update(visible=not has_rows),
    )


def _selection_updates(selected_keys: list[str], key: str | None):
    if key:
        if key in selected_keys:
            selected_keys.remove(key)
        else:
            selected_keys.append(key)
    count = len(selected_keys)
    summary = (
        f"<strong>{count} registro{'s' if count != 1 else ''} seleccionado"
        f"{'s' if count != 1 else ''}</strong><span>{', '.join(selected_keys)}</span>"
    )
    return (
        selected_keys,
        gr.update(visible=bool(count)),
        summary,
        gr.update(visible=bool(count), value=None),
        gr.update(interactive=bool(count)),
    )


def select_inventory_row(
    selected: list[str] | None,
    page_rows: list[list[Any]],
    event: gr.SelectData,
):
    selected_keys = list(selected or [])
    index = event.index[0] if isinstance(event.index, (tuple, list)) else event.index
    if index is None or index >= len(page_rows):
        return (
            selected_keys,
            gr.update(),
            gr.update(),
            gr.update(),
            gr.update(),
        )
    key = str(page_rows[index][0])
    return _selection_updates(selected_keys, key)


def select_inventory_key(selected: list[str] | None, key: str | None):
    return _selection_updates(list(selected or []), key)


def clear_inventory_selection():
    return (
        [],
        gr.update(visible=False),
        "",
        gr.update(visible=False, value=None),
        gr.update(interactive=False),
    )


def table_action_feedback(action: str | None, selected: list[str] | None):
    count = len(selected or [])
    if not action:
        return ""
    return inline_feedback(
        InterfaceState.SUCCESS,
        f"{action} preparado para {count or 1} registro(s).",
        "Esta acción permanece en la maqueta frontend.",
    )


def managed_inventory_table(role: str):
    initial_rows = _inventory_rows("", "Todos", "Todos", "SKU · A–Z")[:3]
    has_initial_rows = bool(initial_rows)
    selected_state = gr.State([])
    page_state = gr.State(1)
    current_rows_state = gr.State(initial_rows)
    has_rows_state = gr.State(has_initial_rows)

    with gr.Column(elem_classes=["managed-table"]):
        with gr.Row(elem_classes=["table-primary-toolbar"]):
            query = gr.Textbox(
                placeholder="Buscar por nombre, SKU o categoría",
                show_label=False,
                elem_classes=["table-search"],
                scale=3,
            )
            warehouse = dashboard_dropdown(
                ["Todos", "Central", "Norte", "Sur"],
                value="Todos",
                label="Almacén",
            )
            status = dashboard_dropdown(
                ["Todos", "Disponible", "Bajo", "Crítico"],
                value="Todos",
                label="Estado",
            )
            export = gr.DownloadButton(
                "Exportar CSV",
                value="static/inventory-demo.csv",
                elem_classes=["table-export"],
            )
            clear_filters = gr.Button(
                "Limpiar filtros",
                elem_classes=["table-clear-filters"],
            )
        active_filters = gr.HTML(_active_filter_markup("", "Todos", "Todos"))
        with gr.Row(elem_classes=["table-secondary-toolbar"]):
            sort = dashboard_dropdown(
                list(SORT_OPTIONS),
                value="SKU · A–Z",
                label="Ordenar por",
                elem_classes=["table-sort"],
            )
            page_size = dashboard_dropdown(
                [3, 5, 10],
                value=3,
                label="Filas por página",
            )
            density = gr.Radio(
                ["Cómoda", "Compacta"],
                value="Cómoda",
                label="Densidad",
                elem_classes=["table-density"],
            )
            with gr.Accordion(
                "Configurar columnas",
                open=False,
                elem_classes=["column-config"],
            ):
                columns = gr.CheckboxGroup(
                    PRODUCT_HEADERS,
                    value=[
                        "SKU",
                        "Producto",
                        "Categoría",
                        "Almacén",
                        "Existencia",
                        "Costo",
                        "Estado",
                    ],
                    label="Columnas visibles",
                )
        with gr.Group(
            visible=False,
            elem_classes=["bulk-action-bar"],
        ) as bulk_bar:
            bulk_summary = gr.HTML()
            with gr.Row():
                bulk_status = gr.Button("Cambiar estado")
                bulk_category = gr.Button("Asignar categoría")
                bulk_export = gr.Button("Exportar selección")
                clear_selection = gr.Button("Limpiar selección")
        comfortable_table = gr.Dataframe(
            value=initial_rows,
            headers=PRODUCT_HEADERS,
            interactive=False,
            elem_classes=[
                "data-table",
                "managed-data-table",
                "data-table--comfortable",
            ],
        )
        compact_table = gr.Dataframe(
            value=initial_rows,
            headers=PRODUCT_HEADERS,
            interactive=False,
            visible=False,
            elem_classes=[
                "data-table",
                "managed-data-table",
                "data-table--compact",
            ],
        )
        mobile_rows = gr.HTML(
            _mobile_rows(initial_rows),
            elem_classes=["managed-mobile-host"],
        )
        mobile_selector = dashboard_dropdown(
            [
                (f"{row[0]} · {row[1]}", str(row[0]))
                for row in initial_rows
            ],
            label="Seleccionar registro",
            elem_classes=["mobile-row-selector"],
        )
        no_results = gr.HTML(
            state_markup(
                InterfaceState.NO_RESULTS,
                context="Inventario · filtros activos",
            ),
            visible=not has_initial_rows,
            elem_classes=["table-state"],
        )
        with gr.Row(elem_classes=["record-action-row"]):
            record_action = dashboard_dropdown(
                ["Ver detalle", "Editar", "Duplicar", "Desactivar"],
                label="Acciones del registro seleccionado",
                visible=False,
                elem_classes=["record-action-menu"],
            )
            detail = gr.Button(
                "Ver ficha seleccionada",
                interactive=False,
                elem_classes=["detail-trigger"],
            )
        with gr.Row(elem_classes=["table-pagination"]):
            previous = gr.Button("Anterior", interactive=False)
            page_label = gr.HTML(
                f'<span class="page-counter">Mostrando <b>{len(initial_rows)}</b> '
                f'de <b>{len(initial_rows)}</b> · Página 1 de 1</span>'
            )
            next_page = gr.Button("Siguiente")
        action_message = gr.HTML(elem_classes=["table-action-message"])

    inputs = [
        query,
        warehouse,
        status,
        sort,
        page_size,
        columns,
        page_state,
        density,
    ]
    outputs = [
        comfortable_table,
        compact_table,
        page_state,
        current_rows_state,
        has_rows_state,
        page_label,
        previous,
        next_page,
        active_filters,
        mobile_rows,
        mobile_selector,
        no_results,
    ]
    for component in (
        query,
        warehouse,
        status,
        sort,
        page_size,
        columns,
        density,
    ):
        component.change(
            inventory_table_updates,
            inputs=inputs,
            outputs=outputs,
        )
    previous.click(
        lambda *values: inventory_table_updates(*values, direction=-1),
        inputs=inputs,
        outputs=outputs,
    )
    next_page.click(
        lambda *values: inventory_table_updates(*values, direction=1),
        inputs=inputs,
        outputs=outputs,
    )
    clear_event = clear_filters.click(
        lambda: ("", "Todos", "Todos"),
        outputs=[query, warehouse, status],
    )
    clear_event.then(
        inventory_table_updates,
        inputs=inputs,
        outputs=outputs,
    )
    selection_outputs = [
        selected_state,
        bulk_bar,
        bulk_summary,
        record_action,
        detail,
    ]
    for table in (comfortable_table, compact_table):
        table.select(
            select_inventory_row,
            inputs=[selected_state, current_rows_state],
            outputs=selection_outputs,
        )
    mobile_selector.change(
        select_inventory_key,
        inputs=[selected_state, mobile_selector],
        outputs=selection_outputs,
    )
    clear_selection.click(
        clear_inventory_selection,
        outputs=selection_outputs,
    )
    for button, action in (
        (bulk_status, "Cambio de estado"),
        (bulk_category, "Asignación de categoría"),
        (bulk_export, "Exportación de selección"),
    ):
        button.click(
            lambda selected, current_action=action: table_action_feedback(
                current_action, selected
            ),
            inputs=[selected_state],
            outputs=[action_message],
        )
    record_action.change(
        table_action_feedback,
        inputs=[record_action, selected_state],
        outputs=[action_message],
    )
    return detail
