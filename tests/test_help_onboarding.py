from pathlib import Path
from unittest import TestCase


ROOT = Path(__file__).resolve().parent.parent


class HelpOnboardingStructureTests(TestCase):
    def test_help_page_is_available_to_every_role(self):
        config = (ROOT / "inventory_ui" / "config.py").read_text(
            encoding="utf-8"
        )
        self.assertEqual(config.count('"Ayuda"'), 3)
        application = (ROOT / "inventory_ui" / "application.py").read_text(
            encoding="utf-8"
        )
        for role in ("Administrador", "Trabajador", "Cliente"):
            self.assertIn(f'help_center_page("{role}")', application)

    def test_help_center_contains_requested_sections(self):
        source = (ROOT / "inventory_ui" / "help.py").read_text(
            encoding="utf-8"
        )
        for feature in (
            "TOUR_STEPS",
            "AYUDA CONTEXTUAL",
            "TOOLTIPS",
            "Glosario de estados",
            "PREGUNTAS FRECUENTES",
            "Atajos de teclado",
            "ACERCA DEL SISTEMA",
            "CONTACTO Y SOPORTE",
        ):
            self.assertIn(feature, source)

    def test_tour_and_support_have_frontend_behavior(self):
        source = (ROOT / "inventory_ui" / "help.py").read_text(
            encoding="utf-8"
        )
        for symbol in (
            "def move_tour",
            "def restart_tour",
            "def support_confirmation",
            "previous.click",
            "next_step.click",
            "send.click",
        ):
            self.assertIn(symbol, source)

    def test_help_pattern_is_documented(self):
        documentation = (
            ROOT / "docs" / "help-onboarding.md"
        ).read_text(encoding="utf-8")
        for section in (
            "## Recorrido inicial",
            "## Ayuda contextual",
            "## Tooltips",
            "## Glosario de estados",
            "## Preguntas frecuentes",
            "## Atajos de teclado",
            "## Acerca del sistema",
            "## Contacto y soporte",
        ):
            self.assertIn(section, documentation)
