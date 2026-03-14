import unittest

from fastapi.testclient import TestClient

from project.api.server import app


class ApiSmokeTests(unittest.TestCase):
    def test_app_metadata(self):
        self.assertEqual(app.title, "Kombee AI Backbone and Restaurant Planner")

    def test_core_routes_render(self):
        client = TestClient(app)
        self.assertEqual(client.get("/health").status_code, 200)
        self.assertEqual(client.get("/").status_code, 200)
        self.assertEqual(client.get("/restaurant").status_code, 200)

    def test_logs_endpoint_returns_structured_payload(self):
        client = TestClient(app)
        response = client.get("/api/v1/logs?limit=5")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertIn("source", payload)
        self.assertIn("available", payload)
        self.assertIn("entries", payload)
        self.assertIn("returned_entries", payload)
        self.assertIn("log_files", payload)
        self.assertEqual(payload["source"], "all")
        self.assertLessEqual(payload["returned_entries"], 5)

    def test_logs_endpoint_filters_by_source(self):
        client = TestClient(app)

        backbone_response = client.get("/api/v1/logs?source=backbone&limit=5")
        restaurant_response = client.get("/api/v1/logs?source=restaurant&limit=5")

        self.assertEqual(backbone_response.status_code, 200)
        self.assertEqual(restaurant_response.status_code, 200)
        self.assertEqual(backbone_response.json()["source"], "backbone")
        self.assertEqual(restaurant_response.json()["source"], "restaurant")


if __name__ == "__main__":
    unittest.main()
