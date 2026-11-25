"""Scorer validation with KNOWN injected errors.

Each test starts from a perfect prediction derived from a ground-truth document and
injects one controlled error; the scorer must report exactly that error class. This
is the evaluator check required by the EXP-001 protocol (section "Validity").
"""

from __future__ import annotations

import copy

import pytest

from omai.scoring import normalize as nz
from omai.scoring.score import aggregate, score_document
from omai.synth.content import format_ground_truth, generate_content

PRED_KEYS = ("panel", "analyte", "value", "unit", "reference_range", "flag", "comment")


def _gt(layout: str = "L3", idx: int = 3) -> dict:
    # Content 3 contains urinalysis (duplicate analyte names) and, for this seed,
    # previous results shown in layout L3.
    c = generate_content(f"C{idx:03d}", idx, 7000 + idx)
    return format_ground_truth(c, layout, "dev", "test")


def _perfect(gt: dict) -> dict:
    return {
        "document": {k: gt["document"][k] for k in ("lab_name", "collection_date", "report_date")},
        "results": [{k: r[k] for k in PRED_KEYS} for r in gt["results"]],
        "notes": list(gt["notes"]),
    }


def _row(gt: dict, pred: dict, pred_fn) -> tuple[int, dict]:
    for i, r in enumerate(gt["results"]):
        if pred_fn(r):
            return i, pred["results"][i]
    pytest.skip("no suitable row in this GT")


def _score(gt, pred):
    return score_document(gt, pred, schema_valid=True)


def _rec(res, row_id):
    return next(r for r in res["records"] if r.get("row_id") == row_id and r["kind"] == "matched")


def test_perfect_prediction_is_perfect():
    gt = _gt()
    res = _score(gt, _perfect(gt))
    s = res["summary"]
    assert s["n_matched"] == s["n_gt"] == s["n_record_correct"] == s["n_record_exact"]
    assert s["n_hallucinated"] == s["n_duplicate"] == s["n_omitted"] == 0
    assert all(v == 0 for v in s["critical"].values())
    assert s["document_perfect"]
    assert set(s["document_fields"].values()) == {"exact"}


@pytest.mark.parametrize("layout", ["L1", "L2", "L3", "L4"])
def test_perfect_prediction_all_layouts(layout):
    for idx in (1, 2, 3, 6, 9):
        gt = _gt(layout, idx)
        s = _score(gt, _perfect(gt))["summary"]
        assert s["n_record_exact"] == s["n_gt"], (layout, idx)


def test_decimal_shift_is_critical_value_error():
    gt = _gt()
    pred = _perfect(gt)
    i, p = _row(gt, pred, lambda r: r["value_kind"] == "numeric" and "." in r["value"]
                and not r["comparator"])
    num = nz.to_decimal(p["value"])
    p["value"] = str(num * 10)
    rec = _rec(_score(gt, pred), gt["results"][i]["row_id"])
    assert rec["value_status"] == "wrong"
    assert rec["value_error"] in ("decimal_shift", "from_other_row")
    assert "value_wrong" in rec["critical"] or "misattribution" in rec["critical"]


def test_value_from_previous_result_is_misattribution():
    gt = _gt("L3")
    pred = _perfect(gt)
    i, p = _row(gt, pred, lambda r: r.get("previous_value"))
    p["value"] = gt["results"][i]["previous_value"]
    rec = _rec(_score(gt, pred), gt["results"][i]["row_id"])
    assert rec["value_error"] in ("from_previous_result", "from_other_row")
    assert rec["critical"] == ["misattribution"]


def test_value_swapped_between_rows_is_misattribution():
    gt = _gt()
    pred = _perfect(gt)
    a, b = pred["results"][0], pred["results"][1]
    a["value"], b["value"] = b["value"], a["value"]
    res = _score(gt, pred)
    for rid in (gt["results"][0]["row_id"], gt["results"][1]["row_id"]):
        assert _rec(res, rid)["critical"] == ["misattribution"]


def test_wrong_unit_scale_is_critical_but_notation_is_not():
    gt = _gt("L1")
    pred = _perfect(gt)
    i, p = _row(gt, pred, lambda r: r["unit_key"] == "10^3/uL" or r["unit_key"] == "10^9/L")
    original = p["unit"]
    p["unit"] = "K/uL" if gt["results"][i]["unit_key"] == "10^3/uL" else "x10E9/L"
    rec = _rec(_score(gt, pred), gt["results"][i]["row_id"])
    assert rec["unit_status"] == "equivalent" and rec["critical"] == []
    p["unit"] = original.replace("3", "6").replace("9", "12")
    rec = _rec(_score(gt, pred), gt["results"][i]["row_id"])
    assert rec["unit_status"] == "wrong" and "unit_wrong" in rec["critical"]


def test_reference_range_formats_and_errors():
    gt = _gt("L2")
    pred = _perfect(gt)
    i, p = _row(gt, pred, lambda r: r["ref_low"] and r["ref_high"])
    g = gt["results"][i]
    p["reference_range"] = f"{g['ref_low']} to {g['ref_high']}"
    assert _rec(_score(gt, pred), g["row_id"])["range_status"] == "equivalent"
    p["reference_range"] = f"{g['ref_low']} - {nz.to_decimal(g['ref_high']) + 1}"
    rec = _rec(_score(gt, pred), g["row_id"])
    assert rec["range_status"] == "wrong" and "range_wrong" in rec["critical"]


def test_comparator_dropped_is_value_error():
    gt = _gt()
    pred = _perfect(gt)
    pred["results"][0]["value"] = "<" + pred["results"][0]["value"]
    rec = _rec(_score(gt, pred), gt["results"][0]["row_id"])
    assert rec["value_error"] == "comparator" and rec["critical"] == ["value_wrong"]


def test_fabricated_unit_and_range_are_reported():
    gt = _gt()
    pred = _perfect(gt)
    i, p = _row(gt, pred, lambda r: r["unit"] is None and r["value_kind"] == "numeric")
    p["unit"] = "mg/dL"
    rec = _rec(_score(gt, pred), gt["results"][i]["row_id"])
    assert rec["unit_status"] == "fabricated" and not rec["record_correct"]


def test_omission_hallucination_duplicate():
    gt = _gt()
    pred = _perfect(gt)
    dropped = pred["results"].pop(2)
    pred["results"].append({**dropped, "analyte": "Lipase", "value": "33"})          # invented
    pred["results"].append(copy.deepcopy(pred["results"][0]))                         # duplicate
    s = _score(gt, pred)["summary"]
    assert s["n_omitted"] == 1 and s["n_hallucinated"] == 1 and s["n_duplicate"] == 1
    assert not s["document_perfect"]


def test_duplicate_names_resolved_by_panel_and_value():
    gt = _gt(idx=3)
    names = [r["analyte"] for r in gt["results"]]
    dups = {n for n in names if names.count(n) > 1}
    if not dups:
        pytest.skip("no duplicate analyte names in this content")
    pred = _perfect(gt)
    pred["results"].reverse()     # order must not matter
    s = _score(gt, pred)["summary"]
    assert s["n_record_exact"] == s["n_gt"]


def test_flag_notation_equivalence_and_missed_flag():
    gt = _gt("L1")
    pred = _perfect(gt)
    i, p = _row(gt, pred, lambda r: r["flag"] == "H")
    p["flag"] = "High"
    assert _rec(_score(gt, pred), gt["results"][i]["row_id"])["flag_status"] == "equivalent"
    p["flag"] = None
    rec = _rec(_score(gt, pred), gt["results"][i]["row_id"])
    assert rec["flag_status"] == "missing" and not rec["record_correct"]


def test_alias_name_is_matched_but_not_exact():
    gt = _gt("L1")
    pred = _perfect(gt)
    i, p = _row(gt, pred, lambda r: r["catalog_key"] == "HGB")
    p["analyte"] = "Haemoglobin"
    rec = _rec(_score(gt, pred), gt["results"][i]["row_id"])
    assert rec["match_tier"] == "alias" and rec["record_correct"] and not rec["record_exact"]


def test_dates_normalised():
    gt = _gt("L2")
    pred = _perfect(gt)
    pred["document"]["collection_date"] = gt["document"]["collection_date_iso"]
    s = _score(gt, pred)["summary"]
    assert s["document_fields"]["collection_date"] == "equivalent"
    pred["document"]["collection_date"] = "1999-01-01"
    assert _score(gt, pred)["summary"]["document_fields"]["collection_date"] == "wrong"


def test_unparseable_output_counts_everything_as_omitted():
    gt = _gt()
    s = score_document(gt, None, schema_valid=False, status="invalid_json")["summary"]
    assert s["n_omitted"] == s["n_gt"] and s["n_matched"] == 0


def test_aggregate_counts():
    gt = _gt()
    good = score_document(gt, _perfect(gt), True)
    bad = score_document(gt, None, False, "error")
    agg = aggregate([good["summary"], bad["summary"]], good["records"] + bad["records"])
    assert agg["n_gt_records"] == 2 * len(gt["results"])
    assert agg["detection"]["precision"] == 1.0
    assert agg["detection"]["recall"] == pytest.approx(0.5)


@pytest.mark.parametrize("a,b,eq", [
    ("x10³/µL", "10^3/uL", True), ("K/uL", "10*3/uL", True), ("10^6/uL", "10^3/uL", False),
    ("mg/dL", "mmol/L", False), ("µmol/L", "umol/L", True), ("sec", "s", True),
    ("mL/min/1.73m²", "mL/min/1.73m2", True), ("mIU/L", "uIU/mL", False),
])
def test_unit_keys(a, b, eq):
    assert (nz.unit_key(a) == nz.unit_key(b)) is eq


@pytest.mark.parametrize("s,low,high", [
    ("4.0 - 11.0", "4.0", "11.0"), ("(4.0-11.0)", "4", "11"), ("<200", None, "200"),
    ("(>60)", "60", None), ("1.005-1.030", "1.005", "1.03"), ("< 5.2", None, "5.2"),
])
def test_parse_range(s, low, high):
    r = nz.parse_range(s)
    assert r.low == (nz.to_decimal(low) if low else None)
    assert r.high == (nz.to_decimal(high) if high else None)
