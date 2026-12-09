from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("", include("core.urls")),
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("dashboard/", include("authentication.urls")),
]

# Rotas de API só são registradas quando o Django REST Framework está
# instalado, para que o projeto continue subindo em ambientes mínimos.
try:
    import rest_framework  # noqa: F401
    import rest_framework_simplejwt  # noqa: F401
except ImportError:  # pragma: no cover
    pass
else:
    urlpatterns.append(path("api/", include("api.urls")))
