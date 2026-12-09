from django.http import JsonResponse
from django.db import connection
import redis

def healthcheck(request):
    status = {"status": "ok"}

    # DB check
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        status["db"] = "ok"
    except:
        status["db"] = "fail"

    # Redis check
    try:
        r = redis.Redis(host="redis", port=6379)
        r.ping()
        status["redis"] = "ok"
    except:
        status["redis"] = "fail"

    return JsonResponse(status)