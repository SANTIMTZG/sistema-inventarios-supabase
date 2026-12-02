from pathlib import Path
from unittest import TestCase


ROOT = Path(__file__).resolve().parent.parent


class FormStructureTests(TestCase):
    def test_complete_movement_and_request_forms_exist(self):
        source = (ROOT / "inventory_ui" / "forms.py").read_text(
            encoding="utf-8"
        )
        for symbol in (
            "def movement_form",
            "def request_form",
            "def _line_item_editor",
            "def add_product_line",
            "def remove_product_line",
            "def character_counter",
            "def stepper",
            "Guardar borrador",
            "form-validation",
            "form-counter",
            "form-disabled",
            "form-autocomplete",
            "dashboard_dropdown",
            "dashboard_date_picker",
        ):
            self.assertIn(symbol, source)

    def test_pages_use_unified_forms(self):
        components = (ROOT / "inventory_ui" / "components.py").read_text(
            encoding="utf-8"
        )
        client = (
            ROOT / "inventory_ui" / "views" / "client.py"
        ).read_text(encoding="utf-8")
        self.assertIn("movement_form(kind)", components)
        self.assertIn("request_form()", client)

    def test_form_patterns_are_documented(self):
        documentation = (ROOT / "docs" / "forms.md").read_text(
            encoding="utf-8"
        )
        for section in (
            "## Anatomía de campo",
            "## Flujo de múltiples pasos",
            "## Formulario de movimiento",
            "## Formulario de solicitud",
            "## Partidas",
        ):
            self.assertIn(section, documentation)
