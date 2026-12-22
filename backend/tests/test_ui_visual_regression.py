from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest


VISUAL_SCRIPT = Path(__file__).resolve().parent / "visual" / "ui_preview_regression.py"


@pytest.mark.skipif(
    os.environ.get("NOVA_RUN_VISUAL_TESTS") != "1",
    reason="Set NOVA_RUN_VISUAL_TESTS=1 to run Qt WebEngine pixel regression.",
)
def test_ui_component_preview_matches_baseline(tmp_path: Path) -> None:
    result = subprocess.run(
        [sys.executable, str(VISUAL_SCRIPT), "--artifacts", str(tmp_path / "visual-artifacts")],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0, result.stdout + result.stderr
