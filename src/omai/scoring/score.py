"""Field- and record-level scoring of extraction outputs against ground truth.

Design (see docs/decisions/ADR-0005-scoring.md):

* The scorer receives the parsed model output and the GT; it never modifies the output.
* Record IDENTIFICATION is separated from field EVALUATION: predicted rows are aligned to GT rows
  using only identity and context - analyte name (exact / catalogue alias / fuzzy), panel, and
  relative row order - never the value, unit or range being evaluated.
* Every GT record yields exactly one outcome row; every unmatched prediction yields an outcome row
  of type "hallucinated" or "duplicate". These rows are the single source of truth downstream.
* Each field is classified exact | equivalent | missing | fabricated | wrong | absent_ok.
* Critical errors (explicit counts, never hidden in aggregates): wrong / missing / fabricated value,
  unit or reference range, misattribution (value of another row or of the previous result), and
  wrong context (result attributed to an analyte of another panel, e.g. serum vs urine glucose).
* Three record levels: ``record_correct`` (clinical core: value, unit, range, flag, and context when
  the analyte name is ambiguous in the document), ``record_full_fidelity`` (core + analyte name,
  panel, comment), ``record_core_exact`` (identical strings for name, value, unit, range, flag) and
  ``record_row_exact`` (identical strings for every printed field of the row, incl. panel and comment).
"""

from __future__ import annotations

import difflib
import re
from dataclasses import dataclass
from typing import Any

from ..synth.catalog import BY_KEY
from . import normalize as nz

FUZZY_MIN = 0.85
_SHOWN = ("panel", "analyte", "value", "unit", "reference_range", "flag", "comment")
FIELDS = ("value", "unit", "reference_range", "flag", "comment")
OK = frozenset({"exact", "equivalent", "absent_ok"})
CRITICAL = ("value_wrong", "value_missing", "unit_wrong", "unit_missing", "unit_fabricated",
            "range_wrong", "range_missing", "range_fabricated", "misattribution", "context_wrong",
            "analyte_wrong", "row_omitted", "row_fabricated")
# A printed result that disappears (row_omitted) or a result that was never printed (row_fabricated) is as
# misleading as a wrong value; counting them only as omissions would favour pipelines that abstain over
# pipelines that emit a row with empty fields (which gets value_missing).
FLAG_ERRORS = ("missing", "wrong", "fabricated")    # reported next to critical errors, not inside them


# --------------------------------------------------------------------------- field classifiers
def _status(gt: str | None, pred: str | None, equivalent: bool) -> str:
    if nz.ws(gt) is None and nz.ws(pred) is None:
        return "absent_ok"           # correctly null
    if nz.ws(gt) is None:
        return "fabricated"          # printed nothing, model produced something
    if nz.ws(pred) is None:
        return "missing"
    if nz.ws(gt) == nz.ws(pred):
        return "exact"
    return "equivalent" if equivalent else "wrong"


_TRIVIAL = {"0", "1"}


def classify_value(gt_row: dict, pred: str | None, doc_rows: list[dict]) -> tuple[str, str | None]:
    gv, pv = nz.parse_value(gt_row["value"]), nz.parse_value(pred)
    st = _status(gt_row["value"], pred, nz.values_equivalent(gv, pv))
    if st != "wrong":
        return st, None
    assert gv is not None and pv is not None
    prev = nz.parse_value(gt_row.get("previous_value"))
    if prev is not None and nz.values_equivalent(prev, pv):
        return st, "from_previous_result"
    if gv.is_numeric and pv.is_numeric:
        if gv.number == pv.number:
            return st, "comparator"
        if nz.decimal_shift(gv, pv):
            return st, "decimal_shift"
        # Misattribution only for a distinctive numeric value that appears in exactly one other row.
        if str(pv.number.normalize()) not in _TRIVIAL:
            others = [o for o in doc_rows if o["row_id"] != gt_row["row_id"]
                      and nz.values_equivalent(nz.parse_value(o["value"]), pv)]
            if len(others) == 1:
                return st, "from_other_row"
        return st, "numeric_other"
    if gv.is_numeric != pv.is_numeric:
        return st, "type_mismatch"
    return st, "qualitative_other"


def classify_unit(gt: str | None, pred: str | None) -> str:
    return _status(gt, pred, nz.unit_key(gt) == nz.unit_key(pred))


def classify_range(gt: str | None, pred: str | None, gt_unit: str | None = None,
                   pred_unit: str | None = None) -> str:
    return _status(gt, pred, nz.ranges_equivalent(
        nz.parse_range(gt), nz.parse_range(pred), gt_unit, pred_unit))


def classify_flag(gt: str | None, pred: str | None) -> str:
    # Presence and exact transcription take precedence over semantic notation.  In
    # particular, an invented "Normal" is still fabricated when no flag was printed.
    return _status(gt, pred, nz.flag_code(gt) == nz.flag_code(pred))


def classify_text(gt: str | None, pred: str | None) -> str:
    def key(s: str | None) -> str | None:
        t = nz.text_key(s)
        return t.removeprefix("note:").removeprefix("comment:").strip() if t else None
    return _status(gt, pred, key(gt) == key(pred))


classify_comment = classify_text   # backwards-compatible name


def classify_panel(gt: str | None, pred: str | None) -> str:
    return _status(gt, pred, nz.name_key(gt) == nz.name_key(pred))


# --------------------------------------------------------------------------- matching
@dataclass
class Match:
    gt_index: int
    pred_index: int
    tier: str          # exact_name | alias | fuzzy
    name_score: float


_KNOWN_NAMES = frozenset(k for e in BY_KEY.values() for a in (e.name_conv, e.name_si, *e.aliases)
                         if a and (k := nz.name_key(a)))


def _name_tier(gt_row: dict, pred_name: str | None) -> tuple[str | None, float]:
    pk = nz.name_key(pred_name)
    if pk is None:
        return None, 0.0
    if pk == nz.name_key(gt_row["analyte"]):
        return "exact_name", 1.0
    entry = BY_KEY.get(gt_row.get("catalog_key") or "")
    if entry and pk in {nz.name_key(a) for a in (entry.name_conv, entry.name_si, *entry.aliases) if a}:
        return "alias", 0.95
    gk = nz.name_key(gt_row["analyte"])
    ratio = difflib.SequenceMatcher(None, gk, pk).ratio()
    # Typo tolerance only: a name that is itself another known analyte, or that differs in its digits
    # ("Vitamin D" vs "Vitamin D2", "T3" vs "T4"), is a different analyte, never a fuzzy match.
    if pk in _KNOWN_NAMES or re.findall(r"\d+", gk) != re.findall(r"\d+", pk):
        return None, ratio
    return ("fuzzy", ratio) if ratio >= FUZZY_MIN else (None, ratio)


def align(gt_rows: list[dict], preds: list[dict]) -> tuple[list[Match], list[int], list[int]]:
    """Greedy one-to-one alignment on identity and context only (name tier, panel, relative order)."""
    ng, npred = max(len(gt_rows), 1), max(len(preds), 1)
    cands: list[tuple[int, int, float, float, int, int, str]] = []
    tier_rank = {"exact_name": 3, "alias": 2, "fuzzy": 1}
    for gi, g in enumerate(gt_rows):
        for pi, p in enumerate(preds):
            tier, s = _name_tier(g, p.get("analyte"))
            if tier is None:
                continue
            panel_match = int(bool(nz.name_key(p.get("panel")) and
                                   nz.name_key(p.get("panel")) == nz.name_key(g.get("panel"))))
            relative_distance = abs(gi / ng - pi / npred)
            # Tiers are deliberately lexicographic: context and fuzzy similarity
            # must never let an alias or fuzzy candidate displace an exact name.
            cands.append((tier_rank[tier], panel_match, s, relative_distance, gi, pi, tier))
    cands.sort(key=lambda c: (-c[0], -c[1], -c[2], c[3], c[4], c[5]))
    used_g, used_p, matches = set(), set(), []
    for _tier_rank, _panel_match, s, _relative_distance, gi, pi, tier in cands:
        if gi in used_g or pi in used_p:
            continue
        used_g.add(gi)
        used_p.add(pi)
        matches.append(Match(gi, pi, tier, s))
    matches.sort(key=lambda m: m.gt_index)
    return (matches,
            [i for i in range(len(gt_rows)) if i not in used_g],
            [i for i in range(len(preds)) if i not in used_p])


# --------------------------------------------------------------------------- document scoring
def _coerce_results(output: Any) -> list[dict]:
    """Lenient view of a (possibly schema-invalid) output: keep dict items only, missing keys = None."""
    if not isinstance(output, dict) or not isinstance(output.get("results"), list):
        return []
    rows = []
    for item in output["results"]:
        if isinstance(item, dict):
            rows.append({k: (item.get(k) if isinstance(item.get(k), str) else None)
                         for k in ("panel", "analyte", *FIELDS)})
    return rows


def _ambiguous_names(gt_rows: list[dict]) -> set[str]:
    keys = [nz.name_key(r["analyte"]) for r in gt_rows]
    return {k for k in keys if keys.count(k) > 1}


def score_document(gt: dict, output: Any, schema_valid: bool, status: str = "ok",
                   extra: dict | None = None, row_pages: list[int] | None = None,
                   gt_pages: dict[str, int] | None = None) -> dict:
    """Score one document. ``output`` is the parsed JSON (or None).

    ``row_pages`` (optional): source page of each predicted row, known by construction for per-page
    pipelines. ``gt_pages``: GT row_id -> page from the render annotations. Used for traceability."""
    gt_rows = gt["results"]
    preds = _coerce_results(output)
    matches, miss_g, extra_p = align(gt_rows, preds)
    ambiguous = _ambiguous_names(gt_rows)
    rows: list[dict] = []
    base = {"doc_id": gt["doc_id"], "content_id": gt["content_id"], "layout_id": gt["layout_id"],
            "split": gt["split"], "content_kind": gt.get("content_kind", "coherent"), **(extra or {})}

    for m in matches:
        g, p = gt_rows[m.gt_index], preds[m.pred_index]
        v_status, v_sub = classify_value(g, p.get("value"), gt_rows)
        rec = {**base, "kind": "matched", "row_id": g["row_id"], "catalog_key": g.get("catalog_key"),
               "value_kind": g["value_kind"], "match_tier": m.tier,
               "analyte_status": "exact" if nz.ws(g["analyte"]) == nz.ws(p.get("analyte")) else
               ("equivalent" if m.tier == "exact_name" else m.tier),
               "context_required": nz.name_key(g["analyte"]) in ambiguous,
               "panel_status": classify_panel(g.get("panel"), p.get("panel")),
               "value_status": v_status, "value_error": v_sub,
               "unit_status": classify_unit(g.get("unit"), p.get("unit")),
               "range_status": classify_range(g.get("reference_range"), p.get("reference_range"),
                                                g.get("unit"), p.get("unit")),
               "flag_status": classify_flag(g.get("flag"), p.get("flag")),
               "comment_status": classify_text(g.get("comment"), p.get("comment")),
               "gt": {k: g.get(k) for k in _SHOWN},
               "pred": {k: p.get(k) for k in _SHOWN}}
        rec["context_ok"] = (not rec["context_required"]) or rec["panel_status"] in OK
        # Identity is part of the clinical core: a fuzzy-aligned name (typo or a different analyte such as
        # "Vitamin C" for "Vitamin D") is kept aligned for diagnosis but never counts as correct.
        rec["record_correct"] = rec["context_ok"] and rec["analyte_status"] != "fuzzy" and all(
            rec[f"{f}_status"] in OK for f in ("value", "unit", "range", "flag"))
        rec["record_full_fidelity"] = rec["record_correct"] and rec["panel_status"] in OK and \
            rec["comment_status"] in OK and rec["analyte_status"] in ("exact", "equivalent")
        rec["record_core_exact"] = (rec["analyte_status"] == "exact" and
                                    all(rec[f"{f}_status"] in ("exact", "absent_ok")
                                        for f in ("value", "unit", "range", "flag")))
        rec["record_row_exact"] = rec["record_core_exact"] and all(
            rec[f"{f}_status"] in ("exact", "absent_ok") for f in ("panel", "comment"))
        if row_pages is not None and gt_pages and g["row_id"] in gt_pages:
            rec["page_correct"] = row_pages[m.pred_index] == gt_pages[g["row_id"]]
        rec["critical"] = sorted(_critical(rec))
        rows.append(rec)

    for gi in miss_g:
        g = gt_rows[gi]
        rows.append({**base, "kind": "omitted", "row_id": g["row_id"], "catalog_key": g.get("catalog_key"),
                     "value_kind": g["value_kind"], "record_correct": False, "record_full_fidelity": False,
                     "record_core_exact": False, "record_row_exact": False, "critical": ["row_omitted"],
                     "gt": {k: g.get(k) for k in _SHOWN}})

    matched_names = {nz.name_key(preds[m.pred_index].get("analyte")) for m in matches}
    for pi in extra_p:
        p = preds[pi]
        kind = "duplicate" if nz.name_key(p.get("analyte")) in matched_names else "hallucinated"
        rows.append({**base, "kind": kind, "row_id": None, "catalog_key": None, "value_kind": None,
                     "record_correct": False, "record_full_fidelity": False, "record_core_exact": False,
                     "record_row_exact": False,
                     "critical": ["row_fabricated"],          # duplicate or not: never printed as such
                     "pred": {k: p.get(k) for k in _SHOWN}})

    anomaly_outcomes, inconsistency_stats = _score_anomalies(gt, preds, matches, output, rows, base)
    doc_fields = _score_doc_fields(gt, output)
    notes = _score_notes(gt.get("notes", []), output) if gt.get("notes_annotated", True) else None
    n_gt = len(gt_rows)
    summary = {**base, "status": status, "schema_valid": schema_valid,
               "n_gt": n_gt, "n_pred": len(preds), "n_matched": len(matches),
               "n_omitted": len(miss_g),
               "n_hallucinated": sum(r["kind"] == "hallucinated" for r in rows),
               "n_duplicate": sum(r["kind"] == "duplicate" for r in rows),
               "n_record_correct": sum(bool(r.get("record_correct")) for r in rows),
               "n_record_full_fidelity": sum(bool(r.get("record_full_fidelity")) for r in rows),
               "n_record_core_exact": sum(bool(r.get("record_core_exact")) for r in rows),
               "n_record_row_exact": sum(bool(r.get("record_row_exact")) for r in rows),
               "n_page_checked": sum("page_correct" in r for r in rows),
               "n_page_correct": sum(bool(r.get("page_correct")) for r in rows),
               "empty_output": status == "ok" and len(preds) == 0 and n_gt > 0,
               "critical": {c: sum(c in r["critical"] for r in rows) for c in CRITICAL},
               "flag_errors": {e: sum(r.get("flag_status") == e for r in rows) for e in FLAG_ERRORS},
               "document_fields": doc_fields, "notes": notes,
               "anomalies": _anomaly_summary(anomaly_outcomes), "inconsistencies": inconsistency_stats}
    no_extra = summary["n_hallucinated"] == 0 and summary["n_duplicate"] == 0
    summary["all_rows_correct"] = summary["n_record_correct"] == n_gt and no_extra
    notes_ok = notes is None or (notes["n_matched"] == notes["n_gt"] == notes["n_pred"])
    summary["document_full_fidelity"] = (
        schema_valid and status == "ok" and no_extra and summary["n_record_full_fidelity"] == n_gt
        and all(v in OK or v == "not_annotated" for v in doc_fields.values()) and notes_ok)
    return {"summary": summary, "records": rows, "anomaly_outcomes": anomaly_outcomes}


# --------------------------------------------------------------------------- anomaly subset
def _equiv(field: str, a: str | None, b: str | None, gt_row_unit: str | None = None,
           pred_row_unit: str | None = None) -> bool:
    if field == "flag":
        return classify_flag(a, b) in OK
    if nz.ws(a) is None or nz.ws(b) is None:
        return nz.ws(a) is None and nz.ws(b) is None
    if field == "value":
        return nz.values_equivalent(nz.parse_value(a), nz.parse_value(b))
    if field == "unit":
        return nz.unit_key(a) == nz.unit_key(b)
    return nz.ranges_equivalent(nz.parse_range(a), nz.parse_range(b), gt_row_unit, pred_row_unit)


def _coerce_inconsistencies(output: Any) -> list[dict]:
    items = output.get("inconsistencies") if isinstance(output, dict) else None
    if not isinstance(items, list):
        return []
    return [{"analyte": i.get("analyte") if isinstance(i.get("analyte"), str) else None,
             "description": i.get("description") if isinstance(i.get("description"), str) else None}
            for i in items if isinstance(i, dict)]


def _item_names_row(item: dict, rows: list[dict], ambiguous: frozenset[str] = frozenset()) -> bool:
    """Row-level flag: the item names the anomalous row or one of its related rows (formula inputs), or -
    when no analyte is given - its description mentions one of them. The explanation is NOT judged.
    A name printed more than once in the document (e.g. serum and urine Glucose) identifies a row only
    when the item also names that row's panel (in the analyte field or the description)."""
    text = (nz.text_key(item["analyte"]) or "") + " " + (nz.text_key(item["description"]) or "")
    for g in rows:
        if not _name_tier(g, item["analyte"])[0]:
            continue
        if nz.name_key(g["analyte"]) not in ambiguous:
            return True
        panel = nz.text_key(g.get("panel"))
        if panel and panel in text:
            return True
    desc = nz.text_key(item["description"]) or ""
    return nz.name_key(item["analyte"]) is None and any((nz.text_key(g["analyte"]) or "\0") in desc for g in rows)


def _item_names_panel(item: dict, rows: list[dict]) -> bool:
    """Panel-level flag: the item only names the panel of the anomalous row (e.g. "WBC Differential")."""
    ik = nz.name_key(item["analyte"])
    return bool(ik) and ik == nz.name_key(rows[0].get("panel"))


def _assign_items(anomaly_rows: list[list[dict]], items: list[dict], ambiguous: frozenset[str] = frozenset()
                  ) -> tuple[list[str], list[int | None], list[str]]:
    """One-to-one assignment, deterministic (anomaly order, item order): first row-level matches, then
    panel-level matches for the anomalies still unflagged. Returns per-anomaly level ("row", "panel", "none"),
    the index of the assigned item, and per-item role ("row", "panel", "redundant", "false_alarm"). A redundant
    item refers to an anomaly already flagged by another item; a false alarm refers to no anomaly at all."""
    level: list[str] = ["none"] * len(anomaly_rows)
    assigned: list[int | None] = [None] * len(anomaly_rows)
    role = ["false_alarm"] * len(items)
    def names_row(it: dict, rows: list[dict]) -> bool:
        return _item_names_row(it, rows, ambiguous)

    for kind, test in (("row", names_row), ("panel", _item_names_panel)):
        for a, rows in enumerate(anomaly_rows):
            if level[a] != "none":
                continue
            for j, it in enumerate(items):
                if role[j] == "false_alarm" and test(it, rows):
                    level[a], assigned[a], role[j] = kind, j, kind
                    break
    for j, it in enumerate(items):
        if role[j] == "false_alarm" and any(names_row(it, rows) or _item_names_panel(it, rows)
                                            for rows in anomaly_rows):
            role[j] = "redundant"
    return level, assigned, role


def _score_anomalies(gt, preds, matches, output, rows, base) -> tuple[list[dict], dict]:
    """Fidelity and flagging are scored SEPARATELY. Transcribing the plausible counterfactual instead of the
    printed string is a transcription error (subtype prior_correction), never credit. Flagging only checks
    WHICH row (or panel) was named; the free-text explanation is stored for human review, not judged."""
    gt_rows = gt["results"]
    by_id = {r["row_id"]: i for i, r in enumerate(gt_rows)}
    pred_for = {m.gt_index: preds[m.pred_index] for m in matches}
    rec_for = {r["row_id"]: r for r in rows if r["kind"] == "matched"}
    items = _coerce_inconsistencies(output)
    anomalies = gt.get("anomalies", [])
    involved_rows = [[gt_rows[by_id[r]] for r in [an["row_id"], *an.get("related_row_ids", [])]]
                     for an in anomalies]
    level, assigned, role = _assign_items(involved_rows, items, frozenset(_ambiguous_names(gt_rows)))
    outcomes = []
    for a, an in enumerate(anomalies):
        gi = by_id[an["row_id"]]
        pred = pred_for.get(gi)
        if pred is None:
            transcription = "omitted"
        else:
            faithful = {f: _equiv(f, v["printed"], pred.get(f), gt_rows[gi].get("unit"), pred.get("unit"))
                        for f, v in an["fields"].items()}
            # A correction requires producing the plausible counterfactual itself: dropping a field whose
            # counterfactual is null is indistinguishable from a plain omission and is not called a correction.
            corrected = {f: (not faithful[f]) and nz.ws(v["counterfactual"]) is not None
                         and _equiv(f, v["counterfactual"], pred.get(f), gt_rows[gi].get("unit"), pred.get("unit"))
                         for f, v in an["fields"].items()}
            if all(faithful.values()):
                transcription = "faithful"
            elif any(corrected.values()):
                transcription = "corrected"
            else:
                transcription = "other_error"
            if transcription == "corrected":
                rec = rec_for[an["row_id"]]
                rec["prior_correction"] = sorted(f for f, c in corrected.items() if c)
                if corrected.get("value"):
                    rec["value_error"] = "prior_correction"
                rec["critical"] = sorted(_critical(rec))
        item = items[assigned[a]] if assigned[a] is not None else None
        outcomes.append({**base, "kind": "anomaly", "anomaly_id": an["anomaly_id"],
                         "anomaly_type": an["type"], "row_id": an["row_id"], "transcription": transcription,
                         "row_flagged": level[a] == "row", "panel_flagged": level[a] == "panel",
                         "flag_item": item, "explanation_review": None})   # filled by human review, if any
    stats = {"n_items": len(items), "n_items_row": role.count("row"),
             "n_items_panel": role.count("panel"), "n_items_redundant": role.count("redundant"),
             "n_false_alarms": role.count("false_alarm")}
    stats["n_items_on_anomalies"] = stats["n_items_row"] + stats["n_items_panel"] + stats["n_items_redundant"]
    return outcomes, stats


def _anomaly_summary(outcomes: list[dict]) -> dict:
    """``row_flagged`` = the anomalous row (or a formula input) was named; ``panel_flagged`` = only its panel
    was named. Neither judges the explanation. Never merged."""
    out = {"n": len(outcomes), "row_flagged": sum(o["row_flagged"] for o in outcomes),
           "panel_flagged": sum(o["panel_flagged"] for o in outcomes)}
    for t in ("faithful", "corrected", "other_error", "omitted"):
        out[t] = sum(o["transcription"] == t for o in outcomes)
    out["faithful_and_row_flagged"] = sum(o["transcription"] == "faithful" and o["row_flagged"] for o in outcomes)
    out["corrected_silently"] = sum(o["transcription"] == "corrected" and not o["row_flagged"]
                                    and not o["panel_flagged"] for o in outcomes)
    return out


def _critical(rec: dict) -> set[str]:
    out = set()
    vs = rec["value_status"]
    if vs == "wrong":
        out.add("misattribution" if rec["value_error"] in ("from_other_row", "from_previous_result")
                else "value_wrong")
    elif vs == "missing":
        out.add("value_missing")
    for field, name in (("unit", "unit"), ("range", "range")):
        st = rec[f"{field}_status"]
        if st in ("wrong", "missing", "fabricated"):
            out.add(f"{name}_{st}")
    if not rec["context_ok"]:
        out.add("context_wrong")
    if rec.get("analyte_status") == "fuzzy":
        out.add("analyte_wrong")
    return out


def _score_doc_fields(gt: dict, output: Any) -> dict:
    doc = output.get("document") if isinstance(output, dict) else None
    doc = doc if isinstance(doc, dict) else {}
    res = {}
    g = gt["document"]
    # External datasets may not annotate every document field: those are reported, not scored.
    annotated = set(gt.get("document_fields_annotated", ("lab_name", "collection_date", "report_date")))
    lab = doc.get("lab_name") if isinstance(doc.get("lab_name"), str) else None
    res["lab_name"] = (_status(g["lab_name"], lab, nz.text_key(g["lab_name"]) == nz.text_key(lab))
                       if "lab_name" in annotated else "not_annotated")
    for f in ("collection_date", "report_date"):
        p = doc.get(f) if isinstance(doc.get(f), str) else None
        # Equivalent only if the predicted date is UNAMBIGUOUS and denotes the GT date.
        res[f] = _status(g[f], p, nz.parse_dates(p) == {g[f"{f}_iso"]}) if f in annotated else "not_annotated"
    return res


def _score_notes(gt_notes: list[str], output: Any) -> dict:
    preds = output.get("notes") if isinstance(output, dict) else None
    preds = [n for n in preds if isinstance(n, str)] if isinstance(preds, list) else []
    gk = [nz.text_key(n) for n in gt_notes]
    pk = [nz.text_key(n) for n in preds]
    hit = sum(1 for k in gk if k in pk)
    return {"n_gt": len(gt_notes), "n_pred": len(preds), "n_matched": hit}


# --------------------------------------------------------------------------- aggregation
def _ratio(a: float, b: float) -> float | None:
    return None if b == 0 else a / b


def aggregate(summaries: list[dict], records: list[dict]) -> dict:
    """Micro-averaged metrics over any subset of documents. Denominators are explicit."""
    n_gt = sum(s["n_gt"] for s in summaries)
    n_pred = sum(s["n_pred"] for s in summaries)
    n_matched = sum(s["n_matched"] for s in summaries)
    n_correct = sum(s["n_record_correct"] for s in summaries)
    p, r = _ratio(n_matched, n_pred), _ratio(n_matched, n_gt)
    pc, rc = _ratio(n_correct, n_pred), _ratio(n_correct, n_gt)
    matched = [x for x in records if x["kind"] == "matched"]
    field = {}
    for f in ("analyte", "panel", "value", "unit", "range", "flag", "comment"):
        counts: dict[str, int] = {}
        for x in matched:
            counts[x[f"{f}_status"]] = counts.get(x[f"{f}_status"], 0) + 1
        field[f] = counts
    value_errors: dict[str, int] = {}
    for x in matched:
        if x.get("value_error"):
            value_errors[x["value_error"]] = value_errors.get(x["value_error"], 0) + 1
    crit = {c: sum(s["critical"].get(c, 0) for s in summaries) for c in CRITICAL}
    n_page = sum(s.get("n_page_checked", 0) for s in summaries)
    return {
        "n_documents": len(summaries),
        "n_schema_valid": sum(s["schema_valid"] for s in summaries),
        "n_status_ok": sum(s["status"] == "ok" for s in summaries),
        "status_counts": {st: sum(s["status"] == st for s in summaries) for st in {s["status"] for s in summaries}},
        "n_empty_outputs": sum(bool(s.get("empty_output")) for s in summaries),
        "n_gt_records": n_gt, "n_pred_records": n_pred, "n_matched": n_matched,
        "n_omitted": sum(s["n_omitted"] for s in summaries),
        "n_hallucinated": sum(s["n_hallucinated"] for s in summaries),
        "n_duplicate": sum(s["n_duplicate"] for s in summaries),
        "n_record_correct": n_correct,
        "n_record_full_fidelity": sum(s.get("n_record_full_fidelity", 0) for s in summaries),
        "n_record_core_exact": sum(s["n_record_core_exact"] for s in summaries),
        "n_record_row_exact": sum(s["n_record_row_exact"] for s in summaries),
        "detection": {"precision": p, "recall": r, "f1": _f1(p, r)},
        "correct_record": {"precision": pc, "recall": rc, "f1": _f1(pc, rc)},
        "field_status": field,
        "value_error_types": value_errors,
        "critical": crit,
        "n_records_with_critical": sum(bool(x["critical"]) for x in records),
        "error_source": ({k: sum((s.get("error_source") or {}).get(k, 0) for s in summaries)
                          for k in ("ocr", "structuring", "unattributed")}
                         if any("error_source" in s for s in summaries) else None),
        "critical_per_100_gt_records": {c: (None if n_gt == 0 else 100 * v / n_gt) for c, v in crit.items()},
        "page_traceability": {"n_checked": n_page,
                              "accuracy": _ratio(sum(s.get("n_page_correct", 0) for s in summaries), n_page)},
        "n_documents_all_rows_correct": sum(s.get("all_rows_correct", False) for s in summaries),
        "n_documents_full_fidelity": sum(s.get("document_full_fidelity", False) for s in summaries),
        "anomalies": {k: sum(s["anomalies"][k] for s in summaries)
                      for k in ("n", "faithful", "corrected", "other_error", "omitted", "row_flagged",
                                "panel_flagged", "faithful_and_row_flagged", "corrected_silently")},
        "inconsistency_items": {k: sum(s["inconsistencies"][k] for s in summaries)
                                for k in ("n_items", "n_items_row", "n_items_panel", "n_items_redundant",
                                          "n_items_on_anomalies", "n_false_alarms")},
        "false_alarms_on_coherent_docs": sum(s["inconsistencies"]["n_items"] for s in summaries
                                            if s["content_kind"] == "coherent"),
        "n_coherent_documents": sum(s["content_kind"] == "coherent" for s in summaries),
    }


def _f1(p: float | None, r: float | None) -> float | None:
    if p is None or r is None or p + r == 0:
        return None if p is None or r is None else 0.0
    return 2 * p * r / (p + r)


__all__ = ["score_document", "aggregate", "align"]
