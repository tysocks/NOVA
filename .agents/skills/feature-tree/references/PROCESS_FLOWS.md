# NOVA process flows

**Last verification date:** 2026-12-24  
**Last verified Git commit:** `01a98be5729d3446ac8c08de0d5842415500ec2e`

Each process lists ID, features, trigger, and the UI → logic → persistence → UI path.

## PF-INIT-DESKTOP

- **Features:** `FT-SHELL-DESKTOP`
- **Trigger:** user starts `desktop_app.py` or `NOVA.exe`
- **Preconditions:** Python deps or frozen bundle
- **Sequence:** splash → stop stale NOVA backends on 8000–8010 → start uvicorn → poll `GET /health` up to 180s → load WebEngine URL
- **Outputs:** window showing the SPA
- **Failure:** message box; backend log `{user data}/nova_backend.log`
- **Recovery:** quit and relaunch; do not leave a stray uvicorn on 8000

```mermaid
sequenceDiagram
  participant User
  participant Desktop as desktop_app.py
  participant API as FastAPI
  User->>Desktop: launch
  Desktop->>API: start uvicorn
  Desktop->>API: GET /health
  API-->>Desktop: ok NOVA
  Desktop->>API: GET /
  API-->>Desktop: index.html
```

## PF-INIT-HTTP

- **Features:** `FT-SHELL-HTTP`, `FT-SHELL-PATHS`
- **Trigger:** uvicorn start
- **Sequence:** `migrate_legacy_runtime_files` → `clear_temporary_sessions` → `clear_local_catalog_db` → `apply_active_catalog_from_library`. Failures are swallowed.
- **Side effects:** temporary ingest cache from the previous process is gone

## PF-INIT-UI

- **Features:** `FT-PREF`, `FT-SRC-WORKSPACE`, `FT-PAGE`
- **Trigger:** `initialize` in `index.html`
- **Sequence:** load localStorage → fetch libraries and sources workspace → render rail/lists → `setStatus("Ready.")`
- **Rendered empty state:** Sources open, View 1 blank, toast Ready

## PF-ADD-FOLDER

- **Features:** `FT-SRC-FOLDER`, `FT-INGEST-TEMP`
- **Trigger:** Sources `+`
- **Sequence:** `showAddSourceMenu` → `startFolderSourcePicker` → `POST /api/desktop/pick-folder` → `GET /api/file/scan-folder` → add folder source
- **Failure:** browser mode or cancel → toast “No folder selected.”
- **Note:** despite the function name, no add-menu is shown

## PF-OPEN-FILE

- **Features:** `FT-SRC-FILE`, `FT-INGEST-PROBE`, `FT-INGEST-PREVIEW`
- **Trigger:** add/configure a file source
- **Sequence:** `POST /api/v3/file/probe`; CSV may `POST /api/v3/file/preview`; ingest deferred until plot or explicit ingest
- **Outputs:** source row with probe flags

## PF-TEMP-INGEST

- **Features:** `FT-INGEST-TEMP`
- **Trigger:** plot, refresh, or first channel load for a file
- **Preconditions:** readable supported file; schema valid
- **Sequence:** `POST /api/v3/ingest/file` → `run_ingest` temporary → session Parquet + local catalog → `GET .../channels`
- **Side effects:** relative time anchored to ingest UTC
- **Failure:** 400 validation; failed manifest
- **Recovery:** fix file/options, refresh (re-ingest)

```mermaid
flowchart TD
  A[File source selected] --> B[POST /api/v3/file/probe]
  B --> C{schema valid?}
  C -->|no| D[Show errors]
  C -->|yes| E[POST /api/v3/ingest/file]
  E --> F[Write session Parquet]
  F --> G[Register local catalog test]
  G --> H[List channels]
```

## PF-PERM-INGEST

- **Features:** `FT-INGEST-PERM`, `FT-INGEST-RULES`, `FT-CLI`
- **Trigger:** ingest window with a rule, or CLI `ingest-rule`
- **Preconditions:** rule `target_catalog_id` of a project catalog
- **Sequence:** `POST /api/v3/ingest/rule` or CLI → `run_ingest` permanent → lake Parquet + `meta.json` → optional range definitions/rules
- **Failure:** missing catalog, schema, empty channel selection

## PF-PLOT

- **Features:** `FT-PLOT-QUERY`, `FT-CH-CALC`, `FT-MASK`, `FT-LIB-UNIT`
- **Trigger:** Plot button or F5
- **Preconditions:** at least one source (rendered error otherwise)
- **Sequence:**
  1. Ensure file sources are ingested
  2. `loadTimeseries` builds per-source v3 bodies
  3. `NovaV3.querySeries` → `POST /api/v3/series/query?format=series`
  4. `execute_series_query` reads Parquet/Postgres, optional server calcs, Arrow, then JSON series
  5. `seriesToRows` → `applyMasks` → unit convert → `plotRows` → Plotly
- **Outputs:** traces on the active view; toast on error
- **Failure:** “Select at least one source…”; calc produced no finite values; query 400

```mermaid
sequenceDiagram
  participant UI as index.html
  participant V3 as nova-v3.js
  participant API as series_query_v3
  participant Eng as execute_series_query
  participant Disk as Parquet/DuckDB
  UI->>V3: querySeries(body)
  V3->>API: POST /api/v3/series/query?format=series
  API->>Eng: execute_series_query
  Eng->>Disk: read channels
  Disk-->>Eng: frames
  Eng-->>API: Arrow IPC
  API-->>V3: series JSON
  V3-->>UI: rows
  UI->>UI: masks, plotRows, Plotly
```

## PF-ZOOM-DETAIL

- **Features:** `FT-PLOT-ZOOM`
- **Trigger:** zoom end on an absolute-time overview that was downsampled, if `zoomDetailRefetch` is on
- **Sequence:** debounce 750 ms → detail query with visible window and `aggregation_mode: "raw"` → redraw
- **Failure:** abort previous fetch; toast on error
- **Limitation:** UI `raw` detail skips the planner cap

## PF-RANGE-CRUD

- **Features:** `FT-RNG-CRUD`
- **Trigger:** Ranges `+`, Define Range on plot, or ensure-source on load
- **Sequence:** `POST /api/ranges/ensure-source` then `POST /api/ranges/query`; create/patch/delete unified routes
- **Persistence:** session `ranges.json` or catalog `ranges`
- **Failure:** child outside parent; delete of `source` range rejected

## PF-EXPORT

- **Features:** `FT-EXP-SERIES`, `FT-EXP-IMAGE`
- **Trigger:** File → Export or Ctrl+Shift+E / Ctrl+Shift+C
- **Sequence:** series export posts plotted arrays to `/api/v3/series/export` then save dialog; image export is client-side; clipboard posts PNG to `/api/desktop/clipboard-image`
- **Failure:** clipboard raises off Windows

## PF-PROJECT

- **Features:** `FT-EXP-PROJECT`
- **Trigger:** Save Project / Open Project
- **Sequence:** collect JSON → desktop save or download; open reads file, writes libraries, reloads page

## PF-AUTH

No login. The process is “whoever can reach localhost.” Document as absent, not as a planned feature unless product asks.

## Error handling

- HTTP: `HTTPException` 400/404/410/500 on many routes
- Libraries: soft `ok: false`
- UI: `#statusToast` via `setStatus`
- Almost no application logging except a warning in `file_sources.py` and desktop/uvicorn logs

## Import and export

Import = ingest (`PF-TEMP-INGEST`, `PF-PERM-INGEST`). Export = `PF-EXPORT`. There is no separate import wizard beyond Sources and Ingest.
