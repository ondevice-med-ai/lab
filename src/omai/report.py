"""``omai report``: derive every publication artefact from scored run directories.

Single source of truth: ``run.json`` + ``predictions/*.json`` + ``scores/*`` of each run. From them this
command writes, into a NEW directory: results.json (all tables + provenance), results.csv (headline table),
figure.png, report.md (GitHub) and report.html (self-contained, future lab-notebook site). No number is
typed by hand; a human reviews the output before anything is published.

Tables
* headline: STRICT end-to-end view (failed / missing / schema-invalid jobs count as all rows missed), coherent
  (and external) documents only, one row per (configuration, rendition), 95% cluster-bootstrap interval;
* anomalies: fidelity vs detection on the labelled anomaly subset (reported separately);
* layouts: lenient record-correct rate per layout;
* cost: load, first request, warm medians per document and per page, preprocessing, VRAM peak and delta,
  RSS, deployment disk. Missing measurements are shown as n/a, never estimated.
"""

from __future__ import annotations

import base64
import csv
import hashlib
import html
import json
import statistics
from pathlib import Path

from .envinfo import redact_home

# Validated categorical palette (fixed order, never cycled).
SERIES = ("#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948")
INK, INK2, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
NOTES = (
    "Peak VRAM is whole-device memory.used (nvidia-smi); delta = peak - idle before load.",
    "Correct = value, unit, reference range and flag equivalent to GT, plus panel context when the analyte "
    "name is ambiguous (scorer 0.3). Full fidelity also requires analyte name, panel and comment.",
    "Intervals: 95% cluster bootstrap over contents.",
    "Layout table uses the lenient view.",
)
HEADLINE_KINDS = ("coherent", "external")


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _jsonl(p: Path) -> list[dict]:
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def _pct(a, b) -> float | None:
    return None if not b else round(100 * a / b, 1)


def _med(xs: list[float]) -> float | None:
    return round(statistics.median(xs), 2) if xs else None


def _fmt(v) -> str:
    return "n/a" if v is None else str(v)


# --------------------------------------------------------------------------- loading
def load_run(run_dir: Path) -> dict:
    run = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    agg = json.loads((run_dir / "scores" / "aggregate.json").read_text(encoding="utf-8"))
    preds = sorted((run_dir / "predictions").glob("*.json"))
    inputs = [run_dir / "run.json", run_dir / "scores" / "aggregate.json", run_dir / "scores" / "documents.jsonl",
              *preds]
    return {"dir": run_dir, "run": run, "agg": agg, "docs": _jsonl(run_dir / "scores" / "documents.jsonl"),
            "preds": [json.loads(p.read_text(encoding="utf-8")) for p in preds],
            "inputs": [p for p in inputs if p.exists()]}


def _labels(runs: list[dict]) -> list[str]:
    raw = []
    for r in runs:
        run = r["run"]
        cfg = run.get("run_config") or {}
        raw.append(cfg.get("id") or f"{run.get('pipeline', '?')}-{run.get('model_config', {}).get('id', '?')}")
    return [f"{lab} ({r['run']['run_id'][-6:]})" if raw.count(lab) > 1 else lab
            for lab, r in zip(raw, runs, strict=True)]


# --------------------------------------------------------------------------- tables
def _ok(doc: dict) -> bool:
    return doc["status"] == "ok" and doc["schema_valid"]


def _strict(doc: dict, key: str) -> int:
    """Strict end-to-end: a failed, missing or schema-invalid job contributes no correct rows."""
    return doc[key] if _ok(doc) else 0


def headline_rows(label: str, r: dict) -> list[dict]:
    docs = [d for d in r["docs"] if d.get("content_kind", "coherent") in HEADLINE_KINDS]
    unc = (r["agg"].get("uncertainty") or {}).get("by_rendition") or {}
    blank = (r["run"].get("measurements") or {}).get("blank_control") or {}
    crit_keys = sorted({k for d in docs for k in d["critical"]})
    rows = []
    for rend in sorted({d.get("rendition") for d in docs}):
        ds = [d for d in docs if d.get("rendition") == rend]
        n_gt = sum(d["n_gt"] for d in ds)
        correct = _pct(sum(_strict(d, "n_record_correct") for d in ds), n_gt)
        ci = (unc.get(rend) or {}).get("ci95")
        row = {"configuration": label, "rendition": rend, "jobs": len(ds),
               "jobs_ok": sum(d["status"] == "ok" for d in ds), "schema_valid": sum(d["schema_valid"] for d in ds),
               "gt_rows": n_gt, "correct_pct": correct,
               "correct_pct_ci": f"{correct} [{100 * ci[0]:.1f}-{100 * ci[1]:.1f}]" if (ci and correct is not None)
               else _fmt(correct),
               "full_fidelity_pct": _pct(sum(_strict(d, "n_record_full_fidelity") for d in ds), n_gt)
               if all("n_record_full_fidelity" in d for d in ds) else None,
               "exact_pct": _pct(sum(_strict(d, "n_record_exact") for d in ds), n_gt),
               **{f"critical_{k}": sum(d["critical"].get(k, 0) for d in ds if _ok(d)) for k in crit_keys},
               "omitted": sum(d["n_omitted"] for d in ds), "hallucinated": sum(d["n_hallucinated"] for d in ds),
               "blank_control_results": blank.get("n_results"),
               "blank_control_doc_fields_fabricated": blank.get("n_document_fields_fabricated")}
        rows.append(row)
    return rows


def anomaly_row(label: str, r: dict) -> dict | None:
    docs = [d for d in r["docs"] if d.get("content_kind") == "anomalous"]
    coherent = [d for d in r["docs"] if d.get("content_kind", "coherent") == "coherent"]
    if not docs:
        return None
    a = {k: sum(d["anomalies"][k] for d in docs) for k in docs[0]["anomalies"]}
    fa = sum(d["inconsistencies"]["n_items"] for d in coherent)
    return {"configuration": label, **a,
            "inconsistency_items": sum(d["inconsistencies"]["n_items"] for d in docs + coherent),
            "false_alarms_coherent": fa,
            "false_alarms_per_coherent_doc": round(fa / len(coherent), 2) if coherent else None}


def layout_rows(label: str, r: dict) -> list[dict]:
    by = (r["agg"].get("by") or {}).get("layout_id") or {}
    return [{"configuration": label, "layout": k, "correct_pct_lenient": _pct(v["n_record_correct"], v["n_gt_records"])}
            for k, v in sorted(by.items())]


def cost_row(label: str, r: dict) -> dict:
    m = r["run"].get("measurements") or {}
    ok = [p for p in r["preds"] if p.get("status") == "ok"]
    timed = [p for p in ok if "timing" in p]
    first = next((p["timing"]["end_to_end_s"] for p in timed if p["timing"].get("first_request_after_load")), None)
    warm = [p for p in timed if not p["timing"].get("first_request_after_load")]
    if timed:
        per_doc = [p["timing"]["end_to_end_s"] for p in warm]
        per_page = [p["timing"]["end_to_end_s_per_page"] for p in warm]
        prep = [p["timing"]["preprocess_s"] for p in timed]
        reps = [x for p in timed for x in p["timing"].get("warm_repeats_inference_s", [])]
    else:                                              # runs predating the timing block
        per_doc, per_page, prep, reps = [p["wall_s"] for p in ok if "wall_s" in p], [], [], []
    disk = m.get("disk") or {}
    rss = m.get("server_rss_peak_bytes")
    return {"configuration": label, "load_time_s": None if m.get("load_time_s") is None else round(m["load_time_s"], 2),
            "first_request_s": None if first is None else round(first, 2),
            "median_s_per_document": _med(per_doc), "median_s_per_page": _med(per_page),
            "median_preprocess_s": _med(prep), "median_warm_repeat_s": _med(reps),
            "vram_peak_mib": m.get("vram_peak_mib_overall"), "vram_delta_mib": m.get("vram_delta_mib_overall"),
            "rss_peak_gib": None if not rss else round(rss / 2**30, 2),
            "deployment_gb": None if not disk.get("deployment_bytes") else round(disk["deployment_bytes"] / 1e9, 2),
            "model_files_gb": None if not disk.get("model_files_bytes") else round(disk["model_files_bytes"] / 1e9, 2)}


# --------------------------------------------------------------------------- figure
def figure(headline: list[dict], cost: list[dict], colours: dict[str, str], out: Path, title: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    n = len(headline)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 1.6 + 0.55 * max(n, len(cost))), facecolor=SURFACE,
                                 gridspec_kw={"width_ratios": [3, 2]})
    for ax in (a1, a2):
        ax.set_facecolor(SURFACE)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.tick_params(colors=INK2, length=0)
        ax.grid(axis="x", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
    ys = list(range(n))[::-1]
    for y, row in zip(ys, headline, strict=True):
        c, v = colours[row["configuration"]], row["correct_pct"] or 0
        a1.scatter([v], [y], s=60, color=c, zorder=3)
        a1.annotate(row["correct_pct_ci"], (v, y), xytext=(6, 4), textcoords="offset points", color=INK, fontsize=8)
    a1.set_yticks(ys, [f"{r['configuration']} | {r['rendition']}" for r in headline], color=INK, fontsize=8)
    a1.set_xlim(0, 108)
    a1.set_xlabel("Result rows correct (% of GT rows, strict, coherent docs) with 95% CI", color=INK2, fontsize=8.5)
    for y, row in zip(ys, headline, strict=True):          # CI bars drawn from the formatted interval
        txt = row["correct_pct_ci"]
        if "[" in txt:
            lo, hi = (float(x) for x in txt.split("[")[1].rstrip("]").split("-"))
            a1.plot([lo, hi], [y, y], color=colours[row["configuration"]], linewidth=2, zorder=2)
    yc = list(range(len(cost)))[::-1]
    for y, row in zip(yc, cost, strict=True):
        v = row["median_s_per_page"] or 0            # never plot a per-document time on a per-page axis
        if v:
            a2.barh(y, v, height=0.5, color=colours[row["configuration"]])
        a2.annotate(_fmt(row["median_s_per_page"]) + " s/page", (v, y), xytext=(4, 0), textcoords="offset points",
                    va="center", color=INK, fontsize=8)
    a2.set_yticks(yc, [r["configuration"] for r in cost], color=INK, fontsize=8)
    a2.set_xlabel("Median end-to-end seconds per page (warm)", color=INK2, fontsize=8.5)
    fig.suptitle(title, x=0.01, ha="left", color=INK, fontsize=11, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out, dpi=150, facecolor=SURFACE)
    plt.close(fig)


# --------------------------------------------------------------------------- rendering
def _md_table(rows: list[dict]) -> list[str]:
    if not rows:
        return ["(none)"]
    cols = list(dict.fromkeys(k for r in rows for k in r))
    return ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|",
            *["| " + " | ".join(_fmt(r.get(c)) for c in cols) + " |" for r in rows]]


def _html_table(rows: list[dict]) -> str:
    if not rows:
        return "<p>(none)</p>"
    cols = list(dict.fromkeys(k for r in rows for k in r))
    head = "".join(f"<th>{html.escape(c)}</th>" for c in cols)
    body = "".join("<tr>" + "".join(f"<td>{html.escape(_fmt(r.get(c)))}</td>" for c in cols) + "</tr>" for r in rows)
    return f"<table><tr>{head}</tr>{body}</table>"


def build_report(run_dirs: list[Path], out: Path, title: str, caveat: str) -> dict:
    if out.exists():
        raise SystemExit(f"{out} exists; reports are never overwritten")
    runs = [load_run(d) for d in run_dirs]
    labels = _labels(runs)
    if len(labels) > len(SERIES):
        raise ValueError(f"{len(labels)} configurations > {len(SERIES)} palette colours: split the report")
    colours = dict(zip(labels, SERIES, strict=False))
    tables = {"headline": [row for lab, r in zip(labels, runs, strict=True) for row in headline_rows(lab, r)],
              "anomalies": [a for lab, r in zip(labels, runs, strict=True) if (a := anomaly_row(lab, r))],
              "layouts": [row for lab, r in zip(labels, runs, strict=True) for row in layout_rows(lab, r)],
              "cost": [cost_row(lab, r) for lab, r in zip(labels, runs, strict=True)]}
    # Paths are redacted (repository root -> <repo>, home -> ~) so reports never carry personal paths.
    prov = [{"path": redact_home(p.as_posix()), "sha256": _sha(p)} for r in runs for p in r["inputs"]]
    out.mkdir(parents=True)
    (out / "results.json").write_text(json.dumps({"title": title, "caveat": caveat, "notes": NOTES, "tables": tables,
                                                  "runs": [r["run"]["run_id"] for r in runs], "provenance": prov},
                                                 indent=2) + "\n", encoding="utf-8", newline="\n")
    with (out / "results.csv").open("w", newline="", encoding="utf-8") as fh:
        cols = list(dict.fromkeys(k for r in tables["headline"] for k in r))
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(tables["headline"])
    figure(tables["headline"], tables["cost"], colours, out / "figure.png", title)
    sections = (("Headline (strict end-to-end, coherent documents)", "headline"),
                ("Anomaly subset: transcription fidelity vs detection", "anomalies"),
                ("Record-correct rate by layout (lenient)", "layouts"), ("Cost", "cost"))
    md = [f"# {title}", "", f"> {caveat}", "", "![figure](figure.png)", ""]
    for heading, key in sections:
        md += [f"## {heading}", "", *_md_table(tables[key]), ""]
    md += ["## Notes", "", *[f"- {n}" for n in NOTES], "", "## Provenance", "",
           *[f"- `{p['path']}` sha256 `{p['sha256']}`" for p in prov], ""]
    (out / "report.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    img = base64.b64encode((out / "figure.png").read_bytes()).decode()
    body = "".join(f"<h2>{html.escape(h)}</h2>{_html_table(tables[k])}" for h, k in sections)
    notes = "".join(f"<li>{html.escape(n)}</li>" for n in NOTES)
    provs = "".join(f"<li><code>{html.escape(p['path'])}</code> {p['sha256']}</li>" for p in prov)
    (out / "report.html").write_text(
        f"<!doctype html><html lang='en'><meta charset='utf-8'><title>{html.escape(title)}</title>"
        f"<style>body{{font-family:system-ui,sans-serif;max-width:1200px;margin:2rem auto;color:{INK};"
        f"background:{SURFACE}}}table{{border-collapse:collapse;font-size:.8rem;margin-bottom:1rem}}td,th{{border-bottom:"
        f"1px solid {GRID};padding:.25rem .45rem;text-align:right}}td:first-child,th:first-child{{text-align:left}}"
        f".c{{color:{INK2}}}</style><h1>{html.escape(title)}</h1><p class='c'>{html.escape(caveat)}</p>"
        f"<img alt='Accuracy with confidence intervals and latency per configuration' style='max-width:100%' "
        f"src='data:image/png;base64,{img}'>{body}<h2>Notes</h2><ul class='c'>{notes}</ul>"
        f"<h2>Provenance</h2><ul class='c'>{provs}</ul></html>\n", encoding="utf-8", newline="\n")
    return tables


def _cmd(args) -> int:
    build_report([Path(p) for p in args.run_dirs], Path(args.out), args.title, args.caveat)
    print(f"report written to {args.out}")
    return 0


def register(sub) -> None:
    p = sub.add_parser("report", help="build md/png/html/csv/json report from scored runs")
    p.add_argument("run_dirs", nargs="+")
    p.add_argument("--out", required=True, help="new output directory (must not exist)")
    p.add_argument("--title", required=True)
    p.add_argument("--caveat", default="Exploratory pilot on synthetic documents. Not clinical validation.")
    p.set_defaults(func=_cmd)
