# Data Dictionary (Phase 1 design)

> This is the design target. Final column names can change during build; update this file in the same PR as the migration.

## 0. Conventions
- **PK:** `id UUID DEFAULT gen_random_uuid()`.
- **Tenant base columns (`TenantModel`)** — on every tenant table, not repeated below:

| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| `id` | uuid | no | PK |
| `org_id` | uuid FK → organization | no | indexed; RLS key |
| `created_at` | timestamptz | no | stored UTC, shown IST |
| `updated_at` | timestamptz | no | |
| `created_by_id` | uuid FK → user | yes | null for system/webhook |

- **Polymorphic target:** `target_module` (varchar 64, a `module_key` or core name like `contact`) + `target_record_id` (uuid).
- **Money:** `numeric(12,2)`, currency `INR` default per org.
- **Soft delete:** `is_archived boolean` where noted; hard delete is avoided for business records.
- Enum values are stored as uppercase strings (`varchar`) with Django `TextChoices`.

---

## 1. Platform tables (no RLS)

### `tenancy_plan`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| id | uuid | no | PK |
| code | varchar(32) | no | unique: `FREE`, `STANDARD`, `PRO`, `ENTERPRISE` |
| name | varchar(64) | no | |
| default_entitlements | jsonb | no | `{max_users, max_custom_modules, max_records, features:[...]}` |
| is_active | bool | no | |

### `tenancy_organization`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| id | uuid | no | PK |
| name | varchar(200) | no | |
| slug | varchar(63) | no | unique; subdomain / URL key |
| industry_pack | varchar(32) | yes | e.g. `healthcare` (informational only) |
| plan_id | uuid FK | no | |
| entitlements | jsonb | no | effective limits (plan defaults + overrides) |
| is_active | bool | no | inactive → middleware blocks access (HTTP 403) |
| created_at / updated_at | timestamptz | no | |

> **Built (P1-01, 11/12/2026):** `tenancy_plan` + `tenancy_organization` as above; migration `tenancy/0002_seed_plans` seeds the 4 plans with starting `default_entitlements` (final limits in P1-03). `tenancy_branch` built with the base columns + fields in §2; unique `(org_id, name)`.

### `plugins_plugindefinition`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| key | varchar(50) | no | unique: `meta_leads`, `google_leads`, `webform`, `universal_webhook`, `whatsapp_cloud`, `smtp`, `sendgrid`, `razorpay`, `stripe` |
| name, category | varchar | no | category: `LEAD_SOURCE`, `MESSAGING`, `PAYMENT` |
| config_schema | jsonb | no | JSON schema of credentials/settings form |
| is_active | bool | no | |

### `verticals_verticalpack`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| key | varchar(32) | no | unique: `healthcare`, `education`, `construction`, `b2b_sales` |
| version | varchar(16) | no | semantic version of the JSON |
| definition | jsonb | no | full pack content (validated) |
| is_active | bool | no | |

---

## 2. Tenancy & security (`apps/tenancy`)

### `tenancy_businessconfiguration` (1 per org)
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| display_name, logo | varchar / file path | yes | |
| timezone | varchar(64) | no | default `Asia/Kolkata` |
| date_format | varchar(16) | no | default `DD/MM/YYYY` |
| time_format | varchar(16) | no | default `hh:mm A` |
| currency | char(3) | no | default `INR` |
| terminology_map | jsonb | no | `{"contact":{"singular":"Patient","plural":"Patients"}, "pipeline_item":{...}}` |
| active_modules | jsonb | no | `{"healthcare_beds": false, "healthcare_tpa": false}` |
| dedup_policy | jsonb | no | `{"match_on":["phone","email"],"action":"CHILD_REINQUIRY"}` |

### `tenancy_branch`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| name | varchar(150) | no | unique per org |
| code | varchar(20) | yes | |
| address, city, state, pincode, phone | varchar | yes | |
| working_hours | jsonb | no | `{"mon":[["09:00","13:00"],["17:00","21:00"]], ...}` |
| holidays | jsonb | no | list of `YYYY-MM-DD` dates (displayed DD/MM/YYYY) |
| is_active | bool | no | |

### `tenancy_customrole`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| name | varchar(80) | no | unique per org |
| is_system_starter | bool | no | seeded by pack (still editable) |
| scope | varchar(10) | no | `OWN`, `TEAM`, `BRANCH`, `ALL` |
| capabilities | jsonb | no | list of capability keys, e.g. `["leads.view","leads.edit","opd.view_own_queue"]` |
| default_workspace | varchar(64) | no | landing page key, e.g. `lead_desk`, `opd_queue`, `admin_center` |
| menu_config | jsonb | no | sidebar items visible |

### `tenancy_user` (custom user model)
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| org_id | uuid | yes | null only for platform Super Admins |
| email | varchar(254) | no | unique globally (login) |
| phone | varchar(20) | yes | normalized E.164 |
| full_name | varchar(150) | no | |
| password | varchar | no | Django hasher (Argon2/PBKDF2) |
| role_id | uuid FK | yes | |
| reports_to_id | uuid FK self | yes | team hierarchy |
| is_active, is_platform_admin | bool | no | |
| last_login | timestamptz | yes | |

> **Built (P1-01, 11/12/2026):** `id, org_id, email, phone, full_name, password, is_active, is_staff, is_superuser, is_platform_admin, last_login, date_joined` (+ Django `groups` / `user_permissions` links). `role_id`, `reports_to_id` are added by RBAC (P1-04).

### `tenancy_userbranch`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| user_id, branch_id | uuid FK | no | unique together |

### `tenancy_fieldpermission`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| role_id | uuid FK | no | |
| module_key | varchar(64) | no | |
| field_key | varchar(64) | no | |
| access | varchar(10) | no | `HIDDEN`, `READ_ONLY`, `EDIT` (default EDIT if no row) |
| | | | unique (role, module_key, field_key) |

### `tenancy_auditlog` (append-only)
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| actor_id | uuid FK | yes | null for system |
| action | varchar(40) | no | `LOGIN`, `LOGOUT`, `CREATE`, `UPDATE`, `DELETE`, `STAGE_CHANGE`, `EXPORT`, `IMPORT`, `SENSITIVE_READ`, `PERMISSION_CHANGE` |
| target_module, target_record_id | varchar / uuid | yes | |
| ip_address | inet | yes | |
| user_agent | varchar(300) | yes | |
| before_json, after_json | jsonb | yes | sensitive values replaced by `"***"` |
| | | | DB grants: INSERT/SELECT only for app role |

### `tenancy_apikey`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| name | varchar(80) | no | |
| prefix | char(8) | no | shown in UI |
| key_hash | varchar(128) | no | SHA-256 of key; key shown once |
| scopes | jsonb | no | allowed capabilities |
| expires_at, last_used_at | timestamptz | yes | |
| is_active | bool | no | |

### `tenancy_userpreference`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| user_id | uuid FK | no | unique |
| notification_channels | jsonb | no | `{"in_app":true,"whatsapp":true,"email":false}` |
| page_size | smallint | no | 10 / 20 / 25 |

---

## 3. Metadata (`apps/metadata`)

### `metadata_moduledefinition`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| module_key | varchar(64) | no | unique per org, e.g. `healthcare_appointments` |
| label_singular, label_plural | varchar(80) | no | |
| icon | varchar(40) | yes | Bootstrap icon name |
| storage | varchar(10) | no | `CORE` (Contact/Account/PipelineItem extension) or `DYNAMIC` |
| core_model | varchar(20) | yes | for `CORE`: `contact`, `account`, `pipeline_item` |
| has_pipeline | bool | no | uses stages |
| source_pack | varchar(32) | yes | pack that created it |
| is_active, is_archived | bool | no | ON/OFF switch |
| sort_order | int | no | |

### `metadata_fielddefinition`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| module_id | uuid FK | no | |
| field_key | varchar(64) | no | unique per module; snake_case |
| label | varchar(100) | no | |
| field_type | varchar(12) | no | `TEXT`, `TEXTAREA`, `NUMBER`, `DECIMAL`, `DATE`, `DATETIME`, `BOOLEAN`, `SELECT`, `MULTISELECT`, `LOOKUP`, `FILE`, `PHONE`, `EMAIL` |
| options | jsonb | yes | SELECT choices, LOOKUP target module, NUMBER min/max |
| is_required, is_unique | bool | no | unique checked per org+module |
| is_sensitive_encrypted | bool | no | value stored only in `encrypted_data` |
| is_searchable, is_list_column | bool | no | |
| default_value | jsonb | yes | |
| help_text | varchar(250) | yes | |
| sort_order | int | no | |
| is_archived | bool | no | archived fields keep old data |

### `metadata_relationdefinition`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| relation_key | varchar(64) | no | unique per org |
| source_module, target_module | varchar(64) | no | module keys (core or dynamic) |
| relation_type | varchar(4) | no | `1:N`, `M:N` |
| label_on_source, label_on_target | varchar(80) | no | related-list tab titles |
| on_target_disabled | varchar(10) | no | `HIDE` (default) — never cascade delete |

### `metadata_layoutdefinition`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| module_id | uuid FK | no | |
| layout_type | varchar(10) | no | `FORM`, `DETAIL`, `LIST`, `KANBAN_CARD` |
| role_id | uuid FK | yes | null = default for all roles |
| layout_json | jsonb | no | sections → ordered field keys; list columns |

---

## 4. CRM core (`apps/crm_core`)

### `crm_core_contact` (Hospital: Patient)
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| full_name | varchar(150) | no | |
| phone | varchar(20) | yes | as entered |
| phone_normalized | varchar(20) | yes | E.164; indexed `(org_id, phone_normalized)` |
| email, email_normalized | varchar(254) | yes | lower-case normalized, indexed |
| account_id | uuid FK | yes | |
| branch_id | uuid FK | yes | |
| owner_id | uuid FK user | yes | |
| custom_data | jsonb | no | pack fields (uhid, dob, gender, blood_group) |
| encrypted_data | text | yes | Fernet token of sensitive JSON (allergies, medical_history) |
| legacy_id | varchar(64) | yes | from `import_zappcodecrm` |
| is_archived | bool | no | |

### `crm_core_account` (Hospital: Clinic / TPA / Corporate)
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| name | varchar(200) | no | |
| account_type | varchar(40) | yes | free value from metadata SELECT (e.g. `TPA`) |
| phone, email, address | varchar | yes | |
| owner_id, branch_id | uuid FK | yes | |
| custom_data | jsonb | no | |

### `crm_core_pipelineitem` (Hospital: Patient Inquiry / Treatment Case)
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| module_id | uuid FK | no | which pipeline module |
| title | varchar(200) | no | auto: "<name> – <treatment>" |
| contact_id | uuid FK | no | |
| account_id | uuid FK | yes | |
| stage_id | uuid FK | no | |
| stage_category | varchar(12) | no | denormalized from stage for fast funnel |
| owner_id | uuid FK | yes | assigned telecaller |
| branch_id | uuid FK | yes | |
| source_id, campaign_id | uuid FK | yes | current (editable) source/campaign |
| original_attribution | jsonb | no | **frozen**: `{source_category, source, campaign, utm_source, utm_medium, utm_campaign, utm_term, utm_content, captured_at}` |
| external_lead_id | varchar(100) | yes | unique `(org_id, external_lead_id)` where not null |
| parent_id | uuid FK self | yes | re-inquiry child |
| amount | numeric(12,2) | yes | estimated value |
| next_followup_at | timestamptz | yes | indexed for follow-up boards |
| custom_data | jsonb | no | |
| encrypted_data | text | yes | |
| legacy_id | varchar(64) | yes | |
| closed_at | timestamptz | yes | when moved to WON/LOST |

### `crm_core_dynamicrecord`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| module_id | uuid FK | no | |
| display_name | varchar(200) | no | computed from module's title field |
| stage_id | uuid FK | yes | when module has pipeline |
| owner_id, branch_id | uuid FK | yes | |
| data | jsonb | no | non-sensitive values; GIN indexed |
| encrypted_data | text | yes | sensitive values |
| legacy_id | varchar(64) | yes | |
| is_archived | bool | no | |

### `crm_core_recordrelation`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| relation_id | uuid FK relationdefinition | no | |
| source_module, source_record_id | varchar / uuid | no | |
| target_module, target_record_id | varchar / uuid | no | |
| | | | unique (relation, source_record_id, target_record_id); indexes on both ends |

### `crm_core_timelineevent`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| target_module, target_record_id | varchar / uuid | no | index `(org_id, target_record_id, occurred_at DESC)` |
| event_type | varchar(30) | no | `CREATED`, `UPDATED`, `STAGE_CHANGED`, `CALL`, `WHATSAPP`, `EMAIL`, `NOTE`, `FOLLOWUP`, `APPOINTMENT`, `QUOTE`, `PAYMENT`, `IMPORT`, `WEBHOOK_LEAD` |
| summary | varchar(300) | no | human readable |
| payload | jsonb | no | details (no sensitive values) |
| actor_id | uuid FK | yes | |
| occurred_at | timestamptz | no | |

### `crm_core_sourcecategory`, `crm_core_leadsource`, `crm_core_campaign`, `crm_core_tag`
| Table | Key columns |
| :--- | :--- |
| sourcecategory | `name` (unique per org), e.g. Paid Ads, Organic, Referral, Walk-in |
| leadsource | `name`, `category_id`, `plugin_key` (nullable) — e.g. Meta Ads, Google Ads, Website, Practo |
| campaign | `name`, `source_id`, `external_campaign_id`, `budget`, `start_date`, `end_date` |
| tag | `name`, `color`; link table `crm_core_recordtag(tag_id, target_module, target_record_id)` |

### `crm_core_attachment`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| target_module, target_record_id | varchar / uuid | no | |
| file | varchar(500) | no | storage path (private bucket/media) |
| file_name, content_type | varchar | no | |
| size_bytes | bigint | no | max 10 MB default |
| category | varchar(40) | yes | used by Blueprint `required_files` (e.g. `lab_report`) |

### `crm_core_assignmentrule`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| name | varchar(80) | no | |
| module_key | varchar(64) | no | |
| strategy | varchar(12) | no | `ROUND_ROBIN`, `BRANCH`, `FIXED` |
| user_pool | jsonb | no | list of user ids |
| branch_id | uuid FK | yes | |
| last_assigned_index | int | no | updated with `select_for_update` |
| is_active | bool | no | |

---

## 5. Blueprint & workflows (`apps/blueprint`)

### `blueprint_stage`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| module_id | uuid FK | no | |
| name | varchar(80) | no | unique per module |
| category | varchar(12) | no | `OPEN`, `IN_PROGRESS`, `WON`, `LOST` |
| color | char(7) | no | hex |
| sort_order | int | no | |
| is_default | bool | no | stage for new records |
| is_archived | bool | no | archive only when empty |

### `blueprint_blueprinttransition`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| module_id | uuid FK | no | |
| from_stage_id | uuid FK | yes | null = from any stage |
| to_stage_id | uuid FK | no | |
| label | varchar(80) | no | button text, e.g. "Book OPD" |
| allowed_role_ids | jsonb | no | empty = any role with edit capability |
| required_fields | jsonb | no | field keys |
| required_files | jsonb | no | attachment categories |
| is_active | bool | no | |

### `blueprint_stagehistory`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| target_module, target_record_id | varchar / uuid | no | |
| from_stage_id, to_stage_id | uuid | yes / no | |
| transition_id | uuid | yes | |
| actor_id | uuid | yes | |
| duration_in_from_seconds | int | yes | for drop-off/time-in-stage analytics |

### `blueprint_workflowrule`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| name | varchar(100) | no | |
| module_key | varchar(64) | no | |
| event | varchar(30) | no | `record.created`, `record.updated`, `stage.changed`, `followup.overdue`, `payment.recorded`, `appointment.booked` |
| conditions | jsonb | no | e.g. `{"all":[{"field":"source","op":"eq","value":"Meta Ads"}]}` |
| actions | jsonb | no | ordered list: `ASSIGN_OWNER`, `CREATE_FOLLOWUP`, `SEND_WHATSAPP`, `SEND_EMAIL`, `UPDATE_FIELD`, `CALL_WEBHOOK` |
| is_active | bool | no | |

### `blueprint_webhooksubscription` / `blueprint_webhookdeliverylog`
| Table | Key columns |
| :--- | :--- |
| webhooksubscription | `url`, `events` (jsonb), `secret_encrypted`, `is_active` |
| webhookdeliverylog | `subscription_id`, `event`, `payload`, `status_code`, `attempt`, `next_retry_at`, `succeeded` |

---

## 6. Scheduling & notifications (`apps/scheduling`)

### `scheduling_calendarschedule` (Hospital: OPD appointment slot)
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| owner_user_id | uuid FK | no | doctor |
| branch_id | uuid FK | yes | |
| target_module, target_record_id | varchar / uuid | no | the `healthcare_appointments` DynamicRecord |
| start_at, end_at | timestamptz | no | |
| status | varchar(12) | no | `BOOKED`, `CHECKED_IN`, `COMPLETED`, `NO_SHOW`, `CANCELLED`, `RESCHEDULED` |
| token_no | int | yes | per doctor per day |
| | | | exclusion constraint: no overlap of `tstzrange(start_at,end_at)` for same `(org_id, owner_user_id)` where status not in (CANCELLED, RESCHEDULED) |

### `scheduling_availabilityrule` / `scheduling_availabilityexception`
| Table | Key columns |
| :--- | :--- |
| availabilityrule | `user_id`, `branch_id`, `weekday` (0–6), `start_time`, `end_time`, `slot_minutes` (10/15/30), `break_windows` (jsonb) |
| availabilityexception | `user_id`, `date_from`, `date_to`, `reason` (`LEAVE`, `HOLIDAY`, `BLOCKED`) |

### `scheduling_notificationrule`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| key | varchar(50) | no | e.g. `opd_reminder_1h`, `followup_overdue` |
| trigger | varchar(30) | no | `BEFORE_APPOINTMENT`, `FOLLOWUP_OVERDUE`, `INSTALLMENT_DUE` |
| offset_minutes | int | no | e.g. -60 |
| recipients | jsonb | no | `["owner","contact"]` |
| channels | jsonb | no | `["IN_APP","WHATSAPP","EMAIL"]` |
| template_id | uuid | yes | |
| is_enabled | bool | no | no-code toggle |

### `scheduling_notification` / `scheduling_reminderqueue`
| Table | Key columns |
| :--- | :--- |
| notification | `user_id`, `title`, `body`, `link`, `is_read`, `read_at` — index `(org_id, user_id, is_read)` |
| reminderqueue | `rule_id`, `target_module`, `target_record_id`, `channel`, `send_at`, `status` (`PENDING`,`SENT`,`FAILED`,`CANCELLED`), `attempts`, `error` |

---

## 7. Omnichannel (`apps/omnichannel`)

### `omnichannel_activity`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| target_module, target_record_id | varchar / uuid | no | |
| activity_type | varchar(10) | no | `CALL`, `WHATSAPP`, `EMAIL`, `MEETING`, `NOTE`, `FOLLOWUP` |
| direction | varchar(8) | yes | `OUTBOUND`, `INBOUND` |
| outcome | varchar(40) | yes | e.g. `CONNECTED`, `NO_ANSWER`, `BUSY`, `CALL_BACK` |
| notes | text | yes | |
| due_at | timestamptz | yes | follow-ups |
| completed_at | timestamptz | yes | |
| assigned_to_id | uuid FK | yes | |
| provider_message_id | varchar(100) | yes | |

### `omnichannel_providerconnection`, `omnichannel_emailtemplate`, `omnichannel_whatsapptemplate`
| Table | Key columns |
| :--- | :--- |
| providerconnection | `provider` (`SMTP`,`SENDGRID`,`WHATSAPP_CLOUD`), `credentials_encrypted`, `is_default`, `status` |
| emailtemplate | `name`, `subject`, `body_html`, `variables` (jsonb) |
| whatsapptemplate | `name`, `meta_template_name`, `language`, `variables`, `approval_status` |

---

## 8. Billing (`apps/billing`)

### `billing_quoteestimate`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| number | varchar(30) | no | unique per org, e.g. `EST/2026/0001` |
| target_module, target_record_id | varchar / uuid | no | treatment case |
| contact_id | uuid FK | no | |
| status | varchar(10) | no | `DRAFT`, `SENT`, `ACCEPTED`, `REJECTED`, `EXPIRED` |
| subtotal, discount_amount, tax_amount, total_amount | numeric(12,2) | no | computed in service |
| paid_amount | numeric(12,2) | no | sum of payments |
| valid_until | date | yes | |
| pdf_file | varchar(500) | yes | |

### `billing_quotelineitem`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| quote_id | uuid FK | no | |
| description | varchar(250) | no | e.g. "Knee replacement package" |
| quantity | numeric(10,2) | no | |
| unit_price, discount, tax_percent, line_total | numeric | no | |
| sort_order | int | no | |

### `billing_installmentschedule`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| quote_id | uuid FK | no | |
| sequence | smallint | no | 1..N |
| due_date | date | no | |
| amount | numeric(12,2) | no | |
| status | varchar(10) | no | `PENDING`, `PARTIAL`, `PAID`, `OVERDUE` |
| payment_link_url | varchar(500) | yes | |

### `billing_payment` (immutable)
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| quote_id | uuid FK | no | |
| installment_id | uuid FK | yes | |
| amount | numeric(12,2) | no | negative only for reversal rows |
| method | varchar(12) | no | `CASH`, `UPI`, `CARD`, `BANK`, `GATEWAY` |
| gateway_reference | varchar(100) | yes | unique per org when set |
| paid_at | timestamptz | no | |
| receipt_number, receipt_pdf | varchar | yes | |
| reverses_payment_id | uuid FK self | yes | |

---

## 9. Imports (`apps/imports`)

### `imports_importjob`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| target_module | varchar(64) | no | |
| file | varchar(500) | no | |
| file_name | varchar(255) | no | |
| column_mapping | jsonb | no | `{"Excel Column":"field_key"}` |
| options | jsonb | no | dedup action, default stage/branch |
| status | varchar(12) | no | `UPLOADED`, `MAPPED`, `VALIDATING`, `PREVIEW`, `IMPORTING`, `DONE`, `FAILED` |
| is_dry_run | bool | no | |
| total_rows, success_count, skipped_count, error_count | int | no | |
| started_at, finished_at | timestamptz | yes | |
| error_report_file | varchar(500) | yes | |

### `imports_importerrorrow`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| job_id | uuid FK | no | |
| row_number | int | no | |
| raw_data | jsonb | no | |
| errors | jsonb | no | `[{"field":"phone","message":"Invalid phone"}]` |

### `imports_exportjob`
`target_module`, `filters` (jsonb), `format` (`XLSX`/`CSV`), `status`, `file`, `row_count` — every export also writes an `AuditLog` `EXPORT` row.

---

## 10. Plugins (`apps/plugins`)

### `plugins_tenantpluginconnection`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| plugin_key | varchar(50) | no | FK by key to plugin definition |
| name | varchar(100) | no | e.g. "Apollo FB Page – Andheri" |
| credentials_encrypted | text | no | Fernet: tokens, secrets |
| settings | jsonb | no | page ids, form ids, ad account ids |
| webhook_token | varchar(64) | no | random, unique; part of verification |
| status | varchar(12) | no | `ACTIVE`, `PAUSED`, `ERROR`, `EXPIRED` |
| last_error | text | yes | |
| token_expires_at | timestamptz | yes | alert 7 days before |

### `plugins_pluginfieldmapping`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| connection_id | uuid FK | no | |
| form_external_id | varchar(100) | yes | Meta form id etc.; null = all |
| target_module | varchar(64) | no | |
| field_map | jsonb | no | `{"full_name":"contact.full_name","phone_number":"contact.phone","custom_q1":"pipeline_item.treatment_type"}` |
| default_stage_id, default_branch_id | uuid | yes | |
| assignment_rule_id | uuid | yes | |
| source_id, campaign_id | uuid | yes | |

### `plugins_inboundleadlog`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| connection_id | uuid FK | no | |
| external_lead_id | varchar(100) | yes | |
| raw_payload | jsonb | no | kept 90 days |
| status | varchar(12) | no | `RECEIVED`, `PROCESSED`, `DUPLICATE`, `FAILED` |
| pipeline_item_id | uuid | yes | |
| error | text | yes | |

### `plugins_adcampaignmetric`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| connection_id | uuid FK | no | |
| campaign_id | uuid FK | yes | |
| external_campaign_id | varchar(100) | no | |
| date | date | no | unique (connection, external_campaign_id, date) |
| spend | numeric(12,2) | no | |
| impressions, clicks, leads | int | no | |
| cpl | numeric(12,2) | yes | spend ÷ CRM leads |

---

## 11. Verticals (`apps/verticals`)

### `verticals_packinstallation`
| Column | Type | Null | Notes |
| :--- | :--- | :--- | :--- |
| pack_key | varchar(32) | no | |
| pack_version | varchar(16) | no | |
| installed_by_id | uuid | yes | |
| status | varchar(10) | no | `INSTALLED`, `FAILED` |
| created_objects | jsonb | no | ids of seeded modules/stages/roles (for idempotency) |
