import django
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.shortcuts import render


@login_required
def dashboard(request):
    User = get_user_model()

    context = {
        "total_users": User.objects.count(),
        "active_users": User.objects.filter(is_active=True).count(),
        "staff_users": User.objects.filter(is_staff=True).count(),
        "superusers": User.objects.filter(is_superuser=True).count(),
        "debug": settings.DEBUG,
        "db_engine": settings.DATABASES["default"]["ENGINE"].rsplit(".", 1)[-1],
        "django_version": django.get_version(),
    }

    return render(request, "dashboard.html", context)
