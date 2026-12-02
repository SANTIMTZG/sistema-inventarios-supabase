from pathlib import Path
from unittest import TestCase


ROOT = Path(__file__).resolve().parent.parent


class MenuSurfaceTests(TestCase):
    def test_gradio_dropdown_surfaces_are_overridden(self):
        styles = (ROOT / "static" / "styles.css").read_text(encoding="utf-8")
        for selector in (
            '[role="combobox"]',
            '[aria-haspopup="listbox"]',
            '[role="listbox"]',
            '[role="option"]',
            ".options",
            ".selected-option",
            ".multiselect .chip",
            ".gr-accordion",
        ):
            self.assertIn(selector, styles)

    def test_menu_states_match_dashboard_language(self):
        styles = (ROOT / "static" / "styles.css").read_text(encoding="utf-8")
        for token in (
            "var(--ds-color-bg-surface)",
            "var(--ds-color-action-subtle)",
            "var(--ds-color-action)",
            "var(--ds-radius-lg)",
            "var(--ds-shadow-md)",
            "var(--ds-focus-ring)",
            "var(--ds-control-height-md)",
        ):
            self.assertIn(token, styles)
        self.assertIn('[aria-selected="true"]::after', styles)

    def test_menu_pattern_is_documented(self):
        documentation = (
            ROOT / "docs" / "menu-surfaces.md"
        ).read_text(encoding="utf-8")
        for section in (
            "## Componentes cubiertos",
            "## Disparador",
            "## Panel",
            "## Opciones",
            "## Multiselección",
            "## Accordions",
            "## Responsive",
        ):
            self.assertIn(section, documentation)
