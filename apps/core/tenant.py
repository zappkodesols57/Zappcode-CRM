"""Tenant context: which organization the current request / task works for.

Two layers (defence in depth, TRD §3):
1. Python: a ContextVar read by ``TenantManager`` to filter querysets by org.
2. PostgreSQL: ``SET LOCAL app.current_org_id`` inside a transaction, used by RLS
   policies (policies themselves arrive in P1-01 point 3).
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from typing import TYPE_CHECKING

from django.db import connection, transaction

if TYPE_CHECKING:
    from apps.tenancy.models import Organization

_current_org: ContextVar[Organization | None] = ContextVar("current_org", default=None)


def get_current_org() -> Organization | None:
    return _current_org.get()


def get_current_org_id():
    org = _current_org.get()
    return org.pk if org else None


@contextmanager
def tenant_context(org: Organization) -> Iterator[Organization]:
    """Run the block for ``org``: one transaction + SET LOCAL + ContextVar.

    ``set_config(..., true)`` equals ``SET LOCAL`` with a bind parameter, so the value
    is cleared at COMMIT/ROLLBACK and a pooled connection never keeps the old tenant.
    """
    token = _current_org.set(org)
    try:
        with transaction.atomic():
            with connection.cursor() as cursor:
                cursor.execute("SELECT set_config('app.current_org_id', %s, true)", [str(org.pk)])
            yield org
    finally:
        _current_org.reset(token)
