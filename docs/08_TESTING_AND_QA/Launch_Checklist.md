# Phase 1 Launch Checklist (Hospital pilot)

| ID | Requirement | How verified | Status |
| :--- | :--- | :--- | :--- |
| L-01 | Tenant isolation proven (Hospital A cannot see Hospital B) | Isolation suite green on staging | ☐ |
| L-02 | Hospital pack installs in 1 click in < 5 min; other 3 packs seed cleanly | Onboarding wizard E2E | ☐ |
| L-03 | Meta Lead Ads, Google Lead Form & Website form leads land in hospital fields | Live payload test on staging | ☐ |
| L-04 | WhatsApp/Email welcome & OPD/follow-up reminders fire via Celery | Staging worker test with tenant keys | ☐ |
| L-05 | Legacy `zappcodecrm` sample migrates with frozen attribution (if dump available — O7) | `import_zappcodecrm --dry-run` + real run | ☐ |
| L-06 | P95 < 300 ms at 100k records | Benchmark report | ☐ |
| L-07 | Security audit checklist passed (no critical/high open) | `07_SECURITY_AUDIT/Audit_Checklist.md` | ☐ |
| L-08 | Backups running and one restore tested | Restore drill log | ☐ |
| L-09 | Monitoring & error alerts working | Test alert received | ☐ |
| L-10 | Pilot users trained (Admin, Telecaller, Doctor) and sign-off | Sign-off note | ☐ |
