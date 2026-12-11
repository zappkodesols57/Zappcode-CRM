# Indexing & JSONB Strategy

Target: P95 list/Kanban/API < 300 ms at 100,000 records per org (NFR-02).

## 1. Rules
1. Every tenant index **starts with `org_id`** (RLS adds `org_id = …` to every query).
2. Keep frequently filtered, typed values in **real columns** (stage, owner, branch, next_followup_at, phone_normalized). JSONB is for pack/custom fields.
3. Never sort JSON values as text when the field is numeric/date — cast by `FieldDefinition.field_type`.
4. Sensitive fields are not in `data` and therefore never indexed or searchable.
5. Every list is paginated server-side (keyset pagination for > 10k rows, `LIMIT/OFFSET` acceptable below).

## 2. Core indexes
| Table | Index | Serves |
| :--- | :--- | :--- |
| `crm_core_pipelineitem` | `(org_id, module_id, stage_id, created_at DESC)` | Kanban columns, list by stage |
| | `(org_id, owner_id, next_followup_at)` | Telecaller Today/Overdue boards |
| | `(org_id, stage_category, closed_at)` | Funnel & conversion reports |
| | `UNIQUE (org_id, external_lead_id) WHERE external_lead_id IS NOT NULL` | Idempotent ad leads |
| | `(org_id, source_id, created_at)` | Source ROI |
| `crm_core_contact` | `(org_id, phone_normalized)`, `(org_id, email_normalized)` | Dedup, quick search |
| | `GIN (full_name gin_trgm_ops)` (pg_trgm) | Name search "contains" |
| `crm_core_dynamicrecord` | `(org_id, module_id, stage_id, created_at DESC)` | Module lists |
| | `GIN (data jsonb_path_ops)` | `data @> '{"visit_type":"OPD"}'` filters |
| `crm_core_timelineevent` | `(org_id, target_record_id, occurred_at DESC)` | Record timeline |
| `crm_core_recordrelation` | `(org_id, source_record_id)`, `(org_id, target_record_id)` | Related lists both directions |
| `scheduling_calendarschedule` | `(org_id, owner_user_id, start_at)` + GiST exclusion `(org_id, owner_user_id, tstzrange(start_at,end_at))` | Doctor calendar, double-booking guard |
| `omnichannel_activity` | `(org_id, assigned_to_id, due_at) WHERE completed_at IS NULL` | Follow-up boards |
| `scheduling_notification` | `(org_id, user_id, is_read, created_at DESC)` | Bell count |
| `tenancy_auditlog` | `(org_id, created_at DESC)`, `(org_id, actor_id, created_at DESC)` | User logs screen |
| `plugins_adcampaignmetric` | `UNIQUE (org_id, connection_id, external_campaign_id, date)` | Daily sync upsert |

Extensions required: `pgcrypto` (gen_random_uuid), `pg_trgm`, `btree_gist` (exclusion constraint with uuid).

## 3. Typed JSONB queries (Django)
```python
from django.db.models import FloatField, DateTimeField
from django.db.models.functions import Cast
from django.db.models.fields.json import KeyTextTransform

CAST_BY_TYPE = {"NUMBER": FloatField(), "DECIMAL": FloatField(), "DATE": DateTimeField(), "DATETIME": DateTimeField()}

def order_by_field(qs, field_def, desc=False):
    expr = KeyTextTransform(field_def.field_key, "data")
    if field_def.field_type in CAST_BY_TYPE:
        expr = Cast(expr, CAST_BY_TYPE[field_def.field_type])
    qs = qs.annotate(_sort=expr)
    return qs.order_by(("-" if desc else "") + "_sort")
```
- Equality filters use containment (`data__contains={key: value}`) to hit the GIN index.
- Range filters on hot fields get an **expression index**, added via a pack-level "indexed_fields" list, e.g.:
  `CREATE INDEX ON crm_core_dynamicrecord (org_id, module_id, ((data->>'slot_datetime')::timestamptz));` (requires an `IMMUTABLE` cast wrapper function).

## 4. JSON storage rules
| Field type | Stored in JSON as |
| :--- | :--- |
| TEXT / TEXTAREA / PHONE / EMAIL / SELECT | string |
| MULTISELECT | array of strings |
| NUMBER / DECIMAL | number (decimal as string when > 15 digits) |
| DATE | `"YYYY-MM-DD"` (ISO in DB, shown DD/MM/YYYY) |
| DATETIME | ISO 8601 with offset, e.g. `"2026-12-11T10:30:00+05:30"` |
| BOOLEAN | true / false |
| LOOKUP | record uuid string (plus a `RecordRelation` row) |
| FILE | attachment uuid string |

## 5. Dashboards
- Funnel and source charts query real columns (`stage_category`, `source_id`) — not JSON.
- Heavy aggregates (daily leads per source/branch) can be pre-computed nightly by Celery Beat into a summary table if benchmarks require it (decide after P1-34 benchmark).

## 6. Benchmark plan (P1-34)
Seed 100k PipelineItems + 100k DynamicRecords for one org (plus 3 other orgs with 20k each), then measure with `EXPLAIN (ANALYZE, BUFFERS)`: Kanban page, list filtered by stage + owner, JSON filter on `visit_type`, sort by numeric custom field, timeline of one record, follow-up board. Pass = all P95 < 300 ms on the staging DB size.
