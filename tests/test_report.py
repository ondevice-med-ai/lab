"""omai report: strict reconciled headline, split separation, staleness, no overwrite, palette limit, old runs."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from omai.report import build_report

OLD_RUN = Path("experiments/EXP-001/runs/feasibility/20261125T144406Z_smoke-A_qwen3.5-4b-ud-q4_k_xl_848e7d")
DEV_RUN = next(Path("experiments/EXP-001/runs/dev").glob("*_A-qwen3.5-4b_dev_*"))


def _fake_run(tmp: Path, name: str, rendition_ok: dict[str, bool], split: str = "dev") -> Path:
    d = tmp / name
    (d / "predictions").mkdir(parents=True)
    (d / "scores").mkdir()
    docs, preds = [], []
    for i, (rend, ok) in enumerate(rendition_ok.items()):
        for c in ("C001", "C002"):
            docs.append({"doc_id": f"{c}-L1", "content_id": c, "content_kind": "coherent", "rendition": rend,
                         "split": split, "layout_id": "L1", "status": "ok", "schema_valid": ok, "n_gt": 10,
                         "n_record_correct": 9, "n_record_full_fidelity": 8, "n_record_core_exact": 7,
                         "n_record_row_exact": 6, "n_omitted": 1, "n_hallucinated": 0, "n_duplicate": 0,
                         "critical": {"value_wrong": 0}, "anomalies": {"n": 0}, "inconsistencies": {"n_items": 0}})
            preds.append({"doc_id": f"{c}-L1", "rendition": rend, "status": "ok", "n_pages": 2,
                          "pages": [{"wall_s": 6.0, "timings": {"predicted_n": 900, "predicted_per_second": 60.0}},
                                    {"wall_s": 4.0, "timings": {"predicted_n": 800, "predicted_per_second": 62.0}}],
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


def test_headline_is_strict_and_reconciles(tmp_path):
    a = _fake_run(tmp_path, "A-x", {"png": True, "scan": False})          # scan output schema-invalid
    tables = build_report([a], tmp_path / "out", "t", "c")
    for f in ("results.json", "results.csv", "figure.png", "report.md", "report.html"):
        assert (tmp_path / "out" / f).exists()
    rows = {r["rendition"]: r for r in tables["headline"]}
    for r in rows.values():
        assert r["correct"] + r["incorrect"] + r["omitted"] + r["rows_in_failed_jobs"] == r["gt_rows"]
    assert rows["png"]["correct_pct"] == 90.0 and rows["png"]["incorrect"] == 0 and rows["png"]["omitted"] == 2
    assert rows["scan"]["correct_pct"] == 0.0 and rows["scan"]["rows_in_failed_jobs"] == 20
    assert "90.0 [80.0-95.0]" in (tmp_path / "out" / "report.md").read_text(encoding="utf-8")
    cost = tables["cost"][0]
    assert cost["first_request_s"] == 6.0 and cost["first_document_s"] == 10.0   # single request vs document
    assert cost["median_s_per_page"] == 5.0 and cost["median_decode_tok_s"] == 61.0


def test_splits_are_never_merged(tmp_path):
    dev = _fake_run(tmp_path, "A-dev", {"png": True}, split="dev")
    hold = _fake_run(tmp_path, "A-hold", {"png": True}, split="holdout")
    tables = build_report([dev, hold], tmp_path / "out", "t", "c")
    assert {(r["configuration"], r["split"]) for r in tables["headline"]} == {("A-dev", "dev"), ("A-hold", "holdout")}
    assert "mixes splits" in (tmp_path / "out" / "report.md").read_text(encoding="utf-8")


def test_refuses_existing_dir_and_too_many_configurations(tmp_path):
    a = _fake_run(tmp_path, "A-x", {"png": True})
    (tmp_path / "exists").mkdir()
    with pytest.raises(SystemExit):
        build_report([a], tmp_path / "exists", "t", "c")
    runs = [_fake_run(tmp_path, f"A-{i}", {"png": True}) for i in range(9)]
    with pytest.raises(ValueError):
        build_report(runs, tmp_path / "out9", "t", "c")


def test_stale_scores_are_refused(tmp_path):
    from omai.scoring.cli import score_run
    run = tmp_path / "run"
    shutil.copytree(DEV_RUN, run)
    score_run(run, Path("datasets/labsynth/v0.2"))
    build_report([run], tmp_path / "ok", "t", "c")                        # fresh scores are accepted
    pred = next((run / "predictions").glob("*.json"))
    pred.write_text(pred.read_text(encoding="utf-8").replace('"status": "ok"', '"status": "error"', 1),
                    encoding="utf-8")
    with pytest.raises(SystemExit, match="stale"):
        build_report([run], tmp_path / "stale", "t", "c")


def test_old_run_shows_na(tmp_path):
    old = tmp_path / "old"
    shutil.copytree(OLD_RUN, old)
    tables = build_report([old], tmp_path / "out", "t", "c")
    assert tables["cost"][0]["median_s_per_page"] is None
    assert tables["headline"][0]["full_fidelity_pct"] is None
    assert tables["details"][0]["scores_verified"] == "legacy"
    assert "n/a" in (tmp_path / "out" / "report.md").read_text(encoding="utf-8")


def test_report_provenance_has_no_personal_paths(tmp_path):
    a = _fake_run(tmp_path, "A-x", {"png": True})
    build_report([a.resolve()], tmp_path / "out", "t", "c")
    text = (tmp_path / "out" / "results.json").read_text(encoding="utf-8")
    assert str(Path.home()) not in text and str(Path.home()).replace("\\", "/") not in text
