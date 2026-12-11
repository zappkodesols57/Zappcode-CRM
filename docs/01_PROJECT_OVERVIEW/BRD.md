# Business Requirements Document (BRD): Multi-Tenant & Multi-Sector SaaS CRM Platform

| Document Control | Details |
| :--- | :--- |
| Version | v1.2 (Hospital-first Phase 1) — 11/12/2026 |
| Previous | v1.1 (4 verticals in parallel) — 07/12/2026 (`BRD_Multi_Tenant_SaaS_CRM.docx`, kept as reference) |
| Changes in v1.2 | Hospital-first delivery (§4.0), hospital persona mapping (§3), new FR-01.4, FR-07.4, FR-14, FR-15 from the Phase 1 Timeline, relative links |

**Reference Benchmarks:** Zoho CRM (Target Architecture) & `zappcodecrm` (Legacy Lessons Learned)  
**Target Stack:** Django + Django REST Framework (DRF) + HTMX/Templates + PostgreSQL (`JSONB` + Row-Level Security) + Celery/Redis

---

## 1. Executive Summary
The company intends to build its own flagship **Multi-Tenant B2B SaaS CRM Platform** modeled on Zoho CRM's metadata-driven architecture. Instead of building custom one-off codebases per client or polluting core models with industry-specific tables (as occurred in `zappcodecrm`), the platform will provide **one unified CRM engine** configurable via **1-click Industry Vertical Packs**—launching first with **Healthcare/Hospitals**, **Education/Classes**, **Construction/Real Estate**, and **Generic B2B Sales**.

---

## 2. Business Objectives & Success Metrics
1. **Zero-Code Industry Onboarding:** Onboard a Hospital, Coaching Institute, or Construction Firm in `< 5 minutes` using pre-configured Vertical Packs without developer intervention or database migrations.
2. **Strict Multi-Tenant Isolation:** Support hundreds/thousands of SaaS tenants on shared infrastructure with zero cross-tenant data leakage (enforced at both Django middleware and PostgreSQL RLS layers).
3. **Process Enforcement (SOP Compliance):** Eliminate missed follow-ups and incomplete records using a Zoho-style **Blueprint State Machine**.
4. **Multi-Platform Readiness:** Launch Phase 1 with a fast schema-driven Web App (HTMX) and complete REST APIs (`/api/v1/`), enabling Phase 2 Mobile Apps and External Portals without backend rewrites.
5. **Smooth Legacy Migration:** Migrate existing `zappcodecrm` Academy and Hospital clients into the new platform cleanly without losing attribution or follow-up history.

---

## 3. Target User Personas

| Persona | Scope | Primary Responsibilities |
| :--- | :--- | :--- |
| **SaaS Platform Super Admin** | Global (System Operator) | Manage tenant Organizations, Plan Entitlements, Vertical Pack templates, system health |
| **Organization Admin** | Single Tenant (`org_id`) | Configure branches, roles/profiles, custom modules/fields, Blueprints, integrations, users |
| **Branch / Team Manager** | Assigned Branch(es) or Team | Monitor team pipelines, approve Blueprint transitions, reassign leads, view branch analytics |
| **Frontline Staff** *(Telecaller / Counselor / Sales Rep)* | Own or Branch Records | Capture/qualify leads, log calls/WhatsApp/follow-ups, execute Blueprint transitions, generate quotes |
| **Specialist Staff** *(Doctor / Trainer / Site Engineer)* | Assigned Appointments/Tasks | View assigned schedule/records, update consultation/batch/site inspection notes |
| **External Portal User** *(Phase 2)* | Own Linked Records Only | Patients, Students/Parents, Construction Clients viewing status, uploading docs, paying invoices |

**Hospital mapping (Phase 1 starter roles, all editable):** Organization Admin → *Hospital Admin* (HR-01) · Frontline Staff → *Telecaller / Front-Desk* (HR-02) · Specialist Staff → *Doctor* (HR-03). Branch Manager is created by the Hospital Admin with the role builder when needed. Details: [Personas_and_Roles.md](Personas_and_Roles.md).

---

## 4. Scope Definition

### 4.0 Delivery approach — Hospital-first (decision D1, 11/12/2026)
Phase 1 builds the generic core **and proves it with one industry first: Hospital**. The Hospital pack (`healthcare.json`), the Telecaller desk and the Doctor OPD / calendar get full depth. Education, Construction and B2B packs are authored at the end of Phase 1 (Timeline P1-32) on the same core, without new code. Detailed hours and schedule: [Roadmap.md](Roadmap.md).

### In Scope — Phase 1 (Launch-Ready Multi-Sector SaaS MVP)
Phase 1 is designed as a **complete, commercially launch-ready product** capable of onboarding paying clients across multiple industries on Day 1:
- Multi-tenant `Organization`, `Branch`, `User`, `Role`, `Profile`, `FieldPermission`, `AuditLog`, and lightweight `PlanEntitlements`.
- Hybrid Metadata Engine (`ModuleDefinition`, `FieldDefinition`, `RelationDefinition`, `LayoutDefinition`) + PostgreSQL `JSONB` `DynamicRecord` storage.
- Universal Core CRM (`Contact`, `Account`, `PipelineItem`, immutable original attribution, deduplication, unified `TimelineEvent`).
- Blueprint State Machine (stage categories, transition gates for mandatory fields/attachments/roles) + Async Celery Workflow Rules & Webhooks.
- **Plug-and-Play 3rd-Party Plugin Store (`apps/plugins`):**
  - **Meta Lead Ads Plugin:** OAuth/Token connection, multi-form subscription, instant webhook lead capture, dynamic field mapping to any sector, and Meta Campaign spend/CPL/ROI sync.
  - **Google Ads & Google Sheets Plugin:** Google Lead Form Webhook capture + Google Sheet sync adapter + campaign metrics.
  - **Website & Universal Webhook Plugin:** Auto-generated embeddable HTML/JS webform + generic JSON webhook endpoint (supports WordPress, Elementor, React sites, Justdial, IndiaMART, 99acres, Practo).
  - **Communication & Payment Plugins (BYOK):** SMTP/SendGrid Email, Meta WhatsApp Cloud API templates, and Razorpay/Stripe payment link triggers.
- Omnichannel Activity boards (Today/Upcoming/Overdue follow-ups, call/note logging, unified Timeline).
- Billing core (`QuoteEstimate` for BOQs/treatment plans/course quotes, `Invoice`, `Payment`, `InstallmentSchedule`, PDF receipts).
- 4 1-Click Vertical Packs: `healthcare.json`, `education.json`, `construction.json`, `b2b_sales.json`.
- Schema-driven Django + HTMX Web App (responsive for desktop & mobile browsers) + full DRF REST API v1 (`/api/v1/` + Swagger/OpenAPI).
- Async Excel/CSV Import Wizard, Export, and `import_zappcodecrm` migration command.

### In Scope — Phase 2 & 3 (Post-MVP Roadmap)
- **Phase 2:** External Customer/Patient/Student/Client Portals; Cross-platform Mobile App (offline sync + GPS site check-in); Live Cloud Telephony/IVR & two-way WhatsApp inbox.
- **Phase 3:** Visual drag-and-drop Canvas Studio & Blueprint Designer; Marketplace Plugin/Widget SDK; Zia-style AI Lead Scoring & Call/Email Summarizer; Automated SaaS subscription checkout (Stripe/Razorpay).

### Out of Scope (Phase 1)
- Custom per-client Python/Django model forks in the core repository.
- Full accounting/GL ledger or payroll/HRMS (handled via integrations or future modules).

---

## 5. Functional Requirements

### FR-01: Multi-Tenancy, Branches & Plan Entitlements
- **FR-01.1:** Every business tenant maps to a generic `Organization` (`slug`, `industry_pack`, `plan_tier`, `entitlements` JSON, `is_active`).
- **FR-01.2:** Organizations can define multiple `Branch` locations; users can be scoped to 1 branch, multiple branches, or all branches.
- **FR-01.3:** Plan entitlements enforce limits (`max_users`, `max_custom_modules`, `max_records`, `enabled_features` like `blueprint_enabled`, `api_access`, `sensitive_encryption`).
- **FR-01.4:** Business Setup Center: org profile & logo, IST (Asia/Kolkata) and DD/MM/YYYY hh:mm A defaults, branch-wise working hours / shifts / holidays, a no-code **terminology mapper** (e.g. Contact → Patient, Deal → Treatment) and sub-module ON/OFF switches (e.g. Beds, TPA) that never break other modules.

### FR-02: RBAC, Field-Level Security & Audit Logging
- **FR-02.1:** Roles support hierarchical reporting (`reports_to`) and scope (`OWN`, `TEAM`, `BRANCH`, `ALL`).
- **FR-02.2:** Field-level permissions (`HIDDEN`, `READ_ONLY`, `EDIT`) apply consistently across Web forms, List columns, Exports, and DRF API serializers.
- **FR-02.3:** Every create, update, stage transition, export, and sensitive-field read writes an immutable `AuditLog` entry (`actor`, `org_id`, `ip`, `before_json`, `after_json`, `timestamp`).

### FR-03: Dynamic Metadata Engine (Custom Modules & Fields)
- **FR-03.1:** Admins can create/edit/archive `ModuleDefinition` objects without migrations.
- **FR-03.2:** Supported `FieldDefinition` types: `TEXT`, `TEXTAREA`, `NUMBER`, `DECIMAL`, `DATE`, `DATETIME`, `BOOLEAN`, `SELECT`, `MULTISELECT`, `LOOKUP` (cross-module relation), `FILE`, `PHONE`, `EMAIL`.
- **FR-03.3:** Fields flagged `is_sensitive_encrypted=True` are encrypted at rest before DB storage and masked in logs/unprivileged APIs.
- **FR-03.4:** Dynamic records stored in `DynamicRecord` (`JSONB` + GIN index) with `RecordRelation` links supporting 1:N and M:N related lists on detail views.

### FR-04: Core Lead / Pipeline & Attribution Engine
- **FR-04.1:** Configurable deduplication rules per org (e.g., match normalized mobile/email within `org_id`, configurable behavior: block, merge, or create re-engagement child record).
- **FR-04.2:** **Immutable Original Attribution:** `original_source_category`, `original_source`, `original_campaign`, `original_utm_*` are frozen at creation and never overwritten by later edits.
- **FR-04.3:** Tenant-scoped master lists (`SourceCategory`, `LeadSource`, `Campaign`, `Tag`) — strictly isolated per `org_id`.

### FR-05: Blueprint State Machine
- **FR-05.1:** Every `Stage` belongs to an explicit `category` (`OPEN`, `IN_PROGRESS`, `WON`, `LOST`).
- **FR-05.2:** `BlueprintTransition` rules define allowed `from_stage -> to_stage` paths, `allowed_roles`, `required_fields`, and `required_attachments`.
- **FR-05.3:** Attempting an invalid transition via Web UI or REST API returns structured validation errors listing the missing fields/files.

### FR-06: Workflow Automation & Webhooks
- **FR-06.1:** Event triggers (`record.created`, `record.updated`, `stage.changed`, `followup.overdue`, `payment.recorded`) dispatch async Celery tasks.
- **FR-06.2:** Actions supported: assign owner (round-robin/rule-based), create task/follow-up, send Email/WhatsApp template, update field, or send signed HMAC `Webhook` payload to external URLs.

### FR-07: Omnichannel Activity & Unified Timeline
- **FR-07.1:** Unified `Activity` model (`CALL`, `WHATSAPP`, `EMAIL`, `MEETING`, `NOTE`, `FOLLOWUP`) with Today / Upcoming / Overdue views.
- **FR-07.2:** Chronological `TimelineEvent` stream merges activities, stage transitions, quotes, payments, and audit events per record.
- **FR-07.3:** Pluggable `EmailProvider` (SMTP/SendGrid/SES) and `WhatsAppProvider` (Meta Cloud API) configured per `org_id`.
- **FR-07.4:** **Telecaller Lead Workspace:** distraction-free lead list with stage badges and server-side pagination, quick filters (stage, source, branch, my leads), slide-over quick view, 1-click call outcome / note / template logging, Kanban board, and a 1-click "Book OPD Appointment" action.

### FR-08: Quotes / BOQs, Invoices & Payments
- **FR-08.1:** Generic `QuoteEstimate` supports structured line items (Hospital surgery/package items, Academy course fees + discounts, Construction BOQ materials/labor).
- **FR-08.2:** `InstallmentSchedule` + `Payment` tracking calculates paid vs pending balances and triggers automated due reminders.

### FR-09: 1-Click Industry Vertical Packs
- **FR-09.1:** Onboarding wizard lets a new org pick `Healthcare`, `Education`, `Construction`, or `Generic B2B` and seeds modules, fields, relations, Blueprints, roles, and sample dashboard widgets in one atomic transaction.

### FR-10: Async Import / Export & Legacy Migration
- **FR-10.1:** Guided Excel/CSV upload -> sheet/column mapping -> validation preview -> Celery background import with downloadable error report.
- **FR-10.2:** Filtered `.xlsx` / `.csv` exports respect RBAC and field-level masking.
- **FR-10.3:** `import_zappcodecrm` management command migrates legacy Academy & Hospital datasets cleanly.

### FR-11: Dashboards & Reporting
- **FR-11.1:** Dynamic KPI cards, conversion funnel (based on explicit stage categories), source/campaign ROI, and team/branch performance views.

### FR-12: API-First Architecture & Shared Service Layer
- **FR-12.1:** All mutations and queries pass through `services/`.
- **FR-12.2:** Full DRF `/api/v1/` with JWT authentication, API Key authentication (for webhooks/integrations), pagination, filtering, and OpenAPI/Swagger documentation.

### FR-13: Plug-and-Play 3rd-Party Plugin Framework (`apps/plugins`)
- **FR-13.1:** **Plugin Store UI:** Admins can enable/disable integrations per `org_id` without developer deployment. Encrypted credential storage (AES/Fernet) for tokens/secrets.
- **FR-13.2:** **Meta Lead Ads Connector:** Supports multiple Facebook Pages/Ad Accounts per tenant, instant Leadgen webhook ingestion, form selection, and daily `AdCampaignMetric` sync (spend, impressions, clicks, CPL).
- **FR-13.3:** **Google Ads & Universal Lead Capture:** Supports Google Ads Lead Form Extension webhooks, embeddable Website Lead Forms (copy-paste JS snippet), and custom JSON Webhook endpoints (for WordPress, IndiaMART, Justdial, Practo, MagicBricks/99acres).
- **FR-13.4:** **Dynamic Cross-Sector Field Mapper:** Admins map incoming plugin payload fields (e.g., `meta.course_name`, `google.budget`, `web.treatment_type`) directly to their active sector's `PipelineItem` or `DynamicRecord` `JSONB` fields, plus default `Stage`, `Branch`, and auto-assignment rule (Round-Robin / Branch-based).

#### Cross-Sector Plug-and-Play Mapping Examples (Phase 1)
| Plugin Source | Incoming Ad / Web Payload | Healthcare Pack Mapping | Education Pack Mapping | Construction Pack Mapping |
| :--- | :--- | :--- | :--- | :--- |
| **Meta Lead Ads** | `full_name`, `phone`, `custom_q1` | `Patient` + `Treatment_Type` + `Branch` | `Student` + `Course_Interested` + `Batch_Pref` | `Client` + `Property_Type` + `Budget` |
| **Google Lead Forms** | `name`, `phone`, `city`, `notes` | `Patient_Inquiry` -> `Triage` stage | `Student_Inquiry` -> `Counselor Call` stage | `RFP_Inquiry` -> `Site Survey` stage |
| **Website / Portal Webhook** | JSON form POST (`utm_*`, `source`) | Locks `original_source` + auto-WhatsApp confirmation | Locks `original_campaign` + assigns Counselor | Locks `original_source` + schedules Site Visit task |

### FR-14: Scheduling, Calendar & Notifications (added in v1.2)
- **FR-14.1:** Generic `CalendarSchedule` engine (owner, target record, start/end, status). Hospital uses it as the **Doctor OPD calendar**; the same engine later powers coaching batches and site visits.
- **FR-14.2:** Doctor OPD queue: only the doctor's own Today/Upcoming appointments with token no. and visit type; status updates (Checked-In, Completed, No-Show); encrypted clinical note entry.
- **FR-14.3:** Day / Week / Month calendar filtered by doctor, department, branch; real-time slot availability, **double-booking guard**, click/drag reschedule.
- **FR-14.4:** Doctor slot settings: working hours, slot duration (10/15/30 min), breaks, leave/holiday blocks, consultation fee.
- **FR-14.5:** No-code `NotificationRule` toggles (e.g. 1-hour OPD reminder to doctor/patient, overdue follow-up alert to telecaller), in-app notification bell with unread inbox, Celery Beat delivery via WhatsApp / Email.

### FR-15: Admin Control Center & Profile (added in v1.2)
- **FR-15.1:** Admin Control Center grouping Business Setup, Roles, Stages, Imports, Plugins and User Logs; quick-start onboarding checklist; module health and quota cards.
- **FR-15.2:** Role-specific default landing page and sidebar menu (configured per role, not hardcoded).
- **FR-15.3:** Self-service profile, notification preferences, password change/reset with eye-icon visibility toggle.

---

## 6. Non-Functional Requirements (NFRs)

| ID | Category | Requirement |
| :--- | :--- | :--- |
| **NFR-01** | **Tenant Isolation** | PostgreSQL Row-Level Security (`RLS`) policies active on all tenant tables + middleware `org_id` assertion in tests |
| **NFR-02** | **Performance** | P95 API & HTMX list/Kanban responses `< 300ms` for up to 100k records/org using composite `(org_id, ...)` and PostgreSQL `GIN` indexes |
| **NFR-03** | **Data Protection** | Sensitive fields encrypted at rest (AES/Fernet); TLS 1.2+ in transit; secrets never committed to Git |
| **NFR-04** | **Scalability** | Stateless Django web workers + horizontal Celery workers + Redis broker |
| **NFR-05** | **Reliability** | Idempotent webhook/ad-lead ingestion (`external_lead_id` unique per `org_id`) and atomic Blueprint transitions |
| **NFR-06** | **Maintainability** | Modular Django apps, strict service-layer boundaries, zero industry-specific template folders |
| **NFR-07** | **Quality Gate** | Minimum 80% automated `pytest` coverage on Tenancy/RLS, Metadata validation, Blueprint transitions, and Vertical seeders |
| **NFR-08** | **Localisation** | All dates `DD/MM/YYYY`, times `hh:mm AM/PM`, timezone IST (Asia/Kolkata) across UI, API docs, exports, PDFs and logs |
| **NFR-09** | **Usability** | Every table uses server-side pagination (10/20/25 per page, "Page X of Y"); every password field has a show/hide toggle |

---

## 7. BRD-to-TRD & Timeline Traceability
Every Business Requirement (`FR-01`–`FR-15`, `NFR-01`–`NFR-09`) maps to a Technical Requirement (`TR-01`–`TR-15`) in [TRD.md](../02_SYSTEM_ARCHITECTURE/TRD.md), to Phase 1 sub-modules (`P1-01`–`P1-34`) in [Roadmap.md](Roadmap.md), and to tests in [Traceability_Matrix.md](../08_TESTING_AND_QA/Traceability_Matrix.md).
