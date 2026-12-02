"""Referencia visual de responsive y accesibilidad."""

import gradio as gr

from .design_system import IconName, icon


def accessibility_audit_panel():
    gr.HTML(
        f"""
        <section class="ds-showcase accessibility-showcase">
          <header><span>RESPONSIVE Y ACCESIBILIDAD</span><h2>Matriz de revisión final</h2></header>
          <div class="viewport-matrix">
            <article><i>≥1440</i><b>Escritorio grande</b><span>Dashboards en 2–3 columnas, contenido expandido y filtros en línea.</span></article>
            <article><i>1024</i><b>Laptop</b><span>Sidebar completa, módulos compactos y tablas con scroll interno.</span></article>
            <article><i>701</i><b>Tablet</b><span>Paneles apilados, controles reordenados y objetivos táctiles ampliados.</span></article>
            <article><i>320</i><b>Móvil</b><span>Navegación inferior, una columna y acciones a ancho completo.</span></article>
          </div>
          <div class="accessibility-check-grid">
            <article>{icon(IconName.CHECK, 20)}<div><b>Contraste AA</b><span>Texto semántico ≥ 4.5:1 sobre superficie.</span></div></article>
            <article>{icon(IconName.CHECK, 20)}<div><b>Texto mínimo</b><span>12 px para metadatos; 14–17 px para interfaz.</span></div></article>
            <article>{icon(IconName.CHECK, 20)}<div><b>Teclado y foco</b><span>Orden natural, skip links y anillo visible.</span></div></article>
            <article>{icon(IconName.CHECK, 20)}<div><b>Etiquetas</b><span>Campos con label, ayuda y errores asociados visualmente.</span></div></article>
            <article>{icon(IconName.CHECK, 20)}<div><b>Lectores de pantalla</b><span>Landmarks, roles de estado y texto alternativo.</span></div></article>
            <article>{icon(IconName.CHECK, 20)}<div><b>Sin depender del color</b><span>Badges, iconos, títulos y descripciones explícitas.</span></div></article>
            <article>{icon(IconName.CHECK, 20)}<div><b>Áreas táctiles</b><span>44 px en controles principales y móvil.</span></div></article>
            <article>{icon(IconName.CHECK, 20)}<div><b>Movimiento reducido</b><span>Animaciones desactivadas según preferencia.</span></div></article>
          </div>
          <div class="contrast-reference"><span>CONTRASTE SEMÁNTICO</span>
          <div><b class="contrast-action">Acción · 4.94:1</b><b class="contrast-success">Éxito · 5.34:1</b>
          <b class="contrast-warning">Advertencia · 5.92:1</b><b class="contrast-danger">Peligro · 5.04:1</b>
          <b class="contrast-info">Información · 6.32:1</b></div></div>
        </section>
        """
    )
