"""Centro visual de configuración, permisos y seguridad."""

from html import escape

import gradio as gr

from .controls import dashboard_dropdown

from .feedback import InterfaceState, inline_feedback, state_markup


PERMISSION_ROWS = {
    "Administrador": [
        ["Inventario", "Permitido", "Permitido", "Permitido", "Permitido", "Todos"],
        ["Movimientos", "Permitido", "Permitido", "Permitido", "Permitido", "Todos"],
        ["Reportes", "Permitido", "Permitido", "Permitido", "Permitido", "Todos"],
        ["Usuarios", "Permitido", "Permitido", "Permitido", "Permitido", "Todos"],
        ["Configuración", "Permitido", "Permitido", "Permitido", "Permitido", "Global"],
    ],
    "Trabajador": [
        ["Inventario", "Permitido", "Denegado", "Denegado", "Denegado", "Asignados"],
        ["Movimientos", "Permitido", "Permitido", "Solo asignados", "Denegado", "Asignados"],
        ["Reportes", "Solo lectura", "Denegado", "Denegado", "Denegado", "Operativos"],
        ["Usuarios", "Denegado", "Denegado", "Denegado", "Denegado", "—"],
        ["Configuración", "Solo cuenta", "Denegado", "Solo cuenta", "Denegado", "Personal"],
    ],
    "Cliente": [
        ["Productos", "Permitido", "Denegado", "Denegado", "Denegado", "Catálogo"],
        ["Solicitudes", "Permitido", "Permitido", "Borradores", "Borradores", "Propias"],
        ["Reportes", "Denegado", "Denegado", "Denegado", "Denegado", "—"],
        ["Usuarios", "Denegado", "Denegado", "Denegado", "Denegado", "—"],
        ["Configuración", "Solo cuenta", "Denegado", "Solo cuenta", "Denegado", "Personal"],
    ],
}


def warehouse_assignment_markup(role: str) -> str:
    assignments = {
        "Administrador": [
            ("CE", "Almacén Central", "Acceso completo", "Principal"),
            ("NO", "Almacén Norte", "Acceso completo", "Asignado"),
            ("SU", "Almacén Sur", "Acceso completo", "Asignado"),
        ],
        "Trabajador": [
            ("CE", "Almacén Central", "Operación y conteos", "Principal"),
            ("NO", "Almacén Norte", "Solo transferencias", "Temporal"),
        ],
        "Cliente": [
            ("CE", "Almacén Central", "Solicitudes y entregas", "Preferido"),
        ],
    }[role]
    cards = "".join(
        f"""
        <article><i>{code}</i><div><b>{name}</b><span>{scope}</span></div>
        <strong>{badge}</strong></article>
        """
        for code, name, scope, badge in assignments
    )
    return (
        '<section class="warehouse-assignment-list">'
        f"{cards}</section>"
    )


def update_role_permissions(role: str):
    return (
        gr.update(value=PERMISSION_ROWS[role]),
        warehouse_assignment_markup(role),
    )


def settings_feedback(label: str) -> str:
    return inline_feedback(
        InterfaceState.SUCCESS,
        f"{label} actualizado en la maqueta.",
        "Los cambios se conectarán a persistencia en una etapa posterior.",
    )


def password_strength(value: str | None) -> str:
    password = value or ""
    score = sum(
        (
            len(password) >= 10,
            any(character.isupper() for character in password),
            any(character.islower() for character in password),
            any(character.isdigit() for character in password),
            any(not character.isalnum() for character in password),
        )
    )
    label = "Débil" if score < 3 else "Media" if score < 5 else "Fuerte"
    tone = "danger" if score < 3 else "warning" if score < 5 else "success"
    width = max(8, score * 20)
    return (
        f'<div class="password-strength password-strength--{tone}">'
        f'<i><em style="width:{width}%"></em></i><span>Seguridad: {label}</span></div>'
    )


def validate_password_change(
    current: str | None,
    new: str | None,
    confirmation: str | None,
) -> str:
    if not current:
        return inline_feedback(
            InterfaceState.VALIDATION_ERROR,
            "Ingresa la contraseña actual.",
            "Este campo es obligatorio para confirmar tu identidad.",
        )
    if len(new or "") < 10:
        return inline_feedback(
            InterfaceState.VALIDATION_ERROR,
            "La nueva contraseña es demasiado corta.",
            "Utiliza al menos 10 caracteres.",
        )
    if new != confirmation:
        return inline_feedback(
            InterfaceState.VALIDATION_ERROR,
            "Las contraseñas no coinciden.",
            "Vuelve a escribir la confirmación.",
        )
    return inline_feedback(
        InterfaceState.SUCCESS,
        "Cambio de contraseña preparado.",
        "En la maqueta no se modifica ninguna credencial real.",
    )


def _permissions_tab(role: str):
    role_value = role if role in PERMISSION_ROWS else "Cliente"
    gr.HTML(
        """
        <section class="settings-section-heading"><span>CONTROL DE ACCESO</span><h2>Matriz rol–permiso</h2>
        <p>Compara acciones permitidas y alcance efectivo para cada módulo.</p></section>
        """
    )
    role_selector = gr.Radio(
        list(PERMISSION_ROWS),
        value=role_value,
        label="Rol",
        interactive=role == "Administrador",
        elem_classes=["permission-role-selector"],
    )
    if role != "Administrador":
        gr.HTML(
            state_markup(
                InterfaceState.READ_ONLY,
                compact=True,
                context=f"Permisos efectivos · {role}",
            )
        )
    permission_table = gr.Dataframe(
        value=PERMISSION_ROWS[role_value],
        headers=["Módulo", "Consultar", "Crear", "Editar", "Eliminar", "Alcance"],
        interactive=False,
        elem_classes=[
            "data-table",
            "data-table--comfortable",
            "permission-matrix",
        ],
    )
    with gr.Row(elem_classes=["settings-split"]):
        with gr.Column(scale=2, elem_classes=["panel", "warehouse-settings"]):
            gr.HTML(
                '<header><div><span>ALMACENES</span><h2>Asignación y alcance</h2></div></header>'
            )
            assignment_preview = gr.HTML(
                warehouse_assignment_markup(role_value)
            )
            assignments = gr.CheckboxGroup(
                ["Central", "Norte", "Sur"],
                value=(
                    ["Central", "Norte", "Sur"]
                    if role_value == "Administrador"
                    else ["Central"]
                ),
                label="Almacenes asignados",
                interactive=role == "Administrador",
            )
        with gr.Column(scale=1, elem_classes=["panel", "permission-editor"]):
            gr.HTML(
                '<header><div><span>EDICIÓN RÁPIDA</span><h2>Permisos del módulo</h2></div></header>'
            )
            dashboard_dropdown(
                ["Inventario", "Movimientos", "Reportes", "Usuarios", "Configuración"],
                value="Inventario",
                label="Módulo",
                interactive=role == "Administrador",
            )
            gr.CheckboxGroup(
                ["Consultar", "Crear", "Editar", "Eliminar", "Exportar"],
                value=["Consultar", "Crear", "Editar", "Eliminar", "Exportar"]
                if role == "Administrador"
                else ["Consultar"],
                label="Acciones",
                interactive=role == "Administrador",
            )
            save_permissions = gr.Button(
                "Guardar permisos",
                variant="primary",
                interactive=role == "Administrador",
            )
            permission_message = gr.HTML()
    role_selector.change(
        update_role_permissions,
        inputs=[role_selector],
        outputs=[permission_table, assignment_preview],
    )
    save_permissions.click(
        lambda: settings_feedback("Permisos y almacenes"),
        outputs=[permission_message],
    )


def _inventory_rules_tab():
    gr.HTML(
        """
        <section class="settings-section-heading"><span>INVENTARIO Y OPERACIÓN</span><h2>Políticas de existencias</h2>
        <p>Configura niveles objetivo y reglas para proteger cada operación.</p></section>
        """
    )
    with gr.Tabs():
        with gr.Tab("Mínimos y máximos"):
            with gr.Row(elem_classes=["minimum-config-summary"]):
                gr.HTML('<article><span>Productos configurados</span><b>428</b><small>96% del catálogo</small></article>')
                gr.HTML('<article><span>Bajo mínimo</span><b>18</b><small>6 casos críticos</small></article>')
                gr.HTML('<article><span>Sobre máximo</span><b>7</b><small>Revisión sugerida</small></article>')
            gr.Dataframe(
                value=[
                    ["FER-2048", "Taladro modelo X2", "Central", 20, 80, 4, "Bajo mínimo"],
                    ["SEG-1140", "Guantes de carnaza", "Norte", 50, 240, 12, "Bajo mínimo"],
                    ["ELE-0328", "Cable THW calibre 12", "Central", 80, 400, 184, "Dentro de rango"],
                    ["SEG-0451", "Casco industrial blanco", "Sur", 30, 150, 92, "Dentro de rango"],
                ],
                headers=["SKU", "Producto", "Almacén", "Mínimo", "Máximo", "Actual", "Estado"],
                interactive=False,
                elem_classes=["data-table", "data-table--comfortable", "min-max-table"],
            )
            with gr.Accordion("Editar límites seleccionados", open=False):
                with gr.Row():
                    dashboard_dropdown(
                        ["FER-2048 · Taladro modelo X2", "SEG-1140 · Guantes de carnaza"],
                        label="Producto *",
                    )
                    dashboard_dropdown(["Central", "Norte", "Sur"], label="Almacén *")
                    gr.Number(label="Mínimo *", value=20, minimum=0)
                    gr.Number(label="Máximo *", value=80, minimum=1)
                save_limits = gr.Button("Guardar límites", variant="primary")
                limits_message = gr.HTML()
                save_limits.click(
                    lambda: settings_feedback("Límites de inventario"),
                    outputs=[limits_message],
                )
        with gr.Tab("Tipos de movimiento"):
            gr.HTML(
                """
                <div class="movement-type-grid">
                  <article class="active"><i>EN</i><div><b>Entrada</b><span>Incrementa existencias por compra o devolución.</span></div><strong>Activo</strong></article>
                  <article class="active"><i>SA</i><div><b>Salida</b><span>Reduce existencias por consumo o entrega.</span></div><strong>Activo</strong></article>
                  <article class="active"><i>TR</i><div><b>Transferencia</b><span>Mueve productos entre almacenes.</span></div><strong>Activo</strong></article>
                  <article><i>AJ</i><div><b>Ajuste</b><span>Corrige diferencias con autorización.</span></div><strong>Restringido</strong></article>
                </div>
                """
            )
            active_types = gr.CheckboxGroup(
                ["Entrada", "Salida", "Transferencia", "Ajuste"],
                value=["Entrada", "Salida", "Transferencia", "Ajuste"],
                label="Tipos habilitados",
            )
            with gr.Accordion("Crear tipo personalizado", open=False):
                with gr.Row():
                    gr.Textbox(label="Nombre *", placeholder="Devolución a proveedor")
                    gr.Textbox(label="Código *", placeholder="DEV")
                    dashboard_dropdown(
                        ["Incrementa", "Reduce", "Neutro"],
                        label="Efecto en existencias",
                    )
                    gr.Checkbox(label="Requiere autorización", value=True)
                gr.Button("Agregar tipo", variant="primary")
        with gr.Tab("Reglas de operación"):
            with gr.Row(elem_classes=["operation-rule-grid"]):
                with gr.Column(elem_classes=["panel"]):
                    gr.HTML('<header><div><span>VALIDACIÓN</span><h2>Reglas de existencias</h2></div></header>')
                    gr.Checkbox(label="Bloquear salidas sin existencia", value=True)
                    gr.Checkbox(label="Advertir al llegar al mínimo", value=True)
                    gr.Checkbox(label="Bloquear transferencias al mismo almacén", value=True)
                    gr.Checkbox(label="Exigir lote para productos controlados", value=False)
                with gr.Column(elem_classes=["panel"]):
                    gr.HTML('<header><div><span>AUTORIZACIÓN</span><h2>Controles por monto</h2></div></header>')
                    gr.Number(label="Autorizar ajustes mayores a", value=10000, minimum=0)
                    gr.Number(label="Autorizar salidas mayores a unidades", value=500, minimum=1)
                    dashboard_dropdown(
                        ["Administrador", "Supervisor", "Responsable de almacén"],
                        value="Administrador",
                        label="Rol autorizador",
                    )
            save_rules = gr.Button("Guardar reglas de operación", variant="primary")
            rules_message = gr.HTML()
            save_rules.click(
                lambda: settings_feedback("Reglas de operación"),
                outputs=[rules_message],
            )


def _notifications_tab(role: str):
    gr.HTML(
        """
        <section class="settings-section-heading"><span>COMUNICACIÓN</span><h2>Preferencias de notificación</h2>
        <p>Elige qué eventos quieres recibir y por qué canal.</p></section>
        """
    )
    with gr.Row(elem_classes=["notification-settings-grid"]):
        with gr.Column(scale=2, elem_classes=["panel"]):
            gr.HTML('<header><div><span>EVENTOS</span><h2>Notificar cuando</h2></div></header>')
            options = [
                "Stock por debajo del mínimo",
                "Movimiento pendiente de autorización",
                "Transferencia enviada o recibida",
                "Incidencia asignada o vencida",
                "Solicitud aprobada o lista para entrega",
                "Reporte programado disponible",
            ]
            default = (
                options
                if role == "Administrador"
                else options[2:5]
            )
            gr.CheckboxGroup(options, value=default, label="Eventos")
        with gr.Column(scale=1, elem_classes=["panel"]):
            gr.HTML('<header><div><span>CANALES</span><h2>Entrega y frecuencia</h2></div></header>')
            gr.Checkbox(label="Dentro de la aplicación", value=True)
            gr.Checkbox(label="Correo electrónico", value=True)
            gr.Checkbox(label="Resumen diario", value=False)
            dashboard_dropdown(
                ["Inmediata", "Cada hora", "Resumen diario"],
                value="Inmediata",
                label="Frecuencia",
            )
            with gr.Row():
                gr.Textbox(label="No molestar desde", value="20:00")
                gr.Textbox(label="Hasta", value="07:00")
    save_notifications = gr.Button(
        "Guardar preferencias",
        variant="primary",
    )
    notification_message = gr.HTML()
    save_notifications.click(
        lambda: settings_feedback("Preferencias de notificación"),
        outputs=[notification_message],
    )


def _security_tab(role: str):
    gr.HTML(
        """
        <section class="settings-section-heading"><span>SEGURIDAD DE CUENTA</span><h2>Acceso y sesiones</h2>
        <p>Administra tus credenciales y revisa dónde está abierta la cuenta.</p></section>
        """
    )
    with gr.Row(elem_classes=["account-security-grid"]):
        gr.HTML(
            f"""
            <section class="panel security-overview"><div class="security-shield">✓</div>
            <h2>Protección activa</h2><p>La cuenta cumple 4 de 5 recomendaciones.</p>
            <dl><div><dt>Rol</dt><dd>{escape(role)}</dd></div><div><dt>Último cambio</dt><dd>Hace 46 días</dd></div>
            <div><dt>Inicio reciente</dt><dd>Hoy, 10:42</dd></div><div><dt>Intentos fallidos</dt><dd>0</dd></div></dl></section>
            """,
            scale=1,
        )
        with gr.Column(scale=2, elem_classes=["panel", "security-controls"]):
            gr.HTML('<header><div><span>PROTECCIONES</span><h2>Controles de la cuenta</h2></div></header>')
            gr.Checkbox(label="Alertas de inicio de sesión", value=True)
            gr.Checkbox(label="Confirmar operaciones críticas con contraseña", value=True)
            gr.Checkbox(label="Autenticación en dos pasos", value=False)
            gr.HTML(
                '<div class="security-recommendation"><b>Recomendación</b><span>Activa la autenticación en dos pasos para completar la protección.</span></div>'
            )
    with gr.Row(elem_classes=["settings-split"]):
        with gr.Column(elem_classes=["panel", "password-form"]):
            gr.HTML('<header><div><span>CONTRASEÑA</span><h2>Cambiar contraseña</h2></div></header>')
            current = gr.Textbox(label="Contraseña actual *", type="password")
            new = gr.Textbox(
                label="Nueva contraseña *",
                type="password",
                info="Mínimo 10 caracteres, mayúscula, número y símbolo.",
            )
            strength = gr.HTML(password_strength(""))
            new.input(password_strength, inputs=[new], outputs=[strength])
            confirmation = gr.Textbox(
                label="Confirmar nueva contraseña *",
                type="password",
            )
            change = gr.Button("Cambiar contraseña", variant="primary")
            password_message = gr.HTML()
            change.click(
                validate_password_change,
                inputs=[current, new, confirmation],
                outputs=[password_message],
            )
        with gr.Column(elem_classes=["panel", "active-sessions"]):
            gr.HTML('<header><div><span>SESIONES ACTIVAS</span><h2>Dispositivos conectados</h2></div></header>')
            gr.HTML(
                """
                <article class="current"><i>PC</i><div><b>Chrome · Windows</b><span>Ciudad de México · Sesión actual</span><small>Activa ahora</small></div><strong>Actual</strong></article>
                <article><i>MB</i><div><b>Safari · iPhone</b><span>Ciudad de México · Red móvil</span><small>Hace 2 horas</small></div><button>Cerrar</button></article>
                <article><i>TB</i><div><b>Chrome · Tablet</b><span>Almacén Central · Wi-Fi</span><small>Ayer, 16:28</small></div><button>Cerrar</button></article>
                """
            )
            close_sessions = gr.Button(
                "Cerrar todas las demás sesiones",
                variant="stop",
            )
            session_message = gr.HTML()
            close_sessions.click(
                lambda: settings_feedback("Cierre de sesiones"),
                outputs=[session_message],
            )


def settings_workspace(role: str):
    with gr.Tabs(elem_classes=["settings-workspace"]):
        with gr.Tab("Permisos y almacenes"):
            _permissions_tab(role)
        if role == "Administrador":
            with gr.Tab("Inventario y operación"):
                _inventory_rules_tab()
        with gr.Tab("Notificaciones"):
            _notifications_tab(role)
        with gr.Tab("Seguridad"):
            _security_tab(role)
