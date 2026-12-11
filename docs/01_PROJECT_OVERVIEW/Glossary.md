# Glossary

| Term | Meaning |
| :--- | :--- |
| **Tenant / Organization (Org)** | One customer business (e.g. one hospital group). All its data carries `org_id`. |
| **Branch** | A physical location of an org (hospital centre / clinic; campus or site in other industries). |
| **Multi-tenant** | Many orgs share one application and one database, but never see each other's data. |
| **RLS (Row-Level Security)** | PostgreSQL feature that filters rows by `org_id` at the database level, so even a buggy query cannot read another tenant's rows. |
| **`SET LOCAL app.current_org_id`** | Per-transaction setting that tells RLS which org is active. Resets automatically at transaction end. |
| **`@tenant_task`** | Celery decorator that sets the tenant context before a background job runs. |
| **Metadata** | Configuration describing modules, fields, layouts and relations, stored as rows instead of Django models. |
| **ModuleDefinition / FieldDefinition** | Metadata rows that define a custom module (e.g. *OPD_Appointment*) and its fields. |
| **DynamicRecord** | One record of a custom module; its field values live in a `JSONB` column `data`. |
| **JSONB / GIN index** | PostgreSQL binary JSON type and the index that makes JSON key searches fast. |
| **RecordRelation** | Generic link between any two records (1:N or M:N) without hard foreign keys between vertical modules. |
| **PipelineItem** | Generic lead/deal record that moves through stages. Hospital calls it *Patient Inquiry / Treatment Case*. |
| **Stage / Stage category** | A step in a pipeline (e.g. *OPD Booked*). Each belongs to a category: `OPEN`, `IN_PROGRESS`, `WON`, `LOST`. |
| **Blueprint** | Rules for moving between stages: allowed path, roles, required fields and required files. |
| **TransitionExecutor** | Service that validates and applies a stage move atomically. |
| **Workflow rule** | "When event X happens, do action Y" (assign owner, send WhatsApp, call webhook). |
| **Vertical Pack** | JSON file (e.g. `healthcare.json`) that seeds modules, fields, stages, roles and dashboards for one industry. |
| **Terminology mapper** | Per-org label renaming (Contact → Patient, Deal → Treatment) without code. |
| **Original attribution** | Source, campaign and UTM values captured when a lead is created; frozen and never overwritten. |
| **UTM** | URL tags (`utm_source`, `utm_campaign`, …) identifying where a web lead came from. |
| **Dedup (deduplication)** | Detecting an existing contact by normalized phone/email or `external_lead_id`; action = block, merge or create re-inquiry. |
| **Plugin / Connector** | Integration with an external system (Meta Lead Ads, Google Ads, webform, WhatsApp, Razorpay). |
| **BYOK (Bring Your Own Key)** | Each tenant uses its own WhatsApp / email / payment account credentials. |
| **CPL** | Cost Per Lead = ad spend ÷ leads. |
| **HMAC signature** | Hash proving a webhook payload came from the expected sender and was not changed. |
| **ePHI** | Electronic protected health information (diagnosis, history, lab notes); encrypted and audited. |
| **Fernet** | Symmetric encryption (AES-128-CBC + HMAC) from the `cryptography` library used for sensitive fields and tokens. |
| **AuditLog** | Append-only record of who did what, when, from which IP, with before/after values. |
| **OPD / IPD** | Out-Patient Department (consultations) / In-Patient Department (admissions, beds). |
| **UHID** | Unique Hospital ID assigned to a patient. |
| **TPA** | Third-Party Administrator handling insurance claims. |
| **Token no.** | Queue number given to an OPD patient for the day. |
| **BOQ** | Bill of Quantities (construction estimate). Same billing engine as treatment estimates. |
| **HTMX** | Library that updates parts of a page from server-rendered HTML without a SPA framework. |
| **DRF** | Django REST Framework, used for `/api/v1/`. |
| **Service layer (`services/`)** | Python functions holding all business logic; web views and API both call them. |
| **P1-xx** | Phase 1 sub-module ID used in the Roadmap and traceability matrix. |
| **FR / NFR / TR** | Functional / Non-Functional / Technical requirement IDs. |
| **ADR** | Architecture Decision Record — a short doc explaining one technical decision. |
