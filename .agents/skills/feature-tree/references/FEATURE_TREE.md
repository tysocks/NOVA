# NOVA feature tree

Hierarchical decomposition by functional capability. Feature IDs stay stable if files or symbols move.

**Last verification date:** 2026-12-24  
**Last verified Git commit:** `01a98be5729d3446ac8c08de0d5842415500ec2e`

Status values: `IMPLEMENTED`, `PARTIAL`, `SCAFFOLDED`, `PLANNED`, `DEPRECATED`, `BROKEN`, `UNVERIFIED`.

Shared across branches: local FastAPI on `127.0.0.1`, user-data paths in `backend/app/paths.py`, JSON libraries, DuckDB catalog + per-channel Parquet, v3 series query, and the single-page UI in `backend/app/static/index.html`.

```
NOVA
├── FT-SHELL
│   ├── FT-SHELL-DESKTOP
│   ├── FT-SHELL-HTTP
│   └── FT-SHELL-PATHS
├── FT-SRC
│   ├── FT-SRC-FOLDER
│   ├── FT-SRC-FILE
│   ├── FT-SRC-CATALOG
│   └── FT-SRC-WORKSPACE
├── FT-INGEST
│   ├── FT-INGEST-PROBE
│   ├── FT-INGEST-PREVIEW
│   ├── FT-INGEST-TEMP
│   ├── FT-INGEST-PERM
│   └── FT-INGEST-RULES
├── FT-CAT
│   ├── FT-CAT-DUCKDB
│   └── FT-CAT-POSTGRES
├── FT-CH
│   ├── FT-CH-PICK
│   ├── FT-CH-ALIAS
│   └── FT-CH-CALC
├── FT-MASK
├── FT-RNG
│   ├── FT-RNG-CRUD
│   ├── FT-RNG-RULES
│   ├── FT-RNG-DEFS
│   └── FT-RNG-STITCH
├── FT-OBJ
├── FT-PLOT
│   ├── FT-PLOT-QUERY
│   ├── FT-PLOT-ZOOM
│   ├── FT-PLOT-TIME
│   ├── FT-PLOT-STRIPS
│   ├── FT-PLOT-GRID
│   ├── FT-PLOT-PARAM
│   ├── FT-PLOT-SPECTRAL
│   ├── FT-PLOT-CURSOR
│   ├── FT-PLOT-SUMMARY
│   └── FT-PLOT-LEGEND
├── FT-PAGE
├── FT-LIB
│   ├── FT-LIB-CONFIG
│   ├── FT-LIB-UNIT
│   ├── FT-LIB-LIMIT
│   └── FT-LIB-PATHS
├── FT-EXP
│   ├── FT-EXP-SERIES
│   ├── FT-EXP-IMAGE
│   └── FT-EXP-PROJECT
├── FT-PREF
├── FT-CLI
└── FT-PKG
```

---

### FT-SHELL

Application shell: desktop window or browser tab, local HTTP API, user-data layout. Parent: none. Status: `IMPLEMENTED`.

### FT-SHELL-DESKTOP

- **Name:** Desktop window and backend lifecycle
- **Description:** PySide6 window with splash, starts uvicorn on the first free port in 8000–8010, loads `http://127.0.0.1:{port}/`, stops the backend on close. Frozen builds use `--nova-backend` and `--nova-pick-folder`.
- **Parent:** `FT-SHELL`
- **Status:** `IMPLEMENTED` (port/health tests exist; full Qt UI is `UNVERIFIED` in this review)
- **Source:** `backend/desktop_app.py`
- **Objects:** `main`, `start_backend_process`, `wait_for_nova_health`
- **UI:** native window hosting the web UI
- **API:** `GET /health`
- **DB:** none
- **Dependencies:** `FT-SHELL-HTTP`, `FT-SHELL-PATHS`
- **Processes:** `PF-INIT-DESKTOP`
- **Permissions:** local process; no login
- **Tests:** `backend/tests/test_desktop_app_ports.py`
- **Limitations:** native pickers require the desktop app

### FT-SHELL-HTTP

- **Name:** FastAPI application
- **Description:** Serves `index.html` and `/js/*`, JSON APIs, no OpenAPI UI, no auth, no CORS middleware. Lifespan migrates legacy files, clears temporary sessions and the local catalog, applies the active catalog.
- **Parent:** `FT-SHELL`
- **Status:** `IMPLEMENTED`
- **Source:** `backend/app/main.py`, `backend/app/models.py`
- **Objects:** `app`, `_app_lifespan`, `_with_catalog`
- **UI:** entire SPA
- **API:** all routes in `API_REGISTRY.md`
- **DB:** catalog override per request
- **Dependencies:** engine and services packages
- **Processes:** `PF-INIT-HTTP`
- **Permissions:** none; localhost trust model
- **Tests:** many `TestClient` tests under `backend/tests/`
- **Limitations:** library POST handlers often return HTTP 200 with `ok: false`

### FT-SHELL-PATHS

- **Name:** Per-user data root
- **Description:** Settings, libraries, sessions, local catalog, Parquet fallback, and desktop profile live under `NOVA_USER_DATA_DIR` or the OS user-data folder, not next to the app.
- **Parent:** `FT-SHELL`
- **Status:** `IMPLEMENTED`
- **Source:** `backend/app/paths.py`, `backend/app/services/user_settings.py`, `backend/app/config.py`
- **Objects:** `nova_user_data_dir`, `library_path`, `Settings`
- **UI:** Preferences → Directory
- **API:** `GET /api/library-paths`, `POST /api/library-paths`
- **DB:** `.nova_catalog.duckdb` under user data
- **Dependencies:** all libraries and ingest
- **Processes:** `PF-INIT-HTTP`
- **Permissions:** writable user folder
- **Tests:** `backend/tests/test_library_paths.py`, `backend/tests/conftest.py`
- **Limitations:** `docs/data-file-formats.md` still lists some library files at the user-data root; code defaults most libraries to `{user data}/libraries/`

### FT-SRC

Sources panel: folders, files, catalog tests, optional Postgres tests.

### FT-SRC-FOLDER

- **Name:** Folder sources
- **Description:** Sources `+` (`#addSourceBtn`) calls `showAddSourceMenu`, which immediately runs `startFolderSourcePicker` (no add-menu). Native folder picker, then `GET /api/file/scan-folder`. Folder trees expand in the Sources list.
- **Parent:** `FT-SRC`
- **Status:** `IMPLEMENTED`
- **Source:** `backend/app/static/index.html`, `backend/app/services/native_dialogs.py`, `backend/app/main.py`
- **Objects:** `showAddSourceMenu`, `pick_folder`, `scan_folder_files`
- **UI:** Sources toolbar
- **API:** `POST /api/desktop/pick-folder`, `GET /api/file/scan-folder`
- **DB:** none until ingest
- **Dependencies:** `FT-SHELL-DESKTOP`, `FT-INGEST-TEMP`
- **Processes:** `PF-ADD-FOLDER`
- **Permissions:** local filesystem
- **Tests:** scan/ingest tests; pick-folder API has no dedicated test
- **Limitations:** browser-only mode cannot open a native folder picker (rendered toast: “No folder selected.”)

### FT-SRC-FILE

- **Name:** File sources
- **Description:** CSV, TDMS, HDF5, Parquet, Arrow/Feather. Probe, optional CSV configure (time index, units in header/row), temporary ingest on plot/refresh.
- **Parent:** `FT-SRC`
- **Status:** `IMPLEMENTED`
- **Source:** `backend/app/services/file_sources.py`, `backend/app/engine/file_probe.py`, `backend/app/engine/file_schema.py`
- **Objects:** `detect_source_type`, `probe_file_with_validation`, `validate_file_schema`
- **UI:** Sources list, configure/edit source windows, CSV preview pane
- **API:** `POST /api/v3/file/probe`, `POST /api/v3/file/preview`, `GET /api/file/channels`
- **DB:** local catalog after ingest
- **Dependencies:** `FT-INGEST-*`
- **Processes:** `PF-OPEN-FILE`
- **Permissions:** local paths
- **Tests:** `test_file_probe.py`, `test_file_schema.py`, `test_file_sources.py`
- **Limitations:** TDMS has no shared time-index dropdown

### FT-SRC-CATALOG

- **Name:** Catalog test sources
- **Description:** Project DuckDB profiles appear in Sources. Expanding a catalog lists tests. Hidden local catalog is not listed (`isHiddenLocalCatalogProfile`).
- **Parent:** `FT-SRC`
- **Status:** `IMPLEMENTED`
- **Source:** `backend/app/static/index.html`, `backend/app/services/database_library.py`
- **Objects:** `addCatalogTestSource`, `resolve_duckdb_profile`
- **UI:** Sources tree
- **API:** `GET /api/catalog/tests`, `GET /api/catalog/tests/{test_id}/channels`
- **DB:** project `.duckdb`
- **Dependencies:** `FT-CAT-DUCKDB`
- **Processes:** `PF-ADD-CATALOG-TEST`
- **Permissions:** local catalog files
- **Tests:** `test_catalog_api.py`, `test_database_library.py`
- **Limitations:** none confirmed beyond local-file trust

### FT-SRC-WORKSPACE

- **Name:** Durable sources workspace
- **Description:** File/folder sources persist in `.nova_sources_workspace.json`. Probe snapshots are stripped on save.
- **Parent:** `FT-SRC`
- **Status:** `IMPLEMENTED`
- **Source:** `backend/app/main.py`, `backend/app/paths.py`
- **UI:** Sources list on startup (`loadSourcesWorkspace`)
- **API:** `GET /api/sources-workspace`, `POST /api/sources-workspace`
- **Dependencies:** `FT-SHELL-PATHS`
- **Processes:** `PF-INIT-UI`
- **Tests:** covered indirectly via library-path isolation
- **Limitations:** temporary ingest cache is still wiped on backend start

### FT-INGEST

Turn files into per-channel Parquet and catalog rows.

### FT-INGEST-PROBE

- **Name:** File probe and schema validation
- **Description:** Detects type, time-index candidates, channels, units, and blocking schema errors before ingest.
- **Parent:** `FT-INGEST`
- **Status:** `IMPLEMENTED`
- **Source:** `backend/app/engine/file_probe.py`, `backend/app/engine/file_schema.py`
- **API:** `POST /api/v3/file/probe`
- **Tests:** `test_file_probe.py`, `test_file_schema.py`
- **Limitations:** CSV probe uses pandas; CSV ingest uses Polars. The two readers can disagree on a bad file (`UNVERIFIED` frequency).

### FT-INGEST-PREVIEW

- **Name:** Live CSV table preview
- **Description:** Read-only preview of CSV parse settings (units, time index, optional rule channel block). Does not write Parquet. CSV only.
- **Parent:** `FT-INGEST`
- **Status:** `IMPLEMENTED`
- **Source:** `backend/app/engine/polars_tabular.py` (`preview_csv_table`), `backend/app/static/index.html` (`csvPreviewSectionHtml`)
- **UI:** ingest windows, CSV configure modal, CSV source edit
- **API:** `POST /api/v3/file/preview`
- **Tests:** `backend/tests/test_polars_ingest.py`
- **Limitations:** non-CSV files are not previewed as tables

### FT-INGEST-TEMP

- **Name:** Temporary file-open ingest
- **Description:** Writes `{user data}/.nova_sessions/{artifact_id}/data/*.parquet`, registers `durability=temporary` in the hidden local catalog. Reuse lasts only for the current backend process; lifespan clears sessions and the local catalog.
- **Parent:** `FT-INGEST`
- **Status:** `IMPLEMENTED`
- **Source:** `backend/app/engine/file_index.py`, `backend/app/engine/session_store.py`
- **Objects:** `run_ingest`, `artifact_id_for_path`, `clear_temporary_sessions`
- **API:** `POST /api/v3/ingest/file`, `GET /api/v3/ingest/{artifact_id}/status|tests|channels`, `GET /api/v3/ingest/by-path`
- **DB:** local catalog + session Parquet
- **Dependencies:** `FT-SRC-FILE`, `FT-CAT-DUCKDB`
- **Processes:** `PF-TEMP-INGEST`
- **Tests:** `test_v3_ingest.py`, `test_ingest_modes_and_ranges.py`
- **Limitations:** `restore_ranges_from_durable_sidecar` always returns `False`; `durable_ranges_path` is unused

### FT-INGEST-PERM

- **Name:** Permanent catalog ingest
- **Description:** Requires a project `catalog_id`. Writes `{parquet_root}/{run_code}/data/` plus `meta.json`. Channel include/exclude/rename and materialized calculated channels apply here.
- **Parent:** `FT-INGEST`
- **Status:** `IMPLEMENTED`
- **Source:** `backend/app/engine/file_index.py`, `backend/app/engine/ingest_rules.py`
- **API:** `POST /api/v3/ingest/file` with permanent mode, `POST /api/v3/ingest/rule`
- **DB:** project catalog
- **Processes:** `PF-PERM-INGEST`
- **Tests:** `test_ingestion_rules.py`, `test_ingest_modes_and_ranges.py`
- **Limitations:** `_copy_channels_to_dir` is defined and unused

### FT-INGEST-RULES

- **Name:** Ingestion rule library and apply
- **Description:** JSON recipes: target catalog, channel selection, calculated channels, range definitions, time index, unit parsing. UI managers and CLI `ingest-rule`.
- **Parent:** `FT-INGEST`
- **Status:** `IMPLEMENTED` for library CRUD and apply; range-definition apply at ingest is `PARTIAL` (threshold pairing only)
- **Source:** `backend/app/services/ingestion_rule_library.py`, `backend/app/cli.py`
- **UI:** File → Ingestion Rules; Sources ingest button
- **API:** `GET /api/ingestion-library`, `POST /api/ingestion-library`, `POST /api/v3/ingest/rule`
- **Tests:** `test_ingestion_rules.py`, `test_cli.py`
- **Limitations:** see `FT-RNG-DEFS`

### FT-CAT

Catalogs and optional PostgreSQL.

### FT-CAT-DUCKDB

- **Name:** DuckDB catalogs and Databases manager
- **Description:** Project profiles store `catalog_path` and `parquet_root`. Hidden `local` profile is the temp-ingest cache. Manager supports add/edit/test/import/export.
- **Parent:** `FT-CAT`
- **Status:** `IMPLEMENTED`
- **Source:** `backend/app/engine/catalog_store.py`, `backend/app/services/database_library.py`
- **UI:** File → Databases
- **API:** `GET /api/database-library`, `POST /api/database-library`, `POST /api/database-library/test`, `POST /api/database-library/active`, catalog CRUD routes
- **DB:** tables in `DATA_MODEL.md`
- **Tests:** `test_database_library.py`, `test_catalog_api.py`
- **Limitations:** no declared foreign keys; catalog connections open per call

### FT-CAT-POSTGRES

- **Name:** Optional PostgreSQL sources
- **Description:** Off unless `NOVA_ENABLE_POSTGRES=1`. Profiles in the database library. Legacy GET timeseries routes return 410 when disabled. v3 query accepts `type: postgres` sources when enabled.
- **Parent:** `FT-CAT`
- **Status:** `IMPLEMENTED` but gated; live server behavior `UNVERIFIED` (tests mock SQL)
- **Source:** `backend/app/db.py`, `backend/app/engine/postgres_source.py`, `backend/app/services/timeseries.py`, `backend/app/services/query_router.py`
- **UI:** Databases manager when the flag is on
- **API:** `GET /api/databases`, `GET /api/test-tables`, `GET /api/timeseries`, `GET /api/v2/timeseries`
- **Dependencies:** external PostgreSQL
- **Tests:** `test_postgres_source.py`, `test_timeseries_v2.py`
- **Limitations:** passwords stored in plaintext in the local library file

### FT-CH

Channel selection and derived channels.

### FT-CH-PICK

- **Name:** Channel picker
- **Description:** Two-column picker from selected sources. Per-source identity when names overlap. Empty list selection often means “all” (README; selection helpers not fully re-audited).
- **Parent:** `FT-CH`
- **Status:** `IMPLEMENTED`
- **Source:** `backend/app/static/index.html`
- **UI:** Channels `+`
- **API:** ingest/catalog/file channel list routes
- **Processes:** `PF-PLOT`
- **Tests:** no dedicated UI test
- **Limitations:** UI-only; `UNVERIFIED` against a live plot in this review

### FT-CH-ALIAS

- **Name:** Channel aliases and unit/frequency overrides
- **Description:** Right-click channel actions in the UI. Display conversion uses the unit library.
- **Parent:** `FT-CH`
- **Status:** `IMPLEMENTED` in UI; backend stores units on ingest
- **Source:** `backend/app/static/index.html`, `backend/app/services/unit_library.py`
- **Dependencies:** `FT-LIB-UNIT`
- **Tests:** unit library tests; alias UI `UNVERIFIED`

### FT-CH-CALC

- **Name:** Calculated channels
- **Description:** Formula or rolling specs. Default: server evaluates during `POST /api/v3/series/query` when Preferences `useServerCalc` is true. Client `computeCalculatedRows` runs when server calc is off. Permanent ingest can materialize calcs.
- **Parent:** `FT-CH`
- **Status:** `IMPLEMENTED`
- **Source:** `backend/app/engine/calc_engine.py`, `backend/app/engine/calc_graph.py`, `backend/app/static/index.html`
- **Objects:** `apply_calculated_channels`, `_FormulaEvaluator`, `order_calculated_channels`
- **API:** series query body `calculated_channels`
- **Tests:** `test_calc_engine.py`, `test_v3_calc_query.py`
- **Limitations:** overview calcs run on already aggregated points

### FT-MASK

- **Name:** Channel and range masks
- **Description:** Client-side `applyMasks` after series load. Channel masks keep/drop by value; range masks keep/drop by time window.
- **Parent:** `FT-CH` sibling under NOVA
- **Status:** `IMPLEMENTED` in UI
- **Source:** `backend/app/static/index.html` (`applyMasks`)
- **UI:** Masks toolbar
- **API:** none (applied after query)
- **Tests:** masks appear in config-library payloads (`test_definition_libraries.py`); mask evaluation has no backend test
- **Limitations:** evaluation is `UNVERIFIED` beyond source reading

### FT-RNG

Named time windows on a test.

### FT-RNG-CRUD

- **Name:** Range create, list, edit, delete
- **Description:** Unified `/api/ranges*` routes write temporary `ranges.json` or catalog `ranges`. Each source gets a non-deletable full-span `source` range. Children must sit inside parents.
- **Parent:** `FT-RNG`
- **Status:** `IMPLEMENTED`
- **Source:** `backend/app/engine/range_store.py`, `backend/app/engine/catalog_store.py`
- **UI:** Ranges toolbar, Define Range on plot
- **API:** `POST /api/ranges/query`, `POST /api/ranges/ensure-source`, `POST /api/ranges`, `PATCH /api/ranges/{range_id}`, `DELETE /api/ranges/{range_id}`
- **DB:** `ranges`, `range_parameters`; session JSON
- **Tests:** `test_ranges.py`
- **Limitations:** temp ranges do not survive backend restart

### FT-RNG-RULES

- **Name:** Catalog range rules
- **Description:** Rules of kind `threshold`, `edge`, or `formula` stored in `range_rules` and applied to a catalog test.
- **Parent:** `FT-RNG`
- **Status:** `IMPLEMENTED`; edge/formula detection tests are thin
- **Source:** `backend/app/engine/range_detect.py`
- **API:** `GET /api/catalog/range-rules`, `POST /api/catalog/range-rules`, `POST /api/catalog/range-rules/apply`
- **Tests:** threshold apply in `test_ingest_modes_and_ranges.py`
- **Limitations:** edge/formula kinds lack dedicated unit tests

### FT-RNG-DEFS

- **Name:** Range definition library
- **Description:** Reusable JSON definitions with `nodes[]`. UI manager exists. Ingest apply uses a simplified threshold conversion, not the full expression/edge model.
- **Parent:** `FT-RNG`
- **Status:** `PARTIAL`
- **Source:** `backend/app/services/range_definition_library.py`, ingest apply in `file_index.py`
- **UI:** File → Range Definitions; Ranges definitions button
- **API:** `GET /api/range-definition-library`, `POST /api/range-definition-library`
- **Tests:** `test_definition_libraries.py`
- **Limitations:** ingest apply is a threshold subset

### FT-RNG-STITCH

- **Name:** Stitch ranges, align sources, link X
- **Description:** Plot context and shortcuts: stitch selected ranges tip-to-tail, align sources, toggle X-axis link.
- **Parent:** `FT-RNG`
- **Status:** `IMPLEMENTED` in UI
- **Source:** `backend/app/static/index.html` (`stitchSelectedRangesOnPlot`, `togglePlotAxisLink`)
- **Tests:** none
- **Limitations:** `UNVERIFIED` in a live plot session

### FT-OBJ

- **Name:** Plot objects / overlays
- **Description:** Ruler, vertical/horizontal lines, polyline, shape, datanote, text, arrow. Added from plot context menu; listed in Objects.
- **Parent:** none (NOVA child)
- **Status:** `IMPLEMENTED` in UI
- **Source:** `backend/app/static/index.html` (`PlotAnalysisTools`)
- **UI:** Objects toolbar
- **API:** none
- **Tests:** none
- **Limitations:** `UNVERIFIED` beyond source and empty-state render

### FT-PLOT

Load and draw views.

### FT-PLOT-QUERY

- **Name:** Plot load via v3 series query
- **Description:** Plot / F5 calls `loadActiveView` → `loadTimeseries` (or spectral/summary loaders). UI requests `format=series`. Server always builds Arrow internally, then converts for JSON formats.
- **Parent:** `FT-PLOT`
- **Status:** `IMPLEMENTED`
- **Source:** `backend/app/static/index.html`, `backend/app/static/js/nova-v3.js`, `backend/app/engine/series_query.py`
- **API:** `POST /api/v3/series/query`
- **Processes:** `PF-PLOT`
- **Tests:** `test_v3_series_query.py`, `test_v3_file_query.py`
- **Limitations:** UI sends `aggregation_mode: "raw"` for detail, which disables the planner cap

### FT-PLOT-ZOOM

- **Name:** Zoom, pan, detail refetch
- **Description:** Custom wheel handlers (`PlotInteractions`); Plotly `scrollZoom` is off. Optional zoom-in detail refetch for absolute-time overviews. Double-click resets zoom.
- **Parent:** `FT-PLOT`
- **Status:** `IMPLEMENTED`
- **Source:** `backend/app/static/index.html`
- **Dependencies:** `FT-PLOT-QUERY`
- **Tests:** planner tests only
- **Limitations:** relative/t0 plots do not refetch on zoom

### FT-PLOT-TIME

- **Name:** Time Scope
- **Status:** `IMPLEMENTED` (UI)
- **Source:** `VIEW_TYPES` id `time`; `plotRows`
- **Tests:** none for the view type

### FT-PLOT-STRIPS

- **Name:** Stacked Scope
- **Status:** `IMPLEMENTED` (UI)
- **Source:** view id `strips`; `buildStripAxes`

### FT-PLOT-GRID

- **Name:** Grid Scope
- **Status:** `IMPLEMENTED` (UI)
- **Source:** view id `grid`; `buildGridAxes`

### FT-PLOT-PARAM

- **Name:** Parametric view
- **Status:** `IMPLEMENTED` (UI)
- **Source:** `plotParametricRows`

### FT-PLOT-SPECTRAL

- **Name:** Spectral view
- **Description:** Client Welch PSD / spectrogram on a detail query.
- **Status:** `IMPLEMENTED` (UI)
- **Source:** `loadSpectralAnalysis`, `plotSpectralRows`
- **Limitations:** FFT is in the page; no backend spectral endpoint

### FT-PLOT-CURSOR

- **Name:** Cursor view
- **Description:** A/B cursor table driven by a sibling plot.
- **Status:** `IMPLEMENTED` (UI)
- **Source:** `renderCursorScope`

### FT-PLOT-SUMMARY

- **Name:** Summary view
- **Description:** Stats table; README and git history say limit sets and status checks run here. Evaluation is in the page, not a backend service.
- **Status:** `IMPLEMENTED` (UI); limit-check correctness `UNVERIFIED` by tests
- **Source:** `loadSummaryAnalysis`, `renderSummaryPlot`
- **Dependencies:** `FT-LIB-LIMIT`

### FT-PLOT-LEGEND

- **Name:** Legend tile
- **Status:** `IMPLEMENTED` (UI)
- **Source:** `renderViewStub` legend branch

### FT-PAGE

- **Name:** Pages and plot mosaic
- **Description:** Named pages of one or more views. Split panes, tabs, add view. Layout persisted in `localStorage` key `nova.plots.v1`.
- **Status:** `IMPLEMENTED`
- **Source:** `backend/app/static/index.html` (`addPage`, `renderPlotWorkspace`)
- **UI:** Pages toolbar; rendered default is Page 1 / View 1
- **Tests:** none

### FT-LIB

Shared JSON libraries.

### FT-LIB-CONFIG

- **Name:** Configuration manager
- **Description:** Saved plot setups (channels, layout, options, masks). Apply to the current session.
- **Status:** `IMPLEMENTED`
- **Source:** `backend/app/services/config_library.py`
- **UI:** File → Configuration Manager
- **API:** `GET /api/config-library`, `POST /api/config-library`
- **Tests:** `test_definition_libraries.py`

### FT-LIB-UNIT

- **Name:** Unit library and conversion
- **Description:** Categories, preferred display unit, formulas in `x`. Seeded defaults if empty.
- **Status:** `IMPLEMENTED`
- **Source:** `backend/app/services/unit_library.py`
- **UI:** File → Units
- **API:** `GET /api/unit-library`, `POST /api/unit-library`
- **Tests:** `test_unit_library.py`

### FT-LIB-LIMIT

- **Name:** Limit library
- **Description:** Named limit sets stored as JSON. Summary view consumes them in the UI.
- **Status:** `IMPLEMENTED` for persistence; Summary checks `UNVERIFIED`
- **Source:** `backend/app/services/user_settings.py` (`clean_limit_library_rows`)
- **UI:** File → Limits
- **API:** `GET /api/limit-library`, `POST /api/limit-library`
- **Tests:** `test_library_paths.py` roundtrip only

### FT-LIB-PATHS

- **Name:** Library directory preferences
- **Status:** `IMPLEMENTED`
- **See:** `FT-SHELL-PATHS`

### FT-EXP

### FT-EXP-SERIES

- **Name:** Series CSV/Parquet export
- **Status:** `IMPLEMENTED`
- **Source:** `backend/app/engine/export_series.py`
- **UI:** File → Export
- **API:** `POST /api/v3/series/export`, `POST /api/desktop/save-file`
- **Tests:** `test_series_export.py`

### FT-EXP-IMAGE

- **Name:** PNG/PDF view export and clipboard copy
- **Description:** Page builds image bytes. Clipboard PNG uses a Windows-only PowerShell helper.
- **Status:** `PARTIAL` (clipboard `BROKEN` off Windows)
- **Source:** `backend/app/static/index.html`, `backend/app/services/clipboard_image.py`
- **API:** `POST /api/desktop/clipboard-image`
- **Tests:** clipboard API mocked
- **Limitations:** `set_clipboard_png` raises on non-Windows

### FT-EXP-PROJECT

- **Name:** Save / open `.nova` project
- **Description:** Bundles session, plots, appearance, preferences, limits, sources workspace, and library snapshots. Open reloads the page.
- **Status:** `IMPLEMENTED` in UI; no automated tests
- **Source:** `saveNovaProject`, `applyNovaProject` in `index.html`

### FT-PREF

- **Name:** Preferences
- **Description:** Theme, font, shortcuts, features (server calc, zoom refetch), library directories, About. Floating `openAppWindow`, not the small modal.
- **Status:** `IMPLEMENTED`
- **Source:** `backend/app/static/index.html`
- **UI:** File → Preferences; rendered tabs Theme, Font & Text, Keyboard Shortcuts, Features, Directory, About
- **API:** `GET /api/appearance`, `POST /api/appearance`, library-paths
- **Limitations:** Home shortcut id is `resetZoom` but handler is `resetActiveScope`

### FT-CLI

- **Name:** Headless CLI
- **Description:** `python -m app.cli ingest-rule` and `export-series`.
- **Status:** `IMPLEMENTED`
- **Source:** `backend/app/cli.py`
- **Tests:** `test_cli.py`

### FT-PKG

- **Name:** Windows packaging
- **Description:** PyInstaller onedir, zip, install/uninstall scripts. No Linux/macOS packager in-repo.
- **Status:** `IMPLEMENTED` for Windows scripts; build not re-run in this review (`UNVERIFIED` artifact)
- **Source:** `packaging/nova.spec`, `packaging/build_windows.ps1`, `packaging/Install-NOVA.ps1`

## Shared functionality

| Shared piece | Used by |
| --- | --- |
| `run_ingest` | `FT-INGEST-TEMP`, `FT-INGEST-PERM`, `FT-CLI` |
| `execute_series_query` | `FT-PLOT-*`, spectral/summary/range detect queries |
| `catalog_store` | ingest, catalog sources, ranges, results |
| Unit conversion | plot draw, Summary, export preferred units |
| Library path resolver | all `FT-LIB-*` and ingestion rules |
| Native dialogs | sources, ingest, export, project save |
| `index.html` state | every UI feature |
