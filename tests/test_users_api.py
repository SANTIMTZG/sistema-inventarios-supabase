from unittest import TestCase
from unittest.mock import MagicMock, patch
from fastapi import FastAPI
from fastapi.testclient import TestClient
import bcrypt

from inventory_api import router, _user
from user_service import create_user, list_users
from inventory_service import ValidationError


class UsersApiTests(TestCase):
    def setUp(self):
        app = FastAPI()
        app.include_router(router)
        self.account = {"id": 1, "name": "QA", "role": "Administrador"}
        app.dependency_overrides[_user] = lambda: self.account
        self.client = TestClient(app)
        self.payload = {"name": "QA", "email": "qa@example.invalid", "role": "Trabajador", "warehouse": "Central", "password": "QA-local-passphrase"}

    def test_list_only_public_account_fields(self):
        with patch("inventory_api.list_users", return_value=[(1, "QA", "qa@example.invalid", "Trabajador", "Central", True, None)]):
            result = self.client.get("/api/users")
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json()[0]["active"], True)
        self.assertNotIn("password_hash", result.json()[0])

    def test_only_administrator_can_manage_users(self):
        for role in ["Trabajador", "Cliente"]:
            self.account["role"] = role
            self.assertEqual(self.client.get("/api/users").status_code, 403)
            self.assertEqual(self.client.post("/api/users", json=self.payload).status_code, 403)

    def test_admin_creates_via_service(self):
        with patch("inventory_api.create_user", return_value=42) as create:
            response = self.client.post("/api/users", json=self.payload)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json(), {"id": 42})
        create.assert_called_once_with(1, self.payload["name"], self.payload["email"], "Trabajador", "Central", self.payload["password"])

    def test_password_short_rejected(self):
        with patch("inventory_api.create_user") as create:
            response = self.client.post("/api/users", json={**self.payload, "password": "short"})
        self.assertEqual(response.status_code, 422)
        create.assert_not_called()

    def test_service_hashes_password_and_audits(self):
        txn = MagicMock()
        cursor = txn.__enter__.return_value.cursor.return_value.__enter__.return_value
        cursor.fetchone.side_effect = [("Administrador",), (2,), (3,), None, (42,)]
        with patch("user_service.transaction", return_value=txn):
            result = create_user(1, "QA", "QA@Example.invalid", "Trabajador", "Central", self.payload["password"])
        self.assertEqual(result, 42)
        insert = cursor.execute.call_args_list[-2].args
        self.assertEqual(insert[1][3], "qa@example.invalid")
        self.assertTrue(bcrypt.checkpw(self.payload["password"].encode(), insert[1][4].encode()))
        self.assertIn("audit_log", cursor.execute.call_args_list[-1].args[0])

    def test_service_rejects_duplicate_email(self):
        txn = MagicMock()
        cursor = txn.__enter__.return_value.cursor.return_value.__enter__.return_value
        cursor.fetchone.side_effect = [("Administrador",), (2,), (3,), (42,)]
        with patch("user_service.transaction", return_value=txn):
            with self.assertRaisesRegex(ValidationError, "Ya existe"):
                create_user(1, "QA", "qa@example.invalid", "Trabajador", "Central", self.payload["password"])
        self.assertEqual(cursor.execute.call_count, 4)
