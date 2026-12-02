from pathlib import Path
from unittest import TestCase


ROOT = Path(__file__).resolve().parent.parent


class ManagedTableStructureTests(TestCase):
    def test_table_module_contains_requested_behaviors(self):
        source = (ROOT / "inventory_ui" / "tables.py").read_text(
            encoding="utf-8"
        )
        for behavior in (
            "SORT_OPTIONS",
            "inventory_table_updates",
            "select_inventory_row",
            "select_inventory_key",
            "bulk-action-bar",
            "Configurar columnas",
            "data-table--compact",
            "DownloadButton",
            "table-pagination",
            "record-action-menu",
            "active-filters",
        ):
            self.assertIn(behavior, source)

    def test_inventory_pages_use_managed_table(self):
        source = (ROOT / "inventory_ui" / "components.py").read_text(
            encoding="utf-8"
        )
        self.assertIn("from .tables import managed_inventory_table", source)
        self.assertIn("managed_inventory_table(role)", source)

    def test_export_fixture_exists(self):
        export = ROOT / "static" / "inventory-demo.csv"
        self.assertTrue(export.exists())
        content = export.read_text(encoding="utf-8")
        self.assertIn("SKU,Producto", content)
        self.assertIn("FER-2048", content)

    def test_table_pattern_is_documented(self):
        documentation = (ROOT / "docs" / "tables.md").read_text(
            encoding="utf-8"
        )
        for section in (
            "## Ordenamiento",
            "## Paginación",
            "## Selección y acciones",
            "## Columnas y densidad",
            "## Encabezados fijos",
            "## Exportación",
            "## Responsive móvil",
        ):
            self.assertIn(section, documentation)
