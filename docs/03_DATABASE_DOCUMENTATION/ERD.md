# Entity Relationship Diagram (Phase 1)

PostgreSQL 16 · all PKs are `UUID` · every tenant table has `org_id` (RLS). Column details: [Data_Dictionary.md](Data_Dictionary.md).

## 1. Tenancy & security
```mermaid
erDiagram
    PLAN ||--o{ ORGANIZATION : "subscribed to"
    ORGANIZATION ||--|| BUSINESS_CONFIGURATION : has
    ORGANIZATION ||--o{ BRANCH : has
    ORGANIZATION ||--o{ USER : employs
    ORGANIZATION ||--o{ CUSTOM_ROLE : defines
    CUSTOM_ROLE ||--o{ USER : "assigned to"
    USER ||--o{ USER : "reports_to"
    USER ||--o{ USER_BRANCH : "scoped to"
    BRANCH ||--o{ USER_BRANCH : ""
    CUSTOM_ROLE ||--o{ FIELD_PERMISSION : has
    MODULE_DEFINITION ||--o{ FIELD_PERMISSION : "applies to"
    ORGANIZATION ||--o{ AUDIT_LOG : records
    USER ||--o{ AUDIT_LOG : "actor"
    ORGANIZATION ||--o{ API_KEY : issues
```

## 2. Metadata & CRM core
```mermaid
erDiagram
    MODULE_DEFINITION ||--o{ FIELD_DEFINITION : has
    MODULE_DEFINITION ||--o{ LAYOUT_DEFINITION : has
    MODULE_DEFINITION ||--o{ RELATION_DEFINITION : "source"
    MODULE_DEFINITION ||--o{ DYNAMIC_RECORD : "records of"
    MODULE_DEFINITION ||--o{ STAGE : "pipeline of"
    CONTACT }o--o| ACCOUNT : "belongs to"
    CONTACT ||--o{ PIPELINE_ITEM : "inquiries"
    STAGE ||--o{ PIPELINE_ITEM : "current stage"
    STAGE ||--o{ DYNAMIC_RECORD : "current stage (optional)"
    LEAD_SOURCE ||--o{ PIPELINE_ITEM : "source"
    CAMPAIGN ||--o{ PIPELINE_ITEM : "campaign"
    SOURCE_CATEGORY ||--o{ LEAD_SOURCE : groups
    USER ||--o{ PIPELINE_ITEM : owns
    BRANCH ||--o{ PIPELINE_ITEM : "branch"
    RELATION_DEFINITION ||--o{ RECORD_RELATION : "typed by"
    RECORD_RELATION }o--|| ANY_RECORD : "source / target (polymorphic)"
    TIMELINE_EVENT }o--|| ANY_RECORD : "about (polymorphic)"
    ATTACHMENT }o--|| ANY_RECORD : "on (polymorphic)"
```
`ANY_RECORD` = (`target_module`, `target_record_id`) — any Contact, Account, PipelineItem or DynamicRecord. No hard FK between vertical modules (loose coupling).

## 3. Process, scheduling, comms, billing
```mermaid
erDiagram
    STAGE ||--o{ BLUEPRINT_TRANSITION : "from"
    STAGE ||--o{ BLUEPRINT_TRANSITION : "to"
    PIPELINE_ITEM ||--o{ STAGE_HISTORY : moves
    WORKFLOW_RULE }o--|| MODULE_DEFINITION : "on"
    WEBHOOK_SUBSCRIPTION ||--o{ WEBHOOK_DELIVERY_LOG : sends
    USER ||--o{ CALENDAR_SCHEDULE : "owner (doctor)"
    USER ||--o{ AVAILABILITY_RULE : "working hours"
    USER ||--o{ AVAILABILITY_EXCEPTION : "leave / holiday"
    CALENDAR_SCHEDULE }o--|| ANY_RECORD : "for (OPD appointment)"
    NOTIFICATION_RULE ||--o{ REMINDER_QUEUE : schedules
    USER ||--o{ NOTIFICATION : receives
    ACTIVITY }o--|| ANY_RECORD : "on"
    USER ||--o{ ACTIVITY : "done by"
    PROVIDER_CONNECTION ||--o{ ACTIVITY : "sent via"
    QUOTE_ESTIMATE ||--o{ QUOTE_LINE_ITEM : has
    QUOTE_ESTIMATE ||--o{ INSTALLMENT_SCHEDULE : "split into"
    INSTALLMENT_SCHEDULE ||--o{ PAYMENT : "paid by"
    QUOTE_ESTIMATE }o--|| ANY_RECORD : "for (treatment case)"
```

## 4. Imports, plugins, packs
```mermaid
erDiagram
    IMPORT_JOB ||--o{ IMPORT_ERROR_ROW : has
    IMPORT_JOB }o--|| MODULE_DEFINITION : "target"
    PLUGIN_DEFINITION ||--o{ TENANT_PLUGIN_CONNECTION : "connected as"
    TENANT_PLUGIN_CONNECTION ||--o{ PLUGIN_FIELD_MAPPING : has
    TENANT_PLUGIN_CONNECTION ||--o{ INBOUND_LEAD_LOG : receives
    TENANT_PLUGIN_CONNECTION ||--o{ AD_CAMPAIGN_METRIC : syncs
    INBOUND_LEAD_LOG }o--o| PIPELINE_ITEM : "created"
    VERTICAL_PACK ||--o{ PACK_INSTALLATION : "installed as"
    ORGANIZATION ||--o{ PACK_INSTALLATION : has
```

## 5. Platform vs tenant tables
| Platform tables (no `org_id`, no RLS, Super Admin only) | Tenant tables (`org_id` + RLS) |
| :--- | :--- |
| `Plan`, `Organization`, `PluginDefinition`, `VerticalPack` | Everything else |

`Organization` is readable by the tenant middleware via a dedicated selector (lookup by slug) before tenant context is set.
