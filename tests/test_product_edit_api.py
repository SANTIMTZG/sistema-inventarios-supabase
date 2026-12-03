from unittest import TestCase
from unittest.mock import MagicMock, patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from inventory_api import _user, router
from inventory_service import ValidationError, update_product


class ProductEditTests(TestCase):
    def setUp(self):
        app = FastAPI()
        app.include_router(router)
        self.user = {"id": 1, "name": "QA", "role": "Administrador"}
        app.dependency_overrides[_user] = lambda: self.user
        self.client = TestClient(app)
        self.payload = {"sku": "QA-1", "name": "QA editado", "category_id": 2,
                        "unit": "Caja", "unit_cost": 12.5, "minimum_stock": 3}

    def test_admin_reads_edit_metadata(self):
        txn = MagicMock()
        connection = txn.__enter__.return_value
        first, second = MagicMock(), MagicMock()
        connection.execute.side_effect = [first, second]
        first.fetchone.return_value = (8, "QA-1", "QA", 2, "Caja", 12, 3)
        second.fetchall.return_value = [(2, "Materiales")]
        with patch("inventory_api.transaction", return_value=txn):
            result = self.client.get("/api/products/8/edit")
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json()["product"]["minimum_stock"], 3)
        self.assertEqual(result.json()["categories"], [{"id": 2, "name": "Materiales"}])

    def test_admin_updates_using_existing_service(self):
        with patch("inventory_api.update_product") as update:
            result = self.client.put("/api/products/8", json=self.payload)
        self.assertEqual(result.status_code, 204)
        update.assert_called_once_with(1, 8, "QA-1", "QA editado", 2, "Caja", 12.5, 3)

    def test_non_admin_cannot_read_or_write_edit_form(self):
        for role in ("Trabajador", "Cliente"):
            self.user["role"] = role
            self.assertEqual(self.client.get("/api/products/8/edit").status_code, 403)
            self.assertEqual(self.client.put("/api/products/8", json=self.payload).status_code, 403)

    def test_negative_cost_is_rejected(self):
        with patch("inventory_api.update_product") as update:
            result = self.client.put("/api/products/8", json={**self.payload, "unit_cost": -1})
        self.assertEqual(result.status_code, 422)
        update.assert_not_called()

    def test_update_rejects_inactive_category_before_mutating(self):
        txn = MagicMock()
        cursor = txn.__enter__.return_value.cursor.return_value.__enter__.return_value
        cursor.fetchone.side_effect = [("Administrador",), None]
        with patch("inventory_service.transaction", return_value=txn):
            with self.assertRaisesRegex(ValidationError, "categoría activa"):
                update_product(1, 8, "QA-1", "QA", 2, "Caja", 12, 3)
        self.assertEqual(cursor.execute.call_count, 2)
