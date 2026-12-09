from django.urls import path

from .views import LoginView
from .views_healthcheck import HealthCheck

app_name = "api"

urlpatterns = [
    path("health/", HealthCheck.as_view(), name="health"),
    path("login/", LoginView.as_view(), name="login"),
]
