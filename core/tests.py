import json

from django.test import TestCase
from django.urls import reverse


class HomeViewTests(TestCase):
    def test_home_returns_200(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Django funcionando")


class HealthViewTests(TestCase):
    def test_health_returns_ok_and_json(self):
        response = self.client.get("/health/")
        self.assertEqual(response.status_code, 200)
        payload = json.loads(response.content)
        self.assertEqual(payload["status"], "ok")
        self.assertTrue(payload["database"])

    def test_healthz_returns_plain_text(self):
        response = self.client.get("/healthz/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content.decode(), "ok")


class AdminAndDashboardTests(TestCase):
    def test_admin_login_page_is_available(self):
        response = self.client.get("/admin/login/")
        self.assertEqual(response.status_code, 200)

    def test_dashboard_redirects_anonymous_user(self):
        response = self.client.get("/dashboard/")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response["Location"])


class UrlReverseTests(TestCase):
    def test_named_routes_resolve(self):
        self.assertEqual(reverse("core:home"), "/")
        self.assertEqual(reverse("core:health"), "/health/")
        self.assertEqual(reverse("core:healthz"), "/healthz/")
