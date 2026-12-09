from rest_framework.views import APIView
from rest_framework.response import Response
from django.db import connection


class HealthCheck(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                db_ok = True
        except Exception:
            db_ok = False

        return Response({
            "status": "ok",
            "database": db_ok
        })