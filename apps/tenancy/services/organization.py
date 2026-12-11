from django.db import transaction
from django.utils.text import slugify

from apps.tenancy.models import Organization, Plan


@transaction.atomic
def create_organization(
    *,
    name: str,
    slug: str | None = None,
    plan_code: str = Plan.Code.FREE,
    industry_pack: str | None = None,
) -> Organization:
    """Create an org on a plan; effective entitlements start as the plan defaults."""
    name = (name or "").strip()
    if not name:
        raise ValueError("Organization name is required")
    slug = slugify((slug or "").strip() or name)[:63]
    if not slug:
        raise ValueError("Organization slug is required")

    plan = Plan.objects.get(code=plan_code, is_active=True)
    return Organization.objects.create(
        name=name,
        slug=slug,
        plan=plan,
        industry_pack=(industry_pack or "").strip() or None,
        entitlements=dict(plan.default_entitlements),
    )
