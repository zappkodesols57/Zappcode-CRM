# 04 — API Documentation

> **Status: Planned — to be completed during build (P1-33, Weeks 8–9).**
> The API does not exist yet. The full endpoint reference will be **generated automatically** from code by `drf-spectacular` (Swagger UI at `/api/v1/docs/`, OpenAPI file at `/api/v1/schema/`) and exported here as `openapi.yaml` before launch.

## What is decided now (contract for developers)
| Topic | Decision |
| :--- | :--- |
| Base path | `/api/v1/` (version in URL) |
| Logic | API ViewSets call the same `services/` functions as the web UI — no separate business logic |
| Auth | JWT (SimpleJWT) for users · tenant API keys for integrations · session for browser |
| Tenant | From subdomain (`{org_slug}.<domain>`) or `X-Org-Slug` header with API key |
| Format | JSON, `snake_case`, UUID ids |
| Dates | `DD/MM/YYYY`, datetime `DD/MM/YYYY hh:mm A` IST (+ `_iso` field for apps), money as string decimal |
| Pagination | Mandatory on every list: `?page=&page_size=` (10/20/25/50/100) → `count, page, total_pages, next, previous, results` |
| Errors | One shape: `{"error": {"code", "message", "details"}}`; other-tenant ids return `404` |
| Security | Same role permissions, record scope and field masking as web; hidden fields omitted; sensitive reads audited |
| Rate limits | Per org: 120/min (user), 600/min (API key), 10/min auth endpoints |

## Planned endpoint groups (filled in later)
| Group | Path prefix | Timeline |
| :--- | :--- | :--- |
| Auth | `/auth/token/`, `/auth/token/refresh/`, `/auth/logout/` | P1-33 |
| Leads / Patients / Accounts | `/leads/`, `/contacts/`, `/accounts/` | P1-33 |
| Custom modules (any) | `/modules/`, `/records/{module_key}/` | P1-33 |
| Stages & transitions | `/stages/`, `/records/{module_key}/{id}/transition/` | P1-33 |
| Activities & timeline | `/activities/`, `/records/{module_key}/{id}/timeline/` | P1-33 |
| OPD appointments & calendar | `/calendar/`, `/calendar/availability/` | P1-33 |
| Billing | `/quotes/`, `/payments/` | Phase 2 (if needed by portals) |

## Webhooks (decided now)
- **Inbound (plugins):** `POST /hooks/plugins/{org_slug}/{plugin_key}/{webhook_token}/` — signature / verify-token checked, responds `200` quickly, processing in Celery, idempotent on `external_lead_id`.
- **Outbound (tenant subscriptions):** JSON `{event, occurred_at, org, data}` with header `X-CRM-Signature: sha256=<HMAC of body with subscription secret>`; retries with exponential back-off (1 m, 5 m, 30 m, 2 h, 12 h) and delivery logs.

## To do (later)
- [ ] Export `openapi.yaml` from the code repo into this folder
- [ ] Postman collection for QA
- [ ] Per-endpoint examples for Phase 2 mobile team
