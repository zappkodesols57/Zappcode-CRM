# Security Audit Checklist (run in Week 9, before pilot)

> Status: **Not started** — to be ticked during P1-34. Record evidence (test name, screenshot, command output) for each line.

| # | Check | Evidence | Result |
| :--- | :--- | :--- | :--- |
| S-01 | Every tenant table has RLS enabled + forced | introspection test | ☐ |
| S-02 | App DB role has no BYPASSRLS; migrations use owner role | `\du` output | ☐ |
| S-03 | Cross-tenant tests (ORM, SQL, web, API, Celery) pass | CI run | ☐ |
| S-04 | Other-tenant UUID in URL/API returns 404 | API test | ☐ |
| S-05 | Telecaller cannot see clinical fields in form, list, export, API | RBAC tests + manual | ☐ |
| S-06 | Sensitive fields encrypted in DB (raw SELECT shows ciphertext) | SQL check | ☐ |
| S-07 | Plugin tokens encrypted; never returned by API or shown after save | SQL + API check | ☐ |
| S-08 | Webhook with bad signature/token rejected | test | ☐ |
| S-09 | Audit log rows cannot be updated/deleted by app role | SQL check | ☐ |
| S-10 | Login rate limit & lockout work | manual | ☐ |
| S-11 | `manage.py check --deploy` clean, HTTPS + HSTS on | command output | ☐ |
| S-12 | No secrets in Git history (secret scan) | scanner report | ☐ |
| S-13 | Dependency scan (`pip-audit`) no high/critical | report | ☐ |
| S-14 | File upload type/size limits; media not publicly listable | manual | ☐ |
| S-15 | Backups encrypted, restore tested | drill log | ☐ |
| S-16 | Error pages show no stack traces; logs contain no sensitive values | manual + log grep | ☐ |

**Result summary:** _to fill_ · **Auditor:** _to fill_ · **Date:** _DD/MM/YYYY_
