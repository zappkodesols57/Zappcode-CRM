import pytest
from django.db import IntegrityError, transaction

from apps.core.tenant import get_current_org, tenant_context
from apps.tenancy.models import Branch
from tests.factories import BranchFactory

pytestmark = pytest.mark.django_db


@pytest.fixture
def branches(org_a, org_b):
    BranchFactory(org=org_a, name="A Main")
    BranchFactory(org=org_a, name="A East")
    BranchFactory(org=org_b, name="B Main")


def test_org_a_context_sees_only_org_a_rows(org_a, org_b, branches):
    with tenant_context(org_a):
        names = set(Branch.objects.values_list("name", flat=True))
    assert names == {"A Main", "A East"}

    with tenant_context(org_b):
        names = set(Branch.objects.values_list("name", flat=True))
    assert names == {"B Main"}


def test_org_a_cannot_fetch_org_b_row_by_id(org_a, org_b, branches):
    b_branch = Branch.all_objects.get(name="B Main")

    with tenant_context(org_a):
        assert not Branch.objects.filter(pk=b_branch.pk).exists()


def test_no_context_returns_zero_rows(branches):
    assert get_current_org() is None
    assert Branch.objects.count() == 0
    assert Branch.all_objects.count() == 3


def test_context_is_cleared_after_block(org_a):
    with tenant_context(org_a):
        assert get_current_org() == org_a
    assert get_current_org() is None


def test_save_fills_org_from_context(org_a, org_b):
    with tenant_context(org_a):
        branch = Branch.objects.create(name="Auto Org")
    assert branch.org == org_a


def test_branch_name_unique_per_org_only(org_a, org_b):
    BranchFactory(org=org_a, name="Main")
    BranchFactory(org=org_b, name="Main")  # same name in another org is fine

    with pytest.raises(IntegrityError), transaction.atomic():
        BranchFactory(org=org_a, name="Main")
