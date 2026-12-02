from pathlib import Path
from unittest import TestCase


ROOT = Path(__file__).resolve().parent.parent


class ReportsWorkspaceStructureTests(TestCase):
    def test_reports_workspace_contains_all_requested_surfaces(self):
        source = (ROOT / "inventory_ui" / "reports.py").read_text(
            encoding="utf-8"
        )
        for feature in (
            "REPORT_TYPES",
            "Filtros avanzados",
            "parameter_summary",
            "report_preview",
            "report-results-table",
            "report-print-chart",
            "report-generation-state",
            "Historial",
            "PANTALLA DE EXPORTACIÓN",
            "DownloadButton",
        ):
            self.assertIn(feature, source)

    def test_admin_report_page_uses_workspace(self):
        source = (
            ROOT / "inventory_ui" / "views" / "admin.py"
        ).read_text(encoding="utf-8")
        self.assertIn("from ..reports import reports_workspace", source)
        self.assertIn("reports_workspace()", source)

    def test_print_and_export_assets_exist(self):
        styles = (ROOT / "static" / "styles.css").read_text(encoding="utf-8")
        self.assertIn("@media print", styles)
        self.assertIn(".report-print-sheet", styles)
        export = ROOT / "static" / "report-demo.csv"
        self.assertTrue(export.exists())
        self.assertIn("SKU,Producto", export.read_text(encoding="utf-8"))

    def test_reports_pattern_is_documented(self):
        documentation = (ROOT / "docs" / "reports.md").read_text(
            encoding="utf-8"
        )
        for section in (
            "## Crear reporte",
            "## Filtros avanzados",
            "## Estado de generación",
            "## Vista previa y gráficas",
            "## Historial",
            "## Exportación",
            "## Diseño imprimible",
        ):
            self.assertIn(section, documentation)
