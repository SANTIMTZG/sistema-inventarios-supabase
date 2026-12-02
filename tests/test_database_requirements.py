import re
from pathlib import Path
from unittest import TestCase


ROOT = Path(__file__).resolve().parent.parent


class DatabaseRequirementTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = (ROOT / "database" / "schema.sql").read_text(
            encoding="utf-8"
        )
        cls.seed = (ROOT / "database" / "seed.sql").read_text(
            encoding="utf-8"
        )
        cls.queries = (ROOT / "database" / "queries.sql").read_text(
            encoding="utf-8"
        )

    def test_has_at_least_eight_related_tables(self):
        tables = re.findall(
            r"CREATE TABLE IF NOT EXISTS (\w+)", self.schema
        )
        self.assertGreaterEqual(len(tables), 8)
        self.assertIn("REFERENCES", self.schema)

    def test_has_three_roles_and_over_one_thousand_seed_rows(self):
        for role in ("Administrador", "Trabajador", "Cliente"):
            self.assertIn(f"'{role}'", self.seed)
        for series in (
            "generate_series(1, 350)",
            "CROSS JOIN product",
            "generate_series(1, 300)",
        ):
            self.assertIn(series, self.seed)

    def test_has_twenty_queries(self):
        self.assertEqual(
            len(re.findall(r"^-- Q\d{2}\.", self.queries, re.MULTILINE)),
            20,
        )

    def test_has_views_procedures_functions_and_triggers(self):
        self.assertGreaterEqual(
            len(re.findall(r"CREATE OR REPLACE VIEW", self.schema)), 3
        )
        self.assertGreaterEqual(
            len(re.findall(r"CREATE OR REPLACE PROCEDURE", self.schema)), 4
        )
        self.assertGreaterEqual(
            len(re.findall(r"CREATE OR REPLACE FUNCTION", self.schema)), 3
        )
        self.assertGreaterEqual(
            len(re.findall(r"CREATE TRIGGER", self.schema)), 3
        )

    def test_has_reports_transactions_and_isolation_examples(self):
        reports = (ROOT / "database" / "reports.sql").read_text(
            encoding="utf-8"
        )
        concurrency = (ROOT / "database" / "concurrency.sql").read_text(
            encoding="utf-8"
        )
        service = (ROOT / "inventory_service.py").read_text(
            encoding="utf-8"
        )
        self.assertEqual(reports.count("-- REPORTE "), 3)
        self.assertIn('transaction("SERIALIZABLE")', service)
        self.assertIn('transaction("REPEATABLE READ")', service)
        self.assertIn("READ COMMITTED", concurrency)
        self.assertIn("SERIALIZABLE", concurrency)

    def test_python_queries_are_parameterized(self):
        database = (ROOT / "database.py").read_text(encoding="utf-8")
        inventory = (ROOT / "inventory_service.py").read_text(
            encoding="utf-8"
        )
        self.assertIn("WHERE u.email = %s", database)
        self.assertIn("WHERE id = %s", inventory)
        self.assertNotIn("WHERE u.email = f", database)
