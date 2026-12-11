import uuid

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models

from apps.core.models import TenantModel

# ---------------------------------------------------------------------------
# Platform tables (no RLS) — Data_Dictionary.md §1
# ---------------------------------------------------------------------------


class Plan(models.Model):
    class Code(models.TextChoices):
        FREE = "FREE", "Free"
        STANDARD = "STANDARD", "Standard"
        PRO = "PRO", "Pro"
        ENTERPRISE = "ENTERPRISE", "Enterprise"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=32, unique=True, choices=Code.choices)
    name = models.CharField(max_length=64)
    # {max_users, max_custom_modules, max_records, features: [...]}
    default_entitlements = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return self.name


class Organization(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=63, unique=True)
    # Informational only (e.g. "healthcare"); never used for branching logic.
    industry_pack = models.CharField(max_length=32, null=True, blank=True)
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, related_name="organizations")
    # Effective limits: plan defaults + per-org overrides.
    entitlements = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return self.name


# ---------------------------------------------------------------------------
# Users — minimal now (needed before first migration); RBAC fields come later.
# ---------------------------------------------------------------------------


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, email, password, **extra):
        email = self.normalize_email((email or "").strip()).lower()
        if not email:
            raise ValueError("Email is required")
        user = self.model(email=email, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra):
        extra.setdefault("is_staff", False)
        extra.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra)

    def create_superuser(self, email, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        extra.setdefault("is_platform_admin", True)
        return self._create_user(email, password, **extra)


class User(AbstractBaseUser, PermissionsMixin):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    # Null only for platform Super Admins.
    org = models.ForeignKey(
        Organization, on_delete=models.PROTECT, null=True, blank=True, related_name="users"
    )
    email = models.EmailField(max_length=254, unique=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    full_name = models.CharField(max_length=150)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_platform_admin = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    EMAIL_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    def __str__(self) -> str:
        return self.email


# ---------------------------------------------------------------------------
# Tenant tables
# ---------------------------------------------------------------------------


class Branch(TenantModel):
    name = models.CharField(max_length=150)
    code = models.CharField(max_length=20, null=True, blank=True)
    address = models.CharField(max_length=300, null=True, blank=True)
    city = models.CharField(max_length=100, null=True, blank=True)
    state = models.CharField(max_length=100, null=True, blank=True)
    pincode = models.CharField(max_length=10, null=True, blank=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    # {"mon": [["09:00","13:00"],["17:00","21:00"]], ...}
    working_hours = models.JSONField(default=dict, blank=True)
    # list of "YYYY-MM-DD" (displayed DD/MM/YYYY)
    holidays = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta(TenantModel.Meta):
        verbose_name_plural = "branches"
        constraints = [
            models.UniqueConstraint(fields=["org", "name"], name="tenancy_branch_org_name_uniq"),
        ]

    def __str__(self) -> str:
        return self.name
