from unittest import TestCase

from inventory_ui.config import ADMIN_PAGES, CLIENT_PAGES, WORKER_PAGES
from inventory_ui.data import DEMO_USERS, MOVEMENTS, PRODUCTS, REQUESTS, USERS


class NavigationConfigurationTests(TestCase):
    def test_each_role_has_a_unique_navigation(self):
        for pages in (ADMIN_PAGES, WORKER_PAGES, CLIENT_PAGES):
            self.assertGreater(len(pages), 4)
            self.assertEqual(len(pages), len(set(pages)))
            self.assertEqual(pages[-1], "Configuración")

    def test_expected_role_home_pages_are_first(self):
        self.assertEqual(ADMIN_PAGES[0], "Resumen")
        self.assertEqual(WORKER_PAGES[0], "Mi jornada")
        self.assertEqual(CLIENT_PAGES[0], "Mi resumen")


class FrontendFixtureTests(TestCase):
    def test_demo_account_exists_for_every_role(self):
        roles = {account[1] for account in DEMO_USERS.values()}
        self.assertEqual(roles, {"Administrador", "Trabajador", "Cliente"})

    def test_primary_tables_have_demo_rows(self):
        for rows in (PRODUCTS, MOVEMENTS, USERS, REQUESTS):
            self.assertGreater(len(rows), 0)
