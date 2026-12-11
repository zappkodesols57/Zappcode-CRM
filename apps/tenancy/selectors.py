from apps.tenancy.models import Organization


def get_org_by_slug(slug: str | None) -> Organization | None:
    """Organization for a slug (active or not), or None. Caller decides on inactive."""
    slug = (slug or "").strip().lower()
    if not slug:
        return None
    return Organization.objects.select_related("plan").filter(slug=slug).first()
