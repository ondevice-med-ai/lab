"""omai report: single-source artefacts, strict headline, no overwrite, palette limit, old runs."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from omai.report import build_report

OLD_RUN = Path("experiments/EXP-001/runs/feasibility/20261125T144406Z_smoke-A_qwen3.5-4b-ud-q4_k_xl_848e7d")


def _fake_new_run(tmp: Path, name: str, rendition_ok: dict[str, bool]) -> Path:
    d = tmp / name
    (d / "predictions").mkdir(parents=True)
    (d / "scores").mkdir()
    docs, preds = [], []
    for i, (rend, ok) in enumerate(rendition_ok.items()):
        for c in ("C001", "C002"):
            docs.append({"doc_id": f"{c}-L1", "content_id": c, "content_kind": "coherent", "rendition": rend,
                         "layout_id": "L1", "status": "ok" if ok else "error", "schema_valid": ok, "n_gt": 10,
                         "n_record_correct": 9, "n_record_full_fidelity": 8, "n_record_exact": 7, "n_omitted": 1,
                         "n_hallucinated": 0, "critical": {"value_wrong": 1},
                         "anomalies": {"n": 0}, "inconsistencies": {"n_items": 0}})
            preds.append({"doc_id": f"{c}-L1", "rendition": rend, "status": "ok", "n_pages": 2,
                          "timing": {"preprocess_s": 0.1, "inference_s": 9.9, "end_to_end_s": 10.0,
                                     "end_to_end_s_per_page": 5.0, "first_request_after_load": i == 0 and c == "C001",
                                     "warm_repeats_inference_s": []}})
    for p in preds:
        (d / "predictions" / f"{p['doc_id']}__{p['rendition']}.json").write_text(json.dumps(p), encoding="utf-8")
    (d / "scores" / "documents.jsonl").write_text("\n".join(json.dumps(x) for x in docs), encoding="utf-8")
    agg = {"by": {"layout_id": {"L1": {"n_record_correct": 9, "n_gt_records": 10}}},
           "uncertainty": {"by_rendition": {r: {"ci95": [0.8, 0.95]} for r in rendition_ok}}}
    (d / "scores" / "aggregate.json").write_text(json.dumps(agg), encoding="utf-8")
    run = {"run_id": f"2026_{name}", "pipeline": "A", "run_config": {"id": name}, "model_config": {"id": "m"},
           "measurements": {"load_time_s": 5.0, "vram_peak_mib_overall": 3000, "vram_delta_mib_overall": 2900,
                            "disk": {"deployment_bytes": 5e9, "model_files_bytes": 4e9},
                            "blank_control": {"n_results": 0, "n_document_fields_fabricated": 0}}}
    (d / "run.json").write_text(json.dumps(run), encoding="utf-8")
    return d


def test_report_tables_and_strict_headline(tmp_path):
    a = _fake_new_run(tmp_path, "A-x", {"png": True, "scan": False})
    b = _fake_new_run(tmp_path, "A-y", {"png": True})
    tables = build_report([a, b], tmp_path / "out", "t", "c")
    for f in ("results.json", "results.csv", "figure.png", "report.md", "report.html"):
        assert (tmp_path / "out" / f).exists()
    rows = {(r["configuration"], r["rendition"]): r for r in tables["headline"]}
    assert set(rows) == {("A-x", "png"), ("A-x", "scan"), ("A-y", "png")}
    assert rows[("A-x", "png")]["correct_pct"] == 90.0
    assert rows[("A-x", "scan")]["correct_pct"] == 0.0          # failed jobs count as all rows missed
    assert "90.0 [80.0-95.0]" in (tmp_path / "out" / "report.md").read_text(encoding="utf-8")
    cost = tables["cost"][0]
    assert cost["median_s_per_page"] == 5.0 and cost["first_request_s"] == 10.0


def test_report_refuses_existing_dir_and_too_many_configurations(tmp_path):
    a = _fake_new_run(tmp_path, "A-x", {"png": True})
    (tmp_path / "exists").mkdir()
    with pytest.raises(SystemExit):
        build_report([a], tmp_path / "exists", "t", "c")
    runs = [_fake_new_run(tmp_path, f"A-{i}", {"png": True}) for i in range(9)]
    with pytest.raises(ValueError):
        build_report(runs, tmp_path / "out9", "t", "c")


def test_report_on_old_run_shows_na(tmp_path):
    old = tmp_path / "old"
    shutil.copytree(OLD_RUN, old)
    tables = build_report([old], tmp_path / "out", "t", "c")
    assert tables["cost"][0]["median_s_per_page"] is None
    assert tables["headline"][0]["full_fidelity_pct"] is None
    assert "n/a" in (tmp_path / "out" / "report.md").read_text(encoding="utf-8")


def test_report_provenance_has_no_personal_paths(tmp_path):
    a = _fake_new_run(tmp_path, "A-x", {"png": True})
    build_report([a.resolve()], tmp_path / "out", "t", "c")
    text = (tmp_path / "out" / "results.json").read_text(encoding="utf-8")
    assert str(Path.home()) not in text and str(Path.home()).replace("\\", "/") not in text
