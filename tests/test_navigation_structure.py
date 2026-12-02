from pathlib import Path
from unittest import TestCase


ROOT = Path(__file__).resolve().parent.parent


class GlobalNavigationStructureTests(TestCase):
    def test_navigation_module_contains_required_surfaces(self):
        source = (ROOT / "inventory_ui" / "navigation.py").read_text(
            encoding="utf-8"
        )
        required = [
            "global_search_results",
            "breadcrumb",
            "collapsed_rail",
            "toolbar",
            "mobile_navigation",
            "logout_confirmation",
        ]
        for function_name in required:
            self.assertIn(f"def {function_name}", source)
        self.assertIn('elem_classes=["sidebar-nav-scroll"]', source)
        self.assertIn('elem_classes=["sidebar-account"]', source)
        self.assertIn('SIDEBAR_UTILITY_PAGES = {"Ayuda", "Sistema UI"}', source)
        self.assertIn("choice not in SIDEBAR_UTILITY_PAGES", source)
        self.assertIn('if role == "Administrador"', source)
        self.assertIn('navigation_classes.append("side-navigation--admin")', source)

    def test_all_roles_receive_global_navigation(self):
        source = (ROOT / "inventory_ui" / "application.py").read_text(
            encoding="utf-8"
        )
        for prefix in ("admin", "worker", "client"):
            self.assertIn(f"{prefix}_toolbar = toolbar(", source)
            self.assertIn(f"{prefix}_mobile = mobile_navigation(", source)
            self.assertIn(f"{prefix}_rail", source)

    def test_navigation_pattern_is_documented(self):
        documentation = (ROOT / "docs" / "navigation.md").read_text(
            encoding="utf-8"
        )
        for section in (
            "## Búsqueda global",
            "## Centro de notificaciones",
            "## Menú de usuario",
            "## Breadcrumbs",
            "## Accesos rápidos",
            "## Navegación móvil",
        ):
            self.assertIn(section, documentation)
