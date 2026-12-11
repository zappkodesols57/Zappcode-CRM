import uuid

from django.conf import settings
from django.db import models

from apps.core.tenant import get_current_org


class TenantManager(models.Manager):
    """Default manager for tenant tables: only rows of the current org.

    No tenant context -> empty queryset (fail closed, same as the RLS policy).
    Platform / admin code that must see every org uses ``Model.all_objects``.
    """

    def get_queryset(self):
        qs = super().get_queryset()
        org = get_current_org()
        if org is None:
            return qs.none()
        return qs.filter(org=org)


class TenantModel(models.Model):
    """Abstract base for every tenant table (Data_Dictionary.md §0)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    org = models.ForeignKey(
        "tenancy.Organization",
        on_delete=models.PROTECT,
        related_name="+",
        db_index=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
    )

    objects = TenantManager()  # first = default manager (tenant filtered)
    all_objects = models.Manager()  # noqa: DJ012 - unfiltered, platform/admin only

    class Meta:
        abstract = True
        base_manager_name = "all_objects"

    def save(self, *args, **kwargs):
        if self.org_id is None:
            org = get_current_org()
            if org is not None:
                self.org = org
        super().save(*args, **kwargs)
