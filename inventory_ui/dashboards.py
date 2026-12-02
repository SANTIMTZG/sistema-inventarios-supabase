"""Composición visual de los dashboards específicos por rol."""

import gradio as gr

from .design_system import IconName, StatusTone, icon, status_badge


def admin_dashboard():
    with gr.Row(elem_classes=["role-dashboard-grid"]):
        gr.HTML(
            """
            <section class="panel dashboard-module warehouse-comparison">
              <header><div><span>COMPARACIÓN ENTRE ALMACENES</span><h2>Existencia, capacidad y movimientos</h2></div><small>Últimos 30 días</small></header>
              <div class="comparison-legend"><span><i class="stock"></i>Existencia</span><span><i class="capacity"></i>Ocupación</span><span><i class="movement"></i>Movimientos</span></div>
              <div class="warehouse-bars">
                <article><div><b>Central</b><span>12,480 unidades</span></div><section><i class="stock" style="width:88%"></i><i class="capacity" style="width:78%"></i><i class="movement" style="width:92%"></i></section><strong>1,284 mov.</strong></article>
                <article><div><b>Norte</b><span>7,220 unidades</span></div><section><i class="stock" style="width:62%"></i><i class="capacity" style="width:64%"></i><i class="movement" style="width:58%"></i></section><strong>768 mov.</strong></article>
                <article><div><b>Sur</b><span>4,980 unidades</span></div><section><i class="stock" style="width:43%"></i><i class="capacity" style="width:46%"></i><i class="movement" style="width:36%"></i></section><strong>482 mov.</strong></article>
              </div>
            </section>
            """,
            scale=2,
        )
        gr.HTML(
            """
            <section class="panel dashboard-module category-distribution">
              <header><div><span>DISTRIBUCIÓN</span><h2>Valor por categoría</h2></div></header>
              <div class="category-donut"><div><strong>$1.28 M</strong><span>valor total</span></div></div>
              <div class="category-legend"><div><i class="tools"></i><span>Herramientas</span><b>38%</b></div>
              <div><i class="safety"></i><span>Seguridad</span><b>26%</b></div>
              <div><i class="materials"></i><span>Materiales</span><b>22%</b></div>
              <div><i class="electric"></i><span>Eléctrico</span><b>14%</b></div></div>
            </section>
            """,
            scale=1,
        )
    with gr.Row(elem_classes=["role-dashboard-grid"]):
        gr.HTML(
            """
            <section class="panel dashboard-module valuation-trend">
              <header><div><span>TENDENCIA DE VALUACIÓN</span><h2>Valor del inventario</h2></div><strong>+8.4% <small>vs. periodo anterior</small></strong></header>
              <svg viewBox="0 0 680 190" role="img" aria-label="Tendencia ascendente del valor del inventario">
                <path class="dashboard-grid-line" d="M0 30H680M0 80H680M0 130H680M0 180H680"/>
                <path class="valuation-area" d="M0 156C72 146 92 132 158 138S252 102 322 112s109-52 175-38 105-39 183-53V190H0Z"/>
                <path class="valuation-line" d="M0 156C72 146 92 132 158 138S252 102 322 112s109-52 175-38 105-39 183-53"/>
                <circle cx="680" cy="21" r="5"/>
              </svg>
              <div class="dashboard-axis"><span>Jun</span><span>Jul</span><span>Ago</span><span>Sep</span><span>Oct</span><span>Nov</span></div>
            </section>
            """,
            scale=2,
        )
        gr.HTML(
            """
            <section class="panel dashboard-module rotation-list">
              <header><div><span>ROTACIÓN</span><h2>Productos más activos</h2></div><a>Ver reporte</a></header>
              <article><i>01</i><div><b>Guantes de carnaza</b><span>SEG-1140 · 428 salidas</span></div><strong>8.4x</strong></article>
              <article><i>02</i><div><b>Cable THW calibre 12</b><span>ELE-0328 · 384 salidas</span></div><strong>7.9x</strong></article>
              <article><i>03</i><div><b>Casco industrial</b><span>SEG-0451 · 316 salidas</span></div><strong>6.8x</strong></article>
              <article><i>04</i><div><b>Pintura blanca 19 L</b><span>PIN-0093 · 284 salidas</span></div><strong>5.6x</strong></article>
            </section>
            """,
            scale=1,
        )
    with gr.Row(elem_classes=["role-dashboard-grid", "dashboard-triple"]):
        gr.HTML(
            """
            <section class="panel dashboard-module user-activity">
              <header><div><span>ACTIVIDAD DE USUARIOS</span><h2>Operación reciente</h2></div><small>Ahora</small></header>
              <article><i>DS</i><div><b>Diego Santos</b><span>Confirmó SAL-03841</span></div><time>2 min</time></article>
              <article><i>AT</i><div><b>Ana Torres</b><span>Actualizó INC-204</span></div><time>8 min</time></article>
              <article><i>CM</i><div><b>Carlos Méndez</b><span>Recibió TR-00219</span></div><time>14 min</time></article>
              <footer><span>12 usuarios activos</span><b>84 acciones hoy</b></footer>
            </section>
            """
        )
        gr.HTML(
            f"""
            <section class="panel dashboard-module priority-alerts">
              <header><div><span>ALERTAS PRIORITARIAS</span><h2>Requieren atención</h2></div>{status_badge("6 críticas", StatusTone.DANGER)}</header>
              <article class="danger"><i></i><div><b>Stock por debajo del mínimo</b><span>Taladro X2 · Central · 4 de 20</span></div><strong>Ahora</strong></article>
              <article class="warning"><i></i><div><b>Transferencia retrasada</b><span>TR-00222 · 42 minutos</span></div><strong>Alta</strong></article>
              <article class="info"><i></i><div><b>Conteo pendiente</b><span>Zona B · Vence 16:00</span></div><strong>Media</strong></article>
              <button>Revisar todas las alertas</button>
            </section>
            """
        )
        gr.HTML(
            """
            <section class="panel dashboard-module admin-summary">
              <header><div><span>SOLICITUDES E INCIDENCIAS</span><h2>Resumen operativo</h2></div></header>
              <div class="summary-rings"><article><div class="mini-ring requests"><strong>72%</strong></div><b>Solicitudes</b><span>18 activas · 7 listas</span></article>
              <article><div class="mini-ring incidents"><strong>64%</strong></div><b>Incidencias</b><span>9 abiertas · 4 críticas</span></article></div>
              <div class="summary-stats"><span><b>6</b> por aprobar</span><span><b>3</b> vencidas</span><span><b>11</b> resueltas hoy</span></div>
            </section>
            """
        )


def worker_dashboard():
    with gr.Row(elem_classes=["role-dashboard-grid"]):
        gr.HTML(
            """
            <section class="panel dashboard-module shift-progress">
              <div class="shift-copy"><span>PROGRESO DE JORNADA</span><h2>Turno matutino · 07:00–15:00</h2>
              <p>Has completado 18 de 26 tareas asignadas.</p><div class="shift-bar"><i style="width:69%"></i></div>
              <div class="shift-labels"><b>69% completado</b><span>3 h 24 min restantes</span></div></div>
              <div class="shift-gauge"><strong>18</strong><span>de 26</span></div>
            </section>
            """,
            scale=2,
        )
        gr.HTML(
            """
            <section class="panel dashboard-module shift-priorities">
              <header><div><span>PRIORIDADES DEL TURNO</span><h2>Orden sugerido</h2></div></header>
              <article class="high"><i>1</i><div><b>Recibir OC-10930</b><span>Vence 10:30 · Muelle 2</span></div><strong>Alta</strong></article>
              <article class="medium"><i>2</i><div><b>Preparar TR-00222</b><span>Vence 12:00 · Zona A</span></div><strong>Media</strong></article>
              <article class="low"><i>3</i><div><b>Conteo zona B</b><span>Vence 15:00 · 48 SKU</span></div><strong>Baja</strong></article>
            </section>
            """,
            scale=1,
        )
    with gr.Row(elem_classes=["role-dashboard-grid"]):
        gr.HTML(
            """
            <section class="panel dashboard-module task-inbox">
              <header><div><span>BANDEJA DE TAREAS</span><h2>Asignaciones del turno</h2></div><a>12 pendientes</a></header>
              <article><label><input type="checkbox"><span></span></label><div><b>Validar 20 taladros recibidos</b><span>OC-10930 · Central · Muelle 2</span></div><em>10:30</em><button>Iniciar</button></article>
              <article><label><input type="checkbox"><span></span></label><div><b>Surtir solicitud #P-1092</b><span>12 artículos · Pasillos A y B</span></div><em>11:15</em><button>Continuar</button></article>
              <article><label><input type="checkbox"><span></span></label><div><b>Preparar transferencia Norte</b><span>TR-00222 · 36 unidades</span></div><em>12:00</em><button>Iniciar</button></article>
              <article class="done"><label><input type="checkbox" checked><span></span></label><div><b>Confirmar salida SAL-03841</b><span>84 unidades · Producción</span></div><em>09:42</em><button>Ver</button></article>
            </section>
            """,
            scale=2,
        )
        gr.HTML(
            """
            <section class="panel dashboard-module pending-operations">
              <header><div><span>OPERACIONES PENDIENTES</span><h2>En proceso</h2></div></header>
              <div class="operation-counts"><article><strong>4</strong><span>Entradas</span><i class="success"></i></article>
              <article><strong>3</strong><span>Salidas</span><i class="warning"></i></article>
              <article><strong>2</strong><span>Ajustes</span><i class="info"></i></article></div>
              <div class="operation-timeline"><span><i></i><b>OC-10930</b><small>Validando partidas · 68%</small></span>
              <span><i></i><b>SAL-03845</b><small>Esperando autorización</small></span>
              <span><i></i><b>AJ-00844</b><small>Conteo en curso · 24/48</small></span></div>
            </section>
            """,
            scale=1,
        )
    with gr.Row(elem_classes=["role-dashboard-grid"]):
        gr.HTML(
            """
            <section class="panel dashboard-module transfer-inbox">
              <header><div><span>TRANSFERENCIAS POR RECIBIR</span><h2>En tránsito hacia tu almacén</h2></div><a>Ver todas</a></header>
              <article><i>TR</i><div><b>TR-00224 · Norte → Central</b><span>18 productos · 146 unidades</span><small>Salida 08:42 · Carlos Méndez</small></div><strong>11:20</strong></article>
              <article><i>TR</i><div><b>TR-00227 · Sur → Central</b><span>6 productos · 42 unidades</span><small>Salida 09:18 · Ana Torres</small></div><strong>12:05</strong></article>
            </section>
            """
        )
        gr.HTML(
            f"""
            <section class="panel dashboard-module assigned-incidents">
              <header><div><span>INCIDENCIAS ASIGNADAS</span><h2>Seguimiento requerido</h2></div>{status_badge("3 abiertas", StatusTone.WARNING)}</header>
              <article><i class="danger"></i><div><b>INC-204 · Diferencia en conteo</b><span>Taladro X2 · Vence hoy 16:00</span></div><strong>Alta</strong></article>
              <article><i class="warning"></i><div><b>INC-201 · Empaque dañado</b><span>Pintura 19 L · Evidencia pendiente</span></div><strong>Media</strong></article>
              <article><i class="neutral"></i><div><b>INC-198 · Ubicación incorrecta</b><span>Cable THW · En verificación</span></div><strong>Baja</strong></article>
            </section>
            """
        )


def client_dashboard():
    gr.HTML(
        f"""
        <section class="panel dashboard-module client-request-hero">
          <div><span>ESTADO DE SOLICITUDES</span><h2>Pedido #P-1092</h2><p>El material está siendo preparado en el Almacén Central.</p>
          <div class="client-request-steps"><b class="done"><i>{icon(IconName.CHECK, 13)}</i>Solicitud</b>
          <b class="done"><i>{icon(IconName.CHECK, 13)}</i>Aprobación</b><b class="active"><i>3</i>Preparación</b><b><i>4</i>Entrega</b></div></div>
          <div class="client-request-progress"><strong>72%</strong><span>9 de 12 artículos</span><small>Entrega estimada · 14 nov</small></div>
        </section>
        """
    )
    with gr.Row(elem_classes=["role-dashboard-grid"]):
        gr.HTML(
            """
            <section class="panel dashboard-module frequent-products">
              <header><div><span>PRODUCTOS FRECUENTES</span><h2>Solicita nuevamente</h2></div><a>Ver catálogo</a></header>
              <div class="product-card-grid"><article><i>GC</i><b>Guantes de carnaza</b><span>Última solicitud · 8 piezas</span><strong>Disponible</strong><button>Agregar</button></article>
              <article><i>CI</i><b>Casco industrial</b><span>Última solicitud · 4 piezas</span><strong>92 unidades</strong><button>Agregar</button></article>
              <article><i>CT</i><b>Cable THW calibre 12</b><span>Última solicitud · 40 m</span><strong>Disponible</strong><button>Agregar</button></article></div>
            </section>
            """,
            scale=2,
        )
        gr.HTML(
            """
            <section class="panel dashboard-module favorites-panel">
              <header><div><span>FAVORITOS</span><h2>Acceso rápido</h2></div><a>16 guardados</a></header>
              <article><i>TX</i><div><b>Taladro modelo X2</b><span>FER-2048</span></div><strong class="danger">Stock bajo</strong></article>
              <article><i>LL</i><div><b>Juego de llaves 12 pzas.</b><span>HER-1082</span></div><strong>68 disponibles</strong></article>
              <article><i>PB</i><div><b>Pintura blanca 19 L</b><span>PIN-0093</span></div><strong class="warning">7 disponibles</strong></article>
            </section>
            """,
            scale=1,
        )
    with gr.Row(elem_classes=["role-dashboard-grid", "dashboard-triple"]):
        gr.HTML(
            """
            <section class="panel dashboard-module availability-panel">
              <header><div><span>DISPONIBILIDAD</span><h2>Por almacén</h2></div></header>
              <article><div><b>Central</b><span>328 productos</span></div><strong>82%</strong><i><em style="width:82%"></em></i></article>
              <article><div><b>Norte</b><span>286 productos</span></div><strong>74%</strong><i><em style="width:74%"></em></i></article>
              <article><div><b>Sur</b><span>241 productos</span></div><strong>68%</strong><i><em style="width:68%"></em></i></article>
            </section>
            """
        )
        gr.HTML(
            """
            <section class="panel dashboard-module upcoming-deliveries">
              <header><div><span>ENTREGAS PRÓXIMAS</span><h2>Calendario</h2></div><a>Ver agenda</a></header>
              <article><time><b>14</b><span>NOV</span></time><div><b>Solicitud #P-1092</b><span>12 artículos · Central</span></div><strong>10:30</strong></article>
              <article><time><b>18</b><span>NOV</span></time><div><b>Solicitud #P-1101</b><span>6 artículos · Norte</span></div><strong>12:00</strong></article>
              <article><time><b>22</b><span>NOV</span></time><div><b>Solicitud recurrente</b><span>Seguridad industrial</span></div><strong>09:00</strong></article>
            </section>
            """
        )
        gr.HTML(
            """
            <section class="panel dashboard-module client-history">
              <header><div><span>HISTORIAL RESUMIDO</span><h2>Últimas solicitudes</h2></div><a>Ver historial</a></header>
              <article><i class="success"></i><div><b>#P-1084 · Entregada</b><span>8 nov · 8 artículos</span></div><strong>100%</strong></article>
              <article><i class="success"></i><div><b>#P-1069 · Entregada</b><span>28 oct · 5 artículos</span></div><strong>100%</strong></article>
              <article><i class="neutral"></i><div><b>#P-1052 · Cancelada</b><span>18 oct · 3 artículos</span></div><strong>—</strong></article>
              <footer><span>38 solicitudes históricas</span><b>96% entregadas</b></footer>
            </section>
            """
        )
