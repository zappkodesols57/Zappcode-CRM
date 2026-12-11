# Code Repository Structure

Code and documentation live in one repository: **`Zappcode-CRM`** (GitHub `zappkodesols57/Zappcode-CRM`). Documentation is under `docs/`, reference Excel/Word files under `docs/references/`.

```
Zappcode-CRM/
├── docs/                    # this documentation set (00–08 + references)
├── pyproject.toml            # uv-managed deps, ruff & pytest config
├── uv.lock
├── manage.py
├── .env.example              # every env var, no real secrets
├── docker-compose.yml        # postgres16, redis7, web, worker, beat
├── Dockerfile
├── config/
│   ├── settings/{base,dev,test,prod}.py   # TIME_ZONE="Asia/Kolkata", USE_TZ=True
│   ├── urls.py               # web, /api/v1/, /hooks/
│   ├── celery.py
│   └── wsgi.py / asgi.py
├── apps/
│   ├── core/                 # TenantModel, tenant context, crypto, events, pagination, dates
│   ├── tenancy/
│   ├── metadata/
│   ├── crm_core/
│   ├── blueprint/
│   ├── scheduling/
│   ├── omnichannel/
│   ├── billing/
│   ├── imports/
│   ├── plugins/
│   │   └── connectors/{meta_leads,google_leads,webform,universal_webhook}/
│   ├── verticals/
│   │   └── packs/{healthcare,education,construction,b2b_sales}.json
│   ├── web/
│   └── api/v1/
├── templates/
│   ├── base.html
│   ├── components/           # table + pagination, modal, drawer, kanban, calendar, form fields
│   └── <app>/                # generic screens only — never per industry
├── static/
└── tests/
    ├── isolation/            # RLS & cross-tenant suite
    ├── factories.py
    └── <app>/
```

## Inside each app
```
apps/<app>/
├── models.py         # data only, no business rules
├── services/         # all business logic (create_*, update_*, execute_*)
├── selectors.py      # read queries (scoped, masked)
├── tasks.py          # Celery tasks, always @tenant_task
├── events.py         # domain events published/handled
├── forms.py          # web forms (call services)
├── views.py          # HTMX views (thin)
├── urls.py
├── admin.py          # Super Admin only
└── migrations/       # core tables only — never per tenant/industry
```

## Hard rules
| Rule | Why |
| :--- | :--- |
| No folder, model, table or template named after an industry or client | Avoid repeating `zappcodecrm` bloat (R-01) |
| Views/ViewSets call `services/`/`selectors.py` only | Web & API behave identically (FR-12) |
| Every tenant model inherits `TenantModel` | RLS + tenant manager (TR-02) |
| Every Celery task touching tenant data uses `@tenant_task` | No context leak (R-03) |
| Hospital behaviour goes into `healthcare.json` | One core for all packs (FR-09) |
| Table prefix = app label (Django default, e.g. `crm_core_dynamicrecord`); Phase 2 apps get their own prefix (e.g. `portal_*`) | Namespace isolation (coding rule 9) |
