# NOVA API and integration registry

**Last verification date:** 2026-12-24  
**Last verified Git commit:** `01a98be5729d3446ac8c08de0d5842415500ec2e`

All HTTP routes are in `backend/app/main.py`. Auth: none. OpenAPI UI: disabled. Postgres-only routes return 410 unless `NOVA_ENABLE_POSTGRES=1`.

Consuming UI is `backend/app/static/index.html` unless noted. `nova-v3.js` calls series query.

## Static and meta

| Route | Handler | Auth | UI | Features |
| --- | --- | --- | --- | --- |
| `GET /` | `nova_app` | none | page load | `FT-SHELL-HTTP` |
| `GET /js/{file_path:path}` | `static_js` | none | `nova-v3.js` | `FT-SHELL-HTTP` |
| `GET /health` | `health` | none | desktop wait | `FT-SHELL-DESKTOP` |
| `GET /api/version` | `api_version` | none | About | `FT-PREF` |

## Libraries and settings

Library POSTs often return HTTP 200 with `{ok:false,error}` instead of 4xx.

| Route | Feature | Notes |
| --- | --- | --- |
| `GET /api/database-library` | `FT-CAT-DUCKDB` | loads profiles |
| `POST /api/database-library` | `FT-CAT-DUCKDB` | save |
| `POST /api/database-library/active` | `FT-CAT-DUCKDB` | not referenced by current UI grep |
| `POST /api/database-library/test` | `FT-CAT-DUCKDB` | DuckDB or Postgres test |
| `GET /api/sources-workspace` | `FT-SRC-WORKSPACE` | |
| `POST /api/sources-workspace` | `FT-SRC-WORKSPACE` | strips `probe_snapshot` |
| `GET /api/config-library` | `FT-LIB-CONFIG` | |
| `POST /api/config-library` | `FT-LIB-CONFIG` | |
| `GET /api/range-definition-library` | `FT-RNG-DEFS` | |
| `POST /api/range-definition-library` | `FT-RNG-DEFS` | |
| `GET /api/ingestion-library` | `FT-INGEST-RULES` | |
| `POST /api/ingestion-library` | `FT-INGEST-RULES` | |
| `GET /api/limit-library` | `FT-LIB-LIMIT` | |
| `POST /api/limit-library` | `FT-LIB-LIMIT` | |
| `GET /api/library-paths` | `FT-SHELL-PATHS` | |
| `POST /api/library-paths` | `FT-SHELL-PATHS` | |
| `GET /api/unit-library` | `FT-LIB-UNIT` | seeds defaults |
| `POST /api/unit-library` | `FT-LIB-UNIT` | |
| `GET /api/appearance` | `FT-PREF` | |
| `POST /api/appearance` | `FT-PREF` | |

## PostgreSQL discovery (gated)

| Route | Feature | Notes |
| --- | --- | --- |
| `GET /api/databases` | `FT-CAT-POSTGRES` | connection query params |
| `GET /api/test-tables` | `FT-CAT-POSTGRES` | |

## Tests and channels

| Route | Feature | Notes |
| --- | --- | --- |
| `GET /api/tests` | `FT-SRC-CATALOG` / `FT-CAT-POSTGRES` | catalog unless Postgres params present |
| `GET /api/channels` | `FT-CH-PICK` | |
| `GET /api/available-channels` | `FT-CH-PICK` | catalog path may ignore multi-catalog override (`UNVERIFIED`) |
| `GET /api/metadata` | `FT-PLOT-QUERY` | |

## Catalog CRUD

Optional `catalog_id` via `_with_catalog`.

| Route | Feature |
| --- | --- |
| `GET /api/catalog/tests` | `FT-CAT-DUCKDB` |
| `GET /api/catalog/tests/{test_id}/channels` | `FT-SRC-CATALOG` |
| `GET /api/catalog/tests/{test_id}/parameters` | `FT-CAT-DUCKDB` (UI grep: unused) |
| `PATCH /api/catalog/tests/{test_id}` | `FT-CAT-DUCKDB` (UI grep: unused) |
| `DELETE /api/catalog/tests/{test_id}` | `FT-CAT-DUCKDB` |
| `GET /api/catalog/ranges` | `FT-RNG-CRUD` (UI uses unified `/api/ranges*`) |
| `POST /api/catalog/ranges` | `FT-RNG-CRUD` |
| `GET /api/catalog/range-rules` | `FT-RNG-RULES` |
| `POST /api/catalog/range-rules` | `FT-RNG-RULES` |
| `POST /api/catalog/range-rules/apply` | `FT-RNG-RULES` |
| `GET /api/catalog/results` | `FT-CAT-DUCKDB` (UI grep: unused) |
| `POST /api/catalog/results` | `FT-CAT-DUCKDB` (UI grep: unused) |

## Unified ranges

| Route | Body | Feature |
| --- | --- | --- |
| `POST /api/ranges/query` | `RangeListRequest` | `FT-RNG-CRUD` |
| `POST /api/ranges/ensure-source` | `RangeSourceRef` | `FT-RNG-CRUD` |
| `POST /api/ranges` | `RangeCreateRequest` | `FT-RNG-CRUD` |
| `PATCH /api/ranges/{range_id}` | `RangeUpdateRequest` | `FT-RNG-CRUD` |
| `DELETE /api/ranges/{range_id}` | `RangeDeleteRequest` | `FT-RNG-CRUD` |

## Series

| Route | Feature | Notes |
| --- | --- | --- |
| `GET /api/timeseries` | `FT-CAT-POSTGRES` | `DEPRECATED`; Postgres required |
| `GET /api/v2/timeseries` | `FT-CAT-POSTGRES` | `DEPRECATED`; Postgres required |
| `POST /api/v3/series/query` | `FT-PLOT-QUERY` | `SeriesQueryRequest`; `format=arrow\|series\|json` |
| `POST /api/v3/series/export` | `FT-EXP-SERIES` | `SeriesExportRequest` |

v3 query errors: 400 on `ValueError`. Arrow responses set `X-NOVA-Series-Meta`.

## File probe, preview, ingest

| Route | Model | Feature |
| --- | --- | --- |
| `POST /api/v3/file/probe` | `FileProbeRequest` | `FT-INGEST-PROBE` |
| `POST /api/v3/file/preview` | `FilePreviewRequest` | `FT-INGEST-PREVIEW` |
| `POST /api/v3/ingest/file` | `FileIngestRequest` | `FT-INGEST-TEMP` / `FT-INGEST-PERM` |
| `POST /api/v3/ingest/rule` | `IngestWithRuleRequest` | `FT-INGEST-RULES` |
| `GET /api/v3/ingest/by-path` | query path | `FT-INGEST-TEMP` |
| `GET /api/v3/ingest/{artifact_id}/status` | | `FT-INGEST-TEMP` |
| `GET /api/v3/ingest/{artifact_id}/tests` | | `FT-INGEST-TEMP` |
| `GET /api/v3/ingest/{artifact_id}/channels` | | `FT-INGEST-TEMP` |

## Direct file helpers

| Route | Feature | Notes |
| --- | --- | --- |
| `GET /api/file/tests` | `FT-SRC-FILE` | |
| `GET /api/file/channels` | `FT-SRC-FILE` | |
| `GET /api/file/timeseries` | `FT-SRC-FILE` | `DEPRECATED` headers |
| `GET /api/file/scan-folder` | `FT-SRC-FOLDER` | 400 if not a directory |

## Desktop IPC

| Route | Feature | Notes |
| --- | --- | --- |
| `POST /api/desktop/pick-folder` | `FT-SRC-FOLDER` | subprocess picker |
| `POST /api/desktop/pick-files` | `FT-INGEST-RULES` | tkinter in request thread |
| `POST /api/desktop/save-file` | `FT-EXP-SERIES` | tkinter save |
| `POST /api/desktop/clipboard-image` | `FT-EXP-IMAGE` | Windows only in service |

## CLI (not HTTP)

| Command | Feature |
| --- | --- |
| `python -m app.cli ingest-rule` | `FT-CLI` |
| `python -m app.cli export-series` | `FT-CLI` |

## Validator route list

Exact `METHOD path` strings as registered in `backend/app/main.py`:

`GET /`
`GET /js/{file_path:path}`
`GET /health`
`GET /api/version`
`GET /api/database-library`
`POST /api/database-library`
`POST /api/database-library/active`
`POST /api/database-library/test`
`GET /api/sources-workspace`
`POST /api/sources-workspace`
`GET /api/config-library`
`POST /api/config-library`
`GET /api/range-definition-library`
`POST /api/range-definition-library`
`GET /api/ingestion-library`
`POST /api/ingestion-library`
`GET /api/limit-library`
`POST /api/limit-library`
`GET /api/library-paths`
`POST /api/library-paths`
`GET /api/databases`
`GET /api/tests`
`GET /api/test-tables`
`GET /api/channels`
`GET /api/catalog/tests`
`GET /api/catalog/tests/{test_id}/channels`
`GET /api/catalog/tests/{test_id}/parameters`
`PATCH /api/catalog/tests/{test_id}`
`DELETE /api/catalog/tests/{test_id}`
`GET /api/catalog/ranges`
`POST /api/catalog/ranges`
`POST /api/ranges/query`
`POST /api/ranges/ensure-source`
`POST /api/ranges`
`PATCH /api/ranges/{range_id}`
`DELETE /api/ranges/{range_id}`
`GET /api/catalog/range-rules`
`POST /api/catalog/range-rules`
`POST /api/catalog/range-rules/apply`
`GET /api/catalog/results`
`POST /api/catalog/results`
`GET /api/available-channels`
`GET /api/timeseries`
`GET /api/v2/timeseries`
`POST /api/v3/series/query`
`POST /api/v3/series/export`
`POST /api/v3/file/probe`
`POST /api/v3/file/preview`
`POST /api/v3/ingest/file`
`POST /api/v3/ingest/rule`
`GET /api/v3/ingest/by-path`
`GET /api/v3/ingest/{artifact_id}/status`
`GET /api/v3/ingest/{artifact_id}/tests`
`GET /api/v3/ingest/{artifact_id}/channels`
`GET /api/metadata`
`GET /api/file/tests`
`GET /api/file/channels`
`GET /api/file/timeseries`
`POST /api/desktop/pick-folder`
`POST /api/desktop/pick-files`
`POST /api/desktop/save-file`
`POST /api/desktop/clipboard-image`
`GET /api/file/scan-folder`
`GET /api/unit-library`
`POST /api/unit-library`
`GET /api/appearance`
`POST /api/appearance`

## Other boundaries

- Desktop ↔ backend: localhost HTTP; frozen exe flags `--nova-backend`, `--nova-pick-folder`
- Folder picker child: env `NOVA_FOLDER_PICKER_OUT`
- No event bus, no WebSocket
- External: Plotly CDN, Google Fonts, optional PostgreSQL, local filesystem
