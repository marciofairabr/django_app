from django.contrib import admin
from django.urls import path, include
from .views import healthcheck

urlpatterns = [
    path("health/", healthcheck),
    path(
        "admin/",
        admin.site.urls
    ),

    path(
        "accounts/",
        include("django.contrib.auth.urls")
    ),

    path(
        "api/",
        include("api.urls")
    ),
]