"""Focused environment-snapshot coverage without external hardware or network access."""

from __future__ import annotations

import hashlib
from types import SimpleNamespace

from omai import envinfo


def test_snapshot_records_ocr_packages_lock_and_battery(tmp_path, monkeypatch):
    lock = tmp_path / "uv.lock"
    lock.write_text("locked\n", encoding="utf-8", newline="\n")
    monkeypatch.setattr(envinfo, "_run", lambda command: (None, "unavailable"))
    monkeypatch.setattr(envinfo.psutil, "sensors_battery", lambda: SimpleNamespace(power_plugged=True))

    snapshot = envinfo.snapshot(tmp_path)

    assert snapshot["uv_lock_sha256"] == hashlib.sha256(lock.read_bytes()).hexdigest()
    assert snapshot["power_plugged"] is True
    for package in ("onnxruntime", "rapidocr", "pyclipper", "shapely", "pyyaml", "numpy", "pillow"):
        assert package in snapshot["packages"]
    assert "opencv-python" in snapshot["packages"] or "opencv-python-headless" in snapshot["packages"]


def test_snapshot_uses_none_when_lock_and_battery_are_unavailable(tmp_path, monkeypatch):
    monkeypatch.setattr(envinfo, "_run", lambda command: (None, "unavailable"))
    monkeypatch.setattr(envinfo.psutil, "sensors_battery", lambda: None)

    snapshot = envinfo.snapshot(tmp_path)

    assert snapshot["uv_lock_sha256"] is None
    assert snapshot["power_plugged"] is None
