# Local Setup (Developer Machine)

> **Status: Skeleton.** Exact commands are confirmed in Week 1 (Phase 0) when the code repo is created. Update this file in the same PR.

## 1. Prerequisites
| Tool | Version |
| :--- | :--- |
| Git | latest |
| uv | ≥ 0.8 (manages Python 3.12 automatically) |
| Docker Desktop | latest (PostgreSQL 16 + Redis 7 containers) |
| Node | not required (HTMX/Alpine via static files) |
| WeasyPrint system libs | GTK/Pango (Windows: via MSYS2 or run PDF in Docker) |

## 2. First-time setup (planned)
```bash
git clone https://github.com/zappkodesols57/Zappcode-CRM.git && cd Zappcode-CRM
cp .env.example .env                  # fill local values
docker compose up -d db redis         # PostgreSQL 16 + Redis 7
uv sync                               # create venv + install deps
uv run python manage.py migrate       # runs as crm_owner role
uv run python manage.py setup_db_roles   # creates crm_app / crm_platform roles (local only)
uv run python manage.py loadpacks     # registers healthcare/education/construction/b2b packs
uv run python manage.py create_demo_org --pack healthcare --slug demo-hospital
uv run python manage.py runserver
uv run celery -A config worker -l info      # second terminal
uv run celery -A config beat -l info        # third terminal
```
Open `http://demo-hospital.localhost:8000/` (subdomain routing works on `*.localhost`).

## 3. Environment variables (`.env.example`)
| Variable | Example | Notes |
| :--- | :--- | :--- |
| `DJANGO_SETTINGS_MODULE` | `config.settings.dev` | |
| `SECRET_KEY` | — | random, never commit |
| `DEBUG` | `True` | `False` outside dev |
| `DATABASE_URL` | `postgres://crm_app:***@localhost:5432/crm` | app role (RLS applies) |
| `DATABASE_OWNER_URL` | `postgres://crm_owner:***@localhost:5432/crm` | migrations only |
| `DATABASE_PLATFORM_URL` | `postgres://crm_platform:***@…` | Super Admin console |
| `REDIS_URL` | `redis://localhost:6379/0` | Celery broker & cache |
| `FIELD_ENCRYPTION_KEYS` | `key1,key2` | Fernet keys, newest first |
| `BASE_DOMAIN` | `localhost:8000` | tenant subdomains |
| `TIME_ZONE` | `Asia/Kolkata` | fixed |
| `EMAIL_BACKEND` | console | tenants use own SMTP (BYOK) |
| `META_APP_ID` / `META_APP_SECRET` | — | platform Meta app for Lead Ads OAuth |
| `GOOGLE_*` | — | Google Ads/Sheets app |
| `SENTRY_DSN` | — | optional |

## 4. Common commands
| Task | Command |
| :--- | :--- |
| Run tests | `uv run pytest` |
| Coverage | `uv run pytest --cov=apps --cov-report=term-missing` |
| Lint / format | `uv run ruff check . && uv run ruff format .` |
| New migration | `uv run python manage.py makemigrations <app>` |
| Shell | `uv run python manage.py shell` |

## 5. Troubleshooting
- **Queries return no rows:** tenant context not set (RLS fails closed) — use `tenant_context(org_id)` in shell/scripts.
- **WeasyPrint errors on Windows:** generate PDFs inside the Docker web container.
