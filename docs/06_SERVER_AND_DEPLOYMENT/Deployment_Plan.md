# Server & Deployment Plan

> **Status: Plan only — to be completed in Phase 1D (Weeks 8–9, P1-34).** Hosting owner and budget are open decision **O6**.

## 1. Environments
| Env | Purpose | Deploys from | Data |
| :--- | :--- | :--- | :--- |
| Local | Development | — | Fake data |
| Staging | QA, demos, plugin testing with real Meta/Google test pages | `develop` (auto) | Fake / anonymised |
| Production | Pilot hospital & customers | `main` tag (manual approve) | Real |

## 2. Target production setup (recommended start)
```
             Internet (HTTPS, *.domain wildcard cert)
                          │
                   Nginx (TLS, gzip, static)
                          │
             Gunicorn + Django (2+ containers)
             │                     │
   Managed PostgreSQL 16     Redis 7 (managed)
   (daily backups, PITR)           │
                          Celery workers (2+) + Celery Beat (1)
                          │
                 Object storage (private media, PDFs)
```
| Component | Starting size (pilot) |
| :--- | :--- |
| App server | 1 VM, 4 vCPU / 8 GB (web + workers in Docker Compose) |
| PostgreSQL | Managed, 2 vCPU / 4 GB, 50 GB SSD, PITR enabled |
| Redis | Managed or container, 1 GB |
| Storage | S3-compatible bucket, private |

## 3. Deployment steps (to automate in CI)
1. Build Docker image, run tests.
2. Run migrations with `crm_owner` role (`DATABASE_OWNER_URL`).
3. Apply/verify RLS policies (CI check).
4. Collect static, restart web + workers (rolling).
5. Smoke test: login, lead list, webhook ping.

## 4. Backups & recovery
| Item | Target |
| :--- | :--- |
| DB backups | Daily full + PITR (7–30 days), encrypted |
| Media | Bucket versioning |
| RPO / RTO | ≤ 24 h / ≤ 4 h (pilot) |
| Restore drill | Before go-live, then monthly |

## 5. Monitoring & alerts
- Errors: Sentry (or similar).
- Uptime: external ping on `/health/`.
- Metrics: CPU, RAM, disk, DB connections, Celery queue length, failed tasks, webhook failures, plugin token expiry.
- Logs: JSON logs with `request_id`, `org_id`, no sensitive values; 30-day retention.

## 6. To complete later
- [ ] Hosting provider & budget (O6)
- [ ] Domain & wildcard TLS certificate
- [ ] CI/CD pipeline file
- [ ] Runbook: deploy, rollback, restore, rotate encryption keys, revoke API keys
