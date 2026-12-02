"""Centro de ayuda, onboarding y soporte para todos los roles."""

from html import escape

import gradio as gr

from .controls import dashboard_dropdown

from .components import page_header
from .design_system import IconName, StatusTone, icon, status_badge
from .feedback import InterfaceState, inline_feedback


TOUR_STEPS = {
    "Administrador": (
        (
            "Conoce tu resumen",
            "Supervisa valuación, almacenes, alertas y actividad desde el dashboard.",
            "Resumen",
            "01",
        ),
        (
            "Controla el inventario",
            "Busca productos, configura columnas y abre fichas detalladas.",
            "Inventario",
            "02",
        ),
        (
            "Revisa operaciones",
            "Confirma movimientos, transacciones y reglas antes de aplicarlas.",
            "Movimientos",
            "03",
        ),
        (
            "Genera reportes",
            "Configura parámetros, revisa la vista previa y exporta resultados.",
            "Reportes",
            "04",
        ),
    ),
    "Trabajador": (
        (
            "Organiza tu jornada",
            "Consulta tareas, prioridades y progreso del turno.",
            "Mi jornada",
            "01",
        ),
        (
            "Registra operaciones",
            "Captura entradas, salidas y transferencias con múltiples partidas.",
            "Operaciones",
            "02",
        ),
        (
            "Consulta existencias",
            "Busca productos y verifica disponibilidad por almacén.",
            "Existencias",
            "03",
        ),
        (
            "Resuelve incidencias",
            "Adjunta evidencia, documenta seguimiento y cierra casos asignados.",
            "Incidencias",
            "04",
        ),
    ),
    "Cliente": (
        (
            "Revisa tu resumen",
            "Consulta solicitudes activas, entregas y productos frecuentes.",
            "Mi resumen",
            "01",
        ),
        (
            "Explora productos",
            "Filtra el catálogo y consulta disponibilidad sin editar registros.",
            "Productos",
            "02",
        ),
        (
            "Crea una solicitud",
            "Agrega varios productos, guarda borrador y revisa antes de enviar.",
            "Solicitudes",
            "03",
        ),
        (
            "Sigue la entrega",
            "Consulta etapas, comentarios y evidencia desde el detalle.",
            "Historial",
            "04",
        ),
    ),
}


def tour_markup(role: str, step: int) -> str:
    steps = TOUR_STEPS[role]
    index = max(0, min(int(step), len(steps) - 1))
    title, detail, location, number = steps[index]
    indicators = "".join(
        f'<i class="{"done" if position < index else "active" if position == index else ""}"></i>'
        for position in range(len(steps))
    )
    return f"""
    <section class="onboarding-tour">
      <div class="tour-visual"><span>{escape(number)}</span><div>{icon(IconName.DASHBOARD, 32)}</div>
      <small>{escape(location)}</small></div>
      <div class="tour-copy"><span>RECORRIDO PARA {escape(role.upper())}</span>
      <h2>{escape(title)}</h2><p>{escape(detail)}</p>
      <div class="tour-progress">{indicators}<b>Paso {index + 1} de {len(steps)}</b></div></div>
    </section>
    """


def move_tour(step: int, direction: int, role: str):
    last = len(TOUR_STEPS[role]) - 1
    next_step = max(0, min(int(step) + direction, last))
    return (
        next_step,
        tour_markup(role, next_step),
        gr.update(interactive=next_step > 0),
        gr.update(
            value="Finalizar recorrido" if next_step == last else "Siguiente",
            interactive=True,
        ),
    )


def restart_tour(role: str):
    return (
        0,
        tour_markup(role, 0),
        gr.update(interactive=False),
        gr.update(value="Siguiente", interactive=True),
    )


def support_confirmation(topic: str, detail: str) -> str:
    if not (detail or "").strip():
        return inline_feedback(
            InterfaceState.VALIDATION_ERROR,
            "Describe brevemente cómo podemos ayudarte.",
            "El mensaje es obligatorio para preparar la solicitud.",
        )
    return inline_feedback(
        InterfaceState.SUCCESS,
        "Solicitud de soporte preparada.",
        f"Tema: {topic or 'Consulta general'} · No se enviaron datos reales.",
    )


def _onboarding_tab(role: str):
    gr.HTML(
        """
        <section class="help-section-heading"><span>PRIMEROS PASOS</span><h2>Recorrido inicial</h2>
        <p>Conoce las áreas más importantes para tu rol en cuatro pasos.</p></section>
        """
    )
    state = gr.State(0)
    preview = gr.HTML(
        tour_markup(role, 0),
        elem_classes=["tour-preview"],
    )
    with gr.Row(elem_classes=["tour-actions"]):
        previous = gr.Button("Anterior", interactive=False)
        restart = gr.Button("Reiniciar")
        next_step = gr.Button("Siguiente", variant="primary")
    previous.click(
        lambda step: move_tour(step, -1, role),
        inputs=[state],
        outputs=[state, preview, previous, next_step],
    )
    next_step.click(
        lambda step: move_tour(step, 1, role),
        inputs=[state],
        outputs=[state, preview, previous, next_step],
    )
    restart.click(
        lambda: restart_tour(role),
        outputs=[state, preview, previous, next_step],
    )
    gr.HTML(
        f"""
        <section class="help-section-heading contextual"><span>AYUDA CONTEXTUAL</span><h2>Orientación dentro de la interfaz</h2>
        <p>Los indicadores aparecen cerca de la tarea y explican términos sin interrumpirla.</p></section>
        <div class="context-help-grid">
          <article>{icon(IconName.SEARCH, 20)}<div><b>Búsqueda global</b><span>Escribe dos caracteres para encontrar productos, movimientos y personas.</span></div></article>
          <article>{icon(IconName.WARNING, 20)}<div><b>Acciones críticas</b><span>Una confirmación explica impacto y recuperación antes de continuar.</span></div></article>
          <article>{icon(IconName.AUDIT, 20)}<div><b>Trazabilidad</b><span>Los detalles conservan responsables, fechas, estados y relaciones.</span></div></article>
        </div>
        <section class="tooltip-playground"><header><span>TOOLTIPS</span><h2>Información breve al pasar o enfocar</h2></header>
        <div><button class="help-tooltip" aria-label="Ayuda sobre existencia disponible" data-tooltip="Unidades que pueden utilizarse sin comprometer reservas.">Existencia disponible <i>i</i></button>
        <button class="help-tooltip" aria-label="Ayuda sobre stock mínimo" data-tooltip="Nivel que activa una alerta de reposición.">Stock mínimo <i>i</i></button>
        <button class="help-tooltip" aria-label="Ayuda sobre commit" data-tooltip="Confirma todos los cambios de una transacción.">Commit <i>i</i></button></div></section>
        """
    )


def _knowledge_tab():
    gr.HTML(
        """
        <section class="help-section-heading"><span>REFERENCIA</span><h2>Glosario de estados</h2>
        <p>Significado operativo de las etiquetas usadas en el sistema.</p></section>
        """
    )
    badges = (
        status_badge("Disponible", StatusTone.SUCCESS),
        status_badge("En proceso", StatusTone.INFO),
        status_badge("Pendiente", StatusTone.WARNING),
        status_badge("Crítico", StatusTone.DANGER),
        status_badge("Inactivo", StatusTone.NEUTRAL),
    )
    gr.HTML(
        f"""
        <div class="status-glossary">
          <article>{badges[0]}<div><b>Disponible</b><span>El registro está activo y puede utilizarse en nuevas operaciones.</span></div></article>
          <article>{badges[1]}<div><b>En proceso</b><span>La operación inició y todavía no alcanza su estado final.</span></div></article>
          <article>{badges[2]}<div><b>Pendiente</b><span>Requiere una acción, revisión o autorización posterior.</span></div></article>
          <article>{badges[3]}<div><b>Crítico</b><span>Necesita atención prioritaria para evitar impacto operativo.</span></div></article>
          <article>{badges[4]}<div><b>Inactivo</b><span>Se conserva por trazabilidad, pero no admite nuevas operaciones.</span></div></article>
        </div>
        """
    )
    gr.HTML(
        """
        <section class="help-section-heading contextual"><span>PREGUNTAS FRECUENTES</span><h2>Respuestas rápidas</h2>
        <p>Consulta las dudas más comunes sobre inventario y operaciones.</p></section>
        """
    )
    faqs = (
        (
            "¿Por qué no puedo editar un producto?",
            "Tu rol puede tener acceso de solo lectura o el registro puede estar desactivado. Revisa el aviso superior de la ficha.",
        ),
        (
            "¿Qué ocurre al guardar un borrador?",
            "La maqueta conserva visualmente el flujo. La persistencia de borradores se conectará en la etapa de backend.",
        ),
        (
            "¿Cómo se revierte un movimiento?",
            "Abre el detalle, selecciona Revertir e indica un motivo. La reversión crea un movimiento compensatorio.",
        ),
        (
            "¿Cómo limpio los filtros de una tabla?",
            "Usa Limpiar filtros en la barra superior. La tabla volverá a la primera página y mostrará todos los registros.",
        ),
        (
            "¿Dónde encuentro un reporte descargado?",
            "La pantalla de exportación prepara el archivo y el navegador gestiona la carpeta de descarga.",
        ),
        (
            "¿Cómo cierro una sesión en otro dispositivo?",
            "Ve a Configuración, abre Seguridad y utiliza Cerrar junto al dispositivo correspondiente.",
        ),
    )
    for question, answer in faqs:
        with gr.Accordion(question, open=False, elem_classes=["faq-item"]):
            gr.Markdown(answer)


def _shortcuts_tab():
    gr.HTML(
        """
        <section class="help-section-heading"><span>PRODUCTIVIDAD</span><h2>Atajos de teclado</h2>
        <p>Combinaciones sugeridas para navegar y operar con rapidez.</p></section>
        <div class="shortcut-groups">
          <section><header><span>NAVEGACIÓN</span><h3>Ir a una sección</h3></header>
          <div><span>Abrir búsqueda global</span><kbd>Ctrl</kbd><i>+</i><kbd>K</kbd></div>
          <div><span>Ir al resumen</span><kbd>G</kbd><i>luego</i><kbd>H</kbd></div>
          <div><span>Ir a inventario</span><kbd>G</kbd><i>luego</i><kbd>I</kbd></div>
          <div><span>Abrir ayuda</span><kbd>?</kbd></div></section>
          <section><header><span>FORMULARIOS</span><h3>Captura y confirmación</h3></header>
          <div><span>Guardar borrador</span><kbd>Ctrl</kbd><i>+</i><kbd>S</kbd></div>
          <div><span>Continuar al siguiente paso</span><kbd>Alt</kbd><i>+</i><kbd>→</kbd></div>
          <div><span>Volver al paso anterior</span><kbd>Alt</kbd><i>+</i><kbd>←</kbd></div>
          <div><span>Cerrar modal</span><kbd>Esc</kbd></div></section>
          <section><header><span>TABLAS</span><h3>Datos y selección</h3></header>
          <div><span>Enfocar filtros</span><kbd>F</kbd></div>
          <div><span>Seleccionar fila enfocada</span><kbd>Espacio</kbd></div>
          <div><span>Página siguiente</span><kbd>Alt</kbd><i>+</i><kbd>↓</kbd></div>
          <div><span>Exportar</span><kbd>Ctrl</kbd><i>+</i><kbd>E</kbd></div></section>
        </div>
        <div class="shortcut-note"><b>Nota de la maqueta</b><span>Los atajos muestran la especificación visual; su escucha global se conectará después.</span></div>
        """
    )


def _about_support_tab(role: str):
    with gr.Row(elem_classes=["about-support-grid"]):
        gr.HTML(
            f"""
            <section class="panel about-system"><div class="about-mark">A</div>
            <span>ACERCA DEL SISTEMA</span><h2>Almacén · Control de inventario</h2>
            <p>Interfaz multi-almacén diseñada para existencias, movimientos, solicitudes y reportes.</p>
            <dl><div><dt>Interfaz</dt><dd>Python + Gradio</dd></div><div><dt>Rol actual</dt><dd>{escape(role)}</dd></div>
            <div><dt>Diseño</dt><dd>Sistema semántico</dd></div><div><dt>Entorno</dt><dd>Demostración frontend</dd></div></dl>
            <footer><span>Documentación visual integrada</span><b>Estado estable</b></footer></section>
            """,
            scale=1,
        )
        with gr.Column(scale=2, elem_classes=["panel", "support-form"]):
            gr.HTML(
                '<header><div><span>CONTACTO Y SOPORTE</span><h2>¿Cómo podemos ayudarte?</h2></div></header>'
            )
            with gr.Row():
                topic = dashboard_dropdown(
                    [
                        "Consulta general",
                        "Problema de acceso",
                        "Inventario o movimiento",
                        "Reporte",
                        "Sugerencia",
                    ],
                    value="Consulta general",
                    label="Tema *",
                )
                priority = dashboard_dropdown(
                    ["Normal", "Alta", "Urgente"],
                    value="Normal",
                    label="Prioridad",
                )
            detail = gr.Textbox(
                label="Describe tu consulta *",
                lines=5,
                placeholder="Incluye la pantalla, folio y pasos realizados.",
                info="No incluyas contraseñas ni información sensible.",
            )
            gr.File(label="Adjuntar captura o evidencia", file_count="multiple")
            with gr.Row(elem_classes=["support-actions"]):
                gr.Button("Consultar documentación")
                send = gr.Button("Preparar solicitud", variant="primary")
            result = gr.HTML()
            send.click(
                support_confirmation,
                inputs=[topic, detail],
                outputs=[result],
            )
    gr.HTML(
        """
        <div class="support-channels"><article><b>Centro de ayuda</b><span>Disponible dentro del sistema</span></article>
        <article><b>Horario de atención</b><span>Lunes a viernes · 08:00–18:00</span></article>
        <article><b>Tiempo objetivo</b><span>Normal 8 h · Alta 2 h · Urgente 30 min</span></article></div>
        """
    )


def help_center_page(role: str):
    page_header(
        "AYUDA Y EXPERIENCIA INICIAL",
        "Centro de ayuda",
        "Aprende a usar el sistema, consulta conceptos y prepara una solicitud de soporte.",
    )
    with gr.Tabs(elem_classes=["help-workspace"]):
        with gr.Tab("Primeros pasos"):
            _onboarding_tab(role)
        with gr.Tab("Glosario y FAQ"):
            _knowledge_tab()
        with gr.Tab("Atajos"):
            _shortcuts_tab()
        with gr.Tab("Acerca y soporte"):
            _about_support_tab(role)
