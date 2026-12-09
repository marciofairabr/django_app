from rest_framework.views import APIView
from rest_framework.response import Response
from django.db import connection
import os

import ldap
import redis


class HealthCheckView(APIView):

    authentication_classes = []
    permission_classes = []

    def get(self, request):

        status = {
            "django": "ok",
            "database": self.check_db(),
            "redis": self.check_redis(),
            "ldap": self.check_ldap(),
        }

        http_status = 200 if all(v == "ok" for v in status.values()) else 500

        return Response(status, status=http_status)

    def check_db(self):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
            return "ok"
        except Exception:
            return "error"

    def check_redis(self):
        try:
            r = redis.Redis(
                host=os.getenv("REDIS_HOST", "redis"),
                port=int(os.getenv("REDIS_PORT", "6379")),
                db=0,
            )
            r.ping()
            return "ok"
        except Exception:
            return "error"

    def check_ldap(self):
        try:
            conn = ldap.initialize(os.getenv("LDAP_SERVER_URI", "ldap://ldap:389"))
            conn.simple_bind_s(
                os.getenv("LDAP_BIND_DN", ""),
                os.getenv("LDAP_BIND_PASSWORD", ""),
            )
            return "ok"
        except Exception:
            return "error"

from django.contrib.auth.models import User
from rest_framework.views import APIView
from rest_framework.response import Response


class DashboardView(APIView):

    def get(self, request):

        return Response({
            "users_total": User.objects.count(),
            "users_active": User.objects.filter(is_active=True).count(),
            "staff_users": User.objects.filter(is_staff=True).count(),
            "superusers": User.objects.filter(is_superuser=True).count(),
        })

class UserStatsView(APIView):

    def get(self, request):

        users = User.objects.all()

        data = [
            {
                "username": u.username,
                "email": u.email,
                "active": u.is_active,
                "staff": u.is_staff,
            }
            for u in users
        ]

        return Response(data)

