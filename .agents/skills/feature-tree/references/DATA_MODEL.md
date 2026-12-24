# NOVA data model

**Last verification date:** 2026-12-24  
**Last verified Git commit:** `01a98be5729d3446ac8c08de0d5842415500ec2e`

Distinguish:

- **Persistent:** DuckDB catalogs, Parquet lakes, JSON libraries, user settings, sources workspace, appearance
- **Session / process:** `.nova_sessions/{artifact_id}/` (cleared on backend start), in-memory UI state
- **Frontend representations:** `state`, `plots`, `pages`, row objects after `seriesToRows`

## DuckDB catalog

Created by `ensure_catalog_schema()` in `backend/app/engine/catalog_store.py`. No separate migration files. Legacy columns added with `PRAGMA table_info` + `ALTER TABLE`. No declared `FOREIGN KEY`s. No secondary indexes beyond PK/UNIQUE.

Local catalog file: `{user data}/.nova_catalog.duckdb`  
Project catalogs: profile `catalog_path`

### Tables

**tests** — PK `test_id`. Also `run_code`, `start_time`, `end_time`, `duration_s`, `t0_utc`, `source_type`, `source_uri`, `artifact_id`, `status`, `durability`, `created_at`, `updated_at`.

**test_parameters** — PK (`test_id`, `key`); `value_text`, `value_num`. Logical child of `tests` (not enforced).

**channels** — PK `channel_id`. UNIQUE (`test_id`, `channel_name`). `parquet_uri` required. Also `display_name`, `unit`, `sample_rate_hz`, `point_count`.

**ranges** — PK `range_id`. `test_id`, `name`, `start_time`, `end_time`, `source`. Optional `label`, `status`, `start_ms`, `end_ms`, `color`, `tags`, `parent_range_id`, `rule_id`, `notes`.

**range_parameters** — PK (`range_id`, `key`).

**range_rules** — PK `rule_id`. `kind`, `channel_name`, `config` (JSON text). Distinct from the JSON range-definition library.

**results** — PK `result_id`. UNIQUE (`test_id`, `range_id`, `analysis_name`, `key`).

```mermaid
erDiagram
  tests ||--o{ test_parameters : "test_id"
  tests ||--o{ channels : "test_id"
  tests ||--o{ ranges : "test_id"
  ranges ||--o{ range_parameters : "range_id"
  tests ||--o{ results : "test_id"
  ranges ||--o{ results : "range_id"
  range_rules ||--o{ ranges : "rule_id"
```

Relationships above are application-level. The schema does not declare foreign keys.

## Parquet samples

Written by `backend/app/engine/file_index.py` and `backend/app/engine/polars_tabular.py`:

| Column | Role |
| --- | --- |
| `timestamp_utc` | absolute UTC |
| `x_ms` | epoch milliseconds |
| `y` | value; optional field metadata `unit` |

Queries in `backend/app/engine/duckdb_source.py` read `x_ms` and `y`. `docs/data-file-formats.md` saying samples are only `x_ms`,`y` is incomplete: on-disk files also store `timestamp_utc`.

| Durability | Parquet dir | Catalog |
| --- | --- | --- |
| temporary | `{user data}/.nova_sessions/{artifact_id}/data/` | local `.nova_catalog.duckdb` |
| permanent | `{parquet_root}/{run_code}/data/` + `meta.json` | project `.duckdb` |

Relative numeric time is anchored so the first sample equals ingest wall-clock UTC (`t0_utc`).

## Session artifacts

`backend/app/engine/session_store.py`:

- `manifest.json` — ingest status, channels, time bounds
- `data/*.parquet`
- `ranges.json` — temporary ranges (`backend/app/engine/range_store.py`)

`durable_ranges_path()` would name `{stem}.nova_ranges.json` beside the source file. Nothing writes that sidecar. `restore_ranges_from_durable_sidecar` returns `False`.

## JSON libraries and settings

| Store | Default path | Shape |
| --- | --- | --- |
| Database profiles | `{user data}/.nova_database_library.json` | `{ databases, active_catalog_id }` |
| Configurations | `{user data}/libraries/.nova_config_library.json` | `{ configs: [...] }` |
| Units | `{user data}/libraries/.nova_unit_library.json` | `{ categories: [...] }` |
| Range definitions | `{user data}/libraries/.nova_range_definition_library.json` | `{ definitions: [...] }` |
| Ingestion rules | `{user data}/libraries/.nova_ingestion_library.json` | `{ rules: [...] }` |
| Limits | `{user data}/libraries/.nova_limit_library.json` | `{ limits: [...] }` |
| User settings | `{user data}/.nova_user_settings.json` | `{ libraries: { kind → path } }` |
| Sources workspace | `{user data}/.nova_sources_workspace.json` | sources list |
| Appearance | `{user data}/.nova_appearance.json` | theme fields |

Paths are overridable in Preferences → Directory. Hidden local catalog id is `local` and is not stored as a user profile.

Postgres profile passwords are plaintext in the database library file.

## Domain models and DTOs

Pydantic models live in `backend/app/models.py`. Important ones:

- `SeriesQueryRequest` — `sources[]` discriminated as `catalog` \| `file` \| `postgres`, plus mode, resolution, calculated channels
- `FileIngestRequest` / `FileIngestResponse`
- `FileProbeRequest` / `FileProbeResponse`
- `FilePreviewRequest` / `FilePreviewResponse`
- `RangeItem`, `RangeCreateRequest`, `RangeRuleItem`
- `CalculatedChannelSpec` — `kind` `rolling` \| `formula`
- `TimeSeriesPoint` — legacy row shape
- `HealthResponse`

Validation is Pydantic on HTTP bodies plus library cleaners (`clean_*` functions). Ingest also runs `validate_file_schema`.

## Serialization

- HTTP JSON for most routes
- Series query: Arrow IPC (`format=arrow`, default), columnar JSON (`format=series`, used by the UI), or row JSON (`format=json`)
- Export: CSV or Parquet long format (`time_utc`, `source`, `channel`, `value`, `unit`)
- UI project files: `.nova` JSON

## PostgreSQL (optional)

Expected logical schema (from code/docs; live DB `UNVERIFIED` here):

- `sensor_readings(test_run_id, channel_id, time, value)`
- `channels(id, channel_name, …)`
- test table default `test_runs` with `id`, `run_code`, `start_time`

Discovery: public tables that contain `id`, `run_code`, `start_time`.

## Frontend representations

After `NovaV3.querySeries`, each sample becomes a row `{ test_run_id, test_run_code, channel_name, unit, x_ms, value, time, __ts, __dbId }`. Plotly traces are built from those rows. `seriesToPlotArrays` exists in `nova-v3.js` and is unused by `index.html`.

`localStorage`: `nova.uiState.v7`, `nova.plots.v1`, `nova.appearance.notion-v1`, `nova.preferences.notion-v2`, `nova.toolbarBodyWidth.v1`.

## Integrity and lifecycle

- Temporary sessions and local catalog deleted in FastAPI lifespan
- Permanent catalogs survive restarts
- Re-ingest of the same path reuses `artifact_id` within a process if the manifest is `ready` and options are unchanged
- Catalog test delete: `DELETE /api/catalog/tests/{test_id}`
- No multi-user locking story for shared catalog files (`UNVERIFIED` on network drives)
