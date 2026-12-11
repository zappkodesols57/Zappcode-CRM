from django.db import migrations

# Starting values; final limits are decided in P1-03 (Plan & Module Entitlements).
PLANS = [
    ("FREE", "Free", {"max_users": 3, "max_custom_modules": 2, "max_records": 1000, "features": []}),
    (
        "STANDARD",
        "Standard",
        {"max_users": 15, "max_custom_modules": 10, "max_records": 50000, "features": []},
    ),
    (
        "PRO",
        "Pro",
        {"max_users": 50, "max_custom_modules": 30, "max_records": 250000, "features": []},
    ),
    (
        "ENTERPRISE",
        "Enterprise",
        {"max_users": None, "max_custom_modules": None, "max_records": None, "features": []},
    ),
]


def seed_plans(apps, schema_editor):
    Plan = apps.get_model("tenancy", "Plan")
    for code, name, entitlements in PLANS:
        Plan.objects.update_or_create(
            code=code,
            defaults={"name": name, "default_entitlements": entitlements, "is_active": True},
        )


def unseed_plans(apps, schema_editor):
    Plan = apps.get_model("tenancy", "Plan")
    Plan.objects.filter(code__in=[p[0] for p in PLANS], organizations__isnull=True).delete()


class Migration(migrations.Migration):
    dependencies = [("tenancy", "0001_initial")]

    operations = [migrations.RunPython(seed_plans, unseed_plans)]
