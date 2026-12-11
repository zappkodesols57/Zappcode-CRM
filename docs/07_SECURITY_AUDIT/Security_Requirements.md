# Security Requirements

> Patient data (ePHI) lives in this system. Security items are **never cut** from scope.

## 1. Threat model (top threats)
| Threat | Control |
| :--- | :--- |
| Hospital A sees Hospital B data | Middleware + tenant managers + PostgreSQL RLS (`SET LOCAL`), isolation tests |
| Staff sees more than their role | Capability guard, record scope, field permissions in services (web, API, export) |
| DB dump / backup leak exposes clinical data | Fernet encryption of sensitive fields & plugin tokens; encrypted backups |
| Stolen password / session | Strong hashing (Argon2), login rate limit, session timeout 8 h, optional 2FA for Admin (Phase 2) |
| Fake webhook creates junk leads | Per-connection token + signature check (Meta `X-Hub-Signature-256`), rate limit |
| API key abuse | Hashed keys, scopes, expiry, per-org rate limits, last-used tracking |
| Insider misuse | Append-only audit log (logins, edits, stage moves, exports, sensitive reads) |
| Web attacks (XSS, CSRF, SQLi) | Django auto-escaping, CSRF on all forms/HTMX, ORM / bound params only, CSP header |
| Secrets in Git | `.env` only, `.env.example` without values, secret scanning in CI |

## 2. Encryption
- **In transit:** HTTPS only (TLS 1.2+), HSTS, secure + HttpOnly + SameSite cookies.
- **At rest:** Fernet for `is_sensitive_encrypted` fields and all integration credentials; keys from env (`FIELD_ENCRYPTION_KEYS`, list to allow rotation via `MultiFernet`); managed DB disk encryption.
- Sensitive values never written to logs, audit `before/after` (masked `***`), timeline payloads or error reports.

## 3. Access & audit
- Decrypt only on authorized detail views/API; each read → `AuditLog SENSITIVE_READ`.
- Exports blocked for encrypted fields unless role has `export.sensitive`; every export audited.
- Super Admin actions use a separate DB role and are audited.

## 4. Compliance (to confirm — open decision O4)
Design follows Indian **DPDP Act 2023** basics: purpose-limited data, consent field on Contact (Phase 1: `consent_given`, `consent_at`), data export/delete request handled by Admin. ABDM/HIPAA only if a client needs it.

## 5. Application settings checklist
`DEBUG=False` · `ALLOWED_HOSTS` set · `SECURE_SSL_REDIRECT` · `SESSION_COOKIE_SECURE` · `CSRF_COOKIE_SECURE` · `SECURE_HSTS_SECONDS` · `X_FRAME_OPTIONS=DENY` · CSP · upload size/type limits (10 MB, whitelist) · private media (signed URLs) · password validators · `manage.py check --deploy` clean.
