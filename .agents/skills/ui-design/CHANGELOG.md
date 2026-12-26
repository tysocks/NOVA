# UI design changelog

## 2026-12-26 — initial skill

- Verified against commit `1964d6c1514ef8d5d9b067820da630f6a94d7d68`.
- Documented the visual system in `backend/app/static/index.html`: CSS variables, type, shell layout, windows, lists, forms, plot chrome, and interactions.
- Rendered the backend-only page at `http://127.0.0.1:8000/` (1440×900 and 900×600). Desktop Qt was not launched. Google Fonts did not load in that environment.
- A plotted Time Scope was inspected only after a local DuckDB compatibility shim, because the environment's DuckDB 2.x client rejected `Connection.arrow()`. Treat plotted-series screenshots as limited evidence of chrome, not of the query path.

No approved redesign is recorded here. Inconsistencies are documented as current implementation, not as new requirements.
