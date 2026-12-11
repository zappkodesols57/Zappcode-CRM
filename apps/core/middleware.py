from django.conf import settings
from django.http import HttpResponseForbidden, HttpResponseNotFound

from apps.core.tenant import tenant_context
from apps.tenancy.selectors import get_org_by_slug


def _strip_port(host: str) -> str:
    return host.split(":", 1)[0].lower()


def _slug_from_subdomain(request) -> str | None:
    host = _strip_port(request.get_host())
    base = _strip_port(settings.BASE_DOMAIN)
    suffix = "." + base
    if not host.endswith(suffix):
        return None
    sub = host[: -len(suffix)]
    if not sub or "." in sub or sub == "www":
        return None
    return sub


def resolve_org_slug(request) -> str | None:
    """Order: subdomain -> X-Org-Slug header -> session."""
    slug = _slug_from_subdomain(request)
    if not slug:
        slug = (request.META.get(settings.TENANT_HEADER) or "").strip()
    if not slug and hasattr(request, "session"):
        slug = (request.session.get(settings.TENANT_SESSION_KEY) or "").strip()
    return slug.lower() or None


class TenantMiddleware:
    """Resolve the organization per request and run the view in its tenant context.

    - no slug -> ``request.org = None`` (platform pages: admin, health, login)
    - unknown slug -> 404, inactive org -> 403
    - else the view runs inside ``tenant_context(org)`` (transaction + SET LOCAL)
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.org = None
        slug = resolve_org_slug(request)
        if slug is None:
            return self.get_response(request)

        org = get_org_by_slug(slug)
        if org is None:
            return HttpResponseNotFound("Organization not found")
        if not org.is_active:
            return HttpResponseForbidden("Organization inactive")

        request.org = org
        with tenant_context(org):
            return self.get_response(request)
