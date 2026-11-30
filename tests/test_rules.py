from __future__ import annotations

from omai.rules import parse_artifact


def _token(text: str, x0: float, x1: float, y: float) -> dict:
    return {"text": text, "confidence": 0.99, "bbox": [x0, y, x1, y + 0.02],
            "polygon": [[x0, y], [x1, y], [x1, y + 0.02], [x0, y + 0.02]]}


def _artifact(tokens: list[dict]) -> dict:
    return {"pages": [{"number": 1, "width": 1000, "height": 1000, "tokens": tokens}]}


def test_rules_parse_columns_and_panel_without_clinical_inference():
    tokens = [
        _token("Test", 0.05, 0.10, 0.10), _token("Result", 0.35, 0.42, 0.10),
        _token("Flag", 0.48, 0.53, 0.10), _token("Units", 0.60, 0.66, 0.10),
        _token("Reference Interval", 0.76, 0.92, 0.10),
        _token("Chemistry Panel", 0.05, 0.20, 0.16),
        _token("Sodium", 0.05, 0.13, 0.22), _token("140", 0.36, 0.40, 0.22),
        _token("mmol/L", 0.60, 0.68, 0.22), _token("135 - 145", 0.78, 0.88, 0.22),
        _token("Potassium", 0.05, 0.15, 0.28), _token("7.0", 0.36, 0.40, 0.28),
        _token("H", 0.49, 0.51, 0.28), _token("mmol/L", 0.60, 0.68, 0.28),
        _token("3.5 - 5.0", 0.78, 0.88, 0.28),
    ]
    output = parse_artifact(_artifact(tokens))
    assert output["document"] == {"lab_name": None, "collection_date": None, "report_date": None}
    assert output["inconsistencies"] == []
    assert output["results"] == [
        {"panel": "Chemistry Panel", "analyte": "Sodium", "value": "140", "unit": "mmol/L",
         "reference_range": "135 - 145", "flag": None, "comment": None},
        {"panel": "Chemistry Panel", "analyte": "Potassium", "value": "7.0", "unit": "mmol/L",
         "reference_range": "3.5 - 5.0", "flag": "H", "comment": None},
    ]


def test_rules_abstain_before_header_and_on_missing_result():
    tokens = [
        _token("Sodium", 0.05, 0.13, 0.05), _token("140", 0.36, 0.40, 0.05),
        _token("Test", 0.05, 0.10, 0.10), _token("Result", 0.35, 0.42, 0.10),
        _token("Units", 0.60, 0.66, 0.10),
        _token("Potassium", 0.05, 0.15, 0.16), _token("mmol/L", 0.60, 0.68, 0.16),
    ]
    assert parse_artifact(_artifact(tokens))["results"] == []


def test_rules_do_not_correct_implausible_printed_values():
    tokens = [
        _token("Test", 0.05, 0.10, 0.10), _token("Result", 0.35, 0.42, 0.10),
        _token("Units", 0.60, 0.66, 0.10),
        _token("Sodium", 0.05, 0.13, 0.16), _token("999", 0.36, 0.40, 0.16),
        _token("mmol/L", 0.60, 0.68, 0.16),
    ]
    row = parse_artifact(_artifact(tokens))["results"][0]
    assert row["value"] == "999"
    assert row["flag"] is None


def test_rules_blank_artifact_returns_empty_contract():
    output = parse_artifact(_artifact([]))
    assert output["results"] == []
    assert output["notes"] == []


def test_previous_column_is_discarded_not_attached_to_flag_or_unit():
    tokens = [
        _token("Test", 0.05, 0.10, 0.10), _token("Result", 0.30, 0.37, 0.10),
        _token("Flag", 0.43, 0.48, 0.10), _token("Previous", 0.53, 0.62, 0.10),
        _token("Units", 0.67, 0.73, 0.10), _token("Reference Interval", 0.80, 0.95, 0.10),
        _token("Sodium", 0.05, 0.13, 0.16), _token("140", 0.31, 0.35, 0.16),
        _token("139", 0.55, 0.59, 0.16), _token("mmol/L", 0.67, 0.75, 0.16),
        _token("135 - 145", 0.82, 0.92, 0.16),
    ]
    row = parse_artifact(_artifact(tokens))["results"][0]
    assert row["flag"] is None
    assert row["unit"] == "mmol/L"
    assert "139" not in row.values()


def test_multiline_notes_never_become_results_or_panel_names():
    tokens = [
        _token("Test", 0.05, 0.10, 0.10), _token("Result", 0.35, 0.42, 0.10),
        _token("Notes", 0.05, 0.12, 0.16),
        _token("Reference intervals are", 0.05, 0.30, 0.22), _token("method specific", 0.36, 0.50, 0.22),
        _token("Second line of prose", 0.05, 0.30, 0.28), _token("continues here", 0.36, 0.50, 0.28),
    ]
    output = parse_artifact(_artifact(tokens))
    assert output["results"] == []
    assert output["notes"] == ["Notes", "Reference intervals are method specific",
                                "Second line of prose continues here"]


def test_ambiguous_combined_header_box_causes_abstention():
    tokens = [_token("Test Result", 0.05, 0.42, 0.10),
              _token("Sodium", 0.05, 0.13, 0.16), _token("140", 0.35, 0.40, 0.16)]
    assert parse_artifact(_artifact(tokens))["results"] == []


def test_prose_is_not_accepted_as_value_but_qualitative_result_is():
    tokens = [
        _token("Test", 0.05, 0.10, 0.10), _token("Result", 0.35, 0.42, 0.10),
        _token("Narrative", 0.05, 0.14, 0.16), _token("method specific", 0.35, 0.50, 0.16),
        _token("Ketones", 0.05, 0.13, 0.22), _token("Negative", 0.35, 0.44, 0.22),
    ]
    output = parse_artifact(_artifact(tokens))
    assert [row["analyte"] for row in output["results"]] == ["Ketones"]


def test_lis_style_decorations_are_headings_comments_and_footers_not_rows():
    tokens = [
        _token("TEST", 0.05, 0.10, 0.10), _token("RESULT", 0.38, 0.45, 0.10), _token("FLAG", 0.49, 0.53, 0.10),
        _token("UNITS", 0.55, 0.60, 0.10), _token("REFERENCE", 0.70, 0.80, 0.10),
        _token("** * COMPLETE BLOOD COUNT", 0.03, 0.30, 0.16), _token("* * *", 0.39, 0.43, 0.16),
        _token("WBC", 0.05, 0.09, 0.22), _token("9.4", 0.39, 0.42, 0.22),
        _token("10*3/uL", 0.55, 0.62, 0.22), _token("4.0-11.0", 0.70, 0.78, 0.22),
        _token(">> Fasting status not provided.", 0.05, 0.25, 0.28),
        _token("*** END OF REPORT ***", 0.30, 0.55, 0.34),
    ]
    output = parse_artifact(_artifact(tokens))
    assert [(r["panel"], r["analyte"], r["value"]) for r in output["results"]] == [
        ("COMPLETE BLOOD COUNT", "WBC", "9.4")]
    assert output["notes"] == [">> Fasting status not provided."]
