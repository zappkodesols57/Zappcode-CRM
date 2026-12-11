# PostgreSQL Row-Level Security (RLS) Design

## 1. Database roles
| Role | Used by | Rights |
| :--- | :--- | :--- |
| `crm_owner` | Migrations only (CI/deploy step) | Owns tables; runs DDL. Never used by the running app. |
| `crm_app` | Django web + Celery workers | DML on tenant tables; **subject to RLS** (`NOBYPASSRLS`); `INSERT, SELECT` only on `tenancy_auditlog` and `billing_payment` |
| `crm_platform` | Super Admin console & platform jobs (pack registry, org create) | `BYPASSRLS`; separate DB connection alias `platform`; every action audited |
| `crm_readonly` | Reporting / support (optional) | `SELECT` only, subject to RLS |

`FORCE ROW LEVEL SECURITY` is enabled so even the table owner is filtered when it connects outside migrations.

## 2. Tenant context
```sql
-- set by middleware / @tenant_task at the start of every transaction
SET LOCAL app.current_org_id = '6f1c…-uuid';
```
- `SET LOCAL` lasts only until `COMMIT`/`ROLLBACK`, so a pooled connection never carries the old tenant (safe with PgBouncer transaction pooling).
- If the setting is missing, `current_setting('app.current_org_id', true)` returns `NULL`, the policy compares to `NULL`, and **no rows are returned** (fail closed).

## 3. Policy template (applied to every tenant table)
```sql
ALTER TABLE crm_core_pipelineitem ENABLE ROW LEVEL SECURITY;
ALTER TABLE crm_core_pipelineitem FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON crm_core_pipelineitem
    USING      (org_id = NULLIF(current_setting('app.current_org_id', true), '')::uuid)
    WITH CHECK (org_id = NULLIF(current_setting('app.current_org_id', true), '')::uuid);
```
- `USING` filters reads/updates/deletes; `WITH CHECK` blocks inserting or moving a row into another org.
- A reusable Django migration operation `EnableTenantRLS("app_label", "model")` generates this SQL; a CI check fails if any `TenantModel` table lacks the policy.

## 4. Special tables
| Table | Policy |
| :--- | :--- |
| `tenancy_organization`, `tenancy_plan`, `plugins_plugindefinition`, `verticals_verticalpack` | No RLS. `crm_app` gets `SELECT` only on `organization` (needed by middleware to resolve slug); writes only via `crm_platform`. |
| `tenancy_user` | RLS with extra clause allowing platform admins: `org_id = current_org OR (org_id IS NULL AND current_setting('app.is_platform', true) = 'on')`. Login lookup by email uses a `SECURITY DEFINER` function `auth_lookup_user(email)` returning id + org_id only. |
| `tenancy_auditlog` | Tenant policy + `REVOKE UPDATE, DELETE` from `crm_app` (append-only). |
| `billing_payment` | Tenant policy + no `UPDATE/DELETE` (reversal rows only). |
| Webhook receiver (`/hooks/plugins/{org_slug}/…`) | Resolves org by slug via `organization` SELECT, then sets context before touching `tenantpluginconnection`. |

## 5. Django integration
```python
# apps/core/tenant.py (design sketch)
@contextmanager
def tenant_context(org_id):
    with transaction.atomic():
        with connection.cursor() as cur:
            cur.execute("SELECT set_config('app.current_org_id', %s, true)", [str(org_id)])
        yield

def tenant_task(func):                       # Celery decorator
    @wraps(func)
    def wrapper(org_id, *args, **kwargs):
        with tenant_context(org_id):
            return func(org_id, *args, **kwargs)
    return wrapper
```
- `set_config(..., true)` = `SET LOCAL` with a bind parameter (no SQL injection).
- `ATOMIC_REQUESTS` is **not** used globally; the tenant middleware opens the transaction so the context and the request share it.
- Tenant-aware default manager also adds `.filter(org_id=current_org)` (defence in depth, readable ORM errors).

## 6. Mandatory tests (see `08_TESTING_AND_QA`)
1. Org A context: ORM, raw SQL and API cannot read Org B rows.
2. Insert with Org B `org_id` while in Org A context → error.
3. No context set → zero rows.
4. Celery task with `@tenant_task(orgA)` only sees Org A.
5. Two sequential requests on the same pooled connection with different orgs → no leakage.
6. Every `TenantModel` table has RLS enabled + forced (introspection test on `pg_class.relrowsecurity` / `relforcerowsecurity`).
