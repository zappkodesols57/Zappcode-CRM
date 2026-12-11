# Feature: Tenancy foundation (Phase 0 + P1-01 point 1)

## 1. What was built
| Piece | File |
| :--- | :--- |
| Settings (IST, DD/MM/YYYY, DRF, Celery, env) | `config/settings/{base,dev,test,prod}.py` |
| `Plan`, `Organization`, minimal `User`, `Branch` | `apps/tenancy/models.py` |
| Seed 4 plans | `apps/tenancy/migrations/0002_seed_plans.py` |
| `create_organization()` service | `apps/tenancy/services/organization.py` |
| `get_org_by_slug()` selector | `apps/tenancy/selectors.py` |
| Abstract `TenantModel` + `TenantManager` | `apps/core/models.py` |
| Tenant context (`ContextVar` + `SET LOCAL app.current_org_id`) | `apps/core/tenant.py` |
| `TenantMiddleware` | `apps/core/middleware.py` |
| Docker (PG16, Redis7, web, worker, beat) | `docker-compose.yml`, `Dockerfile` |

## 2. Flow
1. Request arrives → `TenantMiddleware` finds slug: **subdomain** (`org-a.localhost:8000`) → **`X-Org-Slug` header (platform admins only; ignored for others)** → **`session["org_slug"]`**.
2. No slug → `request.org = None` (admin, health, login pages).
3. Unknown slug → 404. Inactive org → 403.
4. Not logged in → `request.org = None`, no tenant context (no tenant data without login).
5. Logged in but `user.org != org` and not platform admin → 403 "Not a member of this organization".
6. Otherwise `request.org = org`, view runs inside `tenant_context(org)`: one transaction, `SET LOCAL app.current_org_id`, and the Python context used by `TenantModel.objects`.
5. `TenantModel.objects` returns only current-org rows; **no context → no rows** (fail closed). `TenantModel.all_objects` is unfiltered (platform/admin only). `save()` fills `org` from the context.

Note: RLS policies + DB roles come in P1-01 point 3. Org API keys (`tenancy_apikey`) will later be another way to pick an org for the API.

## 3. Tests
- `tests/tenancy/test_middleware.py` — subdomain / session resolution, header only for platform admin (ignored for normal user), subdomain priority, Org A user on Org B → 403, platform admin any org, anonymous → no context, no slug, unknown → 404, inactive → 403, DB `app.current_org_id` set.
- `tests/isolation/test_tenant_manager.py` — Org A sees only Org A branches, cannot fetch Org B by id, no context → 0 rows, context cleared after block, `save()` auto-org, branch name unique per org only.

## 4. Manual QA
| # | Steps | Expected |
| :--- | :--- | :--- |
| 1 | `migrate`, open `/admin/` → Plans | 4 plans: FREE, STANDARD, PRO, ENTERPRISE |
| 2 | Create orgs `org-a`, `org-b` and user `a@x.com` (org = org-a) in admin. Log in at `http://org-a.localhost:8000/admin/` as `a@x.com` (give staff), open `http://org-a.localhost:8000/health/` | `{"status":"ok","org":"org-a"}` |
| 3 | Same browser session, open `http://org-b.localhost:8000/health/` (log in there as `a@x.com`) | 403 "Not a member of this organization" |
| 4 | Logged out, open `http://org-a.localhost:8000/health/` | `"org": null` (no tenant data without login) |
| 5 | Open `http://nope.localhost:8000/health/` | 404 |
| 6 | Untick `is_active` on `org-a`, repeat 2 | 403 "Organization inactive" |
| 6b | `curl -H "X-Org-Slug: org-b" http://localhost:8000/health/` (not logged in) | `"org": null` (header ignored unless platform admin) |
| 7 | Admin → Branches: add "Main" to org-a twice | second save fails (unique per org); "Main" in org-b is allowed |
