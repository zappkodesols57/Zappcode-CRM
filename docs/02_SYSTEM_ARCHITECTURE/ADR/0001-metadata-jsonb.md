# ADR 0001 — Hybrid metadata engine with PostgreSQL JSONB

- **Status:** Accepted · **Date:** 11/12/2026

## Context
One codebase must serve hospitals, coaching classes, builders and B2B companies, each needing different entities and fields. In `zappcodecrm`, adding industry fields as Django columns produced a 1,700-line `Lead` model and per-industry views.

## Decision
- Keep a small set of **fixed core tables** that every industry needs (`Contact`, `Account`, `PipelineItem`, `TimelineEvent`, billing, scheduling).
- Industry entities and extra fields are **metadata** (`ModuleDefinition`, `FieldDefinition`, `RelationDefinition`, `LayoutDefinition`) with values in `DynamicRecord.data` (`JSONB`) and core-table `custom_data` (`JSONB`).
- Values are validated against `FieldDefinition` in the service layer; sensitive values go to `encrypted_data`.

## Consequences
- ✅ New hospital modules (OPD, Beds, TPA) need no migration; packs are JSON.
- ✅ Each tenant can add fields themselves.
- ⚠️ Sorting/aggregation on JSON needs typed casts and indexes (see `Indexing_and_JSONB.md`).
- ⚠️ No DB-level foreign keys between dynamic modules; integrity is enforced in services (`RecordRelation`).

## Alternatives rejected
- Django model per industry — repeats legacy problem.
- EAV (one row per field value) — slow reads, complex queries.
- Schema-per-tenant — heavy migrations across thousands of schemas.
