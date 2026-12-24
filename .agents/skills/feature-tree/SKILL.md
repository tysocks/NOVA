---
name: feature-tree
description: >-
  Navigate, understand, and safely modify NOVA using the project feature tree.
  Use when locating a feature, judging change impact, finding existing
  functionality before adding more, tracing UI to API to persistence, or
  updating architecture docs after a code change.
---

# NOVA feature tree

Project-level architecture skill for NOVA (Northern Operation Viewer and Analysis). Source code is authoritative. When these docs conflict with code, investigate the source and update the docs.

**Last verification date:** 2026-12-24  
**Last verified Git commit:** `01a98be5729d3446ac8c08de0d5842415500ec2e`

## Purpose

Give a later agent a stable map of NOVA: functional features, source locations, objects, data, processes, UI, APIs, and dependencies. Use it to answer:

- Where is a feature implemented?
- Which objects own it?
- Which features depend on a service?
- What happens when a user performs an action?
- Which UI consumes an API?
- Which database entities does an operation affect?
- What could break if a class changes?
- Does similar functionality already exist?
- Which features are incomplete?
- Where should a new feature go?

Answers must use feature IDs, repository-relative paths, object names, and the diagrams in the reference files.

## When to use

Load this skill before changing application code, APIs, UI, ingest, query, libraries, packaging, or tests. Also load it when asked how NOVA works, where a feature lives, or what a change would break.

Do not load every reference file. Load only the branches that match the task.

## Progressive disclosure

1. Read this file.
2. Open `references/FEATURE_TREE.md` and identify affected feature IDs.
3. Load only the extra references the task needs:

| Task | Load |
| --- | --- |
| Find a file, layer, or entry point | `references/CODEBASE_MAP.md` |
| Change a class, function, or JS object | `references/OBJECT_REGISTRY.md` |
| Touch catalogs, Parquet, libraries, or DTOs | `references/DATA_MODEL.md` |
| Trace a user action or backend workflow | `references/PROCESS_FLOWS.md` |
| Change pages, rail, dialogs, or plot views | `references/UI_ARCHITECTURE.md` |
| Add or change an HTTP route, CLI, or IPC | `references/API_REGISTRY.md` |
| Judge blast radius | `references/DEPENDENCY_MAP.md` |
| Check incomplete, deprecated, or unverified work | `references/IMPLEMENTATION_STATUS.md` |
| Record a doc or architecture change | `CHANGELOG.md` |

## Operating instructions

### Before changes

1. Read the relevant feature-tree branches.
2. Identify affected feature IDs. Keep IDs stable if files or symbols are renamed.
3. Review objects, processes, and UI for those IDs.
4. Review dependencies and data models.
5. Check whether equivalent functionality already exists.
6. Evaluate downstream impact (query path, ingest, libraries, desktop dialogs, CLI).
7. Identify constraints: local-only API, no auth, DuckDB/Parquet primary store, Postgres off by default, UI is one large `index.html`.
8. Verify the docs against current source. If they disagree, trust the source.

### During implementation

- Preserve existing conventions unless a change is justified.
- Reuse objects and components. Do not add a second ingest, query, or library path without a reason.
- Avoid duplicates of channels, ranges, catalogs, or UI managers.
- Keep separation of responsibilities: `desktop_app.py` shell, `main.py` HTTP, `engine/` query and ingest, `services/` libraries and file helpers, `static/` UI.
- Consider dependent features (plot, export, ranges, calculated channels, Summary limits).
- Record significant architectural decisions in `CHANGELOG.md`.

### After implementation

1. Review the code changes.
2. Identify affected docs.
3. Update feature branches, object registry, process diagrams, UI architecture, data models, API registry, dependencies, and statuses.
4. Record significant changes in `CHANGELOG.md`.
5. Put doc updates in the same commit or pull request as the code.
6. Run `python .agents/skills/feature-tree/scripts/validate_feature_tree.py` from the repository root.

Prefer incremental updates over regenerating the whole tree.

## Maintenance

- Source is authoritative.
- Keep last verification date, last verified Git commit, stable feature IDs, cross-references, and change history.
- Mark uncertain findings. Do not call a feature tested or operational without evidence.
- Status values: `IMPLEMENTED`, `PARTIAL`, `SCAFFOLDED`, `PLANNED`, `DEPRECATED`, `BROKEN`, `UNVERIFIED`.

## Validation

From the repository root:

```bash
python .agents/skills/feature-tree/scripts/validate_feature_tree.py
```

The script checks duplicate feature IDs, missing documented source paths, documented API routes against `backend/app/main.py`, registered significant modules, and broken cross-references among the reference files.

## Feature ID index

Stable IDs live in `references/FEATURE_TREE.md`. Top-level domains:

- `FT-SHELL` desktop shell and local backend
- `FT-SRC` sources
- `FT-INGEST` file ingest, probe, and CSV preview
- `FT-CAT` DuckDB catalogs and optional PostgreSQL
- `FT-CH` channels, aliases, calculated channels
- `FT-MASK` masks
- `FT-RNG` ranges and range definitions
- `FT-OBJ` plot objects
- `FT-PLOT` plotting and view types
- `FT-PAGE` pages and mosaic layout
- `FT-LIB` configuration, units, limits, ingestion-rule libraries
- `FT-EXP` export, clipboard, project files
- `FT-PREF` preferences, theme, shortcuts, library directories
- `FT-CLI` headless CLI
- `FT-PKG` Windows packaging
