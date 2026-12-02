"""Centro visual para generar, revisar y exportar reportes."""

from html import escape

import gradio as gr

from .controls import dashboard_dropdown

from .feedback import InterfaceState, inline_feedback, state_markup


REPORT_TYPES = {
    "Valuación de inventario": (
        "Valor financiero por almacén y categoría",
        "Compara costo, participación y tendencia del inventario.",
    ),
    "Kardex de productos": (
        "Entradas, salidas y saldo acumulado",
        "Consulta el historial de productos y su existencia resultante.",
    ),
    "Rotación y cobertura": (
        "Consumo, rotación y días de cobertura",
        "Detecta productos inmóviles o con riesgo de desabasto.",
    ),
    "Operación de almacenes": (
        "Productividad y movimientos por ubicación",
        "Compara volumen, tiempos y responsables de cada almacén.",
    ),
}

RESULT_ROWS = [
    ["FER-2048", "Taladro modelo X2", "Central", 4, "$9,920", "Crítico"],
    ["SEG-1140", "Guantes de carnaza", "Norte", 12, "$2,220", "Bajo"],
    ["PIN-0093", "Pintura blanca 19 L", "Sur", 7, "$8,680", "Bajo"],
    ["ELE-0328", "Cable THW calibre 12", "Central", 184, "$4,048", "Disponible"],
    ["HER-1082", "Juego de llaves 12 pzas.", "Norte", 68, "$60,520", "Disponible"],
    ["SEG-0451", "Casco industrial blanco", "Sur", 92, "$31,280", "Disponible"],
]


def report_type_detail(report_type: str) -> str:
    title, detail = REPORT_TYPES[report_type]
    return (
        '<div class="report-type-detail"><span>REPORTE SELECCIONADO</span>'
        f"<strong>{escape(title)}</strong><p>{escape(detail)}</p></div>"
    )


def parameter_summary(
    report_type: str,
    period: str,
    warehouses: list[str] | None,
    categories: list[str] | None,
    movements: list[str] | None,
    status: str,
    grouping: str,
) -> str:
    def joined(values: list[str] | None, fallback: str) -> str:
        return escape(", ".join(values or []) or fallback)

    return f"""
    <section class="parameter-summary">
      <header><span>RESUMEN DE PARÁMETROS</span><b>{escape(report_type)}</b></header>
      <dl><div><dt>Periodo</dt><dd>{escape(period)}</dd></div>
      <div><dt>Almacenes</dt><dd>{joined(warehouses, "Todos")}</dd></div>
      <div><dt>Categorías</dt><dd>{joined(categories, "Todas")}</dd></div>
      <div><dt>Movimientos</dt><dd>{joined(movements, "Todos")}</dd></div>
      <div><dt>Estado</dt><dd>{escape(status)}</dd></div>
      <div><dt>Agrupación</dt><dd>{escape(grouping)}</dd></div></dl>
    </section>
    """


def report_preview(report_type: str, period: str) -> str:
    return f"""
    <article class="report-print-sheet">
      <header class="report-print-header"><div><i>A</i><span><b>ALMACÉN</b><small>Control de inventario</small></span></div>
      <section><strong>{escape(report_type)}</strong><span>{escape(period)} · Generado 14 nov 2025, 10:42</span></section></header>
      <div class="report-print-metrics"><article><span>Valor total</span><b>$1,284,920</b><small>+8.4% vs. anterior</small></article>
      <article><span>Unidades</span><b>24,680</b><small>3 almacenes</small></article>
      <article><span>Rotación</span><b>4.8x</b><small>Promedio mensual</small></article>
      <article><span>Bajo mínimo</span><b>18</b><small>6 casos críticos</small></article></div>
      <div class="report-print-chart"><header><span>TENDENCIA</span><b>Valuación por periodo</b></header>
      <svg viewBox="0 0 720 190" role="img" aria-label="Tendencia del reporte">
      <path class="report-grid-line" d="M0 25H720M0 75H720M0 125H720M0 175H720"/>
      <path class="report-chart-area" d="M0 158C80 147 115 130 175 138s103-52 170-35 98-28 165-35 112-35 210-48V190H0Z"/>
      <path class="report-chart-line" d="M0 158C80 147 115 130 175 138s103-52 170-35 98-28 165-35 112-35 210-48"/></svg>
      <div><span>Jun</span><span>Jul</span><span>Ago</span><span>Sep</span><span>Oct</span><span>Nov</span></div></div>
      <table class="report-print-table"><thead><tr><th>SKU</th><th>Producto</th><th>Almacén</th><th>Existencia</th><th>Valor</th></tr></thead>
      <tbody><tr><td>FER-2048</td><td>Taladro modelo X2</td><td>Central</td><td>4</td><td>$9,920</td></tr>
      <tr><td>SEG-1140</td><td>Guantes de carnaza</td><td>Norte</td><td>12</td><td>$2,220</td></tr>
      <tr><td>PIN-0093</td><td>Pintura blanca 19 L</td><td>Sur</td><td>7</td><td>$8,680</td></tr>
      <tr><td>ELE-0328</td><td>Cable THW calibre 12</td><td>Central</td><td>184</td><td>$4,048</td></tr></tbody></table>
      <footer><span>Filtros: Todos los almacenes · Todas las categorías</span><b>Página 1 de 1</b></footer>
    </article>
    """


def finish_report_generation(
    report_type: str,
    period: str,
    warehouses: list[str] | None,
    categories: list[str] | None,
    movements: list[str] | None,
    status: str,
    grouping: str,
):
    return (
        state_markup(
            InterfaceState.SUCCESS,
            compact=True,
            context=f"{report_type} · 6 filas · Generado ahora",
            title="Reporte generado correctamente",
            detail="La vista previa y los resultados están listos para revisar.",
        ),
        report_preview(report_type, period),
        gr.update(value=RESULT_ROWS),
        gr.update(interactive=True),
        parameter_summary(
            report_type,
            period,
            warehouses,
            categories,
            movements,
            status,
            grouping,
        ),
    )


def export_feedback(format_name: str, filename: str) -> str:
    return inline_feedback(
        InterfaceState.SUCCESS,
        f"Exportación {format_name} preparada.",
        f"Archivo: {filename or 'reporte-inventario'}",
    )


def reports_workspace():
    with gr.Tabs(elem_classes=["report-workspace"]):
        with gr.Tab("Crear reporte"):
            gr.HTML(
                """
                <section class="report-section-heading"><span>PASO 1</span><h2>Selecciona el tipo de reporte</h2>
                <p>El formato ajustará métricas, resultados y visualizaciones.</p></section>
                """
            )
            report_type = gr.Radio(
                list(REPORT_TYPES),
                value="Valuación de inventario",
                show_label=False,
                elem_classes=["report-type-selector"],
            )
            type_detail = gr.HTML(
                report_type_detail("Valuación de inventario")
            )
            report_type.change(
                report_type_detail,
                inputs=[report_type],
                outputs=[type_detail],
            )
            with gr.Accordion(
                "Filtros avanzados",
                open=True,
                elem_classes=["advanced-report-filters"],
            ):
                with gr.Row(elem_classes=["report-filter-grid"]):
                    period = dashboard_dropdown(
                        [
                            "Noviembre 2025",
                            "Octubre 2025",
                            "Septiembre 2025",
                            "Últimos 90 días",
                        ],
                        value="Noviembre 2025",
                        label="Periodo *",
                    )
                    warehouses = gr.CheckboxGroup(
                        ["Central", "Norte", "Sur"],
                        value=["Central", "Norte", "Sur"],
                        label="Almacenes",
                    )
                    categories = gr.CheckboxGroup(
                        ["Herramientas", "Seguridad", "Materiales", "Eléctrico"],
                        value=["Herramientas", "Seguridad", "Materiales"],
                        label="Categorías",
                    )
                with gr.Row(elem_classes=["report-filter-grid"]):
                    movements = gr.CheckboxGroup(
                        ["Entradas", "Salidas", "Transferencias", "Ajustes"],
                        value=["Entradas", "Salidas"],
                        label="Movimientos",
                    )
                    status = dashboard_dropdown(
                        ["Todos", "Disponible", "Bajo", "Crítico"],
                        value="Todos",
                        label="Estado de inventario",
                    )
                    grouping = dashboard_dropdown(
                        ["Almacén", "Categoría", "Producto", "Semana"],
                        value="Almacén",
                        label="Agrupar por",
                    )
            summary = gr.HTML(
                parameter_summary(
                    "Valuación de inventario",
                    "Noviembre 2025",
                    ["Central", "Norte", "Sur"],
                    ["Herramientas", "Seguridad", "Materiales"],
                    ["Entradas", "Salidas"],
                    "Todos",
                    "Almacén",
                )
            )
            generate = gr.Button(
                "Generar vista previa",
                variant="primary",
                elem_classes=["report-generate"],
            )
            generation_state = gr.HTML(
                state_markup(
                    InterfaceState.READ_ONLY,
                    compact=True,
                    title="Reporte listo para configurar",
                    detail="Ajusta los parámetros y genera la vista previa.",
                ),
                elem_classes=["report-generation-state"],
            )
            preview = gr.HTML(
                report_preview("Valuación de inventario", "Noviembre 2025"),
                elem_classes=["report-preview"],
            )
            gr.HTML(
                """
                <section class="report-section-heading results"><span>RESULTADOS</span><h2>Detalle del reporte</h2>
                <p>La tabla conserva el mismo conjunto representado en las gráficas.</p></section>
                """
            )
            results = gr.Dataframe(
                value=RESULT_ROWS,
                headers=[
                    "SKU",
                    "Producto",
                    "Almacén",
                    "Existencia",
                    "Valor",
                    "Estado",
                ],
                interactive=False,
                elem_classes=[
                    "data-table",
                    "data-table--comfortable",
                    "report-results-table",
                ],
            )
            report_inputs = [
                report_type,
                period,
                warehouses,
                categories,
                movements,
                status,
                grouping,
            ]
            generation = generate.click(
                lambda: (
                    state_markup(InterfaceState.LOADING, compact=True),
                    gr.update(interactive=False),
                ),
                outputs=[generation_state, generate],
            )
            generation.then(
                finish_report_generation,
                inputs=report_inputs,
                outputs=[
                    generation_state,
                    preview,
                    results,
                    generate,
                    summary,
                ],
            )

        with gr.Tab("Historial"):
            gr.HTML(
                """
                <section class="report-section-heading"><span>HISTORIAL DE REPORTES</span><h2>Generaciones recientes</h2>
                <p>Consulta parámetros, estado y formato de las últimas ejecuciones.</p></section>
                """
            )
            with gr.Row(elem_classes=["report-history-metrics"]):
                gr.HTML('<article><span>Generados este mes</span><b>48</b><small>+12 vs. octubre</small></article>')
                gr.HTML('<article><span>Programados</span><b>6</b><small>Próximo hoy, 18:00</small></article>')
                gr.HTML('<article><span>Compartidos</span><b>21</b><small>8 destinatarios</small></article>')
            gr.Dataframe(
                value=[
                    ["REP-00482", "Valuación de inventario", "14 nov · 10:42", "Lucía Herrera", "PDF", "Completado"],
                    ["REP-00481", "Kardex de productos", "14 nov · 09:18", "Diego Santos", "XLSX", "Completado"],
                    ["REP-00476", "Rotación y cobertura", "13 nov · 17:30", "Lucía Herrera", "PDF", "Completado"],
                    ["REP-00469", "Operación de almacenes", "12 nov · 18:00", "Sistema", "CSV", "Parcial"],
                ],
                headers=["Folio", "Reporte", "Generado", "Usuario", "Formato", "Estado"],
                interactive=False,
                elem_classes=["data-table", "data-table--comfortable", "report-history-table"],
            )
            with gr.Row(elem_classes=["report-history-actions"]):
                gr.Button("Ver parámetros")
                gr.Button("Duplicar reporte")
                gr.Button("Descargar nuevamente", variant="primary")

        with gr.Tab("Exportar"):
            gr.HTML(
                """
                <section class="report-section-heading"><span>PANTALLA DE EXPORTACIÓN</span><h2>Prepara el archivo final</h2>
                <p>Configura formato, contenido y presentación antes de descargar.</p></section>
                """
            )
            with gr.Row(elem_classes=["export-layout"]):
                with gr.Column(scale=2, elem_classes=["panel", "export-options"]):
                    format_name = gr.Radio(
                        ["PDF", "XLSX", "CSV"],
                        value="PDF",
                        label="Formato",
                        elem_classes=["export-format-selector"],
                    )
                    gr.CheckboxGroup(
                        ["Resumen ejecutivo", "Gráficas", "Tabla de resultados", "Parámetros"],
                        value=["Resumen ejecutivo", "Gráficas", "Tabla de resultados", "Parámetros"],
                        label="Contenido incluido",
                    )
                    with gr.Row():
                        gr.Radio(
                            ["Vertical", "Horizontal"],
                            value="Vertical",
                            label="Orientación",
                        )
                        dashboard_dropdown(
                            ["Carta", "A4", "Oficio"],
                            value="Carta",
                            label="Tamaño de página",
                        )
                    filename = gr.Textbox(
                        label="Nombre del archivo",
                        value="valuacion-inventario-nov-2025",
                    )
                    gr.Checkbox(label="Incluir identidad y fecha de generación", value=True)
                gr.HTML(
                    """
                    <section class="panel export-summary"><header><div><span>RESUMEN DE EXPORTACIÓN</span><h2>Archivo preparado</h2></div></header>
                    <div class="export-file-icon">PDF</div><b>valuacion-inventario-nov-2025.pdf</b>
                    <span>6 registros · 1 gráfica · 4 métricas</span>
                    <dl><div><dt>Páginas estimadas</dt><dd>3</dd></div><div><dt>Tamaño estimado</dt><dd>284 KB</dd></div>
                    <div><dt>Idioma</dt><dd>Español</dd></div><div><dt>Privacidad</dt><dd>Uso interno</dd></div></dl></section>
                    """,
                    scale=1,
                )
            with gr.Row(elem_classes=["export-actions"]):
                gr.Button("Vista de impresión")
                download = gr.DownloadButton(
                    "Descargar archivo",
                    value="static/report-demo.csv",
                    variant="primary",
                )
                prepare = gr.Button("Preparar exportación")
            export_state = gr.HTML()
            prepare.click(
                export_feedback,
                inputs=[format_name, filename],
                outputs=[export_state],
            )
