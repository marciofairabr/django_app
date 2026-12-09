import json

from django.contrib.auth import get_user_model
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

    def test_dashboard_renders_for_authenticated_user(self):
        user = get_user_model().objects.create_user(
            username="dashboard-user", password="senha-forte-123"
        )
        self.client.force_login(user)
        response = self.client.get("/dashboard/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bem-vindo, dashboard-user")
        self.assertContains(response, "Painel")


class LoginLogoutTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="tester", password="senha-forte-123"
        )

    def test_invalid_login_shows_error_message(self):
        response = self.client.post(
            "/accounts/login/",
            {"username": "tester", "password": "senha-errada"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "errorlist")
        self.assertContains(response, "Por favor, entre com um usuário")

    def test_login_respects_next_parameter(self):
        response = self.client.post(
            "/accounts/login/?next=/dashboard/",
            {"username": "tester", "password": "senha-forte-123"},
        )
        self.assertRedirects(response, "/dashboard/")

    def test_logout_requires_post(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get("/accounts/logout/").status_code, 405)

        response = self.client.post("/accounts/logout/")
        self.assertEqual(response.status_code, 302)

    def test_dashboard_logout_uses_post_form(self):
        self.client.force_login(self.user)
        response = self.client.get("/dashboard/")
        self.assertContains(response, 'method="post"')
        self.assertContains(response, 'action="/accounts/logout/"')


class UrlReverseTests(TestCase):
    def test_named_routes_resolve(self):
        self.assertEqual(reverse("core:home"), "/")
        self.assertEqual(reverse("core:health"), "/health/")
        self.assertEqual(reverse("core:healthz"), "/healthz/")
        self.assertEqual(reverse("logout"), "/accounts/logout/")
