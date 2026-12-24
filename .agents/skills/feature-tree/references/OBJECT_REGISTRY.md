# NOVA object registry

Significant objects only. Paths are repository-relative.

**Last verification date:** 2026-12-24  
**Last verified Git commit:** `01a98be5729d3446ac8c08de0d5842415500ec2e`

## Shell and HTTP

| Name | Type | Path | Responsibility | Features |
| --- | --- | --- | --- | --- |
| `app` | FastAPI | `backend/app/main.py` | HTTP app, lifespan | `FT-SHELL-HTTP` |
| `_app_lifespan` | function | `backend/app/main.py` | migrate, clear temp sessions/catalog | `FT-SHELL-HTTP` |
| `_with_catalog` | function | `backend/app/main.py` | bind request to a DuckDB profile | `FT-CAT-DUCKDB` |
| `Settings` / `settings` | class / instance | `backend/app/config.py` | `NOVA_*` config | `FT-SHELL-PATHS` |
| `nova_user_data_dir` | function | `backend/app/paths.py` | user-data root | `FT-SHELL-PATHS` |
| `desktop_app.main` | function | `backend/desktop_app.py` | Qt window + backend | `FT-SHELL-DESKTOP` |
| `get_conn` | function | `backend/app/db.py` | psycopg2 context | `FT-CAT-POSTGRES` |

Lifecycle: process start → lifespan → request handlers. Persistence: none in these objects except path helpers.

## Ingest and files

| Name | Type | Path | Responsibility | Features |
| --- | --- | --- | --- | --- |
| `run_ingest` | function | `backend/app/engine/file_index.py` | file → Parquet + catalog | `FT-INGEST-TEMP`, `FT-INGEST-PERM` |
| `ingest_csv` / `ingest_tabular` / `ingest_h5` / `ingest_tdms` | functions | `backend/app/engine/file_index.py` | format readers | `FT-INGEST-TEMP` |
| `preview_csv_table` | function | `backend/app/engine/polars_tabular.py` | CSV preview rows | `FT-INGEST-PREVIEW` |
| `normalize_csv_polars` | function | `backend/app/engine/polars_tabular.py` | CSV ingest normalize | `FT-INGEST-TEMP` |
| `probe_file_with_validation` | function | `backend/app/engine/file_probe.py` | probe + schema | `FT-INGEST-PROBE` |
| `validate_file_schema` | function | `backend/app/engine/file_schema.py` | blocking ingest checks | `FT-INGEST-PROBE` |
| `detect_source_type` | function | `backend/app/services/file_sources.py` | extension → type | `FT-SRC-FILE` |
| `DEFAULT_TIME_COLUMN_NAMES` | constant | `backend/app/services/file_sources.py` | time column search order | `FT-SRC-FILE` |
| `artifact_id_for_path` | function | `backend/app/engine/session_store.py` | stable artifact id | `FT-INGEST-TEMP` |
| `materialize_calculated_channels` | function | `backend/app/engine/ingest_rules.py` | permanent calc Parquet | `FT-INGEST-PERM` |
| `clean_ingestion_rule` | function | `backend/app/services/ingestion_rule_library.py` | rule validation | `FT-INGEST-RULES` |

`_copy_channels_to_dir` in `file_index.py` is unused.

## Catalog, query, calc, ranges

| Name | Type | Path | Responsibility | Features |
| --- | --- | --- | --- | --- |
| `ensure_catalog_schema` | function | `backend/app/engine/catalog_store.py` | DuckDB DDL | `FT-CAT-DUCKDB` |
| `register_ingested_artifact` | function | `backend/app/engine/catalog_store.py` | register test/channels | `FT-INGEST-TEMP` |
| `connect_catalog` | function | `backend/app/engine/catalog_store.py` | open catalog file | `FT-CAT-DUCKDB` |
| `execute_series_query` | function | `backend/app/engine/series_query.py` | v3 multi-source query | `FT-PLOT-QUERY` |
| `plan_points_cap` / `resolve_fetch_strategy` | functions | `backend/app/engine/query_planner.py` | LOD planning | `FT-PLOT-QUERY` |
| `fetch_catalog_timeseries` / `fetch_artifact_timeseries` | functions | `backend/app/engine/duckdb_source.py` | Parquet reads | `FT-PLOT-QUERY` |
| `fetch_postgres_timeseries` | function | `backend/app/engine/postgres_source.py` | Postgres reads | `FT-CAT-POSTGRES` |
| `apply_calculated_channels` | function | `backend/app/engine/calc_engine.py` | server calcs | `FT-CH-CALC` |
| `_FormulaEvaluator` | class | `backend/app/engine/calc_engine.py` | formula AST eval | `FT-CH-CALC` |
| `order_calculated_channels` | function | `backend/app/engine/calc_graph.py` | calc dependency order | `FT-CH-CALC` |
| `encode_series_arrow_ipc` | function | `backend/app/engine/arrow_codec.py` | Arrow encode | `FT-PLOT-QUERY` |
| `create_temp_range` / `list_temp_ranges` | functions | `backend/app/engine/range_store.py` | session ranges | `FT-RNG-CRUD` |
| `restore_ranges_from_durable_sidecar` | function | `backend/app/engine/range_store.py` | always `False` | `FT-INGEST-TEMP` |
| `apply_range_rule_to_test` | function | `backend/app/engine/range_detect.py` | catalog rule apply | `FT-RNG-RULES` |
| `build_series_csv` / `build_series_parquet` | functions | `backend/app/engine/export_series.py` | series export | `FT-EXP-SERIES` |
| `_lttb_series` | function | `backend/app/services/timeseries.py` | LTTB downsample | `FT-PLOT-QUERY` |
| `resolve_overlay_targets` | function | `backend/app/services/query_router.py` | RedScale/BlueScale overlay | `FT-CAT-POSTGRES` |
| `resolve_duckdb_profile` | function | `backend/app/services/database_library.py` | catalog profile | `FT-CAT-DUCKDB` |
| `library_path` | function | `backend/app/services/user_settings.py` | library file path | `FT-LIB-PATHS` |
| `pick_folder` | function | `backend/app/services/native_dialogs.py` | folder picker | `FT-SRC-FOLDER` |
| `set_clipboard_png` | function | `backend/app/services/clipboard_image.py` | Windows clipboard | `FT-EXP-IMAGE` |

## Pydantic models

All in `backend/app/models.py`. Key types: `SeriesQueryRequest`, `CatalogSeriesSource`, `FileSeriesSource`, `PostgresSeriesSource`, `CalculatedChannelSpec`, `FileIngestRequest`, `FilePreviewRequest`, `RangeItem`, `HealthResponse`. Features: `FT-SHELL-HTTP` plus the route’s feature.

## Frontend objects

All in `backend/app/static/index.html` unless noted.

| Name | Type | Responsibility | Features |
| --- | --- | --- | --- |
| `NovaV3` | namespace | `backend/app/static/js/nova-v3.js` query client | `FT-PLOT-QUERY` |
| `SeriesCache` | class | overview/detail cache slots | `FT-PLOT-QUERY` |
| `PlotRenderer` | IIFE | Plotly draw | `FT-PLOT-TIME` |
| `PlotInteractions` | IIFE | wheel zoom/pan | `FT-PLOT-ZOOM` |
| `PlotAnalysisTools` | IIFE | overlays | `FT-OBJ` |
| `loadTimeseries` | function | F5 data path | `FT-PLOT-QUERY` |
| `plotRows` | function | time/strips/grid traces | `FT-PLOT-TIME` |
| `applyMasks` | function | client masks | `FT-MASK` |
| `openAppWindow` | function | floating managers | `FT-LIB-CONFIG` |
| `initialize` | function | UI boot | `FT-SHELL-HTTP` |
| `saveNovaProject` / `applyNovaProject` | functions | `.nova` files | `FT-EXP-PROJECT` |
| `state` | object | session sources/channels/masks | `FT-SRC` |

`seriesToPlotArrays`, `SeriesCache.setDetail`, and `SeriesCache.getDetail` are defined and unused by the page.

## Class diagrams by domain

### Ingest

```mermaid
classDiagram
  class run_ingest
  class ingest_csv
  class ingest_tabular
  class ingest_h5
  class ingest_tdms
  class preview_csv_table
  class validate_file_schema
  class register_ingested_artifact
  run_ingest --> validate_file_schema
  run_ingest --> ingest_csv
  run_ingest --> ingest_tabular
  run_ingest --> ingest_h5
  run_ingest --> ingest_tdms
  ingest_csv --> preview_csv_table : shares Polars normalize helpers
  run_ingest --> register_ingested_artifact
```

### Query

```mermaid
classDiagram
  class SeriesQueryRequest
  class execute_series_query
  class plan_points_cap
  class fetch_catalog_timeseries
  class fetch_artifact_timeseries
  class fetch_postgres_timeseries
  class apply_calculated_channels
  SeriesQueryRequest --> execute_series_query
  execute_series_query --> plan_points_cap
  execute_series_query --> fetch_catalog_timeseries
  execute_series_query --> fetch_artifact_timeseries
  execute_series_query --> fetch_postgres_timeseries
  execute_series_query --> apply_calculated_channels
```

### UI plot

```mermaid
classDiagram
  class loadTimeseries
  class NovaV3
  class applyMasks
  class plotRows
  class PlotRenderer
  loadTimeseries --> NovaV3
  loadTimeseries --> applyMasks
  loadTimeseries --> plotRows
  plotRows --> PlotRenderer
```
