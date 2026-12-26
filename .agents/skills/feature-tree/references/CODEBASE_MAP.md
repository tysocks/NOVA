# NOVA codebase map

**Last verification date:** 2026-12-24  
**Last verified Git commit:** `01a98be5729d3446ac8c08de0d5842415500ec2e`

Skip generated files, virtualenvs, PyInstaller `build/`/`dist/`, and runtime user-data.

## Annotated tree

```
NOVA/
  README.md                      User workflows
  AGENTS.md                      Agent entry; points at this skill
  docs/data-file-formats.md      File, catalog, and Postgres format notes
  examples/                      Sample CSV / Parquet / Arrow + generator
  assets/NOVA_ICON.png           App icon
  packaging/                     Windows PyInstaller + install scripts
  backend/
    desktop_app.py               Qt shell, port scan, backend process
    requirements.txt             Runtime Python deps (pytest not listed)
    .env.example                 Postgres-oriented env sample
    app/
      main.py                    FastAPI routes and lifespan
      models.py                  Pydantic request/response models
      config.py                  NOVA_* settings
      paths.py                   Per-user data paths
      db.py                      psycopg2 connection helper
      cli.py                     Headless ingest-rule / export-series
      engine/                    Ingest, catalog, query, calc, ranges
      services/                  Libraries, file helpers, dialogs
      static/index.html          Entire UI (CSS + ~30k lines)
      static/js/nova-v3.js       v3 series client
    tests/                       pytest suite
  .agents/skills/feature-tree/   Architecture map (this skill)
  .agents/skills/ui-design/      Visual and interaction conventions
```

## Purpose of major directories

| Path | Purpose |
| --- | --- |
| `backend/app/engine/` | Analytical core: ingest to Parquet, DuckDB catalog, v3 query, calc, ranges |
| `backend/app/services/` | JSON libraries, pandas file helpers, native dialogs, legacy Postgres lists |
| `backend/app/static/` | Browser UI |
| `backend/tests/` | Backend tests; UI is not covered by a JS test runner |
| `examples/` | Fixtures used by schema tests |
| `packaging/` | Windows ship path |
| `docs/` | Format documentation (verify against code) |

## Entry points

| Entry | How |
| --- | --- |
| Desktop | `python backend/desktop_app.py` from repo root |
| Backend only | `cd backend && python -m uvicorn app.main:app --host 127.0.0.1 --port 8000` |
| CLI | `cd backend && python -m app.cli …` |
| Frozen | `NOVA.exe`, or `NOVA.exe --nova-backend` |

## Architectural layers

```
Qt WebEngine / browser
        │  HTTP 127.0.0.1
        ▼
backend/app/main.py          routes, static files
        │
        ├── engine/          ingest, query, catalog, calc, ranges
        ├── services/        libraries, probe helpers, dialogs
        └── models.py        request/response shapes
                │
                ▼
     user-data JSON + DuckDB + Parquet
     optional PostgreSQL
```

The UI is not a component framework. Almost all behavior lives in `backend/app/static/index.html`. `backend/app/static/js/nova-v3.js` only wraps `POST /api/v3/series/query` and a small `SeriesCache`.

## Module boundaries

- **Shell:** `backend/desktop_app.py` owns process lifetime and the window.
- **HTTP:** `backend/app/main.py` is the only route module.
- **Engine:** query/ingest must go through engine modules, not ad-hoc SQL in the UI.
- **Services:** libraries and OS integration.
- **UI:** talks HTTP only. No WebSocket or `postMessage` bridge.

## Shared utilities

- `backend/app/paths.py` — data root
- `backend/app/services/user_settings.py` — library locations
- `backend/app/engine/session_store.py` — artifact IDs and session dirs
- `backend/app/engine/query_planner.py` — point caps and fetch strategy
- `getJson` / `postJson` in `index.html`

## Configuration

`backend/app/config.py` loads optional local `backend/.env` (see `backend/.env.example`) with prefix `NOVA_`. Extra env: `NOVA_USER_DATA_DIR`, `NOVA_LEGACY_ROW_ENGINE`, `NOVA_USE_ENGINE`, folder-picker child vars.

`settings.default_ingest_mode` / `NOVA_DEFAULT_INGEST_MODE` exists and is not read by `run_ingest`. Treat as unused config unless a later commit wires it.

## Tests

From `backend/` with pytest installed (not in `requirements.txt`):

```bash
python -m pytest tests/
```

`backend/tests/conftest.py` isolates `NOVA_USER_DATA_DIR`. No CI workflow is in the repo.

## Build and deployment

Windows only in-tree: `packaging/build_windows.ps1`, `packaging/nova.spec`, `packaging/Install-NOVA.ps1`. Runtime data stays in the user folder after install.

## Naming conventions

- HTTP: `/api/v3/...` current analytical API; `/api/catalog/...` DuckDB; `/api/*-library` JSON stores
- Feature IDs: `FT-...` in this skill
- View type ids: `time`, `strips`, `grid`, `parametric`, `spectral`, `cursor`, `summary`, `legend`
- Artifact id: first 16 hex chars of SHA-256(`source_type:resolved_path`)

## Architectural patterns

- Local monolith: one process serves UI and API
- Columnar lake: one Parquet file per channel (`timestamp_utc`, `x_ms`, `y`)
- Catalog index: DuckDB tables point at Parquet URIs
- Temporary vs permanent durability
- Sync FastAPI handlers; no background worker queue
- UI state in `localStorage` plus server JSON for libraries and sources workspace

## Logical feature tree → physical source

| Feature domain | Primary source |
| --- | --- |
| `FT-SHELL-*` | `backend/desktop_app.py`, `backend/app/main.py`, `backend/app/paths.py` |
| `FT-SRC-*`, `FT-CH-*`, `FT-MASK`, `FT-OBJ`, `FT-PLOT-*`, `FT-PAGE`, `FT-PREF` | `backend/app/static/index.html` plus APIs they call |
| `FT-INGEST-*` | `backend/app/engine/file_index.py`, `polars_tabular.py`, `file_probe.py`, `file_schema.py` |
| `FT-CAT-*` | `catalog_store.py`, `database_library.py`, `postgres_source.py` |
| `FT-RNG-*` | `range_store.py`, `catalog_store.py`, `range_detect.py` |
| `FT-LIB-*` | `backend/app/services/config_library.py`, `backend/app/services/unit_library.py`, `backend/app/services/user_settings.py` |
| `FT-CLI` | `backend/app/cli.py` |
| `FT-PKG` | `packaging/` |

## Important files

| File | Responsibility |
| --- | --- |
| `backend/app/main.py` | All HTTP routes |
| `backend/app/static/index.html` | UI, client state, Plotly |
| `backend/app/engine/file_index.py` | `run_ingest` |
| `backend/app/engine/series_query.py` | `execute_series_query` |
| `backend/app/engine/catalog_store.py` | DuckDB schema and CRUD |
| `backend/desktop_app.py` | Desktop lifecycle |
