"""Pantallas profundas para consultar y editar registros individuales."""

from dataclasses import dataclass

import gradio as gr

from ..controls import dashboard_dropdown

from ..components import frontend_confirmation, page_header
from ..design_system import IconName, StatusTone, icon, status_badge
from ..feedback import InterfaceState, state_markup


@dataclass
class DetailActions:
    back: gr.Button
    primary: gr.Button | None = None


def detail_actions(back_label: str, primary_label: str = "") -> DetailActions:
    with gr.Row(elem_classes=["detail-actions"]):
        back = gr.Button(f"← {back_label}")
        primary = (
            gr.Button(primary_label, variant="primary") if primary_label else None
        )
    return DetailActions(back, primary)


def product_detail_page(role: str) -> DetailActions:
    page_header(
        "FICHA DE PRODUCTO",
        "Taladro modelo X2",
        "SKU FER-2048 · Herramientas eléctricas",
    )
    actions = detail_actions(
        "Volver al inventario",
        "Editar producto" if role == "Administrador" else "",
    )
    if role == "Cliente":
        gr.HTML(
            state_markup(
                InterfaceState.READ_ONLY,
                compact=True,
                context="Ficha de producto · permisos de cliente",
            )
        )
    gr.HTML(
        f"""
        <section class="detail-hero">
          <div class="detail-avatar">{icon(IconName.BOX, 28)}</div>
          <div><span>PRODUCTO ACTIVO</span><h2>Taladro modelo X2</h2>
          <p>Taladro profesional de 13 mm, 850 W, velocidad variable.</p></div>
          <div class="detail-status">{status_badge("Stock crítico", StatusTone.DANGER)}
          <strong>23 unidades</strong><span>Existencia total</span></div>
        </section>
        """
    )
    with gr.Row(elem_classes=["detail-grid"]):
        gr.HTML(
            """
            <section class="panel detail-summary"><header><div><span>INFORMACIÓN</span><h2>Datos generales</h2></div></header>
            <dl><div><dt>Categoría</dt><dd>Herramientas</dd></div><div><dt>Unidad</dt><dd>Pieza</dd></div>
            <div><dt>Costo unitario</dt><dd>$2,480.00</dd></div><div><dt>Stock mínimo</dt><dd>20 piezas</dd></div>
            <div><dt>Marca</dt><dd>ProTools</dd></div><div><dt>Última actualización</dt><dd>Hoy, 09:56</dd></div></dl></section>
            """,
            scale=1,
        )
        with gr.Column(scale=2):
            gr.HTML(
                """
                <section class="panel"><header><div><span>EXISTENCIAS</span><h2>Disponibilidad por almacén</h2></div></header>
                <div class="stock-location"><div><b>Central</b><span>Pasillo B · Estante 14</span></div><strong class="danger">4 / 20</strong><i><em style="width:20%"></em></i></div>
                <div class="stock-location"><div><b>Norte</b><span>Pasillo A · Estante 08</span></div><strong>11 / 20</strong><i><em style="width:55%"></em></i></div>
                <div class="stock-location"><div><b>Sur</b><span>Pasillo C · Estante 03</span></div><strong>8 / 20</strong><i><em style="width:40%"></em></i></div></section>
                """
            )
    gr.HTML(
        """
        <section class="minimum-alert"><i></i><div><strong>Alerta de stock mínimo</strong>
        <span>El Almacén Central está 16 unidades por debajo del punto de reorden.</span></div>
        <button>Crear orden de reposición</button></section>
        """
    )
    with gr.Row(elem_classes=["detail-grid"]):
        gr.HTML(
            """
            <section class="panel"><header><div><span>KARDEX VISUAL</span><h2>Saldo de los últimos 30 días</h2></div></header>
            <div class="kardex-chart"><span>46</span><span>38</span><span>52</span><span>41</span><span>23</span>
            <svg viewBox="0 0 500 130"><path class="kardex-area" d="M0 58L105 76L220 28L345 55L500 102V130H0Z"/>
            <path class="kardex-line" d="M0 58L105 76L220 28L345 55L500 102"/></svg></div>
            <div class="kardex-labels"><span>14 oct</span><span>21 oct</span><span>28 oct</span><span>4 nov</span><span>Hoy</span></div></section>
            """,
            scale=2,
        )
        gr.HTML(
            """
            <section class="panel"><header><div><span>PROVEEDORES</span><h2>Proveedores relacionados</h2></div></header>
            <div class="related-row"><i>SC</i><div><b>Suministros del Centro</b><span>Principal · Entrega en 3 días</span></div><strong>$2,480</strong></div>
            <div class="related-row"><i>IN</i><div><b>Industrial del Norte</b><span>Alterno · Entrega en 5 días</span></div><strong>$2,560</strong></div></section>
            """,
            scale=1,
        )
    gr.Dataframe(
        value=[
            ["OC-10928", "Entrada", "+20", "Central", "Lucía Herrera", "12 nov"],
            ["SAL-03841", "Salida", "-8", "Central", "Diego Santos", "10 nov"],
            ["TR-00219", "Transferencia", "-6", "Norte", "Carlos Méndez", "8 nov"],
        ],
        headers=["Folio", "Movimiento", "Cantidad", "Almacén", "Responsable", "Fecha"],
        interactive=False,
        elem_classes=["data-table", "data-table--comfortable"],
    )
    return actions


def product_edit_page() -> DetailActions:
    page_header(
        "EDICIÓN DE PRODUCTO",
        "Editar Taladro modelo X2",
        "Actualiza la información del producto sin modificar su historial.",
    )
    actions = detail_actions("Volver a la ficha")
    with gr.Column(elem_classes=["panel", "edit-form"]):
        with gr.Row():
            gr.Textbox(label="SKU", value="FER-2048")
            gr.Textbox(label="Nombre", value="Taladro modelo X2", scale=2)
            dashboard_dropdown(
                ["Herramientas", "Seguridad", "Materiales"],
                value="Herramientas",
                label="Categoría",
            )
        gr.Textbox(
            label="Descripción",
            value="Taladro profesional de 13 mm, 850 W, velocidad variable.",
            lines=3,
        )
        with gr.Row():
            dashboard_dropdown(["Pieza", "Caja"], value="Pieza", label="Unidad")
            gr.Number(label="Costo unitario", value=2480, minimum=0)
            gr.Number(label="Stock mínimo", value=20, minimum=0)
            dashboard_dropdown(["Activo", "Inactivo"], value="Activo", label="Estado")
        with gr.Row():
            cancel = gr.Button("Cancelar")
            save = gr.Button("Guardar cambios", variant="primary")
        message = gr.Markdown()
        save.click(lambda: frontend_confirmation("Producto"), outputs=[message])
    return DetailActions(actions.back, save if save else cancel)


def movement_detail_page(role: str) -> DetailActions:
    page_header(
        "DETALLE DE MOVIMIENTO",
        "Entrada OC-10928",
        "Compra a proveedor · 12 noviembre 2025, 10:42",
    )
    actions = detail_actions("Volver a movimientos")
    gr.HTML(
        f"""
        <section class="detail-hero compact"><div class="detail-avatar success">{icon(IconName.MOVEMENT, 26)}</div>
        <div><span>ENTRADA DE INVENTARIO</span><h2>OC-10928</h2><p>Recepción de compra · Factura FAC-88291</p></div>
        <div class="detail-status">{status_badge("Confirmado", StatusTone.SUCCESS)}
        <strong>+240 unidades</strong><span>3 partidas</span></div></section>
        """
    )
    gr.Dataframe(
        value=[
            ["FER-2048", "Taladro modelo X2", 20, "$2,480", "$49,600"],
            ["SEG-1140", "Guantes de carnaza", 120, "$185", "$22,200"],
            ["SEG-0451", "Casco industrial blanco", 100, "$340", "$34,000"],
        ],
        headers=["SKU", "Producto", "Cantidad", "Costo unitario", "Subtotal"],
        interactive=False,
        elem_classes=["data-table", "data-table--comfortable"],
    )
    with gr.Row(elem_classes=["detail-grid"]):
        gr.HTML(
            """
            <section class="panel"><header><div><span>RUTA</span><h2>Origen y destino</h2></div></header>
            <div class="route"><div><i>PR</i><b>Suministros del Centro</b><span>Proveedor origen</span></div>
            <em>→</em><div><i>CE</i><b>Almacén Central</b><span>Destino · Zona de recepción</span></div></div></section>
            """
        )
        gr.HTML(
            """
            <section class="panel responsible-card"><header><div><span>RESPONSABLE</span><h2>Operación registrada por</h2></div></header>
            <div><i>LH</i><span><b>Lucía Herrera</b><small>Administrador · Todos los almacenes</small></span></div>
            <p>Autorizada desde sesión segura a las 10:42.</p></section>
            """
        )
    gr.HTML(
        """
        <section class="panel"><header><div><span>LÍNEA DE TIEMPO</span><h2>Estado de la transacción</h2></div></header>
        <div class="timeline horizontal"><article class="done"><i></i><b>Creado</b><span>10:38 · Lucía</span></article>
        <article class="done"><i></i><b>Validado</b><span>10:39 · Sistema</span></article>
        <article class="done"><i></i><b>Recibido</b><span>10:41 · Diego</span></article>
        <article class="done"><i></i><b>Confirmado</b><span>10:42 · COMMIT</span></article></div></section>
        """
    )
    if role in {"Administrador", "Trabajador"}:
        with gr.Accordion("Cancelar o revertir movimiento", open=False):
            gr.HTML(
                '<div class="danger-note"><strong>Operación crítica</strong><span>La reversión creará un movimiento compensatorio y conservará la auditoría.</span></div>'
            )
            reason = dashboard_dropdown(
                [
                    "Captura incorrecta",
                    "Recepción duplicada",
                    "Documento cancelado",
                    "Otro",
                ],
                label="Motivo",
            )
            gr.Textbox(label="Justificación", lines=3)
            reverse = gr.Button("Preparar reversión", variant="stop")
            result = gr.Markdown()
            reverse.click(
                lambda value: frontend_confirmation(
                    f"Reversión · {value or 'sin motivo'}"
                ),
                inputs=[reason],
                outputs=[result],
            )
    return actions


def request_detail_page() -> DetailActions:
    page_header(
        "DETALLE DE SOLICITUD",
        "Solicitud #P-1092",
        "Creada el 12 noviembre 2025 · Almacén Central",
    )
    actions = detail_actions("Volver a solicitudes")
    gr.HTML(
        f"""
        <section class="detail-hero compact"><div class="detail-avatar">{icon(IconName.AUDIT, 26)}</div>
        <div><span>SOLICITUD DE MATERIAL</span><h2>#P-1092</h2><p>12 artículos · Solicitado por Sofía Moreno</p></div>
        <div class="detail-status">{status_badge("En preparación", StatusTone.INFO)}
        <strong>72%</strong><span>avance general</span></div></section>
        <section class="request-stages"><article class="done"><i>1</i><b>Solicitud</b><span>12 nov · 08:10</span></article>
        <article class="done"><i>2</i><b>Aprobación</b><span>12 nov · 08:45</span></article>
        <article class="active"><i>3</i><b>Preparación</b><span>En proceso</span></article>
        <article><i>4</i><b>Entrega</b><span>Pendiente</span></article></section>
        """
    )
    gr.HTML(
        state_markup(
            InterfaceState.PARTIAL,
            compact=True,
            context="Solicitud #P-1092 · 1 partida pendiente",
        )
    )
    gr.Dataframe(
        value=[
            ["FER-2048", "Taladro modelo X2", 2, 2, "Preparado"],
            ["SEG-1140", "Guantes de carnaza", 8, 8, "Preparado"],
            ["SEG-0451", "Casco industrial blanco", 2, 1, "En preparación"],
        ],
        headers=["SKU", "Producto", "Solicitado", "Preparado", "Estado"],
        interactive=False,
        elem_classes=["data-table", "data-table--comfortable"],
    )
    with gr.Row(elem_classes=["detail-grid"]):
        with gr.Column(elem_classes=["panel", "comments-panel"]):
            gr.HTML(
                '<header><div><span>COMENTARIOS</span><h2>Conversación</h2></div></header>'
            )
            gr.HTML(
                """
                <div class="comment"><i>SM</i><div><b>Sofía Moreno</b><small>08:10</small>
                <p>Necesitamos el material antes del viernes para iniciar el proyecto.</p></div></div>
                <div class="comment staff"><i>DS</i><div><b>Diego Santos</b><small>10:18</small>
                <p>Estamos preparando el pedido. Falta confirmar un casco.</p></div></div>
                """
            )
            gr.Textbox(placeholder="Escribe un comentario...", show_label=False)
            gr.Button("Enviar comentario", variant="primary")
        with gr.Column(elem_classes=["panel", "evidence-panel"]):
            gr.HTML(
                '<header><div><span>EVIDENCIA</span><h2>Entrega y documentos</h2></div></header>'
            )
            gr.File(label="Adjuntar evidencia", file_count="multiple")
            gr.HTML(
                '<div class="evidence-empty"><strong>Sin evidencia de entrega</strong><span>Se habilitará al completar la solicitud.</span></div>'
            )
    with gr.Accordion("Cancelar solicitud", open=False):
        gr.HTML(
            '<div class="danger-note"><strong>La solicitud ya está en preparación</strong><span>La cancelación requiere indicar el motivo y será revisada por el almacén.</span></div>'
        )
        reason = gr.Textbox(label="Motivo de cancelación", lines=3)
        cancel = gr.Button("Solicitar cancelación", variant="stop")
        result = gr.Markdown()
        cancel.click(
            lambda: frontend_confirmation("Cancelación de solicitud"),
            outputs=[result],
        )
    return actions


def incident_detail_page() -> DetailActions:
    page_header(
        "DETALLE DE INCIDENCIA",
        "INC-204 · Diferencia en conteo",
        "Taladro modelo X2 · Almacén Central",
    )
    actions = detail_actions("Volver a incidencias")
    gr.HTML(
        f"""
        <section class="detail-hero compact"><div class="detail-avatar warning">{icon(IconName.WARNING, 26)}</div>
        <div><span>INCIDENCIA DE INVENTARIO</span><h2>Diferencia en conteo físico</h2>
        <p>Reportada hoy a las 08:25 en Pasillo B · Estante 14.</p></div>
        <div class="detail-status">{status_badge("Prioridad alta", StatusTone.DANGER)}
        <strong>En revisión</strong><span>Asignada a Ana Torres</span></div></section>
        """
    )
    with gr.Row(elem_classes=["detail-grid"]):
        gr.HTML(
            """
            <section class="panel detail-summary"><header><div><span>RESUMEN</span><h2>Datos de la incidencia</h2></div></header>
            <dl><div><dt>Existencia sistema</dt><dd>12 piezas</dd></div><div><dt>Conteo físico</dt><dd>10 piezas</dd></div>
            <div><dt>Diferencia</dt><dd class="danger">-2 piezas</dd></div><div><dt>Reportó</dt><dd>Diego Santos</dd></div>
            <div><dt>Responsable</dt><dd>Ana Torres</dd></div><div><dt>Vencimiento</dt><dd>Hoy, 16:00</dd></div></dl></section>
            """
        )
        gr.HTML(
            """
            <section class="panel"><header><div><span>SEGUIMIENTO</span><h2>Historial</h2></div></header>
            <div class="timeline vertical"><article class="done"><i></i><div><b>Incidencia creada</b><span>08:25 · Diego Santos</span></div></article>
            <article class="done"><i></i><div><b>Asignada a Ana Torres</b><span>08:31 · Lucía Herrera</span></div></article>
            <article class="active"><i></i><div><b>Conteo de verificación</b><span>En revisión</span></div></article></div></section>
            """
        )
    with gr.Row(elem_classes=["detail-grid"]):
        with gr.Column(elem_classes=["panel"]):
            gr.HTML(
                '<header><div><span>EVIDENCIAS</span><h2>Archivos y fotografías</h2></div></header>'
            )
            gr.File(label="Adjuntar evidencia", file_count="multiple")
        with gr.Column(elem_classes=["panel"]):
            gr.HTML(
                '<header><div><span>RESOLUCIÓN</span><h2>Cerrar incidencia</h2></div></header>'
            )
            dashboard_dropdown(
                [
                    "Ajuste autorizado",
                    "Error de ubicación",
                    "Error de captura",
                    "Sin diferencia",
                ],
                label="Resultado",
            )
            gr.Textbox(label="Notas de resolución", lines=3)
            close = gr.Button("Resolver y cerrar", variant="primary")
            message = gr.Markdown()
            close.click(
                lambda: frontend_confirmation("Resolución de incidencia"),
                outputs=[message],
            )
    return actions


def user_detail_page() -> DetailActions:
    page_header(
        "PERFIL ADMINISTRATIVO",
        "Diego Santos",
        "Trabajador · Almacén Central",
    )
    actions = detail_actions("Volver a usuarios")
    with gr.Row(elem_classes=["detail-grid"]):
        gr.HTML(
            f"""
            <section class="panel admin-profile"><div class="large-avatar">DS</div><h2>Diego Santos</h2>
            <p>operador@almacen.com</p>{status_badge("Cuenta activa", StatusTone.SUCCESS)}
            <dl><div><dt>Rol</dt><dd>Trabajador</dd></div><div><dt>Almacén</dt><dd>Central</dd></div>
            <div><dt>Último acceso</dt><dd>Hoy, 10:18</dd></div><div><dt>Miembro desde</dt><dd>12 ene 2024</dd></div></dl></section>
            """,
            scale=1,
        )
        with gr.Column(scale=2):
            gr.HTML(
                '<div class="section-title"><span>PERMISOS</span><h2>Matriz de acceso</h2></div>'
            )
            gr.Dataframe(
                value=[
                    ["Productos", "Consultar", "Sí", "Todos"],
                    ["Movimientos", "Crear", "Sí", "Central"],
                    ["Transferencias", "Crear y recibir", "Sí", "Central"],
                    ["Reportes", "Consultar", "Sí", "Operativos"],
                    ["Usuarios", "Administrar", "No", "—"],
                ],
                headers=["Módulo", "Permiso", "Concedido", "Alcance"],
                interactive=False,
                elem_classes=["data-table", "data-table--compact"],
            )
    gr.HTML(
        """
        <section class="panel assignment-panel"><header><div><span>ASIGNACIONES</span><h2>Almacenes y responsabilidades</h2></div></header>
        <div class="assignment"><i>CE</i><div><b>Almacén Central</b><span>Operador principal · Entradas, salidas y conteos</span></div><strong>Principal</strong></div>
        <div class="assignment"><i>NO</i><div><b>Almacén Norte</b><span>Apoyo temporal · Solo transferencias</span></div><strong>Temporal</strong></div></section>
        """
    )
    gr.Dataframe(
        value=[
            ["Hoy, 10:18", "Confirmó salida", "SAL-03841", "Correcto"],
            ["Hoy, 09:48", "Actualizó incidencia", "INC-204", "Correcto"],
            ["11 nov, 16:20", "Registró entrada", "OC-10927", "Correcto"],
            ["11 nov, 15:05", "Inició sesión", "Sesión", "Correcto"],
        ],
        headers=["Fecha", "Actividad", "Entidad", "Resultado"],
        interactive=False,
        elem_classes=["data-table", "data-table--compact"],
    )
    with gr.Accordion("Editar cuenta y acceso", open=False):
        with gr.Row():
            gr.Textbox(label="Nombre", value="Diego Santos")
            gr.Textbox(label="Correo", value="operador@almacen.com")
            dashboard_dropdown(
                ["Administrador", "Trabajador", "Cliente"],
                value="Trabajador",
                label="Rol",
            )
            dashboard_dropdown(
                ["Central", "Norte", "Sur"], value="Central", label="Almacén"
            )
        with gr.Row():
            suspend = gr.Button("Suspender usuario", variant="stop")
            save = gr.Button("Guardar cambios", variant="primary")
        message = gr.Markdown()
        save.click(lambda: frontend_confirmation("Usuario"), outputs=[message])
        suspend.click(
            lambda: frontend_confirmation("Suspensión de usuario"),
            outputs=[message],
        )
    return actions
