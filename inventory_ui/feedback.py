"""Sistema unificado de estados para pantallas, tablas y operaciones."""

from dataclasses import dataclass
from enum import StrEnum
from html import escape

import gradio as gr

from .controls import dashboard_dropdown

from .design_system import IconName, icon


class InterfaceState(StrEnum):
    LOADING = "loading"
    EMPTY_TABLE = "empty-table"
    NO_RESULTS = "no-results"
    GENERAL_ERROR = "general-error"
    VALIDATION_ERROR = "validation-error"
    ACCESS_DENIED = "access-denied"
    SESSION_EXPIRED = "session-expired"
    CONNECTION_ERROR = "connection-error"
    SUCCESS = "success"
    PARTIAL = "partial"
    READ_ONLY = "read-only"
    INACTIVE_RECORD = "inactive-record"


@dataclass(frozen=True)
class StateSpec:
    label: str
    eyebrow: str
    title: str
    detail: str
    tone: str
    icon_name: IconName
    action: str = ""
    secondary_action: str = ""


STATE_SPECS = {
    InterfaceState.LOADING: StateSpec(
        "Cargando",
        "PROCESANDO",
        "Cargando información",
        "Estamos consultando los datos más recientes. Esto puede tomar unos segundos.",
        "info",
        IconName.CHART,
    ),
    InterfaceState.EMPTY_TABLE: StateSpec(
        "Tabla vacía",
        "SIN REGISTROS",
        "Aún no hay registros",
        "Los nuevos registros aparecerán aquí cuando se capture la primera operación.",
        "neutral",
        IconName.AUDIT,
        "Crear registro",
    ),
    InterfaceState.NO_RESULTS: StateSpec(
        "Sin resultados",
        "BÚSQUEDA COMPLETADA",
        "No encontramos coincidencias",
        "Prueba con otro término o elimina algunos filtros para ampliar la búsqueda.",
        "neutral",
        IconName.SEARCH,
        "Limpiar filtros",
    ),
    InterfaceState.GENERAL_ERROR: StateSpec(
        "Error general",
        "NO PUDIMOS COMPLETAR LA ACCIÓN",
        "Ocurrió un problema inesperado",
        "Tus datos no se modificaron. Intenta nuevamente o contacta a soporte si continúa.",
        "danger",
        IconName.WARNING,
        "Intentar de nuevo",
        "Ver detalles",
    ),
    InterfaceState.VALIDATION_ERROR: StateSpec(
        "Error de validación",
        "REVISA EL FORMULARIO",
        "Hay información que requiere atención",
        "Corrige los campos señalados antes de continuar.",
        "danger",
        IconName.WARNING,
        "Ir al primer error",
    ),
    InterfaceState.ACCESS_DENIED: StateSpec(
        "Acceso denegado",
        "PERMISO REQUERIDO",
        "No tienes acceso a esta pantalla",
        "Tu rol actual no permite consultar este módulo. Solicita acceso a un administrador.",
        "warning",
        IconName.WARNING,
        "Volver al inicio",
        "Solicitar acceso",
    ),
    InterfaceState.SESSION_EXPIRED: StateSpec(
        "Sesión vencida",
        "SESIÓN FINALIZADA",
        "Tu sesión ha vencido",
        "Por seguridad cerramos la sesión después de un periodo de inactividad.",
        "warning",
        IconName.USERS,
        "Iniciar sesión de nuevo",
    ),
    InterfaceState.CONNECTION_ERROR: StateSpec(
        "Error de conexión",
        "SIN CONEXIÓN",
        "No podemos conectar con el servicio",
        "Verifica tu conexión. Conservaremos los cambios locales mientras vuelves a intentar.",
        "danger",
        IconName.MOVEMENT,
        "Reintentar conexión",
    ),
    InterfaceState.SUCCESS: StateSpec(
        "Operación exitosa",
        "OPERACIÓN COMPLETADA",
        "Los cambios se guardaron correctamente",
        "El registro y su auditoría ya están actualizados.",
        "success",
        IconName.CHECK,
        "Ver registro",
    ),
    InterfaceState.PARTIAL: StateSpec(
        "Operación parcialmente completada",
        "REQUIERE SEGUIMIENTO",
        "La operación se completó parcialmente",
        "8 de 10 partidas se procesaron. Revisa las partidas pendientes antes de cerrar.",
        "warning",
        IconName.WARNING,
        "Revisar pendientes",
        "Descargar detalle",
    ),
    InterfaceState.READ_ONLY: StateSpec(
        "Modo de solo lectura",
        "SOLO CONSULTA",
        "Este registro está en modo de lectura",
        "Puedes consultar la información, pero tu rol no permite modificarla.",
        "info",
        IconName.AUDIT,
        "Solicitar edición",
    ),
    InterfaceState.INACTIVE_RECORD: StateSpec(
        "Registro eliminado o desactivado",
        "REGISTRO NO DISPONIBLE",
        "Este registro está desactivado",
        "Se conserva por trazabilidad, pero ya no puede utilizarse en nuevas operaciones.",
        "neutral",
        IconName.BOX,
        "Ver auditoría",
        "Restaurar registro",
    ),
}


def state_markup(
    state: InterfaceState | str,
    *,
    compact: bool = False,
    context: str = "",
    title: str = "",
    detail: str = "",
) -> str:
    current = InterfaceState(state)
    spec = STATE_SPECS[current]
    spinner = '<i class="state-spinner"></i>' if current == InterfaceState.LOADING else icon(spec.icon_name, 23)
    actions = ""
    if spec.action or spec.secondary_action:
        secondary = (
            f'<button class="secondary">{escape(spec.secondary_action)}</button>'
            if spec.secondary_action
            else ""
        )
        primary = (
            f"<button>{escape(spec.action)}</button>" if spec.action else ""
        )
        actions = f'<div class="state-actions">{secondary}{primary}</div>'
    context_markup = (
        f'<small class="state-context">{escape(context)}</small>'
        if context
        else ""
    )
    compact_class = " compact" if compact else ""
    role = "alert" if spec.tone == "danger" else "status"
    visible_title = title or spec.title
    visible_detail = detail or spec.detail
    return f"""
    <section class="interface-state interface-state--{spec.tone}{compact_class}" role="{role}">
      <div class="state-icon">{spinner}</div>
      <div class="state-copy"><span>{escape(spec.eyebrow)}</span>
      <strong>{escape(visible_title)}</strong><p>{escape(visible_detail)}</p>{context_markup}</div>
      {actions}
    </section>
    """


def inline_feedback(
    state: InterfaceState | str,
    title: str,
    detail: str = "",
) -> str:
    current = InterfaceState(state)
    spec = STATE_SPECS[current]
    return (
        f'<div class="inline-feedback inline-feedback--{spec.tone}" role="status">'
        f'<span>{icon(spec.icon_name, 16)}</span><div><strong>{escape(title)}</strong>'
        f"<small>{escape(detail)}</small></div></div>"
    )


def screen_state_host():
    """Global region available to every route inside a role shell."""
    return gr.HTML(
        value="",
        visible=False,
        elem_classes=["screen-state-host"],
    )


def update_state_preview(label: str):
    state = next(
        key for key, spec in STATE_SPECS.items() if spec.label == label
    )
    return state_markup(state)


def state_gallery():
    gr.HTML(
        """
        <section class="ds-showcase state-showcase-heading">
          <header><span>ESTADOS DE INTERFAZ</span><h2>Respuesta consistente en cada pantalla</h2></header>
          <p>Selecciona un escenario para revisar tono, jerarquía, explicación y acciones de recuperación.</p>
        </section>
        """
    )
    selector = dashboard_dropdown(
        [spec.label for spec in STATE_SPECS.values()],
        value=STATE_SPECS[InterfaceState.LOADING].label,
        label="Estado a visualizar",
        elem_classes=["state-selector"],
    )
    preview = gr.HTML(
        state_markup(InterfaceState.LOADING),
        elem_classes=["state-preview"],
    )
    selector.change(update_state_preview, inputs=[selector], outputs=[preview])
    with gr.Row(elem_classes=["state-compact-grid"]):
        for state in (
            InterfaceState.SUCCESS,
            InterfaceState.PARTIAL,
            InterfaceState.READ_ONLY,
            InterfaceState.INACTIVE_RECORD,
        ):
            gr.HTML(state_markup(state, compact=True))


def empty_state(
    title: str = "Sin resultados",
    detail: str = "No encontramos registros con los filtros actuales.",
):
    return gr.HTML(
        state_markup(
            InterfaceState.NO_RESULTS,
            title=title,
            detail=detail,
        ),
        elem_classes=["feedback-state-host"],
    )


def loading_state(detail: str = "Cargando información..."):
    return gr.HTML(
        state_markup(InterfaceState.LOADING, detail=detail),
        elem_classes=["feedback-state-host"],
    )


def error_state(detail: str = "No fue posible completar la operación."):
    return gr.HTML(
        state_markup(InterfaceState.GENERAL_ERROR, detail=detail),
        elem_classes=["feedback-state-host"],
    )


def access_denied_state():
    return gr.HTML(
        state_markup(InterfaceState.ACCESS_DENIED),
        elem_classes=["feedback-state-host"],
    )
