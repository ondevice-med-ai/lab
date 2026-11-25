"""``omai score``: score a run directory against a labsynth dataset.

Run directory contract (written by runners, never by the scorer):

    <run_dir>/run.json
    <run_dir>/predictions/<doc_id>__<rendition>.json
        {"doc_id": str, "rendition": "pdf"|"png"|"scan", "status": "ok"|"error"|"timeout"|...,
         "raw_output": str | null,      # exactly what the system returned
         "output": object | null,       # JSON parsed by the runner WITHOUT any repair, else null
         ...timing / resource fields...}

Derived outputs (always regenerable, never edited by hand):

    <run_dir>/scores/records.jsonl     one row per GT record + one per unmatched prediction
    <run_dir>/scores/documents.jsonl   one row per scored document
    <run_dir>/scores/aggregate.json    micro-averaged metrics, overall and per rendition/layout/split
"""

from __future__ import annotations

import json
from importlib import resources
from pathlib import Path

import jsonschema

from ..envinfo import redact_home
from .score import aggregate, score_document

SCORER_VERSION = "0.2.0"


DEFAULT_SCHEMA = "extraction-0.2"


def load_schema(name: str = DEFAULT_SCHEMA) -> dict:
    return json.loads(resources.files("omai.schemas").joinpath(f"{name}.schema.json").read_text(encoding="utf-8"))


def schema_errors(output: object, schema: dict) -> list[str]:
    v = jsonschema.Draft202012Validator(schema)
    return [e.message for e in v.iter_errors(output)][:20]


def score_run(run_dir: Path, dataset_dir: Path) -> dict:
    run_file = run_dir / "run.json"
    run_meta = json.loads(run_file.read_text(encoding="utf-8")) if run_file.exists() else {}
    # Runs record the contract they were produced under; runs predating the field used v0.1.
    schema_name = run_meta.get("output_schema", "extraction-0.1")
    schema = load_schema(schema_name)
    pred_dir = run_dir / "predictions"
    summaries, records, anomalies = [], [], []
    for f in sorted(pred_dir.glob("*.json")):
        pred = json.loads(f.read_text(encoding="utf-8"))
        gt = json.loads((dataset_dir / "gt" / f"{pred['doc_id']}.json").read_text(encoding="utf-8"))
        output = pred.get("output")
        errs = schema_errors(output, schema) if output is not None else ["no parsed output"]
        res = score_document(
            gt,
            output,
            schema_valid=not errs,
            status=pred.get("status", "ok"),
            extra={"rendition": pred.get("rendition")},
        )
        res["summary"]["schema_errors"] = errs
        summaries.append(res["summary"])
        records.extend(res["records"])
        anomalies.extend(res["anomaly_outcomes"])

    out = {
        "scorer_version": SCORER_VERSION,
        "output_schema": schema_name,
        "dataset_dir": redact_home(dataset_dir.as_posix()),
        "lenient": {"overall": aggregate(summaries, records)},
        "by": {},
    }
    for key in ("rendition", "layout_id", "split", "content_kind"):
        groups = sorted({s[key] for s in summaries if s.get(key) is not None})
        out["by"][key] = {
            g: aggregate([s for s in summaries if s[key] == g], [r for r in records if r.get(key) == g]) for g in groups
        }
    # Strict end-to-end view: schema-invalid or failed documents count as empty predictions.
    strict_s, strict_r = [], []
    for s in summaries:
        if s["schema_valid"] and s["status"] == "ok":
            strict_s.append(s)
            strict_r.extend(
                r for r in records if r["doc_id"] == s["doc_id"] and r.get("rendition") == s.get("rendition")
            )
        else:
            gt = json.loads((dataset_dir / "gt" / f"{s['doc_id']}.json").read_text(encoding="utf-8"))
            empty = score_document(
                gt, None, schema_valid=False, status=s["status"], extra={"rendition": s.get("rendition")}
            )
            strict_s.append(empty["summary"])
            strict_r.extend(empty["records"])
    out["strict_end_to_end"] = {"overall": aggregate(strict_s, strict_r)}

    sd = run_dir / "scores"
    sd.mkdir(exist_ok=True)
    _jsonl(sd / "records.jsonl", records)
    _jsonl(sd / "documents.jsonl", summaries)
    _jsonl(sd / "anomalies.jsonl", anomalies)
    (sd / "aggregate.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8", newline="\n")
    return out


def _jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")


def _cmd(args) -> int:
    out = score_run(Path(args.run_dir), Path(args.dataset))
    o = out["lenient"]["overall"]
    print(
        json.dumps(
            {
                k: o[k]
                for k in ("n_documents", "n_schema_valid", "n_gt_records", "n_matched", "n_record_correct", "critical")
            },
            indent=2,
        )
    )
    return 0


def register(sub) -> None:
    p = sub.add_parser("score", help="score a run directory (predictions/*.json)")
    p.add_argument("run_dir")
    p.add_argument("--dataset", required=True, help="labsynth dataset version directory")
    p.set_defaults(func=_cmd)
