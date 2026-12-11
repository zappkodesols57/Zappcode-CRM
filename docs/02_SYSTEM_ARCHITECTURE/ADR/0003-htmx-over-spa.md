# ADR 0003 — Server-rendered Django + HTMX instead of a SPA

- **Status:** Accepted · **Date:** 11/12/2026

## Context
Two developers, 570 hours, and every screen must render from metadata (any custom module). A separate React/Vue SPA would double the work (API + client state + build pipeline).

## Decision
- Django templates + HTMX for partial updates, Alpine.js for small client state, SortableJS for Kanban drag, Chart.js for dashboards.
- A generic component library (`templates/components/`) renders lists, forms, detail pages, Kanban and calendar from metadata.
- DRF `/api/v1/` is still built in Phase 1 (same services) for Phase 2 mobile/portals.

## Consequences
- ✅ One language/stack, fast delivery, SEO-irrelevant but simple auth (sessions).
- ✅ Metadata-driven rendering is natural on the server.
- ⚠️ Very rich drag-and-drop designers (Phase 3 Canvas) may need an isolated React island later.
