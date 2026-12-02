from pathlib import Path
from unittest import TestCase


ROOT = Path(__file__).resolve().parent.parent


class InterfaceStateStructureTests(TestCase):
    def test_all_requested_states_exist(self):
        source = (ROOT / "inventory_ui" / "feedback.py").read_text(
            encoding="utf-8"
        )
        for state in (
            "LOADING",
            "EMPTY_TABLE",
            "NO_RESULTS",
            "GENERAL_ERROR",
            "VALIDATION_ERROR",
            "ACCESS_DENIED",
            "SESSION_EXPIRED",
            "CONNECTION_ERROR",
            "SUCCESS",
            "PARTIAL",
            "READ_ONLY",
            "INACTIVE_RECORD",
        ):
            self.assertIn(f"    {state} =", source)

    def test_every_role_shell_has_a_global_state_host(self):
        source = (ROOT / "inventory_ui" / "application.py").read_text(
            encoding="utf-8"
        )
        for prefix in ("admin", "worker", "client"):
            self.assertIn(f"{prefix}_state_host = screen_state_host()", source)

    def test_states_are_applied_to_real_surfaces(self):
        components = (ROOT / "inventory_ui" / "components.py").read_text(
            encoding="utf-8"
        )
        tables = (ROOT / "inventory_ui" / "tables.py").read_text(
            encoding="utf-8"
        )
        details = (
            ROOT / "inventory_ui" / "views" / "details.py"
        ).read_text(encoding="utf-8")
        auth = (ROOT / "inventory_ui" / "auth.py").read_text(encoding="utf-8")
        self.assertIn("filter_products_with_state", components)
        self.assertIn("InterfaceState.NO_RESULTS", tables)
        self.assertIn("InterfaceState.SUCCESS", components)
        self.assertIn("InterfaceState.READ_ONLY", details)
        self.assertIn("InterfaceState.PARTIAL", details)
        self.assertIn("InterfaceState.VALIDATION_ERROR", auth)

    def test_state_catalog_is_documented(self):
        documentation = (
            ROOT / "docs" / "interface-states.md"
        ).read_text(encoding="utf-8")
        for section in (
            "## Niveles de aplicación",
            "## Catálogo",
            "## Reglas de contenido",
            "## Responsive",
        ):
            self.assertIn(section, documentation)
