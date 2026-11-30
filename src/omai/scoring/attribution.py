"""Attribution of row errors to the OCR step or to the structuring step (B-OCR and C only).

Both families read the same persisted OCR artefact through the same line grouping (``ocr.text_lines``). For each
GT row with an error, the OCR line(s) of that row are located by the printed analyte name; then:

* ``ocr``: a printed GT string that the output got wrong is absent from the row's OCR line (e.g. ``mg/dL`` read
  as ``m9dl``), or the analyte name itself is absent while the row's value and unit/range are present (name
  misread). The structuring step could not have produced the printed string without correcting the OCR;
* ``structuring``: every printed GT string that the output got wrong is present in the row's OCR line (the model
  or the rules dropped, moved or changed what the OCR read correctly), and every invented row or field;
* ``unattributed``: the row cannot be located in the OCR text.

Comparison is on case- and whitespace-insensitive substrings of the OCR line. Very short strings (one or two
characters) can be found by coincidence, which biases attribution towards ``structuring``; this is declared.
The attribution never changes a score: it only splits the errors that the scorer already counted.
"""

from __future__ import annotations

import re

from ..ocr import text_lines

OK = frozenset({"exact", "equivalent", "absent_ok"})
# (status key in the record, field name in the GT row)
_FIELDS = (("value", "value"), ("unit", "unit"), ("range", "reference_range"), ("flag", "flag"))
SOURCES = ("ocr", "structuring", "unattributed")


def _k(s: str | None) -> str:
    return re.sub(r"\s+", "", s.casefold()) if s else ""


def _starts(line: str, name: str) -> bool:
    """A table row starts with its analyte name (ornaments such as '>>' or '*' ignored): substring matching
    would find 'Blood' inside the heading 'Complete Blood Count'."""
    return bool(name) and re.sub(r"^[^0-9a-z]+", "", line).startswith(name)


def ocr_line_keys(artifact: dict) -> list[str]:
    return [_k(" ".join(item["token"]["text"] for item in line))
            for page in artifact["pages"] for line in text_lines(page)]


def _row_lines(gt: dict, lines: list[str]) -> tuple[list[str], bool]:
    """OCR lines of a GT row; the flag tells whether they were found by name (False: by value + unit/range)."""
    name = _k(gt.get("analyte"))
    by_name = [ln for ln in lines if _starts(ln, name)]
    if by_name:
        return by_name, True
    value, other = _k(gt.get("value")), _k(gt.get("unit")) or _k(gt.get("reference_range"))
    by_value = [ln for ln in lines if value and other and value in ln and other in ln]
    return by_value, False


def _source(gt: dict, failing: list[str], lines: list[str], name_failing: bool) -> str:
    printed = [f for f in failing if _k(gt.get(f))]
    candidates, found_by_name = _row_lines(gt, lines)
    if not candidates:
        return "unattributed"
    if not found_by_name:                       # the row is there but its printed name is not: OCR misread it
        return "ocr"
    if not printed and not name_failing:        # only invented fields (fabricated flag/unit/range)
        return "structuring"
    best = max(candidates, key=lambda ln: sum(_k(gt.get(f)) in ln for f in printed))
    return "structuring" if all(_k(gt.get(f)) in best for f in printed) else "ocr"


def _misread_row(rec: dict, records: list[dict], lines: list[str]) -> bool:
    """An invented row whose OCR line also holds the value of an omitted GT row: the OCR misread the name
    ('Bod' for 'Blood'), which turned one printed row into an omission plus an invention."""
    name = _k((rec.get("pred") or {}).get("analyte"))
    omitted_values = {_k(r["gt"].get("value")) for r in records if r["kind"] == "omitted"} - {""}
    return any(_starts(ln, name) and any(v in ln for v in omitted_values) for ln in lines)


def attribute(records: list[dict], lines: list[str]) -> dict[str, int]:
    """Add ``error_source`` to every erroneous record; return counts per source."""
    counts = dict.fromkeys(SOURCES, 0)
    for rec in records:
        kind = rec["kind"]
        if kind in ("hallucinated", "duplicate"):
            src = "ocr" if kind == "hallucinated" and _misread_row(rec, records, lines) else "structuring"
        elif kind == "omitted":
            src = _source(rec["gt"], ["value"], lines, False)
        elif kind == "matched" and not rec.get("record_correct"):
            failing = [gt_field for status, gt_field in _FIELDS if rec.get(f"{status}_status") not in OK]
            name_failing = rec.get("analyte_status") == "fuzzy"
            if not failing and not name_failing:   # context (panel) error only: structuring by definition
                src = "structuring"
            else:
                src = _source(rec["gt"], failing + (["analyte"] if name_failing else []), lines, name_failing)
        else:
            continue
        rec["error_source"] = src
        counts[src] += 1
    return counts
