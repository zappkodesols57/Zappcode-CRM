import factory

from apps.tenancy.models import Branch, Organization, Plan, User


def get_plan(code: str = Plan.Code.FREE) -> Plan:
    """Plans are seeded by migration 0002; reuse them."""
    return Plan.objects.get(code=code)


class OrganizationFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Organization

    name = factory.Sequence(lambda n: f"Org {n}")
    slug = factory.Sequence(lambda n: f"org-{n}")
    plan = factory.LazyFunction(get_plan)
    is_active = True


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    email = factory.Sequence(lambda n: f"user{n}@example.com")
    full_name = factory.Sequence(lambda n: f"User {n}")
    org = factory.SubFactory(OrganizationFactory)
    password = factory.django.Password("test-pass-123")


class BranchFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Branch

    org = factory.SubFactory(OrganizationFactory)
    name = factory.Sequence(lambda n: f"Branch {n}")
