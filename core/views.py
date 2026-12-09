import json

from django.conf import settings
from django.db import connection
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render


def home(request):
    context = {
        "debug": settings.DEBUG,
    }
    return render(request, "home.html", context)


def health(request):
    """Healthcheck simples, sem dependências opcionais.

    Retorna 200 quando o Django responde e o banco está acessível,
    503 caso contrário.
    """
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        db_ok = True
    except Exception:
        db_ok = False

    payload = {
        "status": "ok" if db_ok else "error",
        "database": db_ok,
    }
    return JsonResponse(payload, status=200 if db_ok else 503)


def health_ready(request):
    """Versão textual usada por scripts de deploy/rollback."""
    response = health(request)
    body = json.loads(response.content.decode("utf-8"))
    return HttpResponse(
        "ok" if body["status"] == "ok" else "error",
        status=response.status_code,
        content_type="text/plain",
    )
