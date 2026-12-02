from pathlib import Path
from unittest import TestCase


ROOT = Path(__file__).resolve().parent.parent


class RoleDashboardStructureTests(TestCase):
    def test_each_role_has_a_dashboard_builder(self):
        source = (ROOT / "inventory_ui" / "dashboards.py").read_text(
            encoding="utf-8"
        )
        for builder in (
            "def admin_dashboard",
            "def worker_dashboard",
            "def client_dashboard",
        ):
            self.assertIn(builder, source)

    def test_admin_dashboard_contains_requested_modules(self):
        source = (ROOT / "inventory_ui" / "dashboards.py").read_text(
            encoding="utf-8"
        )
        for label in (
            "COMPARACIÓN ENTRE ALMACENES",
            "DISTRIBUCIÓN",
            "TENDENCIA DE VALUACIÓN",
            "ROTACIÓN",
            "ACTIVIDAD DE USUARIOS",
            "ALERTAS PRIORITARIAS",
            "SOLICITUDES E INCIDENCIAS",
        ):
            self.assertIn(label, source)

    def test_worker_and_client_modules_are_complete(self):
        source = (ROOT / "inventory_ui" / "dashboards.py").read_text(
            encoding="utf-8"
        )
        for label in (
            "BANDEJA DE TAREAS",
            "PRIORIDADES DEL TURNO",
            "OPERACIONES PENDIENTES",
            "TRANSFERENCIAS POR RECIBIR",
            "INCIDENCIAS ASIGNADAS",
            "PROGRESO DE JORNADA",
            "ESTADO DE SOLICITUDES",
            "PRODUCTOS FRECUENTES",
            "FAVORITOS",
            "DISPONIBILIDAD",
            "ENTREGAS PRÓXIMAS",
            "HISTORIAL RESUMIDO",
        ):
            self.assertIn(label, source)

    def test_role_views_use_dashboard_builders(self):
        for role, builder in (
            ("admin", "admin_dashboard()"),
            ("worker", "worker_dashboard()"),
            ("client", "client_dashboard()"),
        ):
            source = (
                ROOT / "inventory_ui" / "views" / f"{role}.py"
            ).read_text(encoding="utf-8")
            self.assertIn(builder, source)

    def test_dashboard_pattern_is_documented(self):
        documentation = (
            ROOT / "docs" / "role-dashboards.md"
        ).read_text(encoding="utf-8")
        for section in (
            "## Administrador",
            "## Trabajador",
            "## Cliente",
            "## Responsive",
        ):
            self.assertIn(section, documentation)
