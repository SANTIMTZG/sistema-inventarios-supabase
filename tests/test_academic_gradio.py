from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import MagicMock, patch

import gradio as gr
from fastapi.testclient import TestClient

from app import app
from inventory_ui import academic


class AcademicGradioTests(TestCase):
    def test_single_gradio_dashboard_uses_the_shared_session(self):
        with TestClient(app) as client:
            self.assertEqual(client.get("/healthz").status_code, 200)
            redirect = client.get("/gradio", follow_redirects=False)
            self.assertEqual(redirect.headers["location"], "/")
            config = client.get("/config").json()
            component = next(item for item in config["components"] if item["props"].get("elem_id") == "unified-dashboard")
            self.assertEqual(component["type"], "html")
            body = {"component_id": component["id"], "session_hash": "test", "fn_name": "load_summary", "data": "dashboard"}
            endpoint = "/gradio_api/component_server"
            self.assertEqual(client.post(endpoint, json=body).status_code, 401)
            with patch("inventory_api.authenticate_user", return_value={"id": "1", "name": "Demo", "role": "Administrador"}):
                response = client.post("/api/auth/login", json={"email": "test@example.invalid", "password": "test"})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(client.get("/gradio", follow_redirects=False).headers["location"], "/")
            with patch("inventory_ui.unified.dashboard", return_value={"indicators": {"available_units": 15}}):
                response = client.post(endpoint, json=body)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["indicators"]["available_units"], 15)
            with patch("inventory_ui.unified.products", return_value=[{"sku": "QA"}]) as products:
                result = client.post(endpoint, json={**body, "fn_name": "search_products", "data": "QA"})
            self.assertEqual(result.status_code, 200)
            self.assertEqual(result.json(), [{"sku": "QA"}])
            products.assert_called_once_with(search="QA", warehouse_id=None, user={"id": 1, "name": "Demo", "role": "Administrador"})
            self.assertEqual(client.post("/api/auth/logout").status_code, 204)
            self.assertEqual(client.post(endpoint, json=body).status_code, 401)

    def test_gradio_summary_restricts_client_role(self):
        with TestClient(app) as client:
            component = next(item for item in client.get("/config").json()["components"] if item["props"].get("elem_id") == "unified-dashboard")
            with patch("inventory_api.authenticate_user", return_value={"id": 3, "name": "Cliente", "role": "Cliente"}):
                client.post("/api/auth/login", json={"email": "test@example.invalid", "password": "test"})
            body = {"component_id": component["id"], "session_hash": "client", "fn_name": "load_summary", "data": "dashboard"}
            self.assertEqual(client.post("/gradio_api/component_server", json=body).status_code, 403)
            with patch("inventory_ui.unified.material_requests", return_value=[{"id": 1}]):
                result = client.post("/gradio_api/component_server", json={**body, "data": "requests"})
            self.assertEqual(result.status_code, 200)
            self.assertEqual(result.json(), [{"id": 1}])

    def test_inventory_calls_the_real_service_with_filters(self):
        request = SimpleNamespace(username="25")
        with patch.object(academic, "_actor", return_value=(25, "Demo", "Trabajador")), patch.object(
            academic, "list_products", return_value=[(7, "SKU-07", "Pieza", "Herramientas", "Norte", 12, "Caja", 100, "Disponible")]
        ) as products:
            rows = academic._inventory("Pieza", "2", True, request)
        products.assert_called_once_with("Pieza", 2, True)
        self.assertEqual(rows, [[7, "SKU-07", "Pieza", "Herramientas", "Norte", 12.0, "Caja", "Disponible"]])

    def test_product_write_rejects_missing_or_unauthorized_identity(self):
        # No user-controlled component can supply the actor ID.
        with patch.object(academic, "create_product") as create:
            with self.assertRaises(gr.Error):
                academic._save("Crear", None, "SKU", "Producto", "1", "Pieza", 0, 0, False, SimpleNamespace(username=None))
            txn = MagicMock()
            txn.__enter__.return_value.execute.return_value.fetchone.return_value = (25, "Cliente", "Cliente")
            with patch.object(academic, "transaction", return_value=txn):
                with self.assertRaises(gr.Error):
                    academic._save("Crear", None, "SKU", "Producto", "1", "Pieza", 0, 0, False, SimpleNamespace(username="25"))
            create.assert_not_called()

    def test_delete_requires_explicit_confirmation(self):
        with patch.object(academic, "_actor", return_value=(1, "Admin", "Administrador")), patch.object(academic, "delete_product") as delete:
            with self.assertRaises(gr.Error):
                academic._save("Eliminar", 7, "", "", "", "", 0, 0, False, SimpleNamespace(username="1"))
            delete.assert_not_called()
