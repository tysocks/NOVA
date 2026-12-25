#!/usr/bin/env python3
"""Validate the NOVA feature-tree skill against the repository."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SKILL = ROOT / ".agents" / "skills" / "feature-tree"
REFS = SKILL / "references"
MAIN = ROOT / "backend" / "app" / "main.py"

FEATURE_ID_RE = re.compile(r"\bFT-[A-Z0-9]+(?:-[A-Z0-9]+)*\b")
PATH_RE = re.compile(
    r"`((?:backend|docs|examples|packaging|assets|\.agents)/[^`\s]+)`"
)
ROUTE_RE = re.compile(
    r"`((?:GET|POST|PATCH|DELETE|PUT) /[^`]*)`"
)
MAIN_ROUTE_RE = re.compile(
    r'@app\.(get|post|patch|delete|put)\("([^"]+)"'
)

REQUIRED_REFS = [
    "FEATURE_TREE.md",
    "CODEBASE_MAP.md",
    "OBJECT_REGISTRY.md",
    "DATA_MODEL.md",
    "PROCESS_FLOWS.md",
    "UI_ARCHITECTURE.md",
    "API_REGISTRY.md",
    "DEPENDENCY_MAP.md",
    "IMPLEMENTATION_STATUS.md",
]

SIGNIFICANT_MODULES = [
    "backend/desktop_app.py",
    "backend/app/main.py",
    "backend/app/cli.py",
    "backend/app/models.py",
    "backend/app/config.py",
    "backend/app/paths.py",
    "backend/app/db.py",
    "backend/app/static/index.html",
    "backend/app/static/js/nova-v3.js",
    "backend/app/engine/catalog_store.py",
    "backend/app/engine/file_index.py",
    "backend/app/engine/series_query.py",
    "backend/app/engine/query_planner.py",
    "backend/app/engine/duckdb_source.py",
    "backend/app/engine/calc_engine.py",
    "backend/app/engine/range_store.py",
    "backend/app/engine/polars_tabular.py",
    "backend/app/services/file_sources.py",
    "backend/app/services/database_library.py",
    "backend/app/services/user_settings.py",
]


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def main() -> int:
    errors: list[str] = []

    skill_md = SKILL / "SKILL.md"
    if not skill_md.is_file():
        errors.append("missing SKILL.md")
    for name in REQUIRED_REFS:
        if not (REFS / name).is_file():
            errors.append(f"missing references/{name}")
    if errors:
        print("\n".join(errors))
        return 1

    tree = read(REFS / "FEATURE_TREE.md")
    defined_ids = FEATURE_ID_RE.findall(tree)
    counts: dict[str, int] = {}
    for fid in defined_ids:
        counts[fid] = counts.get(fid, 0) + 1
    # IDs may appear more than once (index + detail). Duplicates of the
    # heading form `### FT-...` are the uniqueness check.
    heading_ids = re.findall(r"^### (FT-[A-Z0-9-]+)\b", tree, flags=re.M)
    seen: set[str] = set()
    for fid in heading_ids:
        if fid in seen:
            errors.append(f"duplicate feature heading: {fid}")
        seen.add(fid)
    if not heading_ids:
        errors.append("FEATURE_TREE.md has no ### FT-... headings")

    all_docs = [skill_md, SKILL / "CHANGELOG.md", *sorted(REFS.glob("*.md"))]
    combined = "\n".join(read(p) for p in all_docs if p.is_file())

    for match in PATH_RE.findall(combined):
        rel = match.split("#", 1)[0].rstrip("/")
        if "*" in rel or rel.endswith(".md") and rel.startswith(".agents/"):
            target = ROOT / rel
            if not target.exists() and not (SKILL / rel.split("feature-tree/", 1)[-1]).exists():
                # Skill-relative refs such as references/FOO.md are not in PATH_RE.
                pass
        target = ROOT / rel
        if rel in {"backend/.env"}:
            continue
        if not target.exists():
            errors.append(f"missing source path: {rel}")

    for module in SIGNIFICANT_MODULES:
        if module not in combined:
            errors.append(f"unregistered significant module: {module}")
        if not (ROOT / module).exists():
            errors.append(f"significant module missing on disk: {module}")

    documented_routes = set(ROUTE_RE.findall(read(REFS / "API_REGISTRY.md")))
    live_routes = {
        f"{method.upper()} {path}" for method, path in MAIN_ROUTE_RE.findall(read(MAIN))
    }
    for route in sorted(live_routes):
        if route not in documented_routes:
            errors.append(f"undocumented API route: {route}")
    for route in sorted(documented_routes):
        if route not in live_routes and not route.startswith("CLI "):
            # Allow documented routes that include query strings only if the
            # path prefix matches a live route.
            method, _, path = route.partition(" ")
            path_only = path.split("?", 1)[0]
            if f"{method} {path_only}" not in live_routes:
                errors.append(f"documented API route not in main.py: {route}")

    known_ids = set(heading_ids)
    for path in REFS.glob("*.md"):
        if path.name == "FEATURE_TREE.md":
            continue
        for fid in set(FEATURE_ID_RE.findall(read(path))):
            if fid not in known_ids:
                errors.append(f"{path.name} references unknown feature ID {fid}")

    if errors:
        print("feature-tree validation failed:")
        for item in errors:
            print(f"  - {item}")
        return 1
    print(
        f"feature-tree validation ok: {len(heading_ids)} feature IDs, "
        f"{len(live_routes)} API routes"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
