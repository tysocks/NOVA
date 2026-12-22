from __future__ import annotations

import argparse
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

import numpy as np


BACKEND_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_BASELINE = Path(__file__).resolve().parent / "baselines" / "ui-preview-1400x900.png"
DEFAULT_ARTIFACTS = BACKEND_ROOT.parent / ".visual-artifacts"


def _available_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _wait_for_server(port: int, timeout_s: float = 15.0) -> None:
    deadline = time.monotonic() + timeout_s
    url = f"http://127.0.0.1:{port}/health"
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1.0) as response:
                if response.status == 200:
                    return
        except OSError:
            time.sleep(0.1)
    raise RuntimeError(f"NOVA preview server did not start within {timeout_s:.0f}s")


def _capture_preview(url: str, output: Path, width: int, height: int) -> None:
    os.environ.setdefault("QT_OPENGL", "software")
    os.environ.setdefault("QTWEBENGINE_CHROMIUM_FLAGS", "--disable-gpu")

    from PySide6.QtCore import QEventLoop, QTimer, QUrl
    from PySide6.QtGui import QImage
    from PySide6.QtWidgets import QApplication
    from PySide6.QtWebEngineWidgets import QWebEngineView

    app = QApplication.instance() or QApplication(["nova-ui-visual-regression"])
    view = QWebEngineView()
    view.resize(width, height)
    view.move(-32_000, -32_000)
    view.setZoomFactor(1.0)
    view.show()

    load_loop = QEventLoop()
    load_result = {"ok": False, "finished": False}

    def on_load_finished(ok: bool) -> None:
        load_result["ok"] = bool(ok)
        load_result["finished"] = True
        load_loop.quit()

    view.loadFinished.connect(on_load_finished)
    view.load(QUrl(url))
    QTimer.singleShot(20_000, load_loop.quit)
    load_loop.exec()
    if not load_result["finished"] or not load_result["ok"]:
        raise RuntimeError(f"Failed to load visual preview at {url}")

    settle_loop = QEventLoop()
    QTimer.singleShot(750, settle_loop.quit)
    settle_loop.exec()
    app.processEvents()

    image = view.grab().toImage().convertToFormat(QImage.Format.Format_RGBA8888)
    output.parent.mkdir(parents=True, exist_ok=True)
    if not image.save(str(output), "PNG"):
        raise RuntimeError(f"Failed to save visual capture to {output}")
    view.close()
    view.deleteLater()
    app.processEvents()


def _image_array(path: Path) -> np.ndarray:
    from PySide6.QtGui import QImage

    image = QImage(str(path)).convertToFormat(QImage.Format.Format_RGBA8888)
    if image.isNull():
        raise RuntimeError(f"Could not read image {path}")
    width = image.width()
    height = image.height()
    stride = image.bytesPerLine()
    raw = np.frombuffer(image.constBits(), dtype=np.uint8, count=height * stride)
    return raw.reshape(height, stride)[:, : width * 4].reshape(height, width, 4).copy()


def _compare_images(baseline: Path, actual: Path, artifacts: Path) -> None:
    expected = _image_array(baseline)
    observed = _image_array(actual)
    if expected.shape != observed.shape:
        raise AssertionError(
            f"Visual baseline size changed: expected {expected.shape[1]}x{expected.shape[0]}, "
            f"got {observed.shape[1]}x{observed.shape[0]}"
        )

    rgb_delta = np.abs(expected[:, :, :3].astype(np.int16) - observed[:, :, :3].astype(np.int16))
    per_pixel_delta = rgb_delta.max(axis=2)
    changed_ratio = float(np.mean(per_pixel_delta > 20))
    mean_delta = float(np.mean(rgb_delta))
    if changed_ratio <= 0.01 and mean_delta <= 1.5:
        return

    from PySide6.QtGui import QImage

    artifacts.mkdir(parents=True, exist_ok=True)
    actual_artifact = artifacts / "ui-preview-actual.png"
    diff_artifact = artifacts / "ui-preview-diff.png"
    actual_artifact.write_bytes(actual.read_bytes())
    amplified = np.clip(rgb_delta * 5, 0, 255).astype(np.uint8)
    alpha = np.full((*amplified.shape[:2], 1), 255, dtype=np.uint8)
    diff_rgba = np.concatenate((amplified, alpha), axis=2)
    diff_image = QImage(
        diff_rgba.data,
        diff_rgba.shape[1],
        diff_rgba.shape[0],
        diff_rgba.strides[0],
        QImage.Format.Format_RGBA8888,
    ).copy()
    diff_image.save(str(diff_artifact), "PNG")
    raise AssertionError(
        "UI preview differs from its baseline "
        f"(changed pixels: {changed_ratio:.2%}, mean RGB delta: {mean_delta:.2f}). "
        f"Review {actual_artifact} and {diff_artifact}; update intentionally with --update."
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Capture and compare the NOVA component preview.")
    parser.add_argument("--update", action="store_true", help="Replace the committed baseline.")
    parser.add_argument("--baseline", type=Path, default=DEFAULT_BASELINE)
    parser.add_argument("--artifacts", type=Path, default=DEFAULT_ARTIFACTS)
    parser.add_argument("--width", type=int, default=1400)
    parser.add_argument("--height", type=int, default=900)
    args = parser.parse_args()

    port = _available_port()
    server = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(port)],
        cwd=BACKEND_ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        _wait_for_server(port)
        with tempfile.TemporaryDirectory(prefix="nova-ui-preview-") as temp_dir:
            actual = Path(temp_dir) / "ui-preview.png"
            _capture_preview(f"http://127.0.0.1:{port}/ui-preview", actual, args.width, args.height)
            if args.update:
                args.baseline.parent.mkdir(parents=True, exist_ok=True)
                args.baseline.write_bytes(actual.read_bytes())
                print(f"Updated visual baseline: {args.baseline}")
                return 0
            if not args.baseline.is_file():
                raise FileNotFoundError(f"Visual baseline is missing: {args.baseline}. Run with --update first.")
            _compare_images(args.baseline, actual, args.artifacts)
            print(f"Visual regression passed: {args.baseline.name}")
            return 0
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait(timeout=5)


if __name__ == "__main__":
    raise SystemExit(main())
