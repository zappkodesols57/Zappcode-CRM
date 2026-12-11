from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


def health(request):
    org = getattr(request, "org", None)
    return JsonResponse({"status": "ok", "org": org.slug if org else None})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health, name="health"),
    path("api/v1/", include(([], "api"), namespace="api-v1")),
]
