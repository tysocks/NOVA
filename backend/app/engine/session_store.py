"""On-disk session artifacts for indexed file sources (Phase 3)."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..paths import sessions_root

SESSIONS_ROOT = sessions_root()


def ensure_sessions_root() -> Path:
    SESSIONS_ROOT.mkdir(parents=True, exist_ok=True)
    return SESSIONS_ROOT


def artifact_id_for_path(
    source_type: str,
    file_path: str,
    *,
    durability: str = "temporary",
    catalog_id: str | None = None,
) -> str:
    """Stable id for the same file path + type (re-ingest overwrites).

    Permanent lake artifacts use a distinct id so a channel-filtered ingest
    cannot replace the temporary full-file cache used by the original source.
    """
    key = f"{source_type}:{Path(file_path).resolve()}"
    if str(durability or "temporary") == "permanent":
        key = f"{key}:permanent:{catalog_id or ''}"
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:16]


def sanitize_channel_filename(channel_name: str) -> str:
    """Map channel names to safe parquet filenames."""
    safe = re.sub(r"[^\w.\-]+", "_", channel_name.replace("/", "__"))
    return safe or "channel"


def artifact_dir(artifact_id: str) -> Path:
    return ensure_sessions_root() / artifact_id


def data_dir(artifact_id: str) -> Path:
    d = artifact_dir(artifact_id) / "data"
    d.mkdir(parents=True, exist_ok=True)
    return d


def manifest_path(artifact_id: str) -> Path:
    return artifact_dir(artifact_id) / "manifest.json"


def load_manifest(artifact_id: str) -> dict[str, Any] | None:
    path = manifest_path(artifact_id)
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except Exception:
        return None


def save_manifest(artifact_id: str, manifest: dict[str, Any]) -> None:
    root = artifact_dir(artifact_id)
    root.mkdir(parents=True, exist_ok=True)
    manifest_path(artifact_id).write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def clear_session_channel_cache(artifact_id: str) -> int:
    """Delete temporary per-channel Parquet files for one artifact. Returns removed count."""
    target = artifact_dir(artifact_id) / "data"
    if not target.is_dir():
        return 0
    removed = 0
    for child in list(target.iterdir()):
        try:
            if child.is_file():
                child.unlink()
                removed += 1
        except OSError:
            continue
    return removed


def find_artifact_for_path(
    file_path: str,
    *,
    durability: str | None = "temporary",
) -> str | None:
    """Return artifact_id if a ready manifest exists for this file path.

    Defaults to temporary artifacts so a channel-filtered permanent ingest
    does not shadow the original uningested source. Pass durability=None to
    match any ready artifact, preferring temporary when both exist.
    """
    resolved = str(Path(file_path).resolve())
    root = ensure_sessions_root()
    if not root.exists():
        return None
    matches: list[tuple[str, dict[str, Any]]] = []
    for child in root.iterdir():
        if not child.is_dir():
            continue
        manifest = load_manifest(child.name)
        if not manifest:
            continue
        if manifest.get("status") != "ready":
            continue
        try:
            stored = str(Path(str(manifest.get("file_path", ""))).resolve())
        except Exception:
            continue
        if stored != resolved:
            continue
        matches.append((child.name, manifest))
    if not matches:
        return None
    if durability is not None:
        want = str(durability)
        for artifact_id, manifest in matches:
            if str(manifest.get("durability") or "temporary") == want:
                return artifact_id
        return None
    for artifact_id, manifest in matches:
        if str(manifest.get("durability") or "temporary") == "temporary":
            return artifact_id
    return matches[0][0]


def clear_temporary_sessions() -> int:
    """Delete all temporary session Parquet caches. Returns removed artifact count."""
    import shutil

    root = Path(SESSIONS_ROOT)
    if not root.exists():
        return 0
    removed = 0
    for child in list(root.iterdir()):
        try:
            if child.is_dir():
                shutil.rmtree(child, ignore_errors=True)
                removed += 1
            else:
                child.unlink(missing_ok=True)
        except Exception:
            continue
    return removed


def clear_local_catalog_db() -> None:
    """Reset the system local DuckDB catalog file used for temporary ingest metadata."""
    path = Path(SESSIONS_ROOT).parent / ".nova_catalog.duckdb"
    # Prefer the catalog_store default path when available.
    try:
        from .catalog_store import DEFAULT_CATALOG_DB_PATH

        path = Path(DEFAULT_CATALOG_DB_PATH)
    except Exception:
        pass
    for candidate in (path, Path(str(path) + ".wal")):
        try:
            if candidate.exists():
                candidate.unlink()
        except Exception:
            continue


def initial_manifest(
    *,
    artifact_id: str,
    source_type: str,
    file_path: str,
    units_in_headers: bool,
    units_in_row: bool = False,
    time_index_channel: str | None = None,
) -> dict[str, Any]:
    return {
        "artifact_id": artifact_id,
        "status": "running",
        "source_type": source_type,
        "file_path": str(Path(file_path).resolve()),
        "run_code": Path(file_path).stem,
        "test_run_id": 1,
        "units_in_headers": units_in_headers,
        "units_in_row": units_in_row,
        "time_index_channel": time_index_channel,
        "time_bounds": None,
        "channels": [],
        "error": None,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
