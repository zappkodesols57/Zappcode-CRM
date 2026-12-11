# 00 — Executive Summary: Zappcode Multi-Tenant SaaS CRM

| Document Control | Details |
| :--- | :--- |
| Version | v1.0 (Pre-code documentation) |
| Date | 11/12/2026 |
| Status | Draft — for review |
| Phase covered | Phase 1 (Hospital-first launch) |
| Source of truth for scope & hours | `CRM_Phase_1_Timeline.xlsx` (570 h) |

---

## 1. What we are building
One **multi-tenant SaaS CRM platform** that can serve many industries from **one shared core engine**, modeled on Zoho CRM's metadata-driven design.

- Industries are added through **configuration (Vertical Packs)**, not by writing new code or new database tables per client.
- **Hospital is the first industry** we launch with. Education, Construction and B2B Sales come later on the same core.

**Why:** In the legacy `zappcodecrm`, Hospital and Academy logic was hardcoded into core models (a 1,700-line `Lead` model, duplicated `hospital/` and `academy/` views). Every new client made the code harder to maintain. This platform avoids that by design.

## 2. Platform rule (non-negotiable)
> Every client or industry need is solved by **Metadata** (custom module/field), a **Blueprint rule**, or a **Vertical Pack JSON**. No table, model, template folder or role check is ever named after one industry or one client.

## 3. Business goals (Phase 1)
| # | Goal | Measure of success |
| :--- | :--- | :--- |
| G1 | Onboard a hospital without developers | New hospital org live in **< 5 minutes** via the Hospital pack |
| G2 | Strict tenant isolation | **Zero** cross-tenant data access (Django middleware + PostgreSQL RLS), proven by automated tests |
| G3 | Enforce hospital SOPs | Blueprint stage rules block incomplete moves (e.g. no "OPD Booked" without doctor + slot) |
| G4 | Capture every ad/web lead | Meta Lead Ads, Google Lead Forms, Website form & JSON webhooks land in the CRM with frozen original attribution |
| G5 | Ready for mobile & portals | Full REST API `/api/v1/` + Swagger at launch, so Phase 2 needs no backend rewrite |
| G6 | Safe patient data | Sensitive clinical fields encrypted at rest, masked by role, every read audited |

## 4. Phase 1 scope (Hospital-first)
**Users (starter roles, all editable):** Hospital Admin, Telecaller / Front-Desk, Doctor.

| Area | What the hospital gets | Hours |
| :--- | :--- | ---: |
| Multi-Tenant & Business Setup | Organization, multi-branch (clinics/centres), working hours, IST & DD/MM/YYYY defaults, terminology mapper, plan limits | 52 |
| Role Based Access Control | No-code role builder, permission matrix, OWN/TEAM/BRANCH/ALL scope, field-level security, ePHI encryption, audit logs | 68 |
| Standard Models & No-Code Studio | Patient / Account / Lead, dedup, frozen attribution, custom modules & 13 field types, relations | 60 |
| Custom Stages & Blueprint | Lead stage builder, stage categories, transition rules, workflows & signed webhooks | 52 |
| Data Connections & Import History | Excel/CSV import wizard, import history & error reports, legacy `zappcodecrm` migration | 46 |
| Plugins & Meta Connectors | Plugin store, Meta Lead Ads (+CPL sync), Google Ads, embeddable webform, universal webhook (Practo, Justdial, IndiaMART) | 48 |
| Admin Management & Analytics | Admin control centre, onboarding checklist, source ROI, funnel, telecaller & OPD KPIs, profile settings | 44 |
| Telecaller Lead Workspace | Lead desk, call/WhatsApp/notes logging, follow-up boards, Kanban, quick OPD booking | 48 |
| Doctor OPD, Calendar & Notifications | Doctor OPD queue, day/week/month calendar, slot & double-booking guard, reminders | 56 |
| Hospital Pack & Billing | `healthcare.json` pack + onboarding wizard, treatment quotes, installments, PDF receipts, payment links; Education/Construction/B2B packs | 52 |
| API, Security QA & Launch | DRF API v1 + Swagger, RLS/RBAC test suite, performance benchmark, production deploy, hospital pilot | 44 |
| **Total** | | **570** |

**Out of scope for Phase 1:** patient/student portals, native mobile app, live telephony/IVR, two-way WhatsApp inbox, visual canvas designer, AI scoring, full accounting/HRMS.

## 5. Technology (summary)
Python 3.12 · Django 5 · Django REST Framework · HTMX + Alpine.js + SortableJS + Chart.js · PostgreSQL 16 (JSONB, GIN, Row-Level Security) · Redis 7 + Celery 5 · Docker · Gunicorn + Nginx.
Details: [`02_SYSTEM_ARCHITECTURE`](../02_SYSTEM_ARCHITECTURE/).

## 6. Team & timeline
**Team:** 2 developers (full-stack Django). QA and DevOps tasks are shared between them.

**Effort:** 570 h ÷ 2 devs ≈ 285 h each ≈ 36 working days (8 h/day).

| Week | Focus |
| :--- | :--- |
| Week 0 | Documentation sign-off (this doc set) |
| Week 1 | Code repo, Docker, CI setup |
| Weeks 2–9 | Build Phase 1 (≈ 8 weeks, both devs in parallel) |
| Week 10 | Buffer, security & performance checks, hospital pilot go-live |

The week-by-week split of every timeline point between Dev 1 and Dev 2 is in [`01_PROJECT_OVERVIEW/Roadmap.md`](../01_PROJECT_OVERVIEW/Roadmap.md).

> Note: the older `CRM_Project_Milestones.xlsx` shows a 13-week plan with 4 verticals in parallel and a 3–4 person team. It is kept as reference only; this doc set follows the Hospital-first timeline.

## 7. Key decisions taken
| # | Decision | Date |
| :--- | :--- | :--- |
| D1 | Phase 1 is Hospital-first; other packs come at the end of Phase 1 | 11/12/2026 |
| D2 | Documentation is written before any code, as Markdown in this repo (`docs/00` – `docs/08`) | 11/12/2026 |
| D3 | Team of 2 developers | 11/12/2026 |
| D4 | Code and docs live together in the `Zappcode-CRM` repository (`F:\Zappcode-CRM`, docs under `docs/`) — revised from "separate repo" | 11/12/2026 |
| D5 | Single shared core + Vertical Packs (no industry-specific models) | BRD v1.1 |
| D6 | PostgreSQL Row-Level Security for tenant isolation | TRD v1.0 |

## 8. Open decisions (need company answers)
| # | Question | Why it matters | Owner |
| :--- | :--- | :--- | :--- |
| O1 | Open-market self-serve SaaS, or our own agency clients first? | Decides how polished signup/onboarding and plan billing must be in Phase 1 | Management |
| O2 | Pricing tiers (Free / Standard / Pro / Enterprise, or per-industry)? | Decides which features are gated in plan entitlements | Management |
| O3 | Which hospital is the pilot client? Can we get their real workflow & Excel sheets? | Validates `healthcare.json` fields and stages against real use | Management / PM |
| O4 | Compliance needs (Indian DPDP Act, ABDM, HIPAA for any foreign client)? | Decides consent tracking and audit export depth on Day 1 | Management |
| O5 | WhatsApp / Email / SMS: clients bring their own keys (BYOK) or we resell credits? | Big impact on billing, legal liability and architecture (recommendation: BYOK) | Management |
| O6 | Who owns hosting, backups and server security in production? Budget? | Needed for the deployment plan | Management / DevOps |
| O7 | Access to the legacy `zappcodecrm` code and an anonymised data dump | Required for the migration feature (46 h block) | Tech Lead |

## 9. Top risks (summary)
| Risk | Mitigation |
| :--- | :--- |
| Client-specific "quick hacks" creeping into core | Platform rule (§2) + code review checklist |
| Celery tasks or connection pooling leaking tenant context | `SET LOCAL` inside transactions + mandatory `@tenant_task` + isolation tests |
| Slow filtering/sorting on custom JSONB fields | GIN + composite indexes, typed casts, 100k-record benchmark |
| Encrypted clinical fields cannot be searched | Keep search identifiers (name, phone) separate from encrypted blobs |
| 2-dev team, 570 h scope | Weekly progress check against Roadmap; Week 10 buffer; cut secondary packs first if late |

Full register: [`01_PROJECT_OVERVIEW/Risks.md`](../01_PROJECT_OVERVIEW/Risks.md).

## 10. Documentation map
| Folder | Contents |
| :--- | :--- |
| `00_EXECUTIVE_SUMMARY` | This summary |
| `01_PROJECT_OVERVIEW` | BRD, roadmap (2-dev plan), personas & roles, glossary, Zoho case study, risks, meeting guide |
| `02_SYSTEM_ARCHITECTURE` | TRD, architecture overview & diagrams, code repo structure, ADRs |
| `03_DATABASE_DOCUMENTATION` | ERD, data dictionary, RLS policies, indexing, Hospital pack schema |
| `04_API_DOCUMENTATION` | API decisions & planned endpoint groups (full reference generated from Swagger during build) |
| `05_SETUP_AND_INSTALLATION` | Local setup, coding standards, Git workflow |
| `06_SERVER_AND_DEPLOYMENT` | Environments, deployment, backups, monitoring |
| `07_SECURITY_AUDIT` | Security requirements, audit checklist |
| `08_TESTING_AND_QA` | Test strategy, launch checklist, traceability matrix |
