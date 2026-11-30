"""Pure OCR artifact tests: no OCR runtime or model is required."""

from __future__ import annotations

import copy
import hashlib
import sys
import types
from pathlib import Path

import pytest
from PIL import Image

from omai import ocr
from omai.ocr import (
    artifact_digest,
    build_artifact,
    create_engine,
    layout_text,
    load_artifact,
    save_artifact,
    validate_artifact,
)


class FakeEngine:
    def __init__(self, model_path: Path):
        self.model_path = model_path

    def __call__(self, _path: str):
        return FakeOutput(
            boxes=[
                [[10, 10], [70, 10], [70, 20], [10, 20]],
                [[90, 10], [110, 10], [110, 20], [90, 20]],
                [[10, 35], [30, 35], [30, 45], [10, 45]],
                [[90, 35], [100, 35], [100, 45], [90, 45]],
            ],
            txts=["Analyte", "Value", "K", "4.2"],
            scores=[0.99, 0.98, 0.97, 0.96],
        )


class FakeOutput:
    def __init__(self, boxes, txts, scores):
        self.boxes, self.txts, self.scores = boxes, txts, scores


class ArrayLike:
    """Minimal NumPy-like object, without making NumPy a test dependency."""
    def __init__(self, value):
        self.value = value

    def __iter__(self):
        return iter(self.value)

    def tolist(self):
        return self.value


def _page(tmp_path: Path) -> Path:
    page = tmp_path / "page.png"
    Image.new("RGB", (120, 60), "white").save(page)
    return page


def _artifact(tmp_path: Path):
    model = tmp_path / "det.onnx"
    model.write_bytes(b"synthetic model")
    return build_artifact("C001-L1", "png", [_page(tmp_path)], engine_factory=lambda: FakeEngine(model))


def test_artifact_records_normalised_tokens_page_integrity_and_model_hash(tmp_path):
    artifact = _artifact(tmp_path)
    page = tmp_path / "page.png"
    assert artifact["pages"][0]["source_path"] == "page.png"
    assert artifact["pages"][0]["sha256"] == hashlib.sha256(page.read_bytes()).hexdigest()
    assert artifact["pages"][0]["width"] == 120 and artifact["pages"][0]["height"] == 60
    assert artifact["pages"][0]["tokens"][0]["bbox"] == [
        pytest.approx(10 / 120), pytest.approx(10 / 60), pytest.approx(70 / 120), pytest.approx(20 / 60),
    ]
    assert artifact["engine"]["models"] == [
        {"path": "det.onnx", "sha256": hashlib.sha256(b"synthetic model").hexdigest()},
    ]
    assert artifact["digest"] == artifact_digest(artifact)


def test_source_path_is_rooted_at_docs_independently_of_working_directory(tmp_path, monkeypatch):
    """Artifact provenance must not depend on where the runner was invoked."""
    model = tmp_path / "det.onnx"
    model.write_bytes(b"synthetic model")
    page = tmp_path / "dataset" / "docs" / "scan" / "C001-L1_p1.jpg"
    page.parent.mkdir(parents=True)
    Image.new("RGB", (120, 60), "white").save(page)
    elsewhere = tmp_path / "somewhere-else"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)

    artifact = build_artifact("C001-L1", "scan", [page], engine_factory=lambda: FakeEngine(model))

    assert artifact["pages"][0]["source_path"] == "docs/scan/C001-L1_p1.jpg"


def test_layout_text_is_deterministic_and_keeps_columns(tmp_path):
    artifact = _artifact(tmp_path)
    first, second = layout_text(artifact), layout_text(copy.deepcopy(artifact))
    assert first == second
    lines = first.splitlines()
    assert lines[0] == "--- page 1 ---"
    assert lines[1].index("Value") > lines[1].index("Analyte")
    assert lines[2].index("4.2") > lines[2].index("K")


def test_current_api_array_like_geometry_is_normalised_without_numpy(tmp_path):
    page = _page(tmp_path)
    model = tmp_path / "det.onnx"
    model.write_bytes(b"synthetic model")

    class ArrayEngine(FakeEngine):
        def __call__(self, _path: str):
            box = ArrayLike([ArrayLike([ArrayLike(10.0), ArrayLike(10.0)]),
                             ArrayLike([ArrayLike(70.0), ArrayLike(10.0)]),
                             ArrayLike([ArrayLike(70.0), ArrayLike(20.0)]),
                             ArrayLike([ArrayLike(10.0), ArrayLike(20.0)])])
            return FakeOutput(ArrayLike([box]), ("Analyte",), (ArrayLike(0.99),))

    artifact = build_artifact("C001-L1", "png", [page], engine_factory=lambda: ArrayEngine(model))
    assert artifact["pages"][0]["tokens"][0]["bbox"] == [
        pytest.approx(10 / 120), pytest.approx(10 / 60), pytest.approx(70 / 120), pytest.approx(20 / 60),
    ]


def test_current_api_empty_detection_is_a_valid_zero_token_page(tmp_path):
    class EmptyEngine(FakeEngine):
        def __call__(self, _path: str):
            return FakeOutput(None, None, None)

    model = tmp_path / "det.onnx"
    model.write_bytes(b"synthetic model")
    artifact = build_artifact("__blank__", "png", [_page(tmp_path)],
                              engine_factory=lambda: EmptyEngine(model))
    assert artifact["pages"][0]["tokens"] == []


def test_current_api_partially_empty_detection_is_rejected(tmp_path):
    class BrokenEngine(FakeEngine):
        def __call__(self, _path: str):
            return FakeOutput(None, [], [])

    model = tmp_path / "det.onnx"
    model.write_bytes(b"synthetic model")
    with pytest.raises(ValueError, match="mismatched"):
        build_artifact("broken", "png", [_page(tmp_path)], engine_factory=lambda: BrokenEngine(model))


def test_validator_rejects_malformed_and_absolute_source_paths(tmp_path):
    artifact = _artifact(tmp_path)
    bad = copy.deepcopy(artifact)
    bad["pages"][0]["source_path"] = "C:/not-portable/page.png"
    bad["digest"] = artifact_digest(bad)
    with pytest.raises(ValueError, match="provenance"):
        validate_artifact(bad)
    bad = copy.deepcopy(artifact)
    bad["pages"][0]["source_path"] = "../outside.png"
    bad["digest"] = artifact_digest(bad)
    with pytest.raises(ValueError, match="provenance"):
        validate_artifact(bad)
    bad = copy.deepcopy(artifact)
    bad["pages"][0]["sha256"] = "not-a-sha256"
    bad["digest"] = artifact_digest(bad)
    with pytest.raises(ValueError, match="provenance"):
        validate_artifact(bad)
    bad = copy.deepcopy(artifact)
    bad["pages"][0]["tokens"][0]["bbox"] = [0, 0, 2, 1]
    bad["digest"] = artifact_digest(bad)
    with pytest.raises(ValueError, match="normalised"):
        validate_artifact(bad)


def test_atomic_save_and_validated_load_roundtrip(tmp_path):
    artifact = _artifact(tmp_path)
    target = tmp_path / "artifacts" / "ocr.json"
    save_artifact(target, artifact)
    assert load_artifact(target) == artifact
    assert not list(target.parent.glob("*.tmp"))


def test_importing_omai_does_not_require_rapidocr(monkeypatch):
    monkeypatch.delitem(sys.modules, "rapidocr", raising=False)
    monkeypatch.delitem(sys.modules, "rapidocr_onnxruntime", raising=False)
    import omai  # noqa: F401

    assert "rapidocr" not in sys.modules
    assert "rapidocr_onnxruntime" not in sys.modules


def test_cached_engine_retains_rapidocr_package_metadata(tmp_path, monkeypatch):
    model = tmp_path / "det.onnx"
    model.write_bytes(b"synthetic model")
    engine = FakeEngine(model)
    package = types.SimpleNamespace(__name__="rapidocr", __file__=str(tmp_path / "__init__.py"))
    monkeypatch.setattr(ocr, "_default_engine", lambda: (engine, package))
    cached = create_engine()
    artifact = build_artifact("C001-L1", "png", [_page(tmp_path)], engine_factory=lambda: cached)
    assert artifact["engine"]["package"] == "rapidocr"
    assert artifact["engine"]["models"] == [
        {"path": "det.onnx", "sha256": hashlib.sha256(b"synthetic model").hexdigest()},
    ]


def _rotated_table(angle_deg: float, n_rows: int = 12) -> dict:
    """A 200-DPI A4 page with a dense two-column table, rotated like a simulated scan (labsynth: up to 1.5 deg)."""
    import math
    width, height = 1654, 2339
    theta = math.radians(angle_deg)
    cx, cy = width / 2, height / 2

    def rot(x: float, y: float) -> list[float]:
        dx, dy = x - cx, y - cy
        return [round((cx + dx * math.cos(theta) - dy * math.sin(theta)) / width, 8),
                round((cy + dx * math.sin(theta) + dy * math.cos(theta)) / height, 8)]

    tokens = []
    for i in range(n_rows):
        y = 600 + 30 * i                                   # 30 px pitch, 22 px text height
        for text, x0, x1 in ((f"Analyte{i}", 150, 400), (f"{i}.5", 700, 760), ("mmol/L", 1100, 1220)):
            poly = [rot(x0, y), rot(x1, y), rot(x1, y + 22), rot(x0, y + 22)]
            xs, ys = [p[0] for p in poly], [p[1] for p in poly]
            tokens.append({"text": text, "confidence": 0.99, "polygon": poly,
                           "bbox": [min(xs), min(ys), max(xs), max(ys)]})
    return {"number": 1, "source_path": "docs/scan/X_p1.jpg", "sha256": "0" * 64, "width": width,
            "height": height, "tokens": tokens}


@pytest.mark.parametrize("angle", [-1.5, -0.7, 0.0, 0.7, 1.5])
def test_text_lines_keep_rows_apart_on_rotated_scans(angle):
    from omai.ocr import page_skew_deg, text_lines
    page = _rotated_table(angle)
    assert abs(page_skew_deg(page) - angle) < 0.05
    lines = [[item["token"]["text"] for item in line] for line in text_lines(page)]
    assert lines == [[f"Analyte{i}", f"{i}.5", "mmol/L"] for i in range(12)]
