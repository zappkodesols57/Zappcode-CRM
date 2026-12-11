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
1. Request arrives → `TenantMiddleware` finds slug: **subdomain** (`org-a.localhost:8000`) → **`X-Org-Slug` header** → **`session["org_slug"]`**.
2. No slug → `request.org = None` (admin, health, login pages).
3. Unknown slug → 404. Inactive org → 403.
4. Otherwise `request.org = org`, view runs inside `tenant_context(org)`: one transaction, `SET LOCAL app.current_org_id`, and the Python context used by `TenantModel.objects`.
5. `TenantModel.objects` returns only current-org rows; **no context → no rows** (fail closed). `TenantModel.all_objects` is unfiltered (platform/admin only). `save()` fills `org` from the context.

Note: the header/session only pick *which* org; checking that the logged-in user belongs to that org comes with auth/RBAC (P1-04). RLS policies + DB roles come in P1-01 point 3.

## 3. Tests
- `tests/tenancy/test_middleware.py` — subdomain / header / session resolution, subdomain priority, no slug, unknown → 404, inactive → 403, DB `app.current_org_id` set.
- `tests/isolation/test_tenant_manager.py` — Org A sees only Org A branches, cannot fetch Org B by id, no context → 0 rows, context cleared after block, `save()` auto-org, branch name unique per org only.

## 4. Manual QA
| # | Steps | Expected |
| :--- | :--- | :--- |
| 1 | `migrate`, open `/admin/` → Plans | 4 plans: FREE, STANDARD, PRO, ENTERPRISE |
| 2 | Create orgs `org-a`, `org-b` in admin; open `http://org-a.localhost:8000/health/` | `{"status":"ok","org":"org-a"}` |
| 3 | `curl -H "X-Org-Slug: org-b" http://localhost:8000/health/` | `"org":"org-b"` |
| 4 | `curl -H "X-Org-Slug: nope" …/health/` | 404 |
| 5 | Untick `is_active` on `org-b`, repeat 3 | 403 "Organization inactive" |
| 6 | `http://localhost:8000/health/` (no slug) | `"org": null` |
| 7 | Admin → Branches: add "Main" to org-a twice | second save fails (unique per org); "Main" in org-b is allowed |
