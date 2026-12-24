# NOVA dependency map

**Last verification date:** 2026-12-24  
**Last verified Git commit:** `01a98be5729d3446ac8c08de0d5842415500ec2e`

Use this for change-impact analysis. Feature IDs are in `FEATURE_TREE.md`.

## System diagram

```mermaid
flowchart LR
  UI[index.html + nova-v3.js]
  API[main.py]
  ENG[engine]
  SVC[services]
  FS[user-data files]
  PG[(PostgreSQL optional)]
  CDN[Plotly / fonts CDN]
  UI --> API
  UI --> CDN
  API --> ENG
  API --> SVC
  ENG --> FS
  SVC --> FS
  ENG --> PG
```

## Domain dependencies

| Domain | Depends on | Depended on by |
| --- | --- | --- |
| `FT-SHELL-HTTP` | paths, engine, services | every UI feature |
| `FT-INGEST-*` | file_sources, catalog, session store | sources, plot, CLI |
| `FT-PLOT-QUERY` | ingest artifacts, catalog, calc, units | all plot views, spectral, summary |
| `FT-CH-CALC` | query results | plot, ingest materialize |
| `FT-RNG-*` | ingest/catalog tests | masks, stitch, overlays |
| `FT-LIB-UNIT` | user settings paths | plot draw, Summary |
| `FT-LIB-LIMIT` | user settings paths | Summary |
| `FT-CAT-POSTGRES` | env flag, `db.py` | optional sources |
| `FT-SHELL-DESKTOP` | HTTP health | native dialogs |

## High-coupling areas

1. **`backend/app/static/index.html`** — UI, state, Plotly, managers. Any UI change lands here. Single point of failure for the product surface.
2. **`backend/app/main.py`** — every HTTP route. Route changes affect UI, CLI is separate.
3. **`run_ingest` / `execute_series_query`** — shared by UI and most tests.
4. **`catalog_store.connect_catalog`** — open/close per call; ingest and query share catalog files.
5. **CDN Plotly** — UI cannot plot if the CDN is blocked.

## Circular dependencies

No Python package cycle was required for this map. `main.py` imports engine and services; engine imports models and some services (`file_sources`, `timeseries`). UI depends on HTTP only.

`UNVERIFIED`: exhaustive import-graph cycle check was not run with a tool.

## Boundary notes

- UI applies masks and unit conversion after the query. Changing query payloads without updating row builders breaks plot.
- CSV probe (pandas) vs ingest/preview (Polars) is a dual-reader boundary.
- Catalog `/api/catalog/ranges` vs unified `/api/ranges*` — UI uses unified routes.
- Legacy timeseries GETs remain registered and deprecated.

## Critical dependencies / SPOFs

| Item | Why it matters |
| --- | --- |
| Local FastAPI process | UI has no offline data path |
| User-data directory writable | libraries, sessions, catalogs |
| DuckDB + Parquet files | plot data |
| `nova-v3.js` load | plot blocked if missing |
| Plotly CDN | plot blocked if missing |
| Native dialogs | folder/file/save UX |

## Third-party packages

From `backend/requirements.txt`: FastAPI, uvicorn, python-multipart, pydantic-settings, PySide6, pandas, polars, nptdms, h5py, pyarrow, duckdb, numpy, psycopg2-binary.

Dev/test extras used in this review: pytest, httpx. Not declared in `requirements.txt`.

## Change-impact cheatsheet

| If you change… | Also review… |
| --- | --- |
| `SeriesQueryRequest` | `nova-v3.js`, `loadTimeseries`, `series_query.py`, tests |
| Parquet columns | ingest writers, `duckdb_source`, range_detect, export |
| Catalog schema | `ensure_catalog_schema`, catalog APIs, ingest register |
| Library JSON shape | cleaner functions, UI managers, project save |
| Rail or view types | `index.html` only, plus `UI_ARCHITECTURE.md` |
| `paths.py` | every library and session path, tests conftest |
