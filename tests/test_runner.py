"""Runner helpers and safeguards that do not need a GPU."""

from __future__ import annotations

from pathlib import Path

import pytest

from omai.runner import _merge, _pages, _parse, _pdf_text, run

DATASET = Path("datasets/labsynth/v0.2")
RUN_CFG = Path("experiments/EXP-001/configs/runs/A-gemma4-e2b.json")


def test_parse_never_repairs():
    assert _parse('{"a": 1}') == ({"a": 1}, None)
    assert _parse('```json\n{"a": 1}\n```') == (None, "invalid_json")
    assert _parse(None) == (None, "no_output")


def test_merge_pages_in_order_and_failure_propagates():
    p1 = {"document": {"lab_name": "X", "collection_date": None}, "results": [{"analyte": "A"}],
          "notes": ["n1"], "inconsistencies": []}
    p2 = {"document": {"lab_name": None, "collection_date": "2026-01-01"}, "results": [{"analyte": "B"}],
          "notes": [], "inconsistencies": [{"analyte": "B", "description": "?"}]}
    m = _merge([p1, p2])
    assert [r["analyte"] for r in m["results"]] == ["A", "B"]
    assert m["document"] == {"lab_name": "X", "collection_date": "2026-01-01"}
    assert len(m["inconsistencies"]) == 1
    assert _merge([p1, None]) is None


def test_pages_sorted_numerically_and_pdf_text_layer():
    two_page = next(d for d in __import__("json").loads((DATASET / "manifest.json").read_text())["documents"]
                    if d["n_pages"] == 2 and d["split"] == "dev")
    pages = _pages(DATASET, two_page["doc_id"], "png")
    assert [p.stem.rsplit("_p", 1)[1] for p in pages] == ["1", "2"]
    text = _pdf_text(DATASET / "docs" / "pdf" / f"{two_page['doc_id']}.pdf")
    assert "--- page 1 ---" in text and "--- page 2 ---" in text


def test_holdout_requires_explicit_flag(tmp_path):
    with pytest.raises(SystemExit, match="allow-holdout"):
        run(RUN_CFG, DATASET, "holdout", tmp_path, None, None, allow_holdout=False, limit=None)


def test_holdout_requires_freeze_tag_and_clean_tree(tmp_path, monkeypatch):
    import omai.runner as r
    monkeypatch.setattr(r, "_git", lambda *a: " M file" if a[0] == "status" else "")
    with pytest.raises(SystemExit, match="freeze"):
        run(RUN_CFG, DATASET, "holdout", tmp_path, None, None, allow_holdout=True, limit=None)


def test_layout_text_keeps_columns_and_empty_cells():
    """Flag column empty vs filled must stay distinguishable (plain text merged 'L' into the unit)."""
    text = _pdf_text(DATASET / "docs" / "pdf" / "C004-L1.pdf", "layout")
    lines = {ln.strip().split("  ")[0]: ln for ln in text.splitlines() if "Mean Cell" in ln}
    mcv, mch = lines["Mean Cell Volume"], lines["Mean Cell Haemoglobin"]
    assert "76.5" in mcv and " L " in mcv and "fL" in mcv
    assert mcv.index("fL") == mch.index("pg")          # units aligned in the same column
    assert _pdf_text(DATASET / "docs" / "pdf" / "C004-L1.pdf", "plain") != text


def test_scorer_counts_planned_jobs_without_predictions_as_failures(tmp_path):
    """Ledger: a crash that leaves no prediction file must not shrink the denominator."""
    import json

    from omai.scoring.cli import score_run
    run_dir = tmp_path / "run"
    (run_dir / "predictions").mkdir(parents=True)
    (run_dir / "run.json").write_text(json.dumps({"output_schema": "extraction-0.2"}), encoding="utf-8")
    jobs = [{"doc_id": "C001-L1", "rendition": "png"}, {"doc_id": "C002-L1", "rendition": "png"}]
    (run_dir / "jobs.json").write_text(json.dumps({"jobs": jobs}), encoding="utf-8")
    gt = json.loads((DATASET / "gt" / "C001-L1.json").read_text(encoding="utf-8"))
    out = {"document": {k: gt["document"][k] for k in ("lab_name", "collection_date", "report_date")},
           "results": [{k: r[k] for k in ("panel", "analyte", "value", "unit", "reference_range", "flag", "comment")}
                       for r in gt["results"]], "notes": gt["notes"], "inconsistencies": []}
    (run_dir / "predictions" / "C001-L1__png.json").write_text(
        json.dumps({"doc_id": "C001-L1", "rendition": "png", "status": "ok", "output": out}), encoding="utf-8")
    agg = score_run(run_dir, DATASET)
    o = agg["strict_end_to_end"]["overall"]
    assert agg["n_planned_jobs"] == 2 and o["n_documents"] == 2 and o["n_status_ok"] == 1
    assert o["status_counts"]["missing"] == 1
    n_gt_2 = len(json.loads((DATASET / "gt" / "C002-L1.json").read_text(encoding="utf-8"))["results"])
    assert o["n_record_correct"] == len(gt["results"]) and o["n_omitted"] == n_gt_2


@pytest.mark.parametrize("kwargs", [{"docs": ["C007-L1"]}, {"limit": 1}, {"renditions": ["png"]}, {"repeats": 2}])
def test_holdout_runs_cannot_be_partial(tmp_path, kwargs):
    args = {"docs": None, "renditions": None, "limit": None, "repeats": 1} | kwargs
    with pytest.raises(SystemExit, match="complete runs only"):
        run(RUN_CFG, DATASET, "holdout", tmp_path, args["docs"], args["renditions"], allow_holdout=True,
            limit=args["limit"], repeats=args["repeats"])


def test_runtime_with_unexpected_file_is_rejected(tmp_path):
    import json

    from omai.fetch import RUNTIME_MANIFEST, sha256, verify_runtime
    (tmp_path / "llama-server").write_bytes(b"binary")
    (tmp_path / RUNTIME_MANIFEST).write_text(
        json.dumps({"files": {"llama-server": sha256(tmp_path / "llama-server")}}), encoding="utf-8")
    assert verify_runtime(tmp_path)["n_files_verified"] == 1
    (tmp_path / "injected.dll").write_bytes(b"x")
    with pytest.raises(SystemExit, match="unexpected files"):
        verify_runtime(tmp_path)
