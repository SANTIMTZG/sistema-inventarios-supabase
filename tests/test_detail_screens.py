from pathlib import Path
from unittest import TestCase


ROOT = Path(__file__).resolve().parent.parent


class DetailScreenStructureTests(TestCase):
    def test_hidden_routes_are_separate_from_visible_navigation(self):
        source = (ROOT / "inventory_ui" / "config.py").read_text(
            encoding="utf-8"
        )
        for name, count in (
            ("ADMIN_DETAIL_ROUTES", 4),
            ("WORKER_DETAIL_ROUTES", 3),
            ("CLIENT_DETAIL_ROUTES", 2),
        ):
            start = source.index(f"{name} = [")
            end = source.index("]", start)
            self.assertEqual(source[start:end].count('"') // 2, count)
        self.assertIn("ADMIN_ROUTES = [*ADMIN_PAGES, *ADMIN_DETAIL_ROUTES]", source)
        self.assertIn("WORKER_ROUTES = [*WORKER_PAGES, *WORKER_DETAIL_ROUTES]", source)
        self.assertIn("CLIENT_ROUTES = [*CLIENT_PAGES, *CLIENT_DETAIL_ROUTES]", source)

    def test_all_requested_detail_builders_exist(self):
        source = (ROOT / "inventory_ui" / "views" / "details.py").read_text(
            encoding="utf-8"
        )
        for builder in (
            "product_detail_page",
            "product_edit_page",
            "movement_detail_page",
            "request_detail_page",
            "incident_detail_page",
            "user_detail_page",
        ):
            self.assertIn(f"def {builder}", source)

    def test_application_wires_open_and_back_actions(self):
        source = (ROOT / "inventory_ui" / "application.py").read_text(
            encoding="utf-8"
        )
        for trigger in (
            "admin_product_open.click",
            "admin_movement_open.click",
            "admin_user_open.click",
            "worker_product_open.click",
            "worker_incident_open.click",
            "client_product_open.click",
            "client_request_actions.back.click",
        ):
            self.assertIn(trigger, source)
        self.assertIn("def deep_navigation_updates", source)
        self.assertIn("*admin_groups", source)
        self.assertIn("*worker_groups", source)
        self.assertIn("*client_groups", source)

    def test_detail_styles_and_documentation_are_present(self):
        styles = (ROOT / "static" / "styles.css").read_text(encoding="utf-8")
        for class_name in (
            ".detail-hero",
            ".stock-location",
            ".kardex-chart",
            ".timeline.horizontal",
            ".request-stages",
            ".comments-panel",
            ".assignment-panel",
        ):
            self.assertIn(class_name, styles)
        documentation = (ROOT / "docs" / "detail-screens.md").read_text(
            encoding="utf-8"
        )
        for section in (
            "## Rutas ocultas",
            "## Producto",
            "## Movimiento",
            "## Solicitud",
            "## Incidencia",
            "## Usuario",
        ):
            self.assertIn(section, documentation)
