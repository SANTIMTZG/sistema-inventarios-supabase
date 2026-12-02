from pathlib import Path
from unittest import TestCase


ROOT = Path(__file__).resolve().parent.parent


class SettingsPermissionsStructureTests(TestCase):
    def test_settings_workspace_contains_requested_sections(self):
        source = (ROOT / "inventory_ui" / "settings.py").read_text(
            encoding="utf-8"
        )
        for feature in (
            "PERMISSION_ROWS",
            "warehouse_assignment_markup",
            "Mínimos y máximos",
            "Tipos de movimiento",
            "Reglas de operación",
            "Preferencias de notificación",
            "SEGURIDAD DE CUENTA",
            "Cambiar contraseña",
            "SESIONES ACTIVAS",
        ):
            self.assertIn(feature, source)

    def test_workspace_is_role_aware(self):
        source = (ROOT / "inventory_ui" / "settings.py").read_text(
            encoding="utf-8"
        )
        self.assertIn('if role == "Administrador"', source)
        self.assertIn("InterfaceState.READ_ONLY", source)
        self.assertIn("interactive=role == \"Administrador\"", source)

    def test_settings_page_uses_workspace(self):
        source = (ROOT / "inventory_ui" / "components.py").read_text(
            encoding="utf-8"
        )
        self.assertIn("from .settings import settings_workspace", source)
        self.assertIn("settings_workspace(role)", source)

    def test_password_validation_and_strength_exist(self):
        source = (ROOT / "inventory_ui" / "settings.py").read_text(
            encoding="utf-8"
        )
        self.assertIn("def password_strength", source)
        self.assertIn("def validate_password_change", source)
        self.assertIn("password-strength", source)

    def test_settings_pattern_is_documented(self):
        documentation = (
            ROOT / "docs" / "settings-permissions.md"
        ).read_text(encoding="utf-8")
        for section in (
            "## Matriz rol–permiso",
            "## Asignación de almacenes",
            "## Mínimos y máximos",
            "## Tipos de movimiento",
            "## Reglas de operación",
            "## Preferencias de notificación",
            "## Seguridad de cuenta",
            "## Cambio de contraseña",
            "## Sesiones activas",
        ):
            self.assertIn(section, documentation)
