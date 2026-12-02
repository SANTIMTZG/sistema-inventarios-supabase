"""Catálogo visual interno del sistema de diseño."""

import gradio as gr

from ..controls import dashboard_dropdown

from ..accessibility import accessibility_audit_panel
from ..design_system import IconName, StatusTone, icon, status_badge
from ..dialogs import dialog_gallery
from ..feedback import state_gallery


def design_system_page():
    gr.HTML(
        """
        <div class="page-heading">
          <div><span>SISTEMA DE DISEÑO</span><h1>Fundamentos y componentes</h1>
          <p>Referencia visual para mantener consistencia en todas las interfaces Gradio.</p></div>
        </div>
        """
    )
    gr.HTML(
        """
        <section class="ds-showcase">
          <header><span>COLOR</span><h2>Paleta semántica</h2></header>
          <div class="ds-swatches">
            <article><i class="swatch-action"></i><b>Acción</b><span>--ds-color-action</span></article>
            <article><i class="swatch-success"></i><b>Éxito</b><span>--ds-color-success</span></article>
            <article><i class="swatch-warning"></i><b>Advertencia</b><span>--ds-color-warning</span></article>
            <article><i class="swatch-danger"></i><b>Peligro</b><span>--ds-color-danger</span></article>
            <article><i class="swatch-info"></i><b>Información</b><span>--ds-color-info</span></article>
            <article><i class="swatch-neutral"></i><b>Neutral</b><span>--ds-color-text-primary</span></article>
          </div>
        </section>
        """
    )
    with gr.Row(elem_classes=["ds-showcase-grid"]):
        gr.HTML(
            """
            <section class="ds-showcase">
              <header><span>TIPOGRAFÍA</span><h2>Escala jerárquica</h2></header>
              <div class="ds-type-scale"><strong>Display / 27</strong><h1>Título de página / 22</h1>
              <h2>Título de tarjeta / 13</h2><p>Texto de interfaz / 9</p><small>Metadatos / 7</small></div>
            </section>
            """
        )
        gr.HTML(
            """
            <section class="ds-showcase">
              <header><span>ESPACIADO Y FORMA</span><h2>Escala base de 4 px</h2></header>
              <div class="ds-spacing"><i class="space-1"></i><i class="space-2"></i>
              <i class="space-3"></i><i class="space-4"></i><i class="space-6"></i></div>
              <div class="ds-radii"><span>6</span><span>8</span><span>10</span><span>12</span><span>15</span></div>
            </section>
            """
        )
    badges = " ".join(
        [
            status_badge("Disponible", StatusTone.SUCCESS),
            status_badge("Stock bajo", StatusTone.WARNING),
            status_badge("Crítico", StatusTone.DANGER),
            status_badge("En proceso", StatusTone.INFO),
            status_badge("Inactivo", StatusTone.NEUTRAL),
        ]
    )
    icons = " ".join(
        f'<span class="ds-icon-sample">{icon(name)}<small>{name.value}</small></span>'
        for name in IconName
    )
    gr.HTML(
        f"""
        <section class="ds-showcase"><header><span>ESTADOS</span><h2>Etiquetas semánticas</h2></header>
        <div class="ds-status-row">{badges}</div></section>
        <section class="ds-showcase"><header><span>ICONOGRAFÍA</span><h2>Familia outline 1.8</h2></header>
        <div class="ds-icon-grid">{icons}</div></section>
        """
    )
    with gr.Row(elem_classes=["ds-showcase-grid"]):
        with gr.Column(elem_classes=["ds-showcase"]):
            gr.HTML('<header><span>CONTROLES</span><h2>Botones y campos</h2></header>')
            with gr.Row():
                gr.Button("Acción principal", variant="primary")
                gr.Button("Secundaria", variant="secondary")
                gr.Button("Destructiva", variant="stop")
            gr.Textbox(label="Campo de texto", placeholder="Contenido de ejemplo")
            dashboard_dropdown(["Opción uno", "Opción dos"], label="Selector")
        with gr.Column(elem_classes=["ds-showcase"]):
            gr.HTML('<header><span>SUPERFICIES</span><h2>Tarjetas</h2></header>')
            gr.HTML(
                """
                <div class="ds-card-row">
                  <article class="ds-card"><b>Predeterminada</b><span>Contenido estándar</span></article>
                  <article class="ds-card ds-card--muted"><b>Sutil</b><span>Contenido secundario</span></article>
                  <article class="ds-card ds-card--interactive"><b>Interactiva</b><span>Acción disponible</span></article>
                </div>
                """
            )
    accessibility_audit_panel()
    state_gallery()
    dialog_gallery()
