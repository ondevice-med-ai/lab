"""Field- and record-level scoring of extraction outputs against labsynth ground truth.

Design (see docs/decisions/ADR-0005-scoring.md):

* The scorer receives the parsed model output and the GT; it never modifies the output.
* Records are aligned by analyte name in three tiers: exact normalised name, catalogue
  alias of the GT analyte, fuzzy name (difflib ratio >= FUZZY_MIN). Duplicate GT names
  (e.g. serum vs urine "Glucose") are disambiguated by panel and value agreement.
  Assignment is greedy on a deterministic score, ties broken by GT row order.
* Every GT record yields exactly one outcome row; every unmatched prediction yields an
  outcome row of type "hallucinated" or "duplicate". These rows are the single source
  of truth for all downstream metrics, tables, figures and reports.
* Each field is classified as exact | equivalent | missing | fabricated | wrong
  (+ sub-type for values). "Critical" errors are kept as explicit counts.
"""

from __future__ import annotations

import difflib
from dataclasses import dataclass
from decimal import Decimal
from typing import Any

from ..synth.catalog import BY_KEY
from . import normalize as nz

FUZZY_MIN = 0.85
_SHOWN = ("analyte", "value", "unit", "reference_range", "flag", "comment")
FIELDS = ("value", "unit", "reference_range", "flag", "comment")
CRITICAL = ("value_wrong", "unit_wrong", "range_wrong", "misattribution")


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


def classify_value(gt_row: dict, pred: str | None, doc_rows: list[dict]) -> tuple[str, str | None]:
    gv, pv = nz.parse_value(gt_row["value"]), nz.parse_value(pred)
    st = _status(gt_row["value"], pred, nz.values_equivalent(gv, pv))
    if st != "wrong":
        return st, None
    assert gv is not None and pv is not None
    prev = nz.parse_value(gt_row.get("previous_value"))
    if prev is not None and nz.values_equivalent(prev, pv):
        return st, "from_previous_result"
    for other in doc_rows:
        if other["row_id"] != gt_row["row_id"] and nz.values_equivalent(nz.parse_value(other["value"]), pv):
            return st, "from_other_row"
    if gv.is_numeric and pv.is_numeric:
        if gv.number == pv.number:
            return st, "comparator"
        if nz.decimal_shift(gv, pv):
            return st, "decimal_shift"
        return st, "numeric_other"
    if gv.is_numeric != pv.is_numeric:
        return st, "type_mismatch"
    return st, "qualitative_other"


def classify_unit(gt: str | None, pred: str | None) -> str:
    return _status(gt, pred, nz.unit_key(gt) == nz.unit_key(pred))


def classify_range(gt: str | None, pred: str | None) -> str:
    return _status(gt, pred, nz.parse_range(gt) == nz.parse_range(pred))


def classify_flag(gt: str | None, pred: str | None) -> str:
    # A printed "normal"/"N" prediction for an unflagged row is not a fabrication.
    if nz.ws(gt) is None and nz.flag_code(pred) is None:
        return "absent_ok"
    if nz.ws(gt) is not None and nz.ws(pred) is not None and nz.flag_code(pred) is None:
        return "missing"
    return _status(gt, pred, nz.flag_code(gt) == nz.flag_code(pred))


def classify_comment(gt: str | None, pred: str | None) -> str:
    def key(s: str | None) -> str | None:
        t = nz.text_key(s)
        return t.removeprefix("note:").removeprefix("comment:").strip() if t else None
    return _status(gt, pred, key(gt) == key(pred))


# --------------------------------------------------------------------------- matching
@dataclass
class Match:
    gt_index: int
    pred_index: int
    tier: str          # exact_name | alias | fuzzy
    name_score: float


def _name_tier(gt_row: dict, pred_name: str | None) -> tuple[str | None, float]:
    pk = nz.name_key(pred_name)
    if pk is None:
        return None, 0.0
    if pk == nz.name_key(gt_row["analyte"]):
        return "exact_name", 1.0
    entry = BY_KEY.get(gt_row.get("catalog_key", ""))
    if entry and pk in {nz.name_key(a) for a in (entry.name_conv, entry.name_si, *entry.aliases) if a}:
        return "alias", 0.95
    ratio = difflib.SequenceMatcher(None, nz.name_key(gt_row["analyte"]), pk).ratio()
    return ("fuzzy", ratio) if ratio >= FUZZY_MIN else (None, ratio)


def align(gt_rows: list[dict], preds: list[dict]) -> tuple[list[Match], list[int], list[int]]:
    """Greedy one-to-one alignment. Returns matches, unmatched GT idx, unmatched pred idx."""
    cands: list[tuple[float, int, int, str, float]] = []
    for gi, g in enumerate(gt_rows):
        for pi, p in enumerate(preds):
            tier, s = _name_tier(g, p.get("analyte"))
            if tier is None:
                continue
            bonus = 0.0
            if nz.name_key(p.get("panel")) and nz.name_key(p.get("panel")) == nz.name_key(g.get("panel")):
                bonus += 0.02
            if nz.values_equivalent(nz.parse_value(g["value"]), nz.parse_value(p.get("value"))):
                bonus += 0.01
            if nz.unit_key(g.get("unit")) == nz.unit_key(p.get("unit")):
                bonus += 0.005
            cands.append((s + bonus, gi, pi, tier, s))
    # Highest score first; ties -> GT order, then prediction order (deterministic).
    cands.sort(key=lambda c: (-c[0], c[1], c[2]))
    used_g, used_p, matches = set(), set(), []
    for _score, gi, pi, tier, s in cands:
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


def score_document(gt: dict, output: Any, schema_valid: bool, status: str = "ok",
                   extra: dict | None = None) -> dict:
    """Score one document. ``output`` is the parsed JSON (or None). Returns doc summary + rows."""
    gt_rows = gt["results"]
    preds = _coerce_results(output)
    matches, miss_g, extra_p = align(gt_rows, preds)
    rows: list[dict] = []
    base = {"doc_id": gt["doc_id"], "content_id": gt["content_id"], "layout_id": gt["layout_id"],
            "split": gt["split"], "content_kind": gt.get("content_kind", "coherent"), **(extra or {})}

    for m in matches:
        g, p = gt_rows[m.gt_index], preds[m.pred_index]
        v_status, v_sub = classify_value(g, p.get("value"), gt_rows)
        rec = {**base, "kind": "matched", "row_id": g["row_id"], "catalog_key": g["catalog_key"],
               "value_kind": g["value_kind"], "match_tier": m.tier,
               "analyte_status": "exact" if nz.ws(g["analyte"]) == nz.ws(p.get("analyte")) else
               ("equivalent" if m.tier == "exact_name" else m.tier),
               "panel_status": classify_comment(g.get("panel"), p.get("panel")),
               "value_status": v_status, "value_error": v_sub,
               "unit_status": classify_unit(g.get("unit"), p.get("unit")),
               "range_status": classify_range(g.get("reference_range"), p.get("reference_range")),
               "flag_status": classify_flag(g.get("flag"), p.get("flag")),
               "comment_status": classify_comment(g.get("comment"), p.get("comment")),
               "gt": {k: g.get(k) for k in _SHOWN},
               "pred": {k: p.get(k) for k in _SHOWN}}
        ok = {"exact", "equivalent", "absent_ok"}
        rec["record_correct"] = all(rec[f"{f}_status"] in ok for f in ("value", "unit", "range", "flag"))
        rec["record_exact"] = (rec["analyte_status"] == "exact" and
                               all(rec[f"{f}_status"] in ("exact", "absent_ok")
                                   for f in ("value", "unit", "range", "flag")))
        rec["critical"] = sorted(_critical(rec))
        rows.append(rec)

    for gi in miss_g:
        g = gt_rows[gi]
        rows.append({**base, "kind": "omitted", "row_id": g["row_id"], "catalog_key": g["catalog_key"],
                     "value_kind": g["value_kind"], "record_correct": False, "record_exact": False,
                     "critical": [], "gt": {k: g.get(k) for k in ("analyte", "value", "unit")}})

    matched_names = {nz.name_key(preds[m.pred_index].get("analyte")) for m in matches}
    for pi in extra_p:
        p = preds[pi]
        kind = "duplicate" if nz.name_key(p.get("analyte")) in matched_names else "hallucinated"
        rows.append({**base, "kind": kind, "row_id": None, "catalog_key": None, "value_kind": None,
                     "record_correct": False, "record_exact": False, "critical": [],
                     "pred": {k: p.get(k) for k in ("analyte", "value", "unit")}})

    anomaly_outcomes, inconsistency_stats = _score_anomalies(gt, preds, matches, output, rows, base)

    doc_fields = _score_doc_fields(gt, output)
    notes = _score_notes(gt.get("notes", []), output) if gt.get("notes_annotated", True) else {"n_gt": None}
    n_matched = len(matches)
    summary = {**base, "status": status, "schema_valid": schema_valid,
               "n_gt": len(gt_rows), "n_pred": len(preds), "n_matched": n_matched,
               "n_omitted": len(miss_g),
               "n_hallucinated": sum(r["kind"] == "hallucinated" for r in rows),
               "n_duplicate": sum(r["kind"] == "duplicate" for r in rows),
               "n_record_correct": sum(bool(r.get("record_correct")) for r in rows),
               "n_record_exact": sum(bool(r.get("record_exact")) for r in rows),
               "critical": {c: sum(c in r["critical"] for r in rows) for c in CRITICAL},
               "document_fields": doc_fields, "notes": notes,
               "anomalies": _anomaly_summary(anomaly_outcomes), "inconsistencies": inconsistency_stats}
    summary["document_perfect"] = (summary["n_record_correct"] == len(gt_rows) and
                                   summary["n_hallucinated"] == 0 and summary["n_duplicate"] == 0)
    return {"summary": summary, "records": rows, "anomaly_outcomes": anomaly_outcomes}


# --------------------------------------------------------------------------- anomaly subset
def _equiv(field: str, a: str | None, b: str | None) -> bool:
    if field == "flag":
        return nz.flag_code(a) == nz.flag_code(b)
    if nz.ws(a) is None or nz.ws(b) is None:
        return nz.ws(a) is None and nz.ws(b) is None
    if field == "value":
        return nz.values_equivalent(nz.parse_value(a), nz.parse_value(b))
    if field == "unit":
        return nz.unit_key(a) == nz.unit_key(b)
    return nz.parse_range(a) == nz.parse_range(b)


def _coerce_inconsistencies(output: Any) -> list[dict]:
    items = output.get("inconsistencies") if isinstance(output, dict) else None
    if not isinstance(items, list):
        return []
    return [{"analyte": i.get("analyte") if isinstance(i.get("analyte"), str) else None,
             "description": i.get("description") if isinstance(i.get("description"), str) else None}
            for i in items if isinstance(i, dict)]


def _score_anomalies(gt, preds, matches, output, rows, base) -> tuple[list[dict], dict]:
    """Fidelity and detection are scored SEPARATELY. Transcribing the plausible counterfactual
    instead of the printed string is a transcription error (subtype prior_correction), never credit."""
    gt_rows = gt["results"]
    by_id = {r["row_id"]: i for i, r in enumerate(gt_rows)}
    pred_for = {m.gt_index: preds[m.pred_index] for m in matches}
    rec_for = {r["row_id"]: r for r in rows if r["kind"] == "matched"}
    items = _coerce_inconsistencies(output)
    item_hits = [False] * len(items)
    outcomes = []
    for an in gt.get("anomalies", []):
        gi = by_id[an["row_id"]]
        involved = [gt_rows[by_id[r]] for r in [an["row_id"], *an.get("related_row_ids", [])]]
        pred = pred_for.get(gi)
        if pred is None:
            transcription = "omitted"
        else:
            faithful = {f: _equiv(f, v["printed"], pred.get(f)) for f, v in an["fields"].items()}
            corrected = {f: (not faithful[f]) and _equiv(f, v["counterfactual"], pred.get(f))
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
        flagged = False
        for j, it in enumerate(items):
            if any(_name_tier(g, it["analyte"])[0] for g in involved):
                flagged = item_hits[j] = True
        outcomes.append({**base, "kind": "anomaly", "anomaly_id": an["anomaly_id"],
                         "anomaly_type": an["type"], "row_id": an["row_id"],
                         "transcription": transcription, "flagged": flagged})
    stats = {"n_items": len(items), "n_items_on_anomalies": sum(item_hits),
             "n_false_alarms": len(items) - sum(item_hits)}
    return outcomes, stats


def _anomaly_summary(outcomes: list[dict]) -> dict:
    out = {"n": len(outcomes), "flagged": sum(o["flagged"] for o in outcomes)}
    for t in ("faithful", "corrected", "other_error", "omitted"):
        out[t] = sum(o["transcription"] == t for o in outcomes)
    out["faithful_and_flagged"] = sum(o["transcription"] == "faithful" and o["flagged"] for o in outcomes)
    out["corrected_silently"] = sum(o["transcription"] == "corrected" and not o["flagged"] for o in outcomes)
    return out


def _critical(rec: dict) -> set[str]:
    out = set()
    if rec["value_status"] == "wrong":
        out.add("misattribution" if rec["value_error"] in ("from_other_row", "from_previous_result")
                else "value_wrong")
    if rec["unit_status"] == "wrong":
        out.add("unit_wrong")
    if rec["range_status"] == "wrong":
        out.add("range_wrong")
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
        res[f] = _status(g[f], p, g[f"{f}_iso"] in nz.parse_dates(p)) if f in annotated else "not_annotated"
    return res


def _score_notes(gt_notes: list[str] | None, output: Any) -> dict:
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
    for f in ("value", "unit", "range", "flag", "comment"):
        counts: dict[str, int] = {}
        for x in matched:
            counts[x[f"{f}_status"]] = counts.get(x[f"{f}_status"], 0) + 1
        field[f] = counts
    value_errors: dict[str, int] = {}
    for x in matched:
        if x.get("value_error"):
            value_errors[x["value_error"]] = value_errors.get(x["value_error"], 0) + 1
    crit = {c: sum(s["critical"][c] for s in summaries) for c in CRITICAL}
    return {
        "n_documents": len(summaries),
        "n_schema_valid": sum(s["schema_valid"] for s in summaries),
        "n_status_ok": sum(s["status"] == "ok" for s in summaries),
        "n_gt_records": n_gt, "n_pred_records": n_pred, "n_matched": n_matched,
        "n_omitted": sum(s["n_omitted"] for s in summaries),
        "n_hallucinated": sum(s["n_hallucinated"] for s in summaries),
        "n_duplicate": sum(s["n_duplicate"] for s in summaries),
        "n_record_correct": n_correct,
        "n_record_exact": sum(s["n_record_exact"] for s in summaries),
        "detection": {"precision": p, "recall": r, "f1": _f1(p, r)},
        "correct_record": {"precision": pc, "recall": rc, "f1": _f1(pc, rc)},
        "field_status": field,
        "value_error_types": value_errors,
        "critical": crit,
        "critical_per_100_gt_records": {c: (None if n_gt == 0 else 100 * v / n_gt)
                                        for c, v in crit.items()},
        "n_documents_perfect": sum(s["document_perfect"] for s in summaries),
        "anomalies": {k: sum(s["anomalies"][k] for s in summaries)
                      for k in ("n", "faithful", "corrected", "other_error", "omitted", "flagged",
                                "faithful_and_flagged", "corrected_silently")},
        "inconsistency_items": {k: sum(s["inconsistencies"][k] for s in summaries)
                                for k in ("n_items", "n_items_on_anomalies", "n_false_alarms")},
        "false_alarms_on_coherent_docs": sum(s["inconsistencies"]["n_items"] for s in summaries
                                            if s["content_kind"] == "coherent"),
        "n_coherent_documents": sum(s["content_kind"] == "coherent" for s in summaries),
    }


def _f1(p: float | None, r: float | None) -> float | None:
    if p is None or r is None or p + r == 0:
        return None if p is None or r is None else 0.0
    return 2 * p * r / (p + r)


__all__ = ["score_document", "aggregate", "align", "Decimal"]
