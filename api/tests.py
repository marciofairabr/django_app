import importlib.util
import json
import unittest

from django.contrib.auth import get_user_model
from django.test import TestCase


HAS_DRF = (
    importlib.util.find_spec("rest_framework") is not None
    and importlib.util.find_spec("rest_framework_simplejwt") is not None
)


@unittest.skipUnless(HAS_DRF, "Django REST Framework não instalado")
class ApiHealthTests(TestCase):
    def test_api_health_endpoint(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["status"], "ok")
        self.assertTrue(payload["database"])


@unittest.skipUnless(HAS_DRF, "Django REST Framework não instalado")
class ApiAuthTests(TestCase):
    def setUp(self):
        self.password = "senha-forte-123"
        self.user = get_user_model().objects.create_user(
            username="api-user", password=self.password
        )

    def post_login(self, password):
        return self.client.post(
            "/api/login/",
            data=json.dumps({"username": self.user.username, "password": password}),
            content_type="application/json",
        )

    def test_login_returns_jwt_tokens(self):
        response = self.post_login(self.password)
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["user"], "api-user")
        self.assertIn("access", payload)
        self.assertIn("refresh", payload)

    def test_login_with_wrong_password_returns_401(self):
        response = self.post_login("senha-errada")
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["error"], "invalid credentials")

    def test_health_endpoint_is_public(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response.status_code, 200)
