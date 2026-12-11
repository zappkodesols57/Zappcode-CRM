# Test Strategy

> Tests are written **with** each feature by the same dev (no separate QA person). Run in CI on every PR.

## 1. Tools
pytest · pytest-django · factory_boy · coverage (gate **80%** on core apps) · ruff · Playwright (smoke E2E, optional) · `EXPLAIN ANALYZE` for performance.

## 2. Test levels
| Level | What | Where |
| :--- | :--- | :--- |
| Unit | Services, validators, calculators (billing totals, slot generator, dedup normalizer) | `tests/<app>/test_services.py` |
| Integration | Service + real PostgreSQL (RLS on), Celery eager mode | `tests/<app>/` |
| Isolation (critical) | Cross-tenant access via ORM, raw SQL, web, API, Celery | `tests/isolation/` |
| API | DRF endpoints: auth, permissions, masking, pagination, errors | `tests/api/` |
| Manual QA | Per-feature test cases in the feature doc (coding rule 11) | code repo `docs/features/` |
| Performance | 100k-record benchmark (P1-34) | `tests/perf/` (manual run) |

## 3. Must-have suites
| Suite | Key cases | Linked |
| :--- | :--- | :--- |
| Tenant isolation | Org A cannot read/update/export Org B; no context → 0 rows; pooled connection no leak; every tenant table has RLS forced | NFR-01, TR-02 |
| RBAC & field security | Scope OWN/TEAM/BRANCH/ALL; HIDDEN fields absent in form, list, export, API; sensitive read audited | FR-02, TR-03 |
| Metadata | 13 field types validate; required/unique; encrypted field never in `data`; archive field keeps data | FR-03, TR-04 |
| Lead core | Dedup block/merge/child; attribution frozen after edit & import; `external_lead_id` idempotent | FR-04, TR-05 |
| Blueprint | Invalid path, wrong role, missing field/file → structured error; valid move atomic; non-empty stage cannot be deleted | FR-05, TR-06 |
| Workflows | Event fires once after commit; webhook HMAC correct; retries logged | FR-06, TR-07 |
| Plugins | Replay sample Meta/Google/Webform payloads → mapped into hospital fields; bad signature → 403; duplicate → no new lead | FR-13, TR-08 |
| Scheduling | Slot generation respects hours/breaks/leave; double booking → 409; reminders queued 1 h before | FR-14, TR-14 |
| Billing | Line totals, discount, tax with `Decimal`; installment status; payment immutable | FR-08, TR-10 |
| Packs | `healthcare.json` installs in one transaction, twice = no-op; all 4 packs in one DB without coupling | FR-09, TR-11 |
| Imports | Dry-run preview, error CSV rows, chunked import, export masked & audited | FR-10, TR-12 |
| Localisation | Dates DD/MM/YYYY, IST in UI/PDF/export | NFR-08 |

## 4. Test data
- Factories create 2 orgs (Hospital A, Hospital B) by default so every test can assert isolation.
- Sample webhook payloads stored in `tests/fixtures/plugins/` (anonymised).
- No real patient data in tests, ever.

## 5. Definition of Done (per feature)
1. Code + tests merged, CI green, coverage not reduced.
2. Reviewed by the other dev.
3. Manual QA cases written & executed.
4. Works for Hospital pack **and** does not mention Hospital in core code.
