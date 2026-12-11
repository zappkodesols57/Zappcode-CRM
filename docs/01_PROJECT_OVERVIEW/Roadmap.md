# Roadmap — Phase 1 Hospital-First Plan (2 Developers)

| Item | Value |
| :--- | :--- |
| Source of truth | `docs/references/CRM_Phase_1_Timeline.xlsx` (34 sub-modules, 100 points, **570 h**) |
| Team | Dev 1 (Platform/Backend lead) · Dev 2 (Product/Full-stack lead) |
| Capacity assumption | 8 h/day · 5 days/week = 40 h/week per dev |
| Load | Dev 1 = **302 h** (≈ 7.6 weeks) · Dev 2 = **268 h** (≈ 6.7 weeks) · Total **570 h** |
| Last updated | 11/12/2026 |

---

## 1. Phase overview

| Week | Phase | Goal | Exit gate |
| :--- | :--- | :--- | :--- |
| W0 | Docs | This documentation set (`docs/00`–`docs/08`) reviewed and signed off | All 9 folders approved |
| W1 | Phase 0 — Setup | Code repo, Django skeleton, Docker (PostgreSQL 16, Redis 7, Celery), CI (pytest + ruff), `.env.example` | `docker compose up` works; CI green |
| W2–W3 | Phase 1A — Core | Tenancy + RLS, business setup, entitlements (Dev 1) · Roles, permissions, field security, audit logs (Dev 2) | RLS isolation tests pass; roles enforced in UI & API |
| W3–W5 | Phase 1B — Engine | Standard CRM core, metadata studio, relations, stages & Blueprint (Dev 1) · Telecaller desk, follow-ups, Kanban, Doctor OPD start (Dev 2) | Custom module created via UI; invalid stage moves blocked |
| W5–W8 | Phase 1C — Hospital product | Workflows, imports, migration, plugins (Dev 1) · Calendar, reminders, `healthcare.json`, billing, secondary packs, admin dashboard, analytics (Dev 2) | Hospital org onboarded in < 5 min; Meta/Web leads captured |
| W8–W9 | Phase 1D — API & hardening | DRF API v1 + Swagger, test suite, performance benchmark, deploy, pilot (Dev 1; Dev 2 joins after W8) | Launch checklist L-01..L-05 green |
| W10 | Buffer | Slippage, bug fixing, pilot feedback | Pilot hospital sign-off |

**If the plan slips:** cut in this order: (1) P1-32 Secondary packs → move to early Phase 2, (2) P1-16 legacy migration (only if no pilot needs it), (3) P1-21 point 3 leaderboards. Never cut P1-01, P1-06, P1-12 or P1-34 (security & isolation).

## 2. Who does what (and why)
- **Dev 1 — Platform:** owns everything data-layer and integration: tenancy/RLS, metadata engine, Blueprint, imports, plugins, API and the final security/performance gate. These pieces share low-level code (`TenantModel`, services layer) so one owner keeps them consistent.
- **Dev 2 — Product:** owns RBAC (built in parallel during W2–W3 inside `apps/tenancy`) then all user-facing hospital workspaces: Telecaller desk, Doctor OPD & calendar, Hospital pack, billing, admin dashboard and analytics.
- **Shared:** code review of each other's PRs (mandatory), Phase 0 setup in W1, pilot go-live in W9–W10.

### Dependency hand-offs (critical path)
| Dev 2 needs | From Dev 1 | Needed by | How to unblock early |
| :--- | :--- | :--- | :--- |
| `Organization`, `Branch`, `TenantModel`, middleware | P1-01 | W2 (day 3) | Dev 1 merges P1-01 point 1 first (6 h) |
| `Contact` / `PipelineItem` service functions | P1-08 | W3 end | Agree service function signatures in W1; Dev 2 builds UI against them |
| `Stage` + `TransitionExecutor` | P1-11, P1-12 | W4 (Kanban) | Kanban drag UI first, wire gates when P1-12 merges (W5) |
| `ModuleDefinition` / `DynamicRecord` | P1-09 | W4–W5 (OPD modules) | Hospital pack JSON authored against the documented schema in `03_DATABASE_DOCUMENTATION` |
| Event bus (`record.created`, etc.) | P1-13 | W5–W6 (reminders) | Reminders scheduled directly first, moved onto event bus later |

## 3. Sub-module schedule

| ID | Dev | Category | Sub-Module | Points | Hours | Weeks |
| :--- | :--- | :--- | :--- | ---: | ---: | :--- |
| P1-01 | Dev 1 | Multi-Tenant & Business Setup | Organization & Multi-Branch Isolation (RLS) | 3 | 24 | W2 |
| P1-02 | Dev 1 | Multi-Tenant & Business Setup | Hospital / Business Setup Center | 3 | 16 | W2 |
| P1-03 | Dev 1 | Multi-Tenant & Business Setup | Plan & Module Entitlements | 2 | 12 | W3 |
| P1-08 | Dev 1 | Standard Models & No-Code Studio | Standard CRM Core (Patient / Account / Lead) | 3 | 20 | W3 |
| P1-09 | Dev 1 | Standard Models & No-Code Studio | No-Code Custom Module & Field Studio | 4 | 24 | W3–W4 |
| P1-10 | Dev 1 | Standard Models & No-Code Studio | Loose Cross-Module Relations (RecordRelation) | 3 | 16 | W4 |
| P1-11 | Dev 1 | Custom Stages & Blueprint | Customer Custom Lead Stages Builder | 3 | 16 | W4–W5 |
| P1-12 | Dev 1 | Custom Stages & Blueprint | Blueprint Stage Rules & Validation | 3 | 20 | W5 |
| P1-13 | Dev 1 | Custom Stages & Blueprint | Async Workflows & Webhooks | 3 | 16 | W5–W6 |
| P1-14 | Dev 1 | Data Connections & Import History | Excel / CSV Mapper (Standard & Custom Models) | 3 | 20 | W6 |
| P1-15 | Dev 1 | Data Connections & Import History | Import History & Error Reports | 2 | 10 | W6 |
| P1-16 | Dev 1 | Data Connections & Import History | Legacy zappcodecrm Migration | 3 | 16 | W6–W7 |
| P1-17 | Dev 1 | Plugins & Meta Connectors | Plug-and-Play Plugin Store | 2 | 12 | W7 |
| P1-18 | Dev 1 | Plugins & Meta Connectors | Meta Lead Ads Connector | 3 | 20 | W7–W8 |
| P1-19 | Dev 1 | Plugins & Meta Connectors | Google Ads, Webform & Practo/Webhook Hub | 3 | 16 | W8 |
| P1-33 | Dev 1 | API, Security QA & Launch | DRF REST API v1 & OpenAPI/Swagger | 3 | 20 | W8 |
| P1-34 | Dev 1 | API, Security QA & Launch | RLS Isolation, RBAC Audit & Hospital Pilot Go-Live | 4 | 24 | W8–W9 |
| P1-04 | Dev 2 | Role Based Access Control | Custom Role Builder | 3 | 20 | W2 |
| P1-05 | Dev 2 | Role Based Access Control | Permission Management Matrix | 3 | 16 | W2 |
| P1-06 | Dev 2 | Role Based Access Control | Field-Level Security & ePHI Encryption | 3 | 16 | W2–W3 |
| P1-07 | Dev 2 | Role Based Access Control | User Activity & Audit Logs | 3 | 16 | W3 |
| P1-23 | Dev 2 | Telecaller Lead Workspace | Simplified Lead Management Desk | 3 | 16 | W3–W4 |
| P1-24 | Dev 2 | Telecaller Lead Workspace | Call, WhatsApp & Follow-Up Boards | 3 | 16 | W4 |
| P1-25 | Dev 2 | Telecaller Lead Workspace | Kanban Pipeline & Quick OPD Booking | 3 | 16 | W4 |
| P1-26 | Dev 2 | Doctor OPD, Calendar & Notifications | Doctor OPD & Appointment View | 2 | 12 | W4–W5 |
| P1-27 | Dev 2 | Doctor OPD, Calendar & Notifications | Interactive Doctor Calendar | 3 | 20 | W5 |
| P1-28 | Dev 2 | Doctor OPD, Calendar & Notifications | Notifications & Reminders Engine | 3 | 16 | W5–W6 |
| P1-29 | Dev 2 | Doctor OPD, Calendar & Notifications | Doctor Profile & Slot Settings | 2 | 8 | W6 |
| P1-30 | Dev 2 | Hospital Pack & Billing | Hospital-First Starter Pack (healthcare.json) | 3 | 20 | W6 |
| P1-31 | Dev 2 | Hospital Pack & Billing | Treatment Quotes, Installments & Payments | 3 | 16 | W6–W7 |
| P1-32 | Dev 2 | Hospital Pack & Billing | Secondary Packs (Education, Construction, B2B) | 3 | 16 | W7 |
| P1-20 | Dev 2 | Admin Management & Analytics | Hospital Admin Control Dashboard | 3 | 16 | W7 |
| P1-21 | Dev 2 | Admin Management & Analytics | Lead & Campaign ROI Analytics | 3 | 20 | W8 |
| P1-22 | Dev 2 | Admin Management & Analytics | Profile Settings (All Roles) | 2 | 8 | W8 |


Week columns are computed from cumulative hours at 40 h/week starting W2. A range like `W3–W4` means the sub-module crosses the week boundary.

## 4. Differences from `CRM_Project_Milestones.xlsx`
The Milestones workbook is **not edited**; it stays as a historical reference. Differences:

| Topic | Milestones workbook | This roadmap |
| :--- | :--- | :--- |
| Focus | 4 verticals in parallel | Hospital first; 3 other packs in P1-32 (W7) |
| Duration | 13 weeks (Phase 0–1D) | 10 weeks (W1 setup + 8 build + 1 buffer) |
| Team | 3–4 roles (backend ×2, fullstack, QA/DevOps) | 2 full-stack devs, QA/DevOps shared |
| Doctor OPD / Calendar / Notifications | Not present | Added (56 h, P1-26..P1-29) |
| Telecaller workspace | Generic activity boards | Dedicated desk (48 h, P1-23..P1-25) |
| Milestone IDs | M0.1 … M1D.3 | Sub-module IDs P1-01 … P1-34 (used in traceability) |

## 5. Phase 2 & 3 (unchanged, short)
- **Phase 2 (after launch, ~8 weeks):** patient / student / client portals, Flutter or React Native mobile app (offline + GPS), cloud telephony & two-way WhatsApp inbox.
- **Phase 3:** visual canvas & Blueprint designer, SaaS subscription checkout, marketplace SDK, AI lead scoring & summaries.

---

## Appendix A — All Phase 1 points (from the Timeline sheet)

**P1-01 — Organization & Multi-Branch Isolation (RLS)** (Multi-Tenant & Business Setup)
- 1. Organization UUID model, tenant slug routing & active-org request middleware (zero industry hardcoding). — 6 h
- 2. Multi-center Branch CRUD & user branch-scoping (supports Hospital Clinics/Centers, reusable for Campuses/Sites). — 6 h
- 3. PostgreSQL SET LOCAL RLS policies + Celery @tenant_task(org_id) wrapper + automated cross-tenant isolation tests. — 12 h

**P1-02 — Hospital / Business Setup Center** (Multi-Tenant & Business Setup)
- 1. Org profile, clinic logo, India Standard Time (Asia/Kolkata) & DD/MM/YYYY hh:mm A display defaults. — 4 h
- 2. Branch-wise working hours, OPD shift timings & holiday calendar configuration UI. — 6 h
- 3. No-code terminology mapper (e.g., Contact -> Patient, Deal -> Treatment) & sub-module ON/OFF switches. — 6 h

**P1-03 — Plan & Module Entitlements** (Multi-Tenant & Business Setup)
- 1. PlanEntitlements JSONB quota schema (max_users, max_modules, max_records) & service-layer limit guards. — 6 h
- 2. Independent module activation registry so Hospital sub-models (OPD, IPD, Beds, TPA) toggle cleanly without hard deps. — 6 h

**P1-04 — Custom Role Builder** (Role Based Access Control)
- 1. Dynamic CustomRole model & no-code CRUD UI—zero hardcoded role checks in Python or templates. — 6 h
- 2. Hospital starter role templates (Hospital Admin, Telecaller, Doctor) seeded cleanly via config. — 6 h
- 3. Role-specific default workspace, landing dashboard & sidebar menu visibility config (reusable across all sectors). — 8 h

**P1-05 — Permission Management Matrix** (Role Based Access Control)
- 1. Point-and-click capability matrix UI (Business Setup, Data Import, Meta/Plugins, Analytics, Custom Stages, Calendar, Logs). — 8 h
- 2. Hierarchical record-scope evaluator (OWN, TEAM, BRANCH, ALL) with reports_to tree support. — 4 h
- 3. Shared permission guard enforced identically across HTMX web views and DRF /api/v1/ endpoints. — 4 h

**P1-06 — Field-Level Security & ePHI Encryption** (Role Based Access Control)
- 1. FieldPermission matrix UI (Hidden / Read-Only / Edit) per role and module. — 6 h
- 2. AES/Fernet field encryption helper for sensitive clinical fields (diagnosis, medical history, lab notes). — 6 h
- 3. Masked DRF/form serializers & export-block enforcement so unprivileged roles cannot view or download ePHI. — 4 h

**P1-07 — User Activity & Audit Logs** (Role Based Access Control)
- 1. Immutable AuditLog capture for user logins/logouts, CRUD edits, stage changes, imports/exports & sensitive reads. — 6 h
- 2. Admin User Logs table UI with user/action/date filters, search & server-side pagination. — 6 h
- 3. Before/After JSON diff inspection drawer inside Admin panel for compliance tracing. — 4 h

**P1-08 — Standard CRM Core (Patient / Account / Lead)** (Standard Models & No-Code Studio)
- 1. Universal Contact (Patient) & Account (Clinic/TPA/Corporate) models with paginated list & detail views. — 6 h
- 2. PipelineItem (Patient Inquiry/Lead) with frozen original_attribution JSONB (source, campaign, UTMs). — 8 h
- 3. Org-scoped mobile/email/external_lead_id deduplication rules (block, merge, or child re-inquiry). — 6 h

**P1-09 — No-Code Custom Module & Field Studio** (Standard Models & No-Code Studio)
- 1. ModuleDefinition runtime CRUD UI (create custom sub-modules, icons, slugs & labels with zero migrations). — 6 h
- 2. FieldDefinition builder supporting 13 field types (Text, Date, Select, Lookup, File, Phone, Encrypted, etc.). — 8 h
- 3. DynamicRecord (JSONB + GIN index) typed ORM filtering & numeric/date sorting engine. — 6 h
- 4. LayoutDefinition drag-and-order form section & list column designer for easy client customization. — 4 h

**P1-10 — Loose Cross-Module Relations (RecordRelation)** (Standard Models & No-Code Studio)
- 1. RelationDefinition UI allowing Admins to link any two modules (1:N / M:N lookup) without SQL migrations. — 6 h
- 2. Polymorphic RecordRelation storage + auto-rendered Related Lists tabs on record detail pages. — 6 h
- 3. Zero-dependency teardown guard ensuring disabling optional modules (e.g., Beds/TPA) never breaks Leads or OPD. — 4 h

**P1-11 — Customer Custom Lead Stages Builder** (Custom Stages & Blueprint)
- 1. No-code CustomStage CRUD UI so Hospital Admins create, rename, reorder & color-code Lead stages. — 6 h
- 2. Explicit stage category mapping (OPEN, IN_PROGRESS, WON, LOST) keeping funnel analytics accurate. — 4 h
- 3. Safe stage archive & bulk-move guard preventing deletion of stages that hold active leads. — 6 h

**P1-12 — Blueprint Stage Rules & Validation** (Custom Stages & Blueprint)
- 1. BlueprintTransition rule builder (allowed roles, mandatory fields & required file attachments per transition). — 8 h
- 2. Atomic TransitionExecutor service enforcing rules consistently across Web UI, Kanban & REST API. — 8 h
- 3. Inline missing-field & attachment prompt modal triggered on invalid stage drag/move. — 4 h

**P1-13 — Async Workflows & Webhooks** (Custom Stages & Blueprint)
- 1. Domain event bus (record.created, record.updated, stage.changed, followup.overdue, payment.recorded). — 4 h
- 2. Round-robin / Branch lead auto-assignment, auto follow-up task creation & WhatsApp/Email trigger actions. — 6 h
- 3. Signed HMAC-SHA256 outbound WebhookSubscription dispatcher with Celery retry & delivery logs. — 6 h

**P1-14 — Excel / CSV Mapper (Standard & Custom Models)** (Data Connections & Import History)
- 1. Guided Excel (.xlsx) & CSV upload with streaming openpyxl header/sheet parser. — 6 h
- 2. Visual column-mapping UI targeting Standard Lead/Patient models or any Custom Sub-Model. — 8 h
- 3. Dry-run duplicate/validation preview + chunked Celery background import worker. — 6 h

**P1-15 — Import History & Error Reports** (Data Connections & Import History)
- 1. Admin Import History UI listing all past jobs (uploader, target model, timestamp, imported/skipped/failed counts). — 6 h
- 2. ImportErrorRow collector & 1-click downloadable error CSV explaining row-level validation failures. — 4 h

**P1-16 — Legacy zappcodecrm Migration** (Data Connections & Import History)
- 1. Legacy schema extractor & dry-run unmapped_report.csv generator for dirty historical sheets. — 6 h
- 2. Idempotent import_zappcodecrm management command preserving original_attribution & legacy_id provenance. — 6 h
- 3. End-to-end verification against sample Hospital & Academy legacy dumps. — 4 h

**P1-17 — Plug-and-Play Plugin Store** (Plugins & Meta Connectors)
- 1. Plugin Store UI & TenantPluginConnection model storing encrypted OAuth/API credentials per org. — 6 h
- 2. Signed inbound webhook router (/hooks/plugins/{org_slug}/{plugin_key}/) with verification tokens. — 6 h

**P1-18 — Meta Lead Ads Connector** (Plugins & Meta Connectors)
- 1. Facebook Page / Ad Account OAuth-token connection & multi-form subscription picker. — 6 h
- 2. Meta Leadgen webhook + visual cross-sector field mapper into Hospital/Standard Lead fields. — 8 h
- 3. Daily Celery Beat AdCampaignMetric sync pulling spend, impressions, clicks & CPL. — 6 h

**P1-19 — Google Ads, Webform & Practo/Webhook Hub** (Plugins & Meta Connectors)
- 1. Google Ads Lead Form Extension webhook receiver & visual field mapper. — 6 h
- 2. Copy-paste embeddable HTML/JS Website Lead Form generator capturing UTMs automatically. — 6 h
- 3. Universal JSON webhook mapper for WordPress, Justdial, Practo & IndiaMART leads. — 4 h

**P1-20 — Hospital Admin Control Dashboard** (Admin Management & Analytics)
- 1. Centralized Admin Control Center organizing Business Setup, Roles, Stages, Imports, Plugins & User Logs. — 6 h
- 2. Guided quick-start onboarding checklist & active sub-module health/quota cards. — 6 h
- 3. Dynamic role-gated Admin navigation & widget layout (reusable across all industries). — 4 h

**P1-21 — Lead & Campaign ROI Analytics** (Admin Management & Analytics)
- 1. Lead Source ROI, Meta/Google CPL & campaign conversion charts (Chart.js) filtered by Branch & Date. — 8 h
- 2. Custom-Stage conversion funnel & stage-to-stage drop-off analytics. — 6 h
- 3. Telecaller call/conversion leaderboard & Doctor OPD volume KPI reports. — 6 h

**P1-22 — Profile Settings (All Roles)** (Admin Management & Analytics)
- 1. Self-service Profile & notification preference screen shared by Admin, Telecaller & Doctor. — 4 h
- 2. Password change & reset forms with mandatory eye-icon visibility toggle (bi-eye / bi-eye-slash). — 4 h

**P1-23 — Simplified Lead Management Desk** (Telecaller Lead Workspace)
- 1. Distraction-free Telecaller lead list/table with custom-stage badges & server-side pagination. — 6 h
- 2. Quick filter bar (Custom Stage, Source, Branch, My Assigned Leads) with Admin/Billing clutter hidden. — 6 h
- 3. Single-screen Lead quick-view slide-over drawer for fast telecalling. — 4 h

**P1-24 — Call, WhatsApp & Follow-Up Boards** (Telecaller Lead Workspace)
- 1. 1-click Call outcome, Note & BYOK WhatsApp/Email template logging modal. — 6 h
- 2. Today / Upcoming / Overdue follow-up boards with quick reschedule actions. — 6 h
- 3. Unified chronological TimelineEvent stream merging calls, messages, stages & payments. — 4 h

**P1-25 — Kanban Pipeline & Quick OPD Booking** (Telecaller Lead Workspace)
- 1. Drag-and-drop Custom Lead Stages Kanban board (HTMX + Alpine.js + SortableJS). — 8 h
- 2. Blueprint transition modal prompting missing mandatory fields/files on card drop. — 4 h
- 3. 1-click 'Book OPD Appointment' button directly from Lead card/detail (links to Doctor Calendar). — 4 h

**P1-26 — Doctor OPD & Appointment View** (Doctor OPD, Calendar & Notifications)
- 1. Scoped Doctor OPD queue showing only assigned Today/Upcoming appointments, token no. & visit type. — 6 h
- 2. Quick consultation status updates (Checked-In, Completed, No-Show) & encrypted clinical note entry. — 6 h

**P1-27 — Interactive Doctor Calendar** (Doctor OPD, Calendar & Notifications)
- 1. Reusable Day / Week / Month calendar UI filtered by Doctor, Department & Branch. — 8 h
- 2. Real-time slot availability check, double-booking guard & drag/click reschedule handler. — 8 h
- 3. Generic CalendarSchedule adapter so the exact same calendar powers Coaching Batches & Site Visits. — 4 h

**P1-28 — Notifications & Reminders Engine** (Doctor OPD, Calendar & Notifications)
- 1. No-code NotificationRule toggles (e.g., 1-hr OPD alert for Doctor/Patient, Telecaller overdue alert). — 6 h
- 2. In-app notification bell, unread inbox & mark-all-read HTMX widget. — 4 h
- 3. Celery Beat reminder queue dispatching WhatsApp Cloud API & SMTP/SendGrid reminders. — 6 h

**P1-29 — Doctor Profile & Slot Settings** (Doctor OPD, Calendar & Notifications)
- 1. Doctor working hours, slot duration (10/15/30 mins), break windows & leave/holiday blocker UI. — 4 h
- 2. Specialty bio, consultation fee & personal reminder channel preferences. — 4 h

**P1-30 — Hospital-First Starter Pack (healthcare.json)** (Hospital Pack & Billing)
- 1. Author healthcare.json pack (Admin/Telecaller/Doctor roles, Custom Stages, 9 Hospital Sub-Models). — 8 h
- 2. Atomic VerticalSeederService + 1-click Tenant Onboarding Wizard installing Hospital pack in <5 mins. — 6 h
- 3. Independent sub-model switches allowing OPD-only clinics to turn IPD/Beds/TPA OFF cleanly. — 6 h

**P1-31 — Treatment Quotes, Installments & Payments** (Hospital Pack & Billing)
- 1. Line-item QuoteEstimate (surgery/OPD packages) & InstallmentSchedule balance calculator. — 6 h
- 2. Branded PDF quote & payment receipt generator (WeasyPrint) with DD/MM/YYYY IST timestamps. — 6 h
- 3. BYOK Razorpay/Stripe payment link trigger & Celery Beat installment due-date reminders. — 4 h

**P1-32 — Secondary Packs (Education, Construction, B2B)** (Hospital Pack & Billing)
- 1. Author education.json, construction.json & b2b_sales.json on the exact same metadata core. — 8 h
- 2. Seed all 4 vertical tenants inside one PostgreSQL DB & verify zero cross-sector coupling. — 4 h
- 3. Verify Role Builder, Calendar, Custom Stages, Plugins & Imports work identically across sectors. — 4 h

**P1-33 — DRF REST API v1 & OpenAPI/Swagger** (API, Security QA & Launch)
- 1. Service-layer parity DRF ViewSets for Leads, Custom Modules, Stages, OPD Appointments & Calendar. — 8 h
- 2. SimpleJWT + Tenant API Key auth + field-level masking & pagination serializers. — 6 h
- 3. drf-spectacular OpenAPI 3 / Swagger docs at /api/v1/docs/ ready for Phase 2 Mobile & Portals. — 6 h

**P1-34 — RLS Isolation, RBAC Audit & Hospital Pilot Go-Live** (API, Security QA & Launch)
- 1. Automated pytest integration suite (>80% coverage) for RLS isolation, RBAC & Blueprint gates. — 8 h
- 2. 100k-record JSONB GIN index performance benchmark (<300ms P95) & N+1 query elimination. — 6 h
- 3. Production Docker/Gunicorn/Nginx/HTTPS deployment, automated DB backups & monitoring. — 6 h
- 4. Live Hospital pilot onboarding + end-to-end Meta Ads, Webform, Telecaller & Doctor OPD verification. — 4 h
