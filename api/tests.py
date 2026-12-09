import importlib.util
import unittest

from django.test import TestCase


HAS_DRF = importlib.util.find_spec("rest_framework") is not None


@unittest.skipUnless(HAS_DRF, "Django REST Framework não instalado")
class ApiHealthTests(TestCase):
    def test_api_health_endpoint(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["status"], "ok")
        self.assertTrue(payload["database"])
