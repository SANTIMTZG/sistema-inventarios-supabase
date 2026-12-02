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

    def test_native_dropdown_and_date_popups_are_not_used_by_screens(self):
        controls = (ROOT / "inventory_ui" / "controls.py").read_text(
            encoding="utf-8"
        )
        self.assertIn("def dashboard_dropdown", controls)
        self.assertIn("def dashboard_date_picker", controls)
        self.assertIn('kwargs.setdefault("filterable", True)', controls)

        for path in (ROOT / "inventory_ui").rglob("*.py"):
            if path.name == "controls.py":
                continue
            source = path.read_text(encoding="utf-8")
            self.assertNotIn("gr.Dropdown(", source, str(path))
            self.assertNotIn("gr.DateTime(", source, str(path))

    def test_custom_calendar_uses_dashboard_surface(self):
        styles = (ROOT / "static" / "styles.css").read_text(encoding="utf-8")
        for selector in (
            ".dashboard-date-picker",
            ".dashboard-calendar-popover",
            ".dashboard-calendar-header",
            ".dashboard-calendar-weekdays",
            ".dashboard-calendar-days",
            ".dashboard-calendar-footer",
        ):
            self.assertIn(selector, styles)
