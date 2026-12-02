from pathlib import Path
from unittest import TestCase

from inventory_ui.design_system import (
    CardVariant,
    IconName,
    StatusTone,
    card,
    icon,
    status_badge,
)


ROOT = Path(__file__).resolve().parent.parent


class DesignTokenTests(TestCase):
    def test_required_semantic_token_groups_exist(self):
        tokens = (ROOT / "static" / "tokens.css").read_text(encoding="utf-8")
        required = [
            "--ds-color-action",
            "--ds-color-success",
            "--ds-color-warning",
            "--ds-color-danger",
            "--ds-font-family-sans",
            "--ds-space-4",
            "--ds-radius-md",
            "--ds-shadow-md",
            "--ds-control-height-md",
            "--ds-focus-ring",
        ]
        for token in required:
            self.assertIn(token, tokens)

    def test_design_system_is_documented(self):
        documentation = (ROOT / "docs" / "design-system.md").read_text(
            encoding="utf-8"
        )
        for section in (
            "## Colores",
            "## Tipografía",
            "## Espaciado",
            "## Controles",
            "## Iconografía",
            "## Tablas",
            "## Formularios",
        ):
            self.assertIn(section, documentation)


class DesignPrimitiveTests(TestCase):
    def test_every_icon_renders_accessible_svg(self):
        for name in IconName:
            rendered = icon(name, label=name.value)
            self.assertIn("<svg", rendered)
            self.assertIn(f'aria-label="{name.value}"', rendered)

    def test_status_tones_render_semantic_classes(self):
        for tone in StatusTone:
            rendered = status_badge("Estado", tone)
            self.assertIn(f"ds-status--{tone.value}", rendered)

    def test_card_variants_render_semantic_classes(self):
        for variant in CardVariant:
            rendered = card("Contenido", variant)
            self.assertIn(f"ds-card--{variant.value}", rendered)
