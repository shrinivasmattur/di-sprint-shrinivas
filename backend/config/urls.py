"""Root URL configuration for Annapoorna Tiffin Centre API."""

from django.contrib import admin
from django.db import connection
from django.http import JsonResponse
from django.urls import include, path
from django.utils import timezone
from zoneinfo import ZoneInfo


def health_check(_request):
    """Lightweight health endpoint verifying database connectivity and IST clock."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    now_ist = timezone.now().astimezone(ZoneInfo("Asia/Kolkata"))
    return JsonResponse(
        {
            "status": "ok",
            "service": "annapoorna-tiffin-api",
            "timezone": "Asia/Kolkata",
            "server_time_ist": now_ist.isoformat(),
        }
    )


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health_check, name="health-check"),
    path("api/auth/", include("accounts.urls")),
    path("api/", include("operations.urls")),
    path("api/", include("orders.urls")),
]
