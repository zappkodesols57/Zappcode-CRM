# Architecture Overview

## 1. Three-layer platform
```
┌──────────────────────────────────────────────────────────────────┐
│ LAYER 3  VERTICAL PACKS        healthcare.json (Phase 1 first),  │
│                                education / construction / b2b    │
├──────────────────────────────────────────────────────────────────┤
│ LAYER 2  NO-CODE STUDIO        custom modules & fields, layouts, │
│                                stages, Blueprint, workflows,     │
│                                roles, terminology, plugins       │
├──────────────────────────────────────────────────────────────────┤
│ LAYER 1  MULTI-TENANT CORE     tenancy + RLS, RBAC, audit,       │
│                                CRM core, timeline, scheduling,   │
│                                billing, imports, REST API        │
└──────────────────────────────────────────────────────────────────┘
```
Hospital-specific behaviour lives **only in Layer 3** (JSON) and tenant data. Layers 1–2 are industry-neutral.

## 2. System context
```mermaid
flowchart LR
    Admin[Hospital Admin] --> CRM
    Tele[Telecaller] --> CRM
    Doc[Doctor] --> CRM
    Super[SaaS Super Admin] --> CRM
    CRM[(Zappcode CRM)]
    Meta[Meta Lead Ads] -- webhook --> CRM
    Google[Google Ads Lead Forms] -- webhook --> CRM
    Web[Hospital website form / Practo / Justdial] -- webhook --> CRM
    CRM -- templates --> WA[WhatsApp Cloud API - tenant key]
    CRM -- email --> SMTP[SMTP / SendGrid - tenant key]
    CRM -- payment links --> Pay[Razorpay / Stripe - tenant key]
    CRM -- signed webhooks --> Ext[Tenant's external systems]
    CRM -. Phase 2 .-> Mobile[Mobile app / Portals]
```

## 3. Containers (runtime)
```mermaid
flowchart TB
    Browser[Browser - HTMX + Alpine] -->|HTTPS| Nginx
    APIClient[API client / Phase 2 mobile] -->|HTTPS JWT / API key| Nginx
    Hooks[Plugin webhooks] -->|HTTPS| Nginx
    Nginx --> Web[Django + Gunicorn<br/>web views + /api/v1 + /hooks]
    Web --> PG[(PostgreSQL 16<br/>RLS + JSONB)]
    Web --> Redis[(Redis 7)]
    Redis --> Worker[Celery workers<br/>imports, plugins, workflows, reminders]
    Beat[Celery Beat<br/>CPL sync, reminders, overdue scan] --> Redis
    Worker --> PG
    Worker --> Ext[WhatsApp / Email / Meta / Google / Razorpay]
    Web --> Media[(Media storage<br/>uploads, PDFs)]
```

## 4. Django apps & dependency direction
```mermaid
flowchart BT
    tenancy --> core_lib[core: TenantModel, encryption, events, pagination]
    metadata --> tenancy
    crm_core --> metadata
    blueprint --> crm_core
    scheduling --> crm_core
    omnichannel --> crm_core
    billing --> crm_core
    imports --> crm_core
    plugins --> crm_core
    verticals --> blueprint
    verticals --> scheduling
    web --> blueprint & scheduling & omnichannel & billing & imports & plugins & verticals
    api --> blueprint & scheduling & omnichannel & billing & imports & plugins & verticals
```
Rules: arrows point to what an app may import. `web` and `api` are thin and contain no business logic. Lower apps never import higher ones; cross-app reactions use domain events.

| App | Responsibility | TR |
| :--- | :--- | :--- |
| `core` | `TenantModel`, tenant context, Fernet helper, event bus, pagination, IST date utils | TR-02 |
| `tenancy` | Organization, branches, business config, entitlements, users, roles, field permissions, audit log | TR-01, TR-03 |
| `metadata` | Module/field/relation/layout definitions, validator | TR-04 |
| `crm_core` | Contact, Account, PipelineItem, DynamicRecord, RecordRelation, Timeline, sources, dedup, attribution | TR-05 |
| `blueprint` | Stages, transitions, workflow rules, outbound webhooks | TR-06, TR-07 |
| `scheduling` | Calendar, availability, notifications, reminders | TR-14 |
| `omnichannel` | Activities, follow-ups, Email/WhatsApp providers & templates | TR-09 |
| `billing` | Quotes, line items, installments, payments, PDFs, payment links | TR-10 |
| `imports` | Import jobs, error rows, exports, legacy migration | TR-12 |
| `plugins` | Plugin store, connections, field mapping, inbound hooks, ad metrics | TR-08 |
| `verticals` | Pack registry & seeder, onboarding wizard | TR-11 |
| `web` | HTMX views, templates, components | TR-13, TR-15 |
| `api` | DRF v1 ViewSets, serializers, auth, Swagger | TR-13 |

## 5. Request flow with tenant context
```mermaid
sequenceDiagram
    participant B as Browser
    participant M as TenantMiddleware
    participant V as View (web/api)
    participant S as Service
    participant DB as PostgreSQL (RLS)
    B->>M: GET /leads/ (session or JWT)
    M->>M: resolve org from host/slug + user membership
    M->>DB: BEGIN; SET LOCAL app.current_org_id = org
    M->>V: request.org, request.user
    V->>S: list_leads(user, filters)
    S->>S: permission guard + scope filter + field mask
    S->>DB: SELECT ... (RLS adds org filter)
    DB-->>S: rows of this org only
    S-->>V: masked data
    V-->>B: HTML partial / JSON
    M->>DB: COMMIT (setting cleared)
```

## 6. Inbound ad lead flow (Hospital example)
```mermaid
sequenceDiagram
    participant Meta as Meta Lead Ads
    participant H as /hooks/plugins/apollo/meta_leads/
    participant Q as Celery @tenant_task
    participant S as Services
    participant T as Telecaller
    Meta->>H: POST leadgen (signed)
    H->>H: verify signature, save InboundLeadLog
    H-->>Meta: 200 OK
    H->>Q: process_inbound_lead(org_id, log_id)
    Q->>S: map fields → Contact(Patient) + PipelineItem(Inquiry)
    S->>S: dedup by external_lead_id / phone
    S->>S: freeze original_attribution (source, campaign, utm)
    S->>S: round-robin assign → Telecaller
    S->>S: TimelineEvent + record.created event
    S-->>T: in-app notification + WhatsApp welcome to patient
```

## 7. Hospital lead pipeline (default stages in `healthcare.json`)
```mermaid
stateDiagram-v2
    [*] --> New_Inquiry
    New_Inquiry --> Contacted: call logged
    Contacted --> OPD_Booked: requires doctor + slot
    Contacted --> Lost: requires lost_reason
    OPD_Booked --> Consulted: status Completed
    OPD_Booked --> No_Show
    No_Show --> OPD_Booked
    Consulted --> Treatment_Advised: requires treatment_type
    Treatment_Advised --> Estimate_Shared: requires estimate
    Estimate_Shared --> Treatment_Confirmed: requires advance payment (WON)
    Estimate_Shared --> Lost
    Treatment_Confirmed --> [*]
    Lost --> [*]
```
Categories: `New_Inquiry` = OPEN; `Contacted`…`Estimate_Shared`, `No_Show` = IN_PROGRESS; `Treatment_Confirmed` = WON; `Lost` = LOST. All editable by the Hospital Admin.

## 8. Same core, other industries
| Concept | Hospital | Education | Construction |
| :--- | :--- | :--- | :--- |
| Contact | Patient | Student / Parent | Client / Owner |
| PipelineItem | Patient Inquiry → Treatment | Admission Inquiry | RFP / Project |
| CalendarSchedule | OPD appointment | Demo class / batch | Site visit |
| QuoteEstimate | Treatment estimate | Course fee plan | BOQ |
| Specialist role | Doctor | Faculty | Site Engineer |

## 9. Architecture decisions
See [ADR/](ADR/): 0001 Metadata + JSONB · 0002 PostgreSQL RLS · 0003 HTMX over SPA · 0004 BYOK integrations.
