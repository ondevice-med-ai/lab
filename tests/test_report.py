"""omai report: strict reconciled headline, split separation, staleness, no overwrite, palette limit, old runs,
provenance levels, publication mode."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from omai.report import build_report, load_run

OLD_RUN = Path("tests/fixtures/runs/20261125T144406Z_smoke-A_qwen3.5-4b-ud-q4_k_xl_848e7d")   # legacy scores
DEV_RUN = next(Path("tests/fixtures/runs").glob("*_A-qwen3.5-4b_dev_*"))   # real pipeline-A dev run


def _fake_run(tmp: Path, name: str, rendition_ok: dict[str, bool], split: str = "dev",
              n_clusters: int = 6) -> Path:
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
           "uncertainty": {"by_rendition": {r: {"ci95": [0.8, 0.95], "n_clusters": n_clusters}
                                           for r in rendition_ok}}}
    (d / "scores" / "aggregate.json").write_text(json.dumps(agg), encoding="utf-8")
    run = {"run_id": f"2026_{name}", "pipeline": "A", "run_config": {"id": name}, "model_config": {"id": "m"},
           "measurements": {"load_time_s": 5.0, "vram_peak_mib_overall": 3000, "vram_delta_mib_overall": 2900,
                            "disk": {"deployment_bytes": 5e9, "model_files_bytes": 4e9},
                            "blank_control": {"n_results": 0, "n_document_fields_fabricated": 0}}}
    (d / "run.json").write_text(json.dumps(run), encoding="utf-8")
    return d


def test_headline_is_strict_and_reconciles(tmp_path):
    a = _fake_run(tmp_path, "A-x", {"png": True, "scan": False})          # scan output schema-invalid
    tables = build_report([a], tmp_path / "out", "t", "c", allow_legacy=True)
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


def test_no_interval_is_shown_with_too_few_contents(tmp_path):
    a = _fake_run(tmp_path, "A-x", {"png": True}, n_clusters=2)
    row = build_report([a], tmp_path / "out", "t", "c", allow_legacy=True)["headline"][0]
    assert row["correct_pct_ci"] == "90.0" and "[" not in row["correct_pct_ci"]


def test_splits_are_never_merged(tmp_path):
    dev = _fake_run(tmp_path, "A-dev", {"png": True}, split="dev")
    hold = _fake_run(tmp_path, "A-hold", {"png": True}, split="holdout")
    tables = build_report([dev, hold], tmp_path / "out", "t", "c", allow_legacy=True)
    assert {(r["configuration"], r["split"]) for r in tables["headline"]} == {("A-dev", "dev"), ("A-hold", "holdout")}
    assert "mixes splits" in (tmp_path / "out" / "report.md").read_text(encoding="utf-8")


def test_refuses_existing_dir_and_too_many_configurations(tmp_path):
    a = _fake_run(tmp_path, "A-x", {"png": True})
    (tmp_path / "exists").mkdir()
    with pytest.raises(SystemExit):
        build_report([a], tmp_path / "exists", "t", "c", allow_legacy=True)
    runs = [_fake_run(tmp_path, f"A-{i}", {"png": True}) for i in range(9)]
    with pytest.raises(ValueError):
        build_report(runs, tmp_path / "out9", "t", "c", allow_legacy=True)


def _scored_copy(tmp_path: Path, dataset: Path = Path("datasets/labsynth/v1")) -> Path:
    from omai.scoring.cli import score_run
    run = tmp_path / "run"
    shutil.copytree(DEV_RUN, run)
    score_run(run, dataset)
    return run


@pytest.mark.parametrize("tamper", ["prediction", "documents", "run_json", "aggregate"])
def test_report_refuses_any_break_in_the_provenance_chain(tmp_path, tamper):
    run = _scored_copy(tmp_path)
    assert build_report([run], tmp_path / "ok", "t", "c")["details"][0]["scores_verified"].startswith("yes")
    target = {"prediction": next((run / "predictions").glob("*.json")),
              "documents": run / "scores" / "documents.jsonl", "run_json": run / "run.json",
              "aggregate": run / "scores" / "aggregate.json"}[tamper]
    target.write_text(target.read_text(encoding="utf-8").replace("0", "1", 1), encoding="utf-8")
    with pytest.raises(SystemExit, match="unverifiable scores"):
        build_report([run], tmp_path / "out", "t", "c")


def test_report_refuses_scores_whose_ground_truth_was_modified(tmp_path):
    ds = tmp_path / "dataset"
    shutil.copytree("datasets/labsynth/v1", ds, ignore=shutil.ignore_patterns("docs"))
    run = _scored_copy(tmp_path, ds)
    used = json.loads((run / "jobs.json").read_text(encoding="utf-8"))["jobs"][0]["doc_id"]
    gt = ds / "gt" / f"{used}.json"                     # a ground-truth file actually read by the scorer
    gt.write_text(gt.read_text(encoding="utf-8").replace('"value": "', '"value": "9', 1), encoding="utf-8")
    with pytest.raises(SystemExit, match="unverifiable scores"):
        build_report([run], tmp_path / "out", "t", "c")


def test_scorer_refuses_unversioned_mismatched_or_modified_datasets(tmp_path):
    from omai.scoring.cli import score_run
    run = tmp_path / "run"
    shutil.copytree(DEV_RUN, run)
    no_manifest = tmp_path / "no_manifest"
    shutil.copytree("datasets/labsynth/v1/gt", no_manifest / "gt")
    with pytest.raises(SystemExit, match="no manifest.json"):
        score_run(run, no_manifest)
    other = tmp_path / "other"
    shutil.copytree("datasets/labsynth/v1", other, ignore=shutil.ignore_patterns("docs"))
    (other / "manifest.json").write_text((other / "manifest.json").read_text(encoding="utf-8") + " ",
                                         encoding="utf-8")
    with pytest.raises(SystemExit, match="differs from the one recorded by the run"):
        score_run(run, other)
    modified = tmp_path / "modified"
    shutil.copytree("datasets/labsynth/v1", modified, ignore=shutil.ignore_patterns("docs"))
    run_meta = run / "run.json"
    gt_name = next(iter(__import__("json").loads((run / "jobs.json").read_text())["jobs"]))["doc_id"]
    gt = modified / "gt" / f"{gt_name}.json"
    gt.write_text(gt.read_text(encoding="utf-8").replace('"value": "', '"value": "9', 1), encoding="utf-8")
    assert run_meta.exists()
    with pytest.raises(SystemExit, match="modified ground truth"):
        score_run(run, modified)


def test_old_run_shows_na(tmp_path):
    old = tmp_path / "old"
    shutil.copytree(OLD_RUN, old)
    tables = build_report([old], tmp_path / "out", "t", "c", allow_legacy=True)
    assert tables["cost"][0]["median_s_per_page"] is None
    assert tables["headline"][0]["full_fidelity_pct"] is None
    assert tables["details"][0]["scores_verified"].startswith("legacy")
    assert "n/a" in (tmp_path / "out" / "report.md").read_text(encoding="utf-8")


def test_report_provenance_has_no_personal_paths(tmp_path):
    a = _fake_run(tmp_path, "A-x", {"png": True})
    build_report([a.resolve()], tmp_path / "out", "t", "c", allow_legacy=True)
    text = (tmp_path / "out" / "results.json").read_text(encoding="utf-8")
    assert str(Path.home()) not in text and str(Path.home()).replace("\\", "/") not in text


def test_load_run_forwards_dataset_override_to_score_verification(tmp_path, monkeypatch):
    run = _fake_run(tmp_path, "A-x", {"png": True})
    dataset = tmp_path / "dataset"
    dataset.mkdir()
    received = {}

    def verify(run_dir, *, allow_legacy, dataset):
        received.update(run_dir=run_dir, allow_legacy=allow_legacy, dataset=dataset)
        return None

    monkeypatch.setattr("omai.report.verify_scores", verify)
    load_run(run, allow_legacy=True, dataset=dataset)
    assert received == {"run_dir": run, "allow_legacy": True, "dataset": dataset}


# --------------------------------------------------------------------------- new: provenance levels

def test_report_default_requires_score_manifests(tmp_path):
    """Without --allow-legacy, report refuses runs without score manifests."""
    a = _fake_run(tmp_path, "A-x", {"png": True})
    with pytest.raises(SystemExit, match="allow-legacy"):
        build_report([a], tmp_path / "out", "t", "c")


def test_scored_run_shows_scores_only_provenance(tmp_path):
    """A properly scored run without input_documents shows 'scores only' provenance."""
    run = _scored_copy(tmp_path)
    tables = build_report([run], tmp_path / "out", "t", "c")
    det = tables["details"][0]
    assert det["scores_verified"].startswith("yes")
    assert "scores only" in det["scores_verified"]
    assert det["input_docs_verified"] == "not recorded"


def test_publication_requires_full_provenance(tmp_path):
    """--publication refuses runs without end-to-end verified provenance."""
    a = _fake_run(tmp_path, "A-x", {"png": True})
    # Even with allow_legacy, publication requires verified provenance
    with pytest.raises(SystemExit, match="publication"):
        build_report([a], tmp_path / "out", "t", "c", publication=True, allow_legacy=True)


def test_publication_refuses_scores_only(tmp_path):
    """--publication refuses properly scored runs that lack input document verification."""
    run = _scored_copy(tmp_path)
    with pytest.raises(SystemExit, match="publication.*input document"):
        build_report([run], tmp_path / "out", "t", "c", publication=True)


def test_results_json_includes_provenance_verification(tmp_path):
    """results.json includes provenance_verification metadata."""
    a = _fake_run(tmp_path, "A-x", {"png": True})
    build_report([a], tmp_path / "out", "t", "c", allow_legacy=True)
    results = json.loads((tmp_path / "out" / "results.json").read_text(encoding="utf-8"))
    assert "provenance_verification" in results
    pv = results["provenance_verification"][0]
    assert pv["scores_verified"] is False  # fake run has no manifest
    assert pv["publication_eligible"] is False


def test_cost_row_handles_new_disk_fields(tmp_path):
    """Cost table includes model_runtime_gb when present, None when absent."""
    a = _fake_run(tmp_path, "A-x", {"png": True})
    tables = build_report([a], tmp_path / "out", "t", "c", allow_legacy=True)
    cost = tables["cost"][0]
    assert cost["model_runtime_gb"] is None  # fake run doesn't have model_runtime_bytes
    assert cost["deployment_gb"] is not None


def test_report_marks_unattempted_c_fields_and_counts_cost_exclusions(tmp_path):
    c = _fake_run(tmp_path, "C-x", {"png": True})
    run_path = c / "run.json"
    run = json.loads(run_path.read_text(encoding="utf-8"))
    run["pipeline"] = "C-ocr-rules"
    run_path.write_text(json.dumps(run), encoding="utf-8")
    pred_path = next((c / "predictions").glob("*.json"))
    pred = json.loads(pred_path.read_text(encoding="utf-8"))
    pred["pages"][0]["finish_reason"] = "length"
    pred_path.write_text(json.dumps(pred), encoding="utf-8")
    failed = {**pred, "doc_id": "failed-L1", "status": "timeout"}
    (c / "predictions" / "failed-L1__png.json").write_text(json.dumps(failed), encoding="utf-8")
    docs = [json.loads(x) for x in (c / "scores" / "documents.jsonl").read_text(encoding="utf-8").splitlines()]
    anomaly = {"n": 1, "row_flagged": 1, "panel_flagged": 0, "faithful": 1, "corrected": 0,
               "other_error": 0, "omitted": 0, "faithful_and_row_flagged": 1, "corrected_silently": 0}
    items = {"n_items": 1, "n_items_row": 1, "n_items_panel": 0, "n_items_redundant": 0,
             "n_false_alarms": 0, "n_items_on_anomalies": 1}
    docs.append({**docs[0], "doc_id": "X001-L1", "content_id": "X001", "content_kind": "anomalous",
                 "anomalies": anomaly, "inconsistencies": items})
    (c / "scores" / "documents.jsonl").write_text("\n".join(json.dumps(d) for d in docs), encoding="utf-8")
    tables = build_report([c], tmp_path / "out", "t", "c", allow_legacy=True)
    anomalies = tables["anomalies"][0]
    assert anomalies["row_flagged"] is None and anomalies["panel_flagged"] is None
    assert anomalies["faithful_and_row_flagged"] is None and anomalies["corrected_silently"] == 0
    assert anomalies["items_row"] is None and anomalies["false_alarms_coherent"] is None
    assert tables["details"][0]["comment_ok_pct"] is None
    assert tables["details"][0]["docs_full_fidelity"] is None
    assert not any(k.startswith("errors_from_") for row in tables["headline"] for k in row)
    assert tables["cost"][0]["jobs_not_ok"] == 1 and tables["cost"][0]["requests_truncated"] == 2
    assert "n/a = not attempted by design (C extracts result rows only)." in (tmp_path / "out" / "report.md").read_text(
        encoding="utf-8"
    )


def test_anomaly_table_is_strict_and_report_has_a_manifest(tmp_path):
    a = _fake_run(tmp_path, "A-x", {"png": True})
    docs = [json.loads(x) for x in (a / "scores" / "documents.jsonl").read_text(encoding="utf-8").splitlines()]
    anomalies = {"n": 2, "row_flagged": 2, "panel_flagged": 0, "faithful": 2, "corrected": 0, "other_error": 0,
                 "omitted": 0, "faithful_and_row_flagged": 2, "corrected_silently": 0}
    items = {"n_items": 2, "n_items_row": 2, "n_items_panel": 0, "n_items_redundant": 0, "n_false_alarms": 0,
             "n_items_on_anomalies": 2}
    for ok in (True, False):                     # same credit claimed by a valid and an invalid job
        docs.append({**docs[0], "doc_id": f"X00{int(ok)}-L1", "content_id": f"X00{int(ok)}",
                     "content_kind": "anomalous", "schema_valid": ok, "anomalies": anomalies,
                     "inconsistencies": items})
    (a / "scores" / "documents.jsonl").write_text("\n".join(json.dumps(d) for d in docs), encoding="utf-8")
    row = build_report([a], tmp_path / "out", "t", "c", allow_legacy=True)["anomalies"][0]
    assert row["n"] == 4 and row["row_flagged"] == 2 and row["faithful"] == 2 and row["omitted"] == 2
    m = json.loads((tmp_path / "out" / "manifest.json").read_text(encoding="utf-8"))
    assert m["report_code"]["file"] == "report.py" and "results.json" in m["outputs"]


FROZEN = {"scorer_version": "1.0.0", "scorer_code_sha256": "s1", "output_schema": "x", "schema_sha256": "h1"}


def _official(tmp_path, cid, commit, *, status="completed", run_id=None, reserve=True, plan=("A-x", "B-x"),
              scored_with="s1"):
    """A fake official run: reservation, frozen scorer and plan in run.json, score manifest of the scorer used."""
    run_id = run_id or f"20260101T000000Z_{cid}_holdout_aaaaaa"
    if reserve:
        res_dir = tmp_path / "_reservations"
        res_dir.mkdir(exist_ok=True)
        (res_dir / f"{commit}__{cid}.json").write_text(json.dumps(
            {"config_id": cid, "freeze_commit": commit, "run_id": run_id, "status": status}), encoding="utf-8")
    (tmp_path / run_id / "scores").mkdir(parents=True, exist_ok=True)
    (tmp_path / run_id / "scores" / "manifest.json").write_text(json.dumps(
        {"scorer_code_sha256": scored_with, "schema_sha256": "h1"}), encoding="utf-8")
    freeze = {"commit": commit, "scoring": FROZEN,
              "official_plan": {"path": "plan.json", "sha256": "p-" + "-".join(plan), "config_ids": list(plan)}}
    return {"dir": tmp_path / run_id,
            "run": {"official": True, "run_id": run_id, "run_config": {"id": cid}, "freeze": freeze}}


def test_publication_accepts_one_official_run_per_configuration_and_freeze(tmp_path):
    from omai.report import _check_official_runs

    attempts = _check_official_runs([_official(tmp_path, "A-x", "c1"), _official(tmp_path, "B-x", "c1")])
    assert {(a["config_id"], a["included_in_report"]) for a in attempts} == {("A-x", True), ("B-x", True)}
    with pytest.raises(SystemExit, match="different or missing freeze"):
        _check_official_runs([_official(tmp_path, "A-x", "c1"), _official(tmp_path, "B-x", "c2")])
    one = _official(tmp_path, "A-x", "c1")
    with pytest.raises(SystemExit, match="more than one official run"):
        _check_official_runs([one, one])
    assert _check_official_runs([{"dir": tmp_path / "d", "run": {"official": False}}]) == []


def test_publication_refuses_missing_mismatched_or_unfinished_reservations(tmp_path):
    from omai.report import _check_official_runs

    with pytest.raises(SystemExit, match="^--publication: no reservation"):
        _check_official_runs([_official(tmp_path, "A-x", "c1", reserve=False)])
    mismatched = _official(tmp_path, "B-x", "c1")
    mismatched["run"]["run_id"] = "another-run"
    with pytest.raises(SystemExit, match="^--publication: reservation .* belongs to run"):
        _check_official_runs([mismatched])
    with pytest.raises(SystemExit, match="^--publication: reservation .* status 'aborted'"):
        _check_official_runs([_official(tmp_path, "C-x", "c1", status="aborted")])


def test_publication_discloses_reservations_of_configurations_not_in_the_report(tmp_path):
    from omai.report import _check_official_runs

    included = _official(tmp_path, "A-x", "c1")
    _official(tmp_path, "B-x", "c1", status="aborted")
    _official(tmp_path, "A-x", "c0")                              # another freeze: not listed
    attempts = _check_official_runs([included])
    by_id = {a["config_id"]: a for a in attempts}
    assert set(by_id) == {"A-x", "B-x"}
    assert by_id["B-x"]["status"] == "aborted" and by_id["B-x"]["included_in_report"] is False
    assert by_id["A-x"]["included_in_report"] is True
    (tmp_path / "_reservations" / "c1__D-x.json").write_text("{truncated", encoding="utf-8")
    by_id = {a["config_id"]: a for a in _check_official_runs([included])}
    assert by_id["D-x"]["status"] == "unreadable" and by_id["D-x"]["included_in_report"] is False


def test_publication_requires_a_terminal_attempt_for_every_planned_configuration(tmp_path):
    from omai.report import _check_official_runs

    plan = ("A-x", "B-x", "C-x")
    runs = [_official(tmp_path, "A-x", "c1", plan=plan), _official(tmp_path, "B-x", "c1", plan=plan)]
    with pytest.raises(SystemExit, match=r"^--publication: planned configurations .*\['C-x'\]"):
        _check_official_runs(runs)                                 # C-x never started: not publishable
    _official(tmp_path, "C-x", "c1", plan=plan, status="aborted")
    attempts = _check_official_runs(runs)                          # every arm attempted: a sub-report is fine
    assert {a["config_id"]: a["status"] for a in attempts}["C-x"] == "aborted"
    with pytest.raises(SystemExit, match="missing or different official plan"):
        _check_official_runs([runs[0], _official(tmp_path, "B-x", "c1", plan=("A-x", "B-x"))])


def test_publication_refuses_scores_from_a_scorer_other_than_the_frozen_one(tmp_path):
    from omai.report import _check_official_runs

    rescored = _official(tmp_path, "A-x", "c1", scored_with="s2")
    _official(tmp_path, "B-x", "c1")
    with pytest.raises(SystemExit, match="^--publication: official run .* scorer_code_sha256 other than"):
        _check_official_runs([rescored])
    unfrozen = _official(tmp_path, "A-x", "c1", run_id="r-unfrozen")
    del unfrozen["run"]["freeze"]["scoring"]
    with pytest.raises(SystemExit, match="records no frozen scorer"):
        _check_official_runs([unfrozen])


def test_publication_requires_identical_ocr_across_ocr_families():
    from omai.report import _check_shared_ocr

    def r(rid, pipeline, digest):
        return {"run": {"run_id": rid, "pipeline": pipeline, "split": "holdout", "ocr_lines_version": "v",
                        "ocr_artifacts": {"C007-L1__scan": {"digest": digest}}}}
    _check_shared_ocr([r("b", "B-OCR", "d1"), r("c", "C-ocr-rules", "d1")])
    with pytest.raises(SystemExit, match="did not read the same OCR"):
        _check_shared_ocr([r("b", "B-OCR", "d1"), r("c", "C-ocr-rules", "d2")])
