"""Conservative deterministic table parser for EXP-001 pipeline C.

The parser consumes only the geometric OCR artifact.  It has no analyser
catalogue, clinical ranges, ground truth, or model calls.  Ambiguous lines are
skipped rather than repaired or completed from domain knowledge.
"""

from __future__ import annotations

import re

from .ocr import text_lines

PARSER_VERSION = "ocr-rules-0.3"   # 0.3: decorated footers and ">>" comment lines (0.2: skew-corrected lines)

_HEADER_NAMES = {
    "analyte": ("test", "analyte"),
    "value": ("result", "value"),
    "flag": ("flag", "flags"),
    "unit": ("unit", "units"),
    "reference_range": ("reference", "interval", "range"),
    "__ignore_previous": ("previous", "prior"),
}
_FOOTER_PREFIXES = ("synthetic test document", "page ", "end of report", "(continued)")


def _text(items: list[dict]) -> str:
    return " ".join(i["token"]["text"].strip() for i in items if i["token"]["text"].strip()).strip()


def _header_positions(items: list[dict]) -> dict[str, float] | None:
    candidates: dict[str, list[float]] = {}
    for item in items:
        label = re.sub(r"[^a-z]+", " ", item["token"]["text"].casefold()).strip()
        matched_fields = []
        for field, words in _HEADER_NAMES.items():
            if any(re.search(rf"\b{re.escape(word)}\b", label) for word in words):
                matched_fields.append(field)
        # A single OCR box such as "Test Result" has no defensible column centre.
        if len(matched_fields) > 1:
            return None
        if matched_fields:
            candidates.setdefault(matched_fields[0], []).append(item["xc"])
    positions = {field: sum(values) / len(values) for field, values in candidates.items()}
    if "analyte" not in positions or "value" not in positions:
        return None
    return positions


def _cells(items: list[dict], positions: dict[str, float]) -> dict[str, str | None]:
    ordered = sorted(positions.items(), key=lambda kv: kv[1])
    boundaries = [(ordered[i][1] + ordered[i + 1][1]) / 2 for i in range(len(ordered) - 1)]
    grouped: dict[str, list[dict]] = {field: [] for field, _ in ordered}
    for item in items:
        index = next((i for i, boundary in enumerate(boundaries) if item["xc"] < boundary), len(ordered) - 1)
        grouped[ordered[index][0]].append(item)
    out = {field: (_text(items) or None) for field, items in grouped.items() if not field.startswith("__ignore")}
    for field in ("analyte", "value"):        # ornaments only ("* * *" around a heading) are not content
        if out.get(field) and not re.search(r"[A-Za-z0-9]", out[field]):
            out[field] = None
    return out


def _looks_like_value(value: str) -> bool:
    if re.search(r"\d|[<>≤≥]", value):
        return True
    qualitative = {
        "negative", "positive", "detected", "not detected", "reactive", "nonreactive", "non reactive",
        "normal", "abnormal", "trace", "none", "present", "absent", "clear", "cloudy", "colorless",
        "yellow", "amber", "straw", "few", "many", "small", "moderate", "large",
    }
    normalized = re.sub(r"[^a-z]+", " ", value.casefold()).strip()
    return normalized in qualitative


def parse_artifact(artifact: dict) -> dict:
    """Return extraction-0.2 output using layout rules only.

    A row is emitted only after a page-local table header has established at
    least analyte and result columns and both cells are non-empty.  This strict
    abstention is intentional for the first deterministic baseline.
    """
    results: list[dict] = []
    notes: list[str] = []
    panel: str | None = None
    for page in artifact["pages"]:
        positions: dict[str, float] | None = None
        in_notes = False
        for tokens in text_lines(page):
            line = _text(tokens)
            # Decorations around a line ("*** END OF REPORT ***", ">> comment") do not change what it is.
            folded = re.sub(r"^[^a-z0-9(%]+|[^a-z0-9)%.]+$", "", line.casefold())
            if not folded or any(folded.startswith(prefix) for prefix in _FOOTER_PREFIXES):
                continue
            if line.lstrip().startswith(">>"):          # LIS-style row comment marker: never a panel or a row
                notes.append(line)
                continue
            if header := _header_positions(tokens):
                positions = header
                in_notes = False
                continue
            if positions is None:
                continue
            if folded == "notes" or folded.startswith("notes "):
                in_notes = True
                notes.append(line)
                continue
            if in_notes:
                notes.append(line)
                continue
            if folded.startswith(("note:", "comment:", "comment ")):
                notes.append(line)
                continue
            cells = _cells(tokens, positions)
            analyte, value = cells.get("analyte"), cells.get("value")
            populated_non_name = [cells.get(k) for k in ("value", "flag", "unit", "reference_range")]
            if analyte and not any(populated_non_name):
                heading = re.sub(r"^[^A-Za-z0-9(]+|[^A-Za-z0-9)%]+$", "", analyte)
                if heading and not heading.casefold().startswith(("note", "comment")):
                    panel = heading
                continue
            if not analyte or not value or not _looks_like_value(value):
                continue
            results.append({
                "panel": panel,
                "analyte": analyte,
                "value": value,
                "unit": cells.get("unit"),
                "reference_range": cells.get("reference_range"),
                "flag": cells.get("flag"),
                "comment": None,
            })
    return {
        "document": {"lab_name": None, "collection_date": None, "report_date": None},
        "results": results,
        "notes": notes,
        "inconsistencies": [],
    }


__all__ = ["PARSER_VERSION", "parse_artifact"]
