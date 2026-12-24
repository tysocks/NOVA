# NOVA implementation status

**Last verification date:** 2026-12-24  
**Last verified Git commit:** `01a98be5729d3446ac8c08de0d5842415500ec2e`

Do not treat a row as tested or operational without the evidence named here. This review ran backend health and rendered the empty UI. It did not execute the full pytest suite (pytest was installed later for the environment; suite run is not claimed). Desktop Qt was not launched.

| ID | Status | Evidence / gap |
| --- | --- | --- |
| `FT-SHELL-DESKTOP` | `IMPLEMENTED` | Source + port tests. Qt window `UNVERIFIED` here |
| `FT-SHELL-HTTP` | `IMPLEMENTED` | `GET /health` returned `{"ok":true,"app":"NOVA"}`; page 200 |
| `FT-SHELL-PATHS` | `IMPLEMENTED` | `paths.py`, library-path tests exist |
| `FT-SRC-FOLDER` | `IMPLEMENTED` | Source. Browser picker fails as expected |
| `FT-SRC-FILE` | `IMPLEMENTED` | Probe/schema/source tests exist |
| `FT-SRC-CATALOG` | `IMPLEMENTED` | Catalog API tests exist |
| `FT-SRC-WORKSPACE` | `IMPLEMENTED` | Routes + UI load |
| `FT-INGEST-PROBE` | `IMPLEMENTED` | Tests exist. Pandas vs Polars dual path |
| `FT-INGEST-PREVIEW` | `IMPLEMENTED` | `test_polars_ingest.py`; UI wired |
| `FT-INGEST-TEMP` | `IMPLEMENTED` | Tests exist. Cache cleared each backend start |
| `FT-INGEST-PERM` | `IMPLEMENTED` | Rule/mode tests exist |
| `FT-INGEST-RULES` | `IMPLEMENTED` | Library + CLI tests |
| `FT-CAT-DUCKDB` | `IMPLEMENTED` | Schema + API tests |
| `FT-CAT-POSTGRES` | `IMPLEMENTED` | Gated; live DB `UNVERIFIED` |
| `FT-CH-PICK` | `IMPLEMENTED` | UI source; no UI test |
| `FT-CH-ALIAS` | `UNVERIFIED` | UI source read only in part |
| `FT-CH-CALC` | `IMPLEMENTED` | Engine tests |
| `FT-MASK` | `UNVERIFIED` | UI `applyMasks`; no evaluation tests |
| `FT-RNG-CRUD` | `IMPLEMENTED` | `test_ranges.py` |
| `FT-RNG-RULES` | `PARTIAL` | Threshold tested; edge/formula thin |
| `FT-RNG-DEFS` | `PARTIAL` | Library implemented; ingest apply is threshold subset |
| `FT-RNG-STITCH` | `UNVERIFIED` | UI functions exist; no live plot check |
| `FT-OBJ` | `UNVERIFIED` | UI source; empty Objects panel rendered |
| `FT-PLOT-QUERY` | `IMPLEMENTED` | API tests. Live plot with data not run here |
| `FT-PLOT-ZOOM` | `IMPLEMENTED` | Source. Detail path sends `aggregation_mode: raw` |
| `FT-PLOT-TIME` … `FT-PLOT-LEGEND` | `IMPLEMENTED` | UI source + `VIEW_TYPES`. No view-type tests |
| `FT-PLOT-SUMMARY` | `UNVERIFIED` | Limit checks are frontend-only; no tests |
| `FT-PAGE` | `IMPLEMENTED` | Rendered Page 1 / View 1 |
| `FT-LIB-CONFIG` | `IMPLEMENTED` | Library tests |
| `FT-LIB-UNIT` | `IMPLEMENTED` | Unit tests |
| `FT-LIB-LIMIT` | `IMPLEMENTED` | Persistence test only |
| `FT-EXP-SERIES` | `IMPLEMENTED` | Export tests |
| `FT-EXP-IMAGE` | `PARTIAL` | Clipboard Windows-only |
| `FT-EXP-PROJECT` | `UNVERIFIED` | UI source; no tests |
| `FT-PREF` | `IMPLEMENTED` | Preferences window rendered |
| `FT-CLI` | `IMPLEMENTED` | CLI tests |
| `FT-PKG` | `UNVERIFIED` | Scripts present; build not run here |

## Deprecated

- `GET /api/timeseries`, `GET /api/v2/timeseries` — deprecation headers; Postgres required
- `GET /api/file/timeseries` — deprecation headers
- `/api/catalog/ranges` and `/api/catalog/results` — still live; UI grep did not find callers

## Scaffolded / unused

- `restore_ranges_from_durable_sidecar` always `False`; `durable_ranges_path` unused
- `_copy_channels_to_dir` unused
- `settings.default_ingest_mode` unused by `run_ingest`
- `NovaV3.seriesToPlotArrays` unused
- `SeriesCache.setDetail` / `getDetail` unused
- `showMetadataModal` / “Chooch” copy has no grepped caller

## Broken

- Clipboard image copy on non-Windows (`clipboard_image.py` raises)

## Technical debt and inconsistencies

- Entire UI in one HTML file
- No CI, pytest not in requirements, README has no test command
- `.env.example` omits `NOVA_ENABLE_POSTGRES`, `NOVA_PARQUET_ROOT`, `NOVA_DEFAULT_INGEST_MODE`
- `docs/data-file-formats.md` time-name list omits `SECONDS`/`seconds`/`SEC`; library path notes lag `{user data}/libraries/`
- README “status bar” is a toast
- Home shortcut labeled like zoom reset but resets scope
- Sync handlers, per-call DuckDB connections, row-object plot path (see project note on plotting responsiveness; that note is analysis, not a product claim)
- No authentication; APIs accept filesystem paths
- Postgres passwords in local JSON
- OpenAPI disabled
- pandas probe vs Polars ingest
- Temporary ranges and sessions die on restart
- Google Fonts / Plotly require network

## Planned

No in-repo planned-feature list was found. CSV preview shipped in the verified commit. Do not treat project notes about future preview work as unimplemented if source already contains `POST /api/v3/file/preview`.
