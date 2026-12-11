# Coding Standards

## 1. Platform rules (most important)
1. **No industry or client names in core code** — no `Hospital` model, no `templates/hospital/`, no `if role == "Doctor"`. Use metadata, capabilities, Blueprint and packs.
2. **Business logic only in `services/`** (writes) and `selectors.py` (reads). Views, ViewSets, tasks and commands stay thin.
3. **Every tenant model inherits `TenantModel`; every tenant Celery task uses `@tenant_task(org_id)`.**
4. **Never bypass the permission guard** — web, API and exports all call the same guard + field masker.

## 2. Python & Django
| Rule | Detail |
| :--- | :--- |
| Run Python via uv | `uv run …` always (never bare `python`) |
| Style | ruff (lint + format), line length 100, type hints on services |
| Timezone | `TIME_ZONE = "Asia/Kolkata"`, `USE_TZ = True`; use `django.utils.timezone.now()`, never `datetime.now()` or naive datetimes |
| Date display | `DD/MM/YYYY`, time `hh:mm A`, datetime `DD/MM/YYYY hh:mm A` IST. Templates: `{{ d\|date:"d/m/Y" }}`, `{{ t\|time:"h:i A" }}` — same in exports, PDFs, API |
| Safe strings | Never `.strip()` on possible `None`: `(cleaned_data.get("field") or "").strip()`; handle `None` / `""` for optional fields |
| Money | `Decimal` only, never float |
| Transactions | Multi-step writes in `transaction.atomic()`; side effects (Celery, emails) via `transaction.on_commit` |
| Queries | `select_related` / `prefetch_related`; no queries in loops (check with django-debug-toolbar / `assertNumQueries`) |
| Table names | Django app-label prefix (`crm_core_*`); Phase 2 modules get their own prefix (`portal_*`, `mobile_*`) |
| Secrets | From env only; never log tokens, passwords or sensitive fields |

## 3. UI (HTMX templates)
| Rule | Detail |
| :--- | :--- |
| Tables | **Always server-side pagination** (Django `Paginator`, 10/20/25 per page) with Previous / Next / "Page X of Y" and record count — use `components/pagination.html` |
| Password fields | Every password input has the eye toggle (`<i class="bi bi-eye"></i>` / `bi-eye-slash`) — use `components/password_input.html` |
| Labels | Read from terminology map / metadata, never hardcoded "Patient" in shared templates |
| Rendering | Generic components (list, form, detail, kanban, calendar) driven by metadata |
| HTMX | Return partials for `HX-Request`; CSRF token on all requests |

## 4. Feature documentation (per feature, in code repo)
Each module/feature PR adds or updates `docs/features/<feature>.md` with:
1. What was built and file structure.
2. End-to-end user flow.
3. Unit tests + manual QA cases (inputs, expected output, edge cases).

## 5. Code review checklist
- [ ] No industry/client names in core
- [ ] Logic in services; view is thin
- [ ] Tenant model / `@tenant_task` used
- [ ] Permission guard + field masking applied (web **and** API)
- [ ] Dates DD/MM/YYYY IST; `timezone.now()`
- [ ] Safe `.strip()`; `None` handled
- [ ] Tables paginated; password eye toggle
- [ ] Tests added (incl. second org for isolation); CI green
- [ ] No secrets or sensitive values in logs
