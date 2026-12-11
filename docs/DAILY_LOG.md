# Daily Log (team memory)

Short, easy notes: what was done each day and what the other dev should do next.
Newest day on top. Dates in DD/MM/YYYY.

---

## 11/12/2026 — Dev 1 (Phase 0 + start of P1-01)

**Branch:** `feature/p1-01-tenancy-setup` (made from `feature/project-docs`) · **Commit:** `77626c5` (local, not pushed yet)

### What we did (in simple words)
1. **Project skeleton** — Django 5 + DRF run with `uv`. Settings are in `config/settings/` (dev / test / prod). Time zone is IST (`Asia/Kolkata`), dates show as DD/MM/YYYY.
2. **Docker file** — `docker-compose.yml` starts PostgreSQL 16 + Redis 7 (+ web, worker, beat). Docker is not installed on Dev 1's PC yet, so we use local PostgreSQL there.
3. **Organization (= one customer / hospital)** — `apps/tenancy/models.py`: `Organization` (UUID id, slug, industry_pack, plan, entitlements JSON, is_active) and `Plan` (FREE / STANDARD / PRO / ENTERPRISE, auto-created by migration).
4. **TenantModel** — `apps/core/models.py`. Every business table must extend this. It adds `org`, `created_at`, `updated_at`, `created_by`. `Model.objects` shows **only the current org's rows**; with no org set it shows **nothing** (safe by default). `Model.all_objects` = all rows (admin only).
5. **Branch** — first tenant table (name unique inside one org).
6. **Minimal User** — custom user with email login and `org`. (Roles come in P1-04.)
7. **Tenant middleware** — `apps/core/middleware.py`. Finds the org of each request from: subdomain (`org-a.localhost:8000`) → header `X-Org-Slug` (platform admins only) → session. Unknown org → 404, inactive org → 403, user from another org → 403, not logged in → no org.
8. **Tests written** — `tests/tenancy/test_middleware.py`, `tests/isolation/test_tenant_manager.py` (2 orgs, checks Org A can't see Org B).
9. **Docs updated** — `Local_Setup.md`, `Data_Dictionary.md`, new `docs/features/tenancy.md`.

### Not done yet / open
- ✅ **Tests run: 17 / 17 passed** (`uv run pytest -v --create-db`, local PostgreSQL 18, database `zappcode_crm`).
- ✅ **Security fix done (later same day):** middleware now checks membership — Org A user asking for Org B → 403; not logged in → no org/tenant data; `X-Org-Slug` header works only for platform admins.
- RLS policies in PostgreSQL + DB roles + `@tenant_task` → next task (P1-01 point 3).

### How to use it in your code (rule for both devs)
```python
from apps.core.models import TenantModel

class Role(TenantModel):          # gets org, created_at, updated_at, created_by
    name = models.CharField(max_length=80)

# inside a request: request.org is set, Role.objects is already filtered by org
# in a script / shell / test:
from apps.core.tenant import tenant_context
with tenant_context(org):
    Role.objects.all()            # only this org
```

### Tasks for Dev 2 (next)
1. Pull `feature/p1-01-tenancy-setup`, copy `.env.example` → `.env`, follow `docs/05_SETUP_AND_INSTALLATION/Local_Setup.md` (section 2a with Docker or 2b without), run `uv sync` and `uv run python manage.py migrate`.
2. Run `uv run pytest -v` — all tests should pass. Tell Dev 1 if any fail.
3. Review this branch (code review checklist in `Coding_Standards.md` §5).
4. Start **P1-04 Custom Role Builder** in `apps/tenancy`: `CustomRole(TenantModel)` with fields from `Data_Dictionary.md` (`tenancy_customrole`), then add `role` FK on `User`. No hardcoded role names in code.
5. Then **P1-05** (permission matrix + OWN/TEAM/BRANCH/ALL scope), **P1-06** (field security), **P1-07** (audit log).
6. Agree with Dev 1 on `Contact` / `PipelineItem` service function names (needed by Telecaller desk in W3).
