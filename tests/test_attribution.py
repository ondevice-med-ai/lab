"""OCR vs structuring attribution of row errors (B-OCR and C)."""

from __future__ import annotations

from omai.scoring.attribution import _k, attribute

GT = {"panel": "Complete Blood Count", "analyte": "Hemoglobin", "value": "18.9", "unit": "g/dL",
      "reference_range": "13.5 - 18.0", "flag": "H", "comment": None}


def _matched(pred_unit: str, **status) -> dict:
    rec = {"kind": "matched", "record_correct": False, "analyte_status": "exact", "value_status": "exact",
           "unit_status": "wrong", "range_status": "exact", "flag_status": "exact",
           "gt": GT, "pred": {**GT, "unit": pred_unit}}
    return rec | status


def _lines(*texts: str) -> list[str]:
    return [_k(t) for t in texts]


def test_a_string_the_ocr_misread_is_an_ocr_error():
    rec = _matched("7p/6")
    counts = attribute([rec], _lines("Complete Blood Count", "Hemoglobin 18.9 H 7p/6 13.5 - 18.0"))
    assert rec["error_source"] == "ocr" and counts["ocr"] == 1


def test_a_string_the_ocr_read_correctly_is_a_structuring_error():
    rec = _matched("mg/dL")
    attribute([rec], _lines("Hemoglobin 18.9 H g/dL 13.5 - 18.0"))
    assert rec["error_source"] == "structuring"


def test_a_name_inside_a_heading_does_not_locate_the_row():
    blood = {**GT, "analyte": "Blood", "value": "1+", "unit": None, "reference_range": "Negative", "flag": "A"}
    omitted = {"kind": "omitted", "gt": blood}
    invented = {"kind": "hallucinated", "pred": {**blood, "analyte": "Bod"}}
    counts = attribute([omitted, invented], _lines("Complete Blood Count", "Bod 1+ A Negative"))
    assert omitted["error_source"] == "ocr" and invented["error_source"] == "ocr" and counts["ocr"] == 2


def test_rows_dropped_although_read_are_structuring_and_unlocated_rows_are_unattributed():
    dropped = {"kind": "omitted", "gt": GT}
    lost = {"kind": "omitted", "gt": {**GT, "analyte": "Ferritin", "value": "120", "unit": "ng/mL"}}
    counts = attribute([dropped, lost], _lines("Hemoglobin 18.9 H g/dL 13.5 - 18.0"))
    assert dropped["error_source"] == "structuring" and lost["error_source"] == "unattributed"
    assert counts == {"ocr": 0, "structuring": 1, "unattributed": 1}


def test_correct_rows_are_not_attributed():
    rec = _matched("g/dL", record_correct=True, unit_status="exact")
    assert attribute([rec], _lines("Hemoglobin 18.9 H g/dL 13.5 - 18.0")) == \
        {"ocr": 0, "structuring": 0, "unattributed": 0} and "error_source" not in rec
