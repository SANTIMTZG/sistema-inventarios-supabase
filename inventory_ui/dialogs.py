"""Diálogos modales reutilizables para operaciones de inventario."""

from dataclasses import dataclass
from enum import StrEnum

import gradio as gr

from .controls import dashboard_dropdown

from .components import frontend_confirmation
from .design_system import IconName, icon, status_badge


class DialogTone(StrEnum):
    DANGER = "danger"
    WARNING = "warning"
    SUCCESS = "success"
    INFO = "info"
    NEUTRAL = "neutral"


@dataclass(frozen=True)
class DialogSpec:
    key: str
    trigger_label: str
    eyebrow: str
    title: str
    description: str
    confirm_label: str
    tone: DialogTone
    icon_name: IconName
    cancel_label: str = "Cancelar"
    secondary_label: str = ""


@dataclass
class DialogParts:
    modal: gr.Group
    close: gr.Button
    cancel: gr.Button
    confirm: gr.Button | None
    secondary: gr.Button | None


DIALOG_SPECS = (
    DialogSpec(
        "delete",
        "Confirmar eliminación",
        "ACCIÓN DESTRUCTIVA",
        "¿Eliminar producto?",
        "Taladro modelo X2 se quitará del catálogo. Esta acción no se puede deshacer.",
        "Eliminar producto",
        DialogTone.DANGER,
        IconName.WARNING,
    ),
    DialogSpec(
        "deactivate",
        "Confirmar desactivación",
        "CAMBIO DE ESTADO",
        "¿Desactivar usuario?",
        "Diego Santos perderá acceso al sistema, pero su actividad histórica se conservará.",
        "Desactivar usuario",
        DialogTone.WARNING,
        IconName.USERS,
    ),
    DialogSpec(
        "movement",
        "Confirmar movimiento",
        "VALIDAR OPERACIÓN",
        "Confirmar entrada OC-10928",
        "Revisa almacén, partidas y cantidades antes de continuar.",
        "Confirmar movimiento",
        DialogTone.INFO,
        IconName.MOVEMENT,
    ),
    DialogSpec(
        "commit",
        "Confirmar commit",
        "TRANSACCIÓN PREPARADA",
        "Aplicar cambios al inventario",
        "El commit actualizará existencias y registrará la operación en auditoría.",
        "Ejecutar commit",
        DialogTone.SUCCESS,
        IconName.CHECK,
    ),
    DialogSpec(
        "rollback",
        "Confirmar rollback",
        "REVERTIR TRANSACCIÓN",
        "¿Ejecutar rollback?",
        "Los cambios sin confirmar volverán a su estado anterior.",
        "Ejecutar rollback",
        DialogTone.DANGER,
        IconName.WARNING,
    ),
    DialogSpec(
        "cancel-request",
        "Cancelar solicitud",
        "SOLICITUD EN PREPARACIÓN",
        "Cancelar solicitud #P-1092",
        "El almacén detendrá la preparación y recibirá el motivo de cancelación.",
        "Cancelar solicitud",
        DialogTone.DANGER,
        IconName.AUDIT,
    ),
    DialogSpec(
        "reverse-movement",
        "Revertir movimiento",
        "MOVIMIENTO CONFIRMADO",
        "Revertir OC-10928",
        "Se creará un movimiento compensatorio; el registro original permanecerá intacto.",
        "Crear reversión",
        DialogTone.WARNING,
        IconName.MOVEMENT,
    ),
    DialogSpec(
        "close-incident",
        "Cerrar incidencia",
        "RESOLUCIÓN",
        "Cerrar incidencia INC-204",
        "Confirma el resultado del conteo y documenta la resolución.",
        "Resolver y cerrar",
        DialogTone.SUCCESS,
        IconName.CHECK,
    ),
    DialogSpec(
        "unsaved",
        "Cambios sin guardar",
        "CAMBIOS PENDIENTES",
        "Hay cambios sin guardar",
        "Si sales ahora, perderás las modificaciones realizadas en este formulario.",
        "Guardar cambios",
        DialogTone.WARNING,
        IconName.WARNING,
        cancel_label="Seguir editando",
        secondary_label="Descartar cambios",
    ),
    DialogSpec(
        "quick-view",
        "Vista rápida de registro",
        "VISTA RÁPIDA",
        "Taladro modelo X2",
        "Consulta la información esencial sin abandonar la pantalla actual.",
        "",
        DialogTone.NEUTRAL,
        IconName.BOX,
        cancel_label="Cerrar",
    ),
)


def _show_dialog():
    return gr.update(visible=True)


def _hide_dialog():
    return gr.update(visible=False)


def _confirm_dialog(label: str):
    return gr.update(visible=False), frontend_confirmation(label)


def _dialog_body(key: str):
    if key == "delete":
        gr.HTML(
            """
            <div class="dialog-record"><i>TX</i><div><b>Taladro modelo X2</b>
            <span>FER-2048 · Herramientas</span></div></div>
            <div class="dialog-callout danger"><b>Impacto</b><span>El producto dejará de estar disponible en búsquedas y solicitudes.</span></div>
            """
        )
        gr.Textbox(label='Escribe "ELIMINAR" para confirmar', placeholder="ELIMINAR")
    elif key == "deactivate":
        gr.HTML(
            """
            <div class="dialog-record"><i>DS</i><div><b>Diego Santos</b>
            <span>Trabajador · Almacén Central</span></div><strong>Activo</strong></div>
            <ul class="dialog-checklist"><li>Se cerrarán sus sesiones activas.</li>
            <li>Sus movimientos y auditoría se conservarán.</li><li>Podrá reactivarse posteriormente.</li></ul>
            """
        )
    elif key == "movement":
        gr.HTML(
            """
            <div class="dialog-summary-grid"><div><span>TIPO</span><b>Entrada</b></div>
            <div><span>DESTINO</span><b>Central</b></div><div><span>PARTIDAS</span><b>3</b></div>
            <div><span>UNIDADES</span><b>240</b></div></div>
            <div class="dialog-ledger"><div><span>Taladro modelo X2</span><b>+20</b></div>
            <div><span>Guantes de carnaza</span><b>+120</b></div>
            <div><span>Casco industrial</span><b>+100</b></div></div>
            """
        )
    elif key == "commit":
        gr.HTML(
            f"""
            <div class="dialog-transaction"><div><i></i><span><b>Transacción lista</b>
            <small>TX-2025-11-10928</small></span>{status_badge("Validada", "success")}</div>
            <dl><div><dt>Operaciones</dt><dd>3 inserciones</dd></div>
            <div><dt>Existencias</dt><dd>+240 unidades</dd></div>
            <div><dt>Auditoría</dt><dd>1 registro</dd></div></dl></div>
            """
        )
    elif key == "rollback":
        gr.HTML(
            """
            <div class="dialog-callout danger"><b>Los cambios preparados se descartarán</b>
            <span>La transacción TX-2025-11-10928 volverá al último estado estable.</span></div>
            """
        )
        gr.Textbox(label="Motivo del rollback", lines=3, placeholder="Describe por qué se revierte la transacción")
    elif key == "cancel-request":
        gr.HTML(
            """
            <div class="dialog-record"><i>P</i><div><b>Solicitud #P-1092</b>
            <span>12 artículos · 72% preparada</span></div><strong>En preparación</strong></div>
            """
        )
        dashboard_dropdown(
            ["Ya no se requiere", "Datos incorrectos", "Solicitud duplicada", "Otro"],
            label="Motivo",
        )
        gr.Textbox(label="Comentario para el almacén", lines=2)
    elif key == "reverse-movement":
        gr.HTML(
            """
            <div class="dialog-reversal"><article><span>ORIGINAL</span><b>OC-10928</b>
            <small>Entrada · +240 unidades</small></article><em>→</em>
            <article><span>COMPENSATORIO</span><b>REV-10928</b>
            <small>Salida · -240 unidades</small></article></div>
            <div class="dialog-callout warning"><b>Trazabilidad protegida</b>
            <span>Ambos movimientos quedarán vinculados en auditoría.</span></div>
            """
        )
        dashboard_dropdown(
            ["Captura incorrecta", "Recepción duplicada", "Documento cancelado", "Otro"],
            label="Motivo de reversión",
        )
    elif key == "close-incident":
        gr.HTML(
            """
            <div class="dialog-record"><i>IN</i><div><b>INC-204 · Diferencia en conteo</b>
            <span>Taladro modelo X2 · Prioridad alta</span></div></div>
            """
        )
        dashboard_dropdown(
            ["Ajuste autorizado", "Error de ubicación", "Error de captura", "Sin diferencia"],
            label="Resultado",
        )
        gr.Textbox(label="Notas de resolución", lines=3)
        gr.Checkbox(label="El conteo físico fue verificado", value=True)
    elif key == "unsaved":
        gr.HTML(
            """
            <div class="dialog-dirty-list"><div><i></i><span><b>Descripción</b>
            <small>Texto modificado</small></span></div><div><i></i><span><b>Stock mínimo</b>
            <small>20 → 24 piezas</small></span></div><div><i></i><span><b>Proveedor principal</b>
            <small>Selección actualizada</small></span></div></div>
            """
        )
    elif key == "quick-view":
        gr.HTML(
            f"""
            <div class="quick-record-hero"><div class="detail-avatar">{icon(IconName.BOX, 26)}</div>
            <div><span>FER-2048 · HERRAMIENTAS</span><h3>Taladro modelo X2</h3>
            <p>Taladro profesional de 13 mm, 850 W.</p></div>{status_badge("Stock crítico", "danger")}</div>
            <div class="dialog-summary-grid quick"><div><span>EXISTENCIA</span><b>23 unidades</b></div>
            <div><span>STOCK MÍNIMO</span><b>20 piezas</b></div><div><span>COSTO</span><b>$2,480.00</b></div>
            <div><span>ALMACENES</span><b>3 ubicaciones</b></div></div>
            <div class="quick-stock"><div><span>Central</span><b class="danger">4</b></div>
            <div><span>Norte</span><b>11</b></div><div><span>Sur</span><b>8</b></div></div>
            """
        )


def modal_dialog(spec: DialogSpec) -> DialogParts:
    with gr.Group(
        visible=False,
        elem_classes=["modal-backdrop", "operation-modal"],
    ) as modal:
        with gr.Column(
            elem_classes=["operation-dialog", f"operation-dialog--{spec.tone.value}"]
        ):
            with gr.Row(elem_classes=["operation-dialog-topbar"]):
                gr.HTML(f'<span class="dialog-eyebrow">{spec.eyebrow}</span>')
                close = gr.Button("×", elem_classes=["dialog-close"])
            gr.HTML(
                f"""
                <div class="operation-dialog-heading">
                  <div class="operation-dialog-icon">{icon(spec.icon_name, 24)}</div>
                  <div><h2>{spec.title}</h2><p>{spec.description}</p></div>
                </div>
                """
            )
            with gr.Column(elem_classes=["operation-dialog-body"]):
                _dialog_body(spec.key)
            with gr.Row(elem_classes=["operation-dialog-actions"]):
                cancel = gr.Button(spec.cancel_label)
                secondary = (
                    gr.Button(spec.secondary_label, variant="secondary")
                    if spec.secondary_label
                    else None
                )
                confirm = (
                    gr.Button(
                        spec.confirm_label,
                        variant=(
                            "stop"
                            if spec.tone == DialogTone.DANGER
                            else "primary"
                        ),
                    )
                    if spec.confirm_label
                    else None
                )
    return DialogParts(modal, close, cancel, confirm, secondary)


def dialog_gallery():
    gr.HTML(
        """
        <section class="ds-showcase dialog-showcase-heading">
          <header><span>MODALES Y CONFIRMACIONES</span><h2>Operaciones críticas y contexto rápido</h2></header>
          <p>Abre cada variante para revisar jerarquía, tono semántico, datos de contexto y acciones.</p>
        </section>
        """
    )
    with gr.Row(elem_classes=["dialog-trigger-grid"]):
        triggers = [
            gr.Button(spec.trigger_label, elem_classes=["dialog-demo-trigger"])
            for spec in DIALOG_SPECS
        ]
    result = gr.Markdown(elem_classes=["dialog-demo-result"])

    for trigger, spec in zip(triggers, DIALOG_SPECS):
        parts = modal_dialog(spec)
        trigger.click(_show_dialog, outputs=[parts.modal])
        parts.close.click(_hide_dialog, outputs=[parts.modal])
        parts.cancel.click(_hide_dialog, outputs=[parts.modal])
        if parts.confirm:
            parts.confirm.click(
                lambda label=spec.trigger_label: _confirm_dialog(label),
                outputs=[parts.modal, result],
            )
        if parts.secondary:
            parts.secondary.click(
                lambda label=spec.secondary_label: _confirm_dialog(label),
                outputs=[parts.modal, result],
            )
