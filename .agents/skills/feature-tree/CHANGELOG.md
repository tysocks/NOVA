# Feature-tree changelog

## 2026-12-26 — pointer to the UI design skill

- Noted `.agents/skills/ui-design/` in the codebase map. Hierarchy and navigation stay in this tree. No feature IDs changed.

## 2026-12-24 — initial tree

- Verified against commit `01a98be5729d3446ac8c08de0d5842415500ec2e`.
- Added project skill `.agents/skills/feature-tree/` with hierarchical feature IDs, codebase map, object registry, data model, process flows, UI architecture, API registry, dependency map, and implementation status.
- Recorded rendered-UI inspection of the backend-only page at `http://127.0.0.1:8000/`.
- Marked uncertain or partial areas: durable temp-range sidecar, `NOVA_DEFAULT_INGEST_MODE`, range-definition ingest subset, unused helpers, Summary/limit evaluation (frontend-only, no backend tests), Linux clipboard, live Postgres, TDMS end-to-end ingest.
