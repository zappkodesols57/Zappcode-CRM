"""Test-only URLs used by middleware tests."""

from django.db import connection
from django.http import JsonResponse
from django.urls import path


def whoami(request):
    with connection.cursor() as cursor:
        cursor.execute("SELECT current_setting('app.current_org_id', true)")
        db_org_id = cursor.fetchone()[0]
    org = request.org
    return JsonResponse({"org": org.slug if org else None, "db_org_id": db_org_id or None})


urlpatterns = [path("whoami/", whoami)]
