# Traceability Matrix — FR → TR → Timeline → Tests

| Requirement | Summary | TR | Timeline (P1-xx) | Test suite |
| :--- | :--- | :--- | :--- | :--- |
| FR-01 | Tenancy, branches, entitlements, business setup | TR-01 | P1-01, P1-02, P1-03 | Isolation, Packs |
| FR-02 | RBAC, field security, audit | TR-03 | P1-04, P1-05, P1-06, P1-07 | RBAC & field security |
| FR-03 | Metadata engine | TR-04 | P1-09 | Metadata |
| FR-04 | Lead core, dedup, attribution | TR-05 | P1-08, P1-10 | Lead core |
| FR-05 | Blueprint | TR-06 | P1-11, P1-12 | Blueprint |
| FR-06 | Workflows & webhooks | TR-07 | P1-13 | Workflows |
| FR-07 | Activities, timeline, telecaller desk | TR-09 | P1-23, P1-24, P1-25 | Lead core, Workflows |
| FR-08 | Quotes, installments, payments | TR-10 | P1-31 | Billing |
| FR-09 | Vertical packs | TR-11 | P1-30, P1-32 | Packs |
| FR-10 | Imports, exports, legacy migration | TR-12 | P1-14, P1-15, P1-16 | Imports |
| FR-11 | Dashboards & analytics | TR-13 | P1-20, P1-21 | API, manual QA |
| FR-12 | Service layer & REST API | TR-13 | P1-33 | API |
| FR-13 | Plugins (Meta, Google, Webform, Webhook) | TR-08 | P1-17, P1-18, P1-19 | Plugins |
| FR-14 | Scheduling, OPD calendar, notifications | TR-14 | P1-26, P1-27, P1-28, P1-29 | Scheduling |
| FR-15 | Admin center, landing pages, profile | TR-15 | P1-02, P1-20, P1-22 | RBAC, manual QA |
| NFR-01 | Tenant isolation (RLS) | TR-02 | P1-01, P1-34 | Isolation |
| NFR-02 | Performance < 300 ms | TR-05 | P1-34 | Performance |
| NFR-03 | Encryption & secrets | TR-03, TR-04, TR-08 | P1-06, P1-17 | RBAC, Plugins, Security audit |
| NFR-04 | Scalability | — | P1-34 | Deployment review |
| NFR-05 | Idempotent ingestion, atomic transitions | TR-06, TR-08 | P1-12, P1-18 | Blueprint, Plugins |
| NFR-06 | Maintainability (no industry code) | all | all | Code review checklist |
| NFR-07 | 80% coverage | — | P1-34 | CI coverage gate |
| NFR-08 | DD/MM/YYYY, IST | TR-15 | P1-02 | Localisation |
| NFR-09 | Pagination, password toggle | TR-15 | P1-07, P1-22, P1-23 | Manual QA |

All 34 sub-modules (P1-01..P1-34) are covered by at least one requirement above.
