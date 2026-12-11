# Technical Requirements Document (TRD): Multi-Tenant SaaS CRM

| Document Control | Details |
| :--- | :--- |
| Version | v1.1 (Hospital-first) — 11/12/2026 |
| Companion to | [BRD.md](../01_PROJECT_OVERVIEW/BRD.md) v1.2 · [Roadmap.md](../01_PROJECT_OVERVIEW/Roadmap.md) |
| Previous | v1.0 — 07/12/2026 (`TRD_Multi_Tenant_SaaS_CRM.docx`) |
| Changes in v1.1 | One TR numbering (Excel `TRB_Technical_Blueprint` order is master), TR-14/TR-15 added, Timeline sub-module links |

---

## 1. Architectural principles
1. **Zero industry hardcoding** — no table, model, template folder or role check named after an industry or client (no `Hospital` model, no `templates/hospital/`).
2. **Service layer first** — all business rules live in `apps/<app>/services/`. HTMX views, DRF ViewSets, Celery tasks and management commands call the same functions.
3. **Defense-in-depth tenancy** — tenant filter in Python (middleware + tenant-aware managers) **and** PostgreSQL RLS.
4. **Metadata over migrations** — new entities/fields for an industry are metadata rows + `JSONB`, never Django migrations.
5. **IST everywhere** — `TIME_ZONE = "Asia/Kolkata"`, `USE_TZ = True`, display `DD/MM/YYYY hh:mm A`.

## 2. Technology stack
| Layer | Choice |
| :--- | :--- |
| Language / runtime | Python 3.12, managed with `uv` |
| Web framework | Django 5.x |
| API | Django REST Framework + `drf-spectacular` (OpenAPI 3) + SimpleJWT |
| UI | Django templates + HTMX + Alpine.js + SortableJS (Kanban) + Chart.js + Bootstrap 5 / Bootstrap Icons |
| Database | PostgreSQL 16 — UUID PKs, `JSONB`, `GIN`, Row-Level Security |
| Async | Redis 7 + Celery 5 + Celery Beat |
| Encryption | `cryptography` Fernet (field & token encryption), HMAC-SHA256 (webhooks) |
| PDF | WeasyPrint |
| Excel | `openpyxl` (streaming read) |
| Tests / lint | pytest, pytest-django, factory_boy, coverage, ruff |
| Runtime (prod) | Docker, Gunicorn, Nginx, managed PostgreSQL & Redis |

## 3. Technical Requirements Matrix (TR-01 – TR-15)

| TR ID | Linked BRD | Django app | Core tables | Implementation spec | Timeline |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TR-01** | FR-01 | `apps/tenancy` | `Organization`, `Branch`, `BusinessConfiguration`, `PlanEntitlements` | UUID PKs; `entitlements` JSONB; middleware resolves org from subdomain/slug and checks `is_active`; service-layer quota guards on user/module/record create; terminology map & active modules JSON | P1-01, P1-02, P1-03 |
| **TR-02** | NFR-01 | `apps/tenancy` (core) | `TenantModel` abstract base + RLS policies on every tenant table | Middleware + `@tenant_task(org_id)` run `SET LOCAL app.current_org_id` inside `transaction.atomic()`; app DB role has no `BYPASSRLS`; migrations run as owner role | P1-01 |
| **TR-03** | FR-02 | `apps/tenancy` | `User`, `CustomRole`, `UserBranch`, `FieldPermission`, `AuditLog` | Capability-based permission guard (one function used by views and DRF permissions); scope evaluator `OWN/TEAM/BRANCH/ALL` with `reports_to` tree; field masker for forms, serializers and exports; append-only `AuditLog` service | P1-04 – P1-07 |
| **TR-04** | FR-03 | `apps/metadata` | `ModuleDefinition`, `FieldDefinition`, `RelationDefinition`, `LayoutDefinition` | Dynamic validator compiled from `FieldDefinition` (13 types) validating `JSONB` payloads; Fernet encryption into `encrypted_data` for `is_sensitive_encrypted` fields | P1-09 |
| **TR-05** | FR-04 | `apps/crm_core` | `Contact`, `Account`, `PipelineItem`, `DynamicRecord`, `RecordRelation`, `TimelineEvent`, `LeadSource`, `Campaign`, `Tag` | Composite `(org_id, module_id, stage_id, created_at DESC)` B-tree + `GIN(data jsonb_path_ops)`; unique `(org_id, external_lead_id)`; frozen `original_attribution` JSONB; normalized phone/email for dedup | P1-08, P1-10 |
| **TR-06** | FR-05 | `apps/blueprint` | `Stage`, `BlueprintTransition` | `TransitionExecutor.execute(record, to_stage, user, payload)` checks path, `allowed_roles`, `required_fields`, `required_files` inside one transaction with `select_for_update`; returns structured errors; non-empty stages can only be archived | P1-11, P1-12 |
| **TR-07** | FR-06 | `apps/blueprint` | `WorkflowRule`, `WebhookSubscription`, `WebhookDeliveryLog` | Domain events published after commit (`transaction.on_commit`) → Celery; actions: assign owner, create follow-up, send template, update field, webhook; exponential retry; `X-CRM-Signature` HMAC-SHA256 | P1-13 |
| **TR-08** | FR-13 | `apps/plugins` | `PluginDefinition`, `TenantPluginConnection`, `PluginFieldMapping`, `InboundLeadLog`, `AdCampaignMetric` | Encrypted credentials; inbound router `/hooks/plugins/{org_slug}/{plugin_key}/`; signature / verify-token check; payload → Contact + PipelineItem + DynamicRecord mapper; idempotent on `external_lead_id`; Celery Beat daily CPL sync | P1-17 – P1-19 |
| **TR-09** | FR-07 | `apps/omnichannel` | `Activity`, `EmailTemplate`, `WhatsAppTemplate`, `ProviderConnection` | `BaseEmailProvider` / `BaseWhatsAppProvider` adapters (SMTP, SendGrid, Meta Cloud API), BYOK per org; every touchpoint writes a `TimelineEvent`; Today/Upcoming/Overdue queries | P1-23 – P1-25 |
| **TR-10** | FR-08 | `apps/billing` | `QuoteEstimate`, `QuoteLineItem`, `InstallmentSchedule`, `Payment` | Polymorphic target (`target_module`, `target_record_id`); `Decimal` money maths; WeasyPrint PDF with IST timestamps; Razorpay/Stripe payment-link adapter; Beat due-date reminders; payments immutable (reversal = new row) | P1-31 |
| **TR-11** | FR-09 | `apps/verticals` | `VerticalPack` registry (`packs/healthcare.json`, `education.json`, `construction.json`, `b2b_sales.json`) | JSON-schema-validated packs; idempotent `VerticalSeederService.install(org, pack_key)` in one transaction; onboarding wizard | P1-30, P1-32 |
| **TR-12** | FR-10 | `apps/imports` | `ImportJob`, `ImportErrorRow` | Streaming `openpyxl` read, mapping UI, dry-run, chunked Celery import (500 rows/chunk), error CSV; `import_zappcodecrm` command with `--dry-run` and `unmapped_report.csv`; exports respect field masking and are audited | P1-14 – P1-16 |
| **TR-13** | FR-11, FR-12 | `apps/web`, `apps/api` | Shared `services/` | Zero business logic in views; DRF `/api/v1/` with JWT + tenant API keys, pagination, filtering, rate limiting; Swagger at `/api/v1/docs/`; Chart.js dashboards from aggregated service queries | P1-20, P1-21, P1-33 |
| **TR-14** | FR-14 | `apps/scheduling` | `CalendarSchedule`, `AvailabilityRule`, `NotificationRule`, `Notification`, `ReminderQueue` | Generic calendar on (`target_module`, `target_record_id`); slot generator from availability rules; double-booking guard via PostgreSQL exclusion constraint on `(org_id, owner_user_id, tstzrange)`; Beat reminder dispatcher; HTMX notification bell | P1-26 – P1-29 |
| **TR-15** | FR-15, NFR-08/09 | `apps/web`, `apps/tenancy` | `CustomRole.default_workspace`, `UserPreference` | Role-driven landing page & sidebar from capabilities; onboarding checklist; profile & password screens with eye toggle; global pagination component | P1-02, P1-20, P1-22 |
| (QA) | NFR-01..07 | all | — | pytest isolation suite, 80% coverage gate, 100k-record benchmark, deploy | P1-34 |

## 4. Multi-tenancy & RLS design (TR-02)
- Every tenant table inherits `TenantModel` (`org = ForeignKey(Organization)`, indexed, non-null).
- Policy per table: `USING (org_id = current_setting('app.current_org_id')::uuid)` and same `WITH CHECK`.
- Request flow: middleware resolves org → opens `transaction.atomic()` → `SET LOCAL app.current_org_id = '<uuid>'` → view → commit/rollback clears the setting.
- Celery: every tenant task is decorated `@tenant_task`, receives `org_id` explicitly, and does the same `SET LOCAL`.
- Super Admin tools use a separate DB role with `BYPASSRLS`, only from the platform admin area, always audited.
- Full SQL: [RLS_Policies.md](../03_DATABASE_DOCUMENTATION/RLS_Policies.md).

## 5. Metadata & JSONB strategy (TR-04 / TR-05)
- Composite B-tree `(org_id, module_id, stage_id, created_at DESC)` on `DynamicRecord`; `(org_id, stage_id, created_at DESC)` on `PipelineItem`.
- `GIN (data jsonb_path_ops)` on `DynamicRecord.data` for containment filters.
- Typed sort/filter: `Cast(KeyTextTransform(key, "data"), FloatField()/DateField())` chosen from `FieldDefinition.field_type`.
- Expression indexes for hot fields (e.g. `(data->>'slot_datetime')`) added per pack after profiling.
- Sensitive fields are stored only in `encrypted_data` and never in `data`.
- Details: [Indexing_and_JSONB.md](../03_DATABASE_DOCUMENTATION/Indexing_and_JSONB.md).

## 6. Inbound lead pipeline (TR-08)
1. External source POSTs to `/hooks/plugins/{org_slug}/{plugin_key}/`.
2. Signature / verify token checked against the encrypted `TenantPluginConnection`; raw payload saved to `InboundLeadLog`; respond `200` fast.
3. Celery `@tenant_task` processes: `PluginFieldMapper` → `DeduplicationService` → `AttributionService` (freeze) → `AssignmentService` (round-robin / branch) → `TimelineEvent` → `record.created` event → workflows (welcome WhatsApp/Email).
4. Same `external_lead_id` again → no new record (idempotent).

## 7. Verification strategy (summary)
Tenant isolation suite (ORM, API, Celery, raw SQL), Blueprint & metadata tests, pack seeding tests, plugin payload replay, 100k-record benchmark, legacy dry-run. Details: [Test_Strategy.md](../08_TESTING_AND_QA/Test_Strategy.md).
