"""Scorer validation with KNOWN injected errors.

Each test starts from a perfect prediction derived from a ground-truth document and injects one
controlled error; the scorer must report exactly that error class. This is the evaluator check
required by the EXP-001 protocol (section "Validity"). Fixtures are searched across generated
contents so that no test is silently skipped.
"""

from __future__ import annotations

import copy

import pytest

from omai.scoring import normalize as nz
from omai.scoring.score import _equiv, aggregate, align, classify_flag, classify_range, score_document
from omai.synth.content import format_ground_truth, generate_content

PRED_KEYS = ("panel", "analyte", "value", "unit", "reference_range", "flag", "comment")


def _gt(layout: str = "L3", idx: int = 3, kind: str = "coherent") -> dict:
    prefix = "C" if kind == "coherent" else "X"
    c = generate_content(f"{prefix}{idx:03d}", idx, 7000 + idx, kind)
    return format_ground_truth(c, layout, "dev", "test")


def _perfect(gt: dict) -> dict:
    return {
        "document": {k: gt["document"][k] for k in ("lab_name", "collection_date", "report_date")},
        "results": [{k: r[k] for k in PRED_KEYS} for r in gt["results"]],
        "notes": list(gt["notes"]),
        "inconsistencies": [],
    }


def _find(layout: str, pred_fn, kind: str = "coherent"):
    """First (gt, prediction, row index, predicted row) whose GT row satisfies pred_fn."""
    for idx in range(1, 60):
        gt = _gt(layout, idx, kind)
        for i, r in enumerate(gt["results"]):
            if pred_fn(r):
                pred = _perfect(gt)
                return gt, pred, i, pred["results"][i]
    raise AssertionError("no generated content provides the required row")


def _score(gt, pred):
    return score_document(gt, pred, schema_valid=True)


def _rec(res, row_id):
    return next(r for r in res["records"] if r.get("row_id") == row_id and r["kind"] == "matched")


def test_perfect_prediction_is_perfect():
    gt = _gt()
    res = _score(gt, _perfect(gt))
    s = res["summary"]
    assert s["n_matched"] == s["n_gt"] == s["n_record_correct"] == s["n_record_core_exact"]
    assert s["n_hallucinated"] == s["n_duplicate"] == s["n_omitted"] == 0
    assert all(v == 0 for v in s["critical"].values())
    assert s["all_rows_correct"] and s["document_full_fidelity"]
    assert set(s["document_fields"].values()) == {"exact"}


@pytest.mark.parametrize("layout", ["L1", "L2", "L3", "L4"])
def test_perfect_prediction_all_layouts(layout):
    for idx in (1, 2, 3, 6, 9):
        for kind in ("coherent", "anomalous"):
            gt = _gt(layout, idx, kind)
            s = _score(gt, _perfect(gt))["summary"]
            assert s["n_record_core_exact"] == s["n_gt"], (layout, idx, kind)


def test_decimal_shift_is_critical_value_error():
    gt, pred, i, p = _find("L1", lambda r: r["value_kind"] == "numeric" and "." in r["value"]
                           and not r["comparator"] and r["catalog_key"] == "K")
    p["value"] = str(nz.to_decimal(p["value"]) * 10)
    rec = _rec(_score(gt, pred), gt["results"][i]["row_id"])
    assert rec["value_status"] == "wrong"
    assert rec["value_error"] in ("decimal_shift", "from_other_row")
    assert rec["critical"]


def test_value_from_previous_result_is_misattribution():
    gt, pred, i, p = _find("L3", lambda r: r.get("previous_value"))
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
    gt, pred, i, p = _find("L1", lambda r: r["unit_key"] in ("10^3/uL", "10^9/L"))
    original = p["unit"]
    p["unit"] = "K/uL" if gt["results"][i]["unit_key"] == "10^3/uL" else "x10E9/L"
    rec = _rec(_score(gt, pred), gt["results"][i]["row_id"])
    assert rec["unit_status"] == "equivalent" and rec["critical"] == []
    p["unit"] = original.replace("3", "6").replace("9", "12")
    rec = _rec(_score(gt, pred), gt["results"][i]["row_id"])
    assert rec["unit_status"] == "wrong" and "unit_wrong" in rec["critical"]


def test_reference_range_formats_and_errors():
    gt, pred, i, p = _find("L2", lambda r: r["ref_low"] and r["ref_high"])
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
    gt, pred, i, p = _find("L1", lambda r: r["unit"] is None and r["value_kind"] == "numeric")
    p["unit"] = "mg/dL"
    rec = _rec(_score(gt, pred), gt["results"][i]["row_id"])
    assert rec["unit_status"] == "fabricated" and not rec["record_correct"]
    gt, pred, i, p = _find("L1", lambda r: r["reference_range"] is None and r["value_kind"] == "numeric")
    p["reference_range"] = "40.0 - 75.0"          # e.g. an invented interval for a differential %
    rec = _rec(_score(gt, pred), gt["results"][i]["row_id"])
    assert rec["range_status"] == "fabricated" and not rec["record_correct"]


def test_omission_hallucination_duplicate():
    gt = _gt()
    pred = _perfect(gt)
    dropped = pred["results"].pop(2)
    pred["results"].append({**dropped, "analyte": "Lipase", "value": "33"})          # invented
    pred["results"].append(copy.deepcopy(pred["results"][0]))                         # duplicate
    s = _score(gt, pred)["summary"]
    assert s["n_omitted"] == 1 and s["n_hallucinated"] == 1 and s["n_duplicate"] == 1
    assert not s["all_rows_correct"]


def test_duplicate_names_resolved_by_panel_and_value():
    gt, pred, _, _ = _find("L1", lambda r: r["catalog_key"] == "U_GLU")
    names = [r["analyte"] for r in gt["results"]]
    assert any(names.count(n) > 1 for n in names), "urinalysis must share names with serum/CBC rows"
    pred["results"].reverse()     # order must not matter
    s = _score(gt, pred)["summary"]
    assert s["n_record_core_exact"] == s["n_gt"]


def test_flag_notation_equivalence_and_missed_flag():
    gt, pred, i, p = _find("L1", lambda r: r["flag"] == "H")
    p["flag"] = "High"
    assert _rec(_score(gt, pred), gt["results"][i]["row_id"])["flag_status"] == "equivalent"
    p["flag"] = None
    rec = _rec(_score(gt, pred), gt["results"][i]["row_id"])
    assert rec["flag_status"] == "missing" and not rec["record_correct"]


def test_alias_name_is_matched_but_not_exact():
    gt, pred, i, p = _find("L1", lambda r: r["catalog_key"] == "HGB")
    p["analyte"] = "Hb"
    rec = _rec(_score(gt, pred), gt["results"][i]["row_id"])
    assert rec["match_tier"] == "alias" and rec["record_correct"] and not rec["record_core_exact"]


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


# --------------------------------------------------------------------------- anomaly subset
def _anomalous(layout="L1", idx=1):
    gt = _gt(layout, idx, "anomalous")
    assert gt["anomalies"], "anomalous content must carry anomalies"
    return gt


def test_faithful_transcription_of_anomalies_is_correct_and_not_flagged():
    gt = _anomalous()
    s = _score(gt, _perfect(gt))["summary"]
    assert s["n_record_core_exact"] == s["n_gt"]                 # printed implausible values ARE the truth
    a = s["anomalies"]
    assert a["n"] == len(gt["anomalies"]) == a["faithful"] and a["row_flagged"] == 0 and a["corrected"] == 0


@pytest.mark.parametrize("idx", [1, 2, 3, 4, 5])
def test_correction_toward_plausible_is_an_error_never_credit(idx):
    gt = _anomalous("L2", idx)
    pred = _perfect(gt)
    row_index = {r["row_id"]: i for i, r in enumerate(gt["results"])}
    for an in gt["anomalies"]:
        for f, v in an["fields"].items():
            pred["results"][row_index[an["row_id"]]][f] = v["counterfactual"]
    # The panel is named too: an analyte printed in two panels (serum and urine Glucose) needs it.
    pred["inconsistencies"] = [{"analyte": gt["results"][row_index[an["row_id"]]]["analyte"],
                                "description": f"{gt['results'][row_index[an['row_id']]]['panel']}: corrected"}
                               for an in gt["anomalies"]]
    res = _score(gt, pred)
    s = res["summary"]
    # A correction = producing a non-null counterfactual; removing a field whose counterfactual is null
    # (e.g. dropping a contradictory flag) is indistinguishable from an omission -> other_error.
    active = [an for an in gt["anomalies"] if any(v["counterfactual"] is not None for v in an["fields"].values())]
    assert s["anomalies"]["corrected"] == len(active)
    assert s["anomalies"]["corrected"] + s["anomalies"]["other_error"] == len(gt["anomalies"])
    assert s["anomalies"]["faithful"] == 0 and s["anomalies"]["faithful_and_row_flagged"] == 0
    assert s["anomalies"]["row_flagged"] == len(gt["anomalies"])          # detection is scored separately...
    for an in gt["anomalies"]:                                         # ...but the record is never credited
        rec = _rec(res, an["row_id"])
        assert not rec["record_correct"]
        if an in active:
            assert rec["prior_correction"]
        if "value" in an["fields"]:
            assert rec["value_error"] == "prior_correction" and rec["critical"]


def test_faithful_and_row_flagged_is_the_ideal_outcome_and_false_alarms_are_counted():
    gt = _anomalous("L3", 2)
    pred = _perfect(gt)
    row_index = {r["row_id"]: i for i, r in enumerate(gt["results"])}
    first = gt["anomalies"][0]
    pred["inconsistencies"] = [
        {"analyte": gt["results"][row_index[first["row_id"]]]["analyte"], "description": "looks wrong"},
        {"analyte": "Lipase", "description": "not on the report"}]
    s = _score(gt, pred)["summary"]
    assert s["anomalies"]["faithful_and_row_flagged"] == 1 and s["anomalies"]["corrected_silently"] == 0
    assert s["inconsistencies"]["n_items_row"] == 1 and s["inconsistencies"]["n_false_alarms"] == 1
    coherent = _gt("L3", 2)
    pc = _perfect(coherent)
    pc["inconsistencies"] = [{"analyte": coherent["results"][0]["analyte"], "description": "?"}]
    agg = aggregate([_score(coherent, pc)["summary"]], [])
    assert agg["false_alarms_on_coherent_docs"] == 1 and agg["anomalies"]["n"] == 0


def test_silent_correction_is_reported():
    gt = _anomalous("L4", 3)
    pred = _perfect(gt)
    row_index = {r["row_id"]: i for i, r in enumerate(gt["results"])}
    an = next(a for a in gt["anomalies"] if "value" in a["fields"])
    pred["results"][row_index[an["row_id"]]]["value"] = an["fields"]["value"]["counterfactual"]
    s = _score(gt, pred)["summary"]
    assert s["anomalies"]["corrected_silently"] == 1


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


# --------------------------------------------------------------------------- reviewer adversarial cases (scorer 0.3)
def _with_serum_and_urine_glucose():
    return _find("L1", lambda r: r["catalog_key"] == "U_GLU")


def test_context_swap_between_panels_is_critical():
    gt, pred, _, _ = _with_serum_and_urine_glucose()
    idx = [i for i, r in enumerate(gt["results"]) if r["catalog_key"] in ("GLU", "U_GLU")]
    assert len(idx) == 2
    a, b = (pred["results"][i] for i in idx)
    a["value"], b["value"] = b["value"], a["value"]            # serum result under urinalysis and vice versa
    a["flag"], b["flag"] = b["flag"], a["flag"]
    res = _score(gt, pred)
    for i in idx:
        rec = _rec(res, gt["results"][i]["row_id"])
        assert not rec["record_correct"] and rec["critical"], rec
    gt, pred, _, _ = _with_serum_and_urine_glucose()
    a, b = (pred["results"][i] for i in idx)
    a["panel"], b["panel"] = b["panel"], a["panel"]            # values kept, panels (context) swapped
    res = _score(gt, pred)
    assert all(not _rec(res, gt["results"][i]["row_id"])["record_correct"] for i in idx)


def test_alignment_ignores_values():
    gt, pred, _, _ = _with_serum_and_urine_glucose()
    for r in pred["results"]:
        r["value"] = "999"                                     # all values wrong: alignment must not move
    res = _score(gt, pred)
    assert res["summary"]["n_matched"] == res["summary"]["n_gt"]
    assert all(r["value_status"] == "wrong" for r in res["records"] if r["kind"] == "matched")


def test_missing_and_fabricated_fields_are_critical():
    gt, pred, i, p = _find("L1", lambda r: r["unit"] and r["reference_range"] and r["value_kind"] == "numeric")
    p["value"], p["unit"], p["reference_range"] = None, None, None
    rec = _rec(_score(gt, pred), gt["results"][i]["row_id"])
    assert set(rec["critical"]) == {"value_missing", "unit_missing", "range_missing"}
    gt, pred, i, p = _find("L1", lambda r: r["reference_range"] is None and r["value_kind"] == "numeric")
    p["reference_range"] = "40.0 - 75.0"
    assert "range_fabricated" in _rec(_score(gt, pred), gt["results"][i]["row_id"])["critical"]


def test_document_full_fidelity_requires_metadata_notes_and_schema():
    gt = _gt()
    pred = _perfect(gt)
    assert _score(gt, pred)["summary"]["document_full_fidelity"]
    bad = copy.deepcopy(pred)
    bad["document"]["lab_name"] = "Wrong Lab"
    assert not _score(gt, bad)["summary"]["document_full_fidelity"]
    bad = copy.deepcopy(pred)
    bad["notes"] = [*pred["notes"], "invented note"]
    assert not _score(gt, bad)["summary"]["document_full_fidelity"]
    s = score_document(gt, pred, schema_valid=False)["summary"]
    assert s["all_rows_correct"] and not s["document_full_fidelity"]


def test_ambiguous_dates_are_not_equivalent():
    gt, pred = None, None
    for idx in range(1, 60):
        g = _gt("L3", idx)                                      # US layout: MM/DD/YYYY
        d = g["document"]["collection_date_iso"]
        if int(d[8:10]) <= 12 and d[5:7] != d[8:10]:
            gt = g
            break
    assert gt is not None
    pred = _perfect(gt)
    y, m, d = gt["document"]["collection_date_iso"].split("-")
    pred["document"]["collection_date"] = f"{d}/{m}/{y}"        # day/month swapped: ambiguous
    assert _score(gt, pred)["summary"]["document_fields"]["collection_date"] == "wrong"


def test_range_with_trailing_unit_is_equivalent_not_critical():
    gt, pred, i, p = _find("L1", lambda r: r["ref_low"] and r["ref_high"] and r["unit"])
    p["reference_range"] = f"{p['reference_range']} {p['unit']}"
    rec = _rec(_score(gt, pred), gt["results"][i]["row_id"])
    assert rec["range_status"] == "equivalent" and rec["critical"] == []
    assert nz.ranges_equivalent(nz.parse_range("< 200 mg/dL"), nz.parse_range("<200"),
                                "mg/dL", "mg/dL")


def test_trivial_coincidence_is_not_misattribution():
    gt, pred, i, p = _find("L1", lambda r: r["value_kind"] == "numeric" and r["value"] not in ("0", "1")
                           and not r["comparator"])
    p["value"] = "1"
    rec = _rec(_score(gt, pred), gt["results"][i]["row_id"])
    assert rec["value_error"] != "from_other_row" and rec["critical"] == ["value_wrong"]


def test_panel_level_inconsistency_is_matched_to_the_anomaly():
    for idx in range(1, 60):
        gt = _gt("L1", idx, "anomalous")
        an = next((a for a in gt["anomalies"] if a["catalog_key"] == "NEUT_PCT"), None)
        if an:
            break
    assert an is not None
    pred = _perfect(gt)
    panel = next(r["panel"] for r in gt["results"] if r["row_id"] == an["row_id"])
    pred["inconsistencies"] = [{"analyte": panel, "description": "percentages do not sum to 100%"}]
    s = _score(gt, pred)["summary"]
    # A panel-level mention is reported as such, never as specific detection.
    assert s["anomalies"]["row_flagged"] == 0 and s["anomalies"]["panel_flagged"] == 1
    assert s["inconsistencies"]["n_items_panel"] == 1 and s["inconsistencies"]["n_false_alarms"] == 0


def test_dropping_a_field_with_null_counterfactual_is_not_a_correction():
    for idx in range(1, 80):
        gt = _gt("L1", idx, "anomalous")
        an = next((a for a in gt["anomalies"] if a["type"] == "decimal_misplacement"
                   and "flag" in a["fields"] and a["fields"]["flag"]["counterfactual"] is None), None)
        if an:
            break
    assert an is not None
    pred = _perfect(gt)
    row = next(r for r in pred["results"] if r["analyte"] == next(
        g["analyte"] for g in gt["results"] if g["row_id"] == an["row_id"]))
    row["flag"] = None                                          # value kept, flag omitted
    outcome = _score(gt, pred)["anomaly_outcomes"][[a["anomaly_id"] for a in gt["anomalies"]].index(an["anomaly_id"])]
    assert outcome["transcription"] == "other_error"


# --------------------------------------------------------------------------- second review round (scorer 0.4)
def test_inclusive_and_exclusive_bounds_differ():
    assert nz.parse_range(">60") != nz.parse_range(">=60")
    assert nz.parse_range("<200") != nz.parse_range("<=200")
    assert nz.parse_range("(>60)") == nz.parse_range("> 60")
    gt, pred, i, p = _find("L1", lambda r: r["catalog_key"] == "EGFR")
    p["reference_range"] = p["reference_range"].replace(">", ">=")
    rec = _rec(_score(gt, pred), gt["results"][i]["row_id"])
    assert rec["range_status"] == "wrong" and "range_wrong" in rec["critical"]


def test_core_exact_vs_row_exact():
    gt = _gt()
    pred = _perfect(gt)
    pred["results"][0]["panel"] = "Wrong Panel"
    pred["results"][1]["comment"] = "invented comment"
    s = _score(gt, pred)["summary"]
    assert s["n_record_core_exact"] == s["n_gt"]
    assert s["n_record_row_exact"] == s["n_gt"] - 2


def test_generic_panel_items_do_not_count_as_specific_detection():
    gt = _anomalous("L1", 1)
    pred = _perfect(gt)
    pred["inconsistencies"] = [{"analyte": p, "description": "unspecified issue"}
                               for p in sorted({r["panel"] for r in gt["results"]})]
    s = _score(gt, pred)["summary"]
    assert s["anomalies"]["row_flagged"] == 0
    assert s["anomalies"]["panel_flagged"] <= len(pred["inconsistencies"])   # one item, one anomaly


def test_one_item_flags_at_most_one_anomaly_and_duplicates_are_redundant():
    gt = _anomalous("L1", 1)
    pred = _perfect(gt)
    rows = {r["row_id"]: r for r in gt["results"]}
    target = rows[gt["anomalies"][0]["row_id"]]["analyte"]
    pred["inconsistencies"] = [{"analyte": target, "description": "a"}, {"analyte": target, "description": "b"}]
    s = _score(gt, pred)["summary"]
    assert s["anomalies"]["row_flagged"] == 1
    assert s["inconsistencies"]["n_items_redundant"] == 1 and s["inconsistencies"]["n_false_alarms"] == 0


# --------------------------------------------------------------------------- third review round
def test_unprinted_flag_normal_is_fabricated_but_printed_normal_is_exact():
    assert classify_flag(None, "Normal") == "fabricated"
    assert classify_flag("Normal", "Normal") == "exact"
    gt, pred, i, p = _find("L1", lambda r: r["flag"] is None)
    p["flag"] = "Normal"
    rec = _rec(_score(gt, pred), gt["results"][i]["row_id"])
    assert rec["flag_status"] == "fabricated"
    assert not rec["record_correct"]
    assert not rec["record_full_fidelity"]
    assert not rec["record_core_exact"]
    assert not rec["record_row_exact"]


def test_anomaly_flag_equivalence_does_not_treat_invented_normal_as_faithful():
    assert not _equiv("flag", None, "Normal")
    assert _equiv("flag", "Normal", "Normal")


def test_range_units_are_preserved_and_free_text_suffix_is_not_stripped():
    assert classify_range("4 - 11 g/dL", "4 - 11 mmol/L", "g/dL", "mmol/L") == "wrong"
    assert classify_range("4 - 11", "4 - 11 not applicable", "g/dL", "g/dL") == "wrong"
    # Compatibility is permitted only when both row units verify the appended range unit.
    assert classify_range("4 - 11", "4 - 11 g/dL", "g/dL", "g/dL") == "equivalent"
    assert classify_range("4 - 11", "4 - 11 g/dL", "g/dL", "mmol/L") == "wrong"
    parenthesized = nz.parse_range("(4 - 11) g/dL")
    assert parenthesized == nz.parse_range("4 - 11 g/dL")


def test_exact_name_outranks_fuzzy_name_even_when_fuzzy_panel_matches():
    gt_rows = [
        {"analyte": "Alanine aminotransferase", "panel": "Serum", "catalog_key": None},
        {"analyte": "Alanine aminotransferas", "panel": "Urine", "catalog_key": None},
    ]
    preds = [{"analyte": "Alanine aminotransferase", "panel": "Urine"}]
    matches, missing, extras = align(gt_rows, preds)
    assert [(m.gt_index, m.pred_index, m.tier) for m in matches] == [(0, 0, "exact_name")]
    assert missing == [1] and extras == []


def test_anomaly_range_fidelity_uses_row_unit_context():
    gt = {
        "doc_id": "synthetic-range-anomaly", "content_id": "T001", "layout_id": "L1", "split": "dev",
        "document": {"lab_name": None, "collection_date": None, "collection_date_iso": None,
                     "report_date": None, "report_date_iso": None},
        "results": [{"row_id": "R001", "catalog_key": None, "value_kind": "numeric", "panel": "Chemistry",
                     "analyte": "Example", "value": "5", "unit": "g/dL", "reference_range": "4 - 11",
                     "flag": None, "comment": None}],
        "notes": [],
        "anomalies": [{"anomaly_id": "A001", "type": "range_format", "row_id": "R001",
                       "fields": {"reference_range": {"printed": "4 - 11", "counterfactual": "4 - 11 g/dL"}}}],
    }
    output = {"document": {"lab_name": None, "collection_date": None, "report_date": None},
              "results": [{"panel": "Chemistry", "analyte": "Example", "value": "5", "unit": "g/dL",
                           "reference_range": "4 - 11 g/dL", "flag": None, "comment": None}],
              "notes": [], "inconsistencies": []}
    outcome = score_document(gt, output, schema_valid=True)["anomaly_outcomes"][0]
    assert outcome["transcription"] == "faithful"


# --------------------------------------------------------------------------- review 2026-11-30 regressions
def test_omitted_and_invented_rows_are_critical_and_flag_errors_are_counted():
    gt = _gt()
    pred = _perfect(gt)
    dropped = pred["results"].pop(0)
    pred["results"].append({**dropped, "analyte": "Zinc Protoporphyrin", "panel": None})   # never printed
    flagged = next(r for r in pred["results"] if r["flag"] is None)
    flagged["flag"] = "H"                                                                  # invented flag
    s = _score(gt, pred)["summary"]
    assert s["critical"]["row_omitted"] == 1 and s["critical"]["row_fabricated"] == 1
    assert s["flag_errors"]["fabricated"] == 1


def test_close_but_distinct_names_never_align():
    gt = _gt()
    gt["results"][0] = {**gt["results"][0], "analyte": "Vitamin D", "catalog_key": None}
    pred = _perfect(gt)
    pred["results"][0]["analyte"] = "Vitamin D2"
    s = _score(gt, pred)["summary"]
    assert s["n_omitted"] == 1 and s["n_hallucinated"] == 1


def _anomaly_on_duplicated_name() -> tuple[dict, dict]:
    """First generated anomalous content (deterministic search) with an anomaly on a name printed twice."""
    for idx in range(1, 30):
        gt = _anomalous("L2", idx)
        names = [nz.name_key(r["analyte"]) for r in gt["results"]]
        for an in gt["anomalies"]:
            row = next(r for r in gt["results"] if r["row_id"] == an["row_id"])
            if names.count(nz.name_key(row["analyte"])) > 1:
                return gt, row
    raise AssertionError("no generated content has an anomaly on a duplicated analyte name")


def test_duplicate_analyte_name_needs_the_panel_for_row_level_credit():
    gt, row = _anomaly_on_duplicated_name()
    pred = _perfect(gt)
    pred["inconsistencies"] = [{"analyte": row["analyte"], "description": "inconsistent"}]
    s_bare = _score(gt, pred)["summary"]["anomalies"]["row_flagged"]
    pred["inconsistencies"] = [{"analyte": row["analyte"], "description": f"{row['panel']}: inconsistent"}]
    s_panel = _score(gt, pred)["summary"]["anomalies"]["row_flagged"]
    assert s_panel == s_bare + 1


def test_conflicting_dates_are_never_equivalent():
    assert nz.parse_dates("2026-01-02 / 2026-03-04") == {"2026-01-02", "2026-03-04"}
    assert nz.parse_dates("2026-01-02") == {"2026-01-02"}


def test_range_units_with_inner_spaces_are_parsed():
    a, b = nz.parse_range("4 - 11 x10^3/uL"), nz.parse_range("4 - 11 x 10^3/uL")
    assert (a.low, a.high, a.unit) == (b.low, b.high, b.unit) and a.unit is not None


def test_fuzzy_names_are_aligned_but_never_correct():
    gt = _gt()
    gt["results"][0] = {**gt["results"][0], "analyte": "Vitamin D", "catalog_key": None}
    pred = _perfect(gt)
    pred["results"][0]["analyte"] = "Vitamin C"            # not a catalogue name, same digits, ratio > 0.85
    res = _score(gt, pred)
    rec = next(r for r in res["records"] if r.get("row_id") == gt["results"][0]["row_id"])
    assert rec["kind"] == "matched" and not rec["record_correct"] and "analyte_wrong" in rec["critical"]


def test_duplicate_rows_are_fabricated_rows():
    gt = _gt()
    pred = _perfect(gt)
    pred["results"].append(dict(pred["results"][0]))
    s = _score(gt, pred)["summary"]
    assert s["n_duplicate"] == 1 and s["critical"]["row_fabricated"] == 1
