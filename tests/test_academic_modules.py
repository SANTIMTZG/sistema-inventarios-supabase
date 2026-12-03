from unittest import TestCase
from unittest.mock import MagicMock, patch
from fastapi import FastAPI
from fastapi.testclient import TestClient
from inventory_api import _user, router


class AcademicModulesTests(TestCase):
    def setUp(self):
        app=FastAPI()
        app.include_router(router)
        self.user={"id": 1, "role": "Administrador", "name":"QA"}
        app.dependency_overrides[_user]=lambda:self.user
        self.client=TestClient(app)

    def test_reports_use_real_services(self):
        with patch("inventory_api.inventory_valuation_report", return_value=[("Central","QA",10,20)]) as service:
            result=self.client.get("/api/reports?kind=valuation")
        self.assertEqual(result.status_code,200)
        self.assertEqual(result.json()["rows"],[["Central","QA",10,20]])
        service.assert_called_once_with(None)
        self.assertEqual(self.client.get("/api/reports?kind=kardex").status_code,422)
        with patch("inventory_api.kardex_report",return_value=[]) as service:
            self.assertEqual(self.client.get("/api/reports?kind=kardex&start=2026-01-01&end=2026-01-31").status_code,200)
            service.assert_called_once()
        with patch("inventory_api.rotation_report",return_value=[]) as service:
            self.assertEqual(self.client.get("/api/reports?kind=rotation&days=30").status_code,200)
            service.assert_called_once_with(30)

    def test_procedure_whitelist_confirmation_and_roles(self):
        self.assertEqual(self.client.post("/api/procedures",json={"operation":"other"}).status_code,422)
        self.assertEqual(self.client.post("/api/procedures",json={"operation":"sp_approve_request","request_id":1}).status_code,422)
        with patch("inventory_api.approve_material_request") as service:
            self.assertEqual(self.client.post("/api/procedures",json={"operation":"sp_approve_request","request_id":1,"confirm":True}).status_code,200)
            service.assert_called_once_with(1,1)
        self.user["role"]="Cliente"
        self.assertEqual(self.client.post("/api/procedures",json={"operation":"fn_inventory_value"}).status_code,403)
        self.assertEqual(self.client.get("/api/reports?kind=valuation").status_code,403)
        self.assertEqual(self.client.get("/api/audit").status_code,403)
        self.assertEqual(self.client.get("/api/catalogs/categories").status_code,403)
        self.assertEqual(self.client.get("/api/incidents").status_code,403)

    def test_catalog_list_and_create(self):
        with patch("inventory_api.catalog_rows",return_value=[(1,"QA","QA",None,True,None,None)]):
            self.assertEqual(self.client.get("/api/catalogs/categories").json()[0]["code"],"QA")
        with patch("inventory_api.save_catalog",return_value=4) as service:
            response=self.client.post("/api/catalogs/categories",json={"code":"QA","name":"QA"})
            self.assertEqual(response.status_code,201)
            service.assert_called_once_with(1,"categories","QA","QA","",None,None)

    def test_demo_uses_selected_isolation_and_savepoint(self):
        context=MagicMock(); cursor=context.__enter__.return_value.cursor.return_value.__enter__.return_value
        cursor.fetchone.side_effect=[("Administrador",),(10,),("serializable",)]
        with patch("inventory_api.transaction",return_value=context) as txn:
            result=self.client.post("/api/transactions/demo",json={"isolation":"SERIALIZABLE","outcome":"rollback"})
        self.assertEqual(result.status_code,200)
        self.assertEqual(result.json()["after"],10)
        txn.assert_called_once_with("SERIALIZABLE")
        self.assertIn("ROLLBACK TO SAVEPOINT demo_change",[c.args[0] for c in cursor.execute.call_args_list])
