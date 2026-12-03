"""Optional end-to-end validation against a disposable, seeded local database."""
import os
from unittest import TestCase, skipUnless
from urllib.parse import urlparse

from fastapi.testclient import TestClient
from app import app
from database import transaction


@skipUnless(os.getenv("NATIVE_LOCAL_QA") == "1" and urlparse(os.getenv("DATABASE_URL", "")).hostname == "127.0.0.1", "requires isolated local PostgreSQL")
class NativeTransactionIntegration(TestCase):
    def login(self, user, password):
        client = TestClient(app)
        self.addCleanup(client.close)
        response = client.post("/api/auth/login", json={"email": f"{user}@almacen.com", "password": password})
        self.assertEqual(response.status_code, 200)
        return client

    def test_multi_item_order_reservation_preparation_and_delivery(self):
        client = self.login("cliente", "Cliente123!")
        admin = self.login("admin", "Admin123!")
        worker = self.login("operador", "Operador123!")
        self.assertEqual(client.get("/api/transactions/options").status_code, 403)
        self.assertEqual(worker.post("/api/transactions/requests", json={}).status_code, 403)
        options = client.get("/api/requests/options")
        self.assertEqual(options.status_code, 200, options.text)
        products = [p for p in options.json()["products"] if p["availability"].get("Central", 0) >= 5][:2]
        self.assertEqual(len(products), 2)
        ids = [p["id"] for p in products]
        def balances():
            with transaction() as conn:
                return conn.execute("SELECT product_id, quantity, reserved_quantity FROM inventory_balance b JOIN warehouse w ON w.id=b.warehouse_id WHERE w.name='Central' AND product_id=ANY(%s) ORDER BY product_id", (ids,)).fetchall()
        before = balances()
        order = client.post("/api/requests/orders", json={"warehouse":"Central", "notes":"QA aislada", "items":[{"product_id":i,"quantity":2} for i in ids]})
        self.assertEqual(order.status_code, 201, order.text)
        rid = order.json()["id"]
        self.assertEqual(len(client.get(f"/api/requests/{rid}").json()["items"]), 2)
        self.assertEqual(worker.post(f"/api/transactions/requests/{rid}/approve").status_code, 403)
        approve = admin.post(f"/api/transactions/requests/{rid}/approve")
        self.assertEqual(approve.status_code, 204, approve.text)
        self.assertEqual(balances(), [(i,q,r+2) for i,q,r in before])
        self.assertEqual(client.post(f"/api/requests/{rid}/cancel", json={"reason":"QA no permitida"}).status_code, 403)
        prepare = worker.post(f"/api/transactions/requests/{rid}/process")
        self.assertEqual(prepare.status_code, 204, prepare.text)
        deliver = worker.post(f"/api/transactions/requests/{rid}/deliver")
        self.assertEqual(deliver.status_code, 204, deliver.text)
        self.assertEqual(balances(), [(i,q-2,r) for i,q,r in before])
        self.assertEqual(client.get(f"/api/requests/{rid}").json()["status"], "ENTREGADA")

    def test_admin_edit_worker_reject_and_preferences(self):
        client = self.login("cliente", "Cliente123!")
        admin = self.login("admin", "Admin123!")
        worker = self.login("operador", "Operador123!")
        options = admin.get("/api/transactions/options").json()
        product = next(p for p in options["products"] if p["availability"].get("Central", 0) >= 8)
        client_id = next(c["id"] for c in options["clients"] if c["email"] == "cliente@almacen.com")
        payload = {"client_id":client_id,"warehouse":"Central","priority":"MEDIA","notes":"QA aislada","items":[{"product_id":product["id"],"quantity":1,"unit_cost":12}]}
        order = admin.post("/api/transactions/requests", json=payload)
        self.assertEqual(order.status_code, 201, order.text)
        rid = order.json()["id"]
        payload["items"][0]["quantity"] = 3
        update = admin.put(f"/api/transactions/requests/{rid}", json=payload)
        self.assertEqual(update.status_code, 200, update.text)
        self.assertEqual(client.get(f"/api/requests/{rid}").json()["items"][0]["quantity"], 3)
        self.assertNotEqual(worker.post(f"/api/transactions/requests/{rid}/no-stock", json={"reason":"QA pendiente"}).status_code, 204)
        self.assertEqual(admin.post(f"/api/transactions/requests/{rid}/approve").status_code, 204)
        reject = worker.post(f"/api/transactions/requests/{rid}/no-stock", json={"reason":"QA faltante"})
        self.assertEqual(reject.status_code, 204, reject.text)
        self.assertEqual(client.get(f"/api/requests/{rid}").json()["status"], "CANCELADA")
        prefs = client.put("/api/settings", json={"timezone":"America/Tijuana","request_updates":False})
        self.assertEqual(prefs.status_code, 200, prefs.text)
        self.assertFalse(client.get("/api/settings").json()["preferences"]["request_updates"])
        self.assertNotEqual(admin.get("/api/settings").json()["preferences"].get("timezone"), "America/Tijuana")
