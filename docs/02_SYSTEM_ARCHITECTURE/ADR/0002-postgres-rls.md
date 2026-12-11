# ADR 0002 — Tenant isolation with PostgreSQL Row-Level Security

- **Status:** Accepted · **Date:** 11/12/2026

## Context
Hospitals store patient data. One forgotten `.filter(org=...)` would leak Hospital A's patients to Hospital B.

## Decision
- Shared database, shared schema, `org_id` on every tenant table.
- **Two layers:** (1) Django tenant middleware + tenant-aware managers; (2) PostgreSQL RLS policies using `current_setting('app.current_org_id')`.
- Context set with `SET LOCAL` inside a transaction (safe with connection pooling), for requests (middleware) and Celery (`@tenant_task`).
- App DB role cannot bypass RLS; migrations use an owner role; Super Admin tooling uses a separate audited `BYPASSRLS` role.

## Consequences
- ✅ Even raw SQL or a buggy query returns only the current tenant's rows.
- ⚠️ All tenant work must run inside a transaction with context set; missing context returns zero rows (fails closed).
- ⚠️ Tests must cover HTTP, API, Celery and raw SQL paths.

## Alternatives rejected
- App-level filtering only — one bug = data leak.
- Database-per-tenant — expensive and slow to onboard in < 5 minutes.
