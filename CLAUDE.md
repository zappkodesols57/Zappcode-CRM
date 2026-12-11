# Zappcode CRM — Project Guide for Claude

Multi-tenant SaaS CRM (Zoho-style). One generic core engine; industries are added by **Vertical Packs (JSON)**. **Phase 1 is Hospital-first.** Team: 2 developers.

## Read before working
- Scope & decisions: `docs/00_EXECUTIVE_SUMMARY/README.md`
- Requirements: `docs/01_PROJECT_OVERVIEW/BRD.md` (FR-01..15, NFR-01..09)
- Plan & owners per sub-module (P1-01..P1-34): `docs/01_PROJECT_OVERVIEW/Roadmap.md`
- Architecture & app layout: `docs/02_SYSTEM_ARCHITECTURE/TRD.md`, `Code_Repo_Structure.md`
- Tables & RLS: `docs/03_DATABASE_DOCUMENTATION/` (Data_Dictionary, RLS_Policies, Hospital_Pack_Schema)
- Coding rules & review checklist: `docs/05_SETUP_AND_INSTALLATION/Coding_Standards.md`
- Tests required: `docs/08_TESTING_AND_QA/Test_Strategy.md`

## Stack
Python 3.12 (via `uv`) · Django 5 · DRF · HTMX + Alpine.js · PostgreSQL 16 (JSONB + Row-Level Security) · Redis 7 + Celery · Docker Compose.

## Non-negotiable platform rules
1. No model, table, template folder or role check named after an industry or client (no `Hospital` model, no `if role == "Doctor"`). Hospital behaviour goes into `apps/verticals/packs/healthcare.json` + metadata.
2. Business logic only in `apps/<app>/services/` (writes) and `selectors.py` (reads); web views and DRF ViewSets stay thin and call the same services.
3. Every tenant table inherits `TenantModel` (`org` FK) and gets a PostgreSQL RLS policy; tenant context set with `SET LOCAL app.current_org_id` inside a transaction; Celery tasks use `@tenant_task(org_id)`.
4. IST everywhere (`TIME_ZONE="Asia/Kolkata"`, `USE_TZ=True`, `timezone.now()`); show dates `DD/MM/YYYY`, times `hh:mm A`.
5. Tables use server-side pagination; password inputs have the eye toggle.
6. Every test suite creates at least 2 orgs and checks isolation.

## Docs stay in sync
If code changes a table, endpoint or decision, update the matching file under `docs/` in the same branch.
