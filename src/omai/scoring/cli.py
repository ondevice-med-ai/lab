"""``omai score``: score a run directory against a dataset (version: SCORER_VERSION in scoring.provenance).

Run directory contract (written by runners, never by the scorer):

    <run_dir>/run.json
    <run_dir>/jobs.json            planned (doc_id, rendition) jobs - the denominator ("ledger")
    <run_dir>/predictions/<doc_id>__<rendition>.json
        {"doc_id", "rendition", "status": "ok"|"error"|"timeout"|"invalid_json"|"not_run"|...,
         "raw_output", "output" (parsed WITHOUT repair, else null), "row_pages" (optional), timings}

Every planned job is scored. A planned job without a prediction file is scored as status
"missing" (all GT rows omitted): crashes can never silently shrink the denominator.

Derived outputs (regenerable, never edited by hand):

    <run_dir>/scores/records.jsonl     one row per GT record + one per unmatched prediction
    <run_dir>/scores/documents.jsonl   one row per scored job
    <run_dir>/scores/anomalies.jsonl   fidelity and detection per injected anomaly
    <run_dir>/scores/aggregate.json    metrics overall and per rendition / layout / split / content_kind,
                                       strict end-to-end view, cluster-bootstrap intervals by content
"""

from __future__ import annotations

import json
import random
from importlib import resources
from pathlib import Path

import jsonschema

from ..envinfo import redact_home
from ..ocr import load_artifact
from .attribution import attribute, ocr_line_keys
from .provenance import SCORER_VERSION, DatasetGuard, write_manifest
from .score import aggregate, score_document

__all__ = ["SCORER_VERSION", "score_run", "load_schema"]
DEFAULT_SCHEMA = "extraction-1"
BOOTSTRAP_B = 2000
BOOTSTRAP_SEED = 20261126


def load_schema(name: str = DEFAULT_SCHEMA) -> dict:
    return json.loads(resources.files("omai.schemas").joinpath(f"{name}.schema.json").read_text(encoding="utf-8"))


def schema_errors(output: object, schema: dict) -> list[str]:
    v = jsonschema.Draft202012Validator(schema)
    return [e.message for e in v.iter_errors(output)][:20]


def _gt_pages(guard: DatasetGuard, doc_id: str) -> dict[str, int] | None:
    rel = f"annotations/{doc_id}.layout.json"
    if rel not in guard.files:                     # e.g. external datasets without render annotations
        return None
    pages = {}
    for f in json.loads(guard.read(rel).read_text(encoding="utf-8"))["fields"]:
        parts = f["path"].split("/")
        if parts[0] == "results" and parts[2] == "value":
            pages[parts[1]] = f["page"]
    return pages


def planned_jobs(run_dir: Path) -> list[tuple[str, str]]:
    ledger = run_dir / "jobs.json"
    if ledger.exists():
        jobs = [(j["doc_id"], j["rendition"]) for j in json.loads(ledger.read_text(encoding="utf-8"))["jobs"]]
        if len(set(jobs)) != len(jobs):
            raise SystemExit(f"{ledger}: duplicate jobs in the ledger")
        # Every prediction file must belong to the ledger: unplanned files would silently enter cost tables.
        planned = {f"{d}__{r}.json" for d, r in jobs}
        extra = sorted(f.name for f in (run_dir / "predictions").glob("*.json") if f.name not in planned)
        if extra:
            raise SystemExit(f"{run_dir}: prediction files not in the ledger: {', '.join(extra[:3])}")
        return jobs
    # Runs predating the ledger: the prediction files are the only record of what was planned.
    jobs = []
    for f in sorted((run_dir / "predictions").glob("*.json")):
        p = json.loads(f.read_text(encoding="utf-8"))
        jobs.append((p["doc_id"], p["rendition"]))
    return jobs


def cluster_bootstrap(summaries: list[dict], num: str, den: str, b: int = BOOTSTRAP_B) -> dict | None:
    """95% percentile interval of sum(num)/sum(den), resampling CONTENTS (layouts and renditions of the
    same content are not independent). Deterministic seed."""
    by_content: dict[str, list[dict]] = {}
    for s in summaries:
        by_content.setdefault(s["content_id"], []).append(s)
    ids = sorted(by_content)
    if len(ids) < 2:
        return None
    rng = random.Random(BOOTSTRAP_SEED)
    stats = []
    for _ in range(b):
        sample = [s for cid in (rng.choice(ids) for _ in ids) for s in by_content[cid]]
        d = sum(s[den] for s in sample)
        if d:
            stats.append(sum(s[num] for s in sample) / d)
    stats.sort()
    point_d = sum(s[den] for s in summaries)
    return {"estimate": (sum(s[num] for s in summaries) / point_d) if point_d else None,
            "ci95": [stats[int(0.025 * len(stats))], stats[int(0.975 * len(stats)) - 1]],
            "n_clusters": len(ids), "resamples": b, "seed": BOOTSTRAP_SEED}


def score_run(run_dir: Path, dataset_dir: Path, *, allow_legacy: bool = False) -> dict:
    run_file = run_dir / "run.json"
    run_meta = json.loads(run_file.read_text(encoding="utf-8")) if run_file.exists() else {}
    # The dataset is verified (manifest present, equal to the run's, files unmodified) before any use.
    guard = DatasetGuard(dataset_dir, run_meta, allow_legacy=allow_legacy)
    # Runs record the output contract they were produced under.
    schema_name = run_meta.get("output_schema")
    if not schema_name:
        raise SystemExit(f"{run_file} records no output_schema")
    schema = load_schema(schema_name)
    summaries, records, anomalies, gts = [], [], [], {}
    if not (run_dir / "jobs.json").exists() and not allow_legacy:
        raise SystemExit(f"{run_dir} has no jobs.json ledger; pass --allow-legacy for runs that predate it")
    if not run_meta.get("split") and not allow_legacy:
        raise SystemExit(f"{run_dir}/run.json records no split; pass --allow-legacy for old runs")
    for doc_id, rendition in planned_jobs(run_dir):
        f = run_dir / "predictions" / f"{doc_id}__{rendition}.json"
        pred = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"status": "missing", "output": None}
        if f.exists() and (pred.get("doc_id"), pred.get("rendition")) != (doc_id, rendition):
            raise SystemExit(f"{f.name}: identity {pred.get('doc_id')}/{pred.get('rendition')} "
                             "differs from its ledger key")
        if doc_id not in gts:
            gts[doc_id] = json.loads(guard.read(f"gt/{doc_id}.json").read_text(encoding="utf-8"))
        gt = gts[doc_id]
        # One run = one split: mixed or mislabelled splits would pool intervals and anomaly tables.
        if run_meta.get("split") and gt.get("split") != run_meta["split"]:
            raise SystemExit(f"{doc_id} is split {gt.get('split')!r} but the run is {run_meta['split']!r}")
        output = pred.get("output")
        errs = schema_errors(output, schema) if output is not None else ["no parsed output"]
        res = score_document(gt, output, schema_valid=not errs, status=pred.get("status", "ok"),
                             extra={"rendition": rendition}, row_pages=pred.get("row_pages"),
                             gt_pages=_gt_pages(guard, doc_id))
        # OCR families: split each error into OCR vs structuring using the very OCR artefact the job read.
        artefact = run_dir / "ocr" / f"{doc_id}__{rendition}.ocr.json"
        if run_meta.get("pipeline") in ("B-OCR", "C-ocr-rules") and artefact.exists():
            res["summary"]["error_source"] = attribute(res["records"], ocr_line_keys(load_artifact(artefact)))
        res["summary"]["schema_errors"] = errs
        summaries.append(res["summary"])
        records.extend(res["records"])
        anomalies.extend(res["anomaly_outcomes"])

    out = {
        "scorer_version": SCORER_VERSION,
        "output_schema": schema_name,
        "dataset_dir": redact_home(dataset_dir.resolve().as_posix()),
        "n_planned_jobs": len(summaries),
        "lenient": {"overall": aggregate(summaries, records)},
        "by": {},
    }
    for key in ("rendition", "layout_id", "split", "content_kind"):
        groups = sorted({s[key] for s in summaries if s.get(key) is not None})
        out["by"][key] = {
            g: aggregate([s for s in summaries if s[key] == g], [r for r in records if r.get(key) == g]) for g in groups
        }
    # Strict end-to-end view: schema-invalid, failed or missing jobs count as empty predictions.
    strict_s, strict_r = [], []
    for s in summaries:
        if s["schema_valid"] and s["status"] == "ok":
            strict_s.append(s)
            strict_r.extend(r for r in records
                            if r["doc_id"] == s["doc_id"] and r.get("rendition") == s.get("rendition"))
        else:
            empty = score_document(gts[s["doc_id"]], None, schema_valid=False, status=s["status"],
                                   extra={"rendition": s.get("rendition")})
            strict_s.append(empty["summary"])
            strict_r.extend(empty["records"])
    out["strict_end_to_end"] = {"overall": aggregate(strict_s, strict_r)}
    # Uncertainty (headline: strict view, coherent documents), overall and per rendition.
    coherent = [s for s in strict_s if s["content_kind"] in ("coherent", "external")]
    out["uncertainty"] = {
        "metric": "record_correct_rate (strict end-to-end, coherent documents)",
        "overall": cluster_bootstrap(coherent, "n_record_correct", "n_gt"),
        "by_rendition": {r: cluster_bootstrap([s for s in coherent if s.get("rendition") == r],
                                              "n_record_correct", "n_gt")
                         for r in sorted({s.get("rendition") for s in coherent})},
    }

    sd = run_dir / "scores"
    sd.mkdir(exist_ok=True)
    _jsonl(sd / "records.jsonl", records)
    _jsonl(sd / "documents.jsonl", summaries)
    _jsonl(sd / "anomalies.jsonl", anomalies)
    (sd / "aggregate.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8", newline="\n")
    write_manifest(run_dir, guard, schema_name)        # last: hashes every input and every output above
    return out


def _jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")


def _cmd(args) -> int:
    out = score_run(Path(args.run_dir), Path(args.dataset).expanduser(), allow_legacy=args.allow_legacy)
    o = out["strict_end_to_end"]["overall"]
    keys = ("n_documents", "n_status_ok", "n_schema_valid", "n_gt_records", "n_record_correct", "critical")
    print(json.dumps({k: o[k] for k in keys}, indent=2))
    return 0


def register(sub) -> None:
    p = sub.add_parser("score", help="score a run directory against its planned jobs")
    p.add_argument("run_dir")
    p.add_argument("--dataset", required=True, help="dataset version directory")
    p.add_argument("--allow-legacy", action="store_true",
                   help="accept runs without dataset binding (pre-manifest runs)")
    p.set_defaults(func=_cmd)
