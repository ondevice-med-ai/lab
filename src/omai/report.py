"""``omai report``: derive every publication artefact from scored run directories.

Single source of truth: ``run.json`` + ``predictions/*.json`` + ``scores/*`` of each run.
From them this command writes, into a NEW output directory:

    results.json   machine-readable table + provenance (sha256 of every input file)
    results.csv    same table, flat
    figure.png     accuracy and latency panels (for GitHub / X)
    report.md      Markdown report for GitHub
    report.html    self-contained static HTML (future lab-notebook site)

No number is typed by hand anywhere in this pipeline; a human reviews the output
before anything is published.
"""

from __future__ import annotations

import base64
import csv
import hashlib
import html
import json
import statistics
from pathlib import Path

# Categorical palette (validated: lightness band, chroma, CVD separation; contrast
# WARN for slots 3-4 is relieved by direct labels and the always-present table).
SERIES = ("#2a78d6", "#eb6834", "#1baf7a", "#eda100")
INK, INK2, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _pct(a: float | None, b: float | None) -> float | None:
    return None if not b else round(100 * a / b, 1)


def collect(run_dir: Path) -> tuple[dict, list[Path]]:
    run = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    agg = json.loads((run_dir / "scores" / "aggregate.json").read_text(encoding="utf-8"))
    o, strict = agg["lenient"]["overall"], agg["strict_end_to_end"]["overall"]
    preds = sorted((run_dir / "predictions").glob("*.json"))
    walls = [json.loads(p.read_text(encoding="utf-8"))["wall_s"] for p in preds]
    m = run.get("measurements", {})
    mc = run.get("model_config", {})
    disk = sum((mc.get(k) or {}).get("bytes") or 0 for k in ("weights", "mmproj")) or None
    row = {
        "run_id": run["run_id"],
        "label": mc.get("id", run["run_id"]),
        "pipeline": run.get("pipeline"),
        "official": run.get("official", False),
        "kind": run.get("kind"),
        "n_documents": o["n_documents"],
        "n_schema_valid": o["n_schema_valid"],
        "n_gt_records": o["n_gt_records"],
        "n_matched": o["n_matched"],
        "record_correct_pct": _pct(o["n_record_correct"], o["n_gt_records"]),
        "record_exact_pct": _pct(o["n_record_exact"], o["n_gt_records"]),
        "strict_e2e_correct_pct": _pct(strict["n_record_correct"], strict["n_gt_records"]),
        "n_omitted": o["n_omitted"],
        "n_hallucinated": o["n_hallucinated"],
        "n_duplicate": o["n_duplicate"],
        **{f"critical_{k}": v for k, v in o["critical"].items()},
        "flag_missing": o["field_status"]["flag"].get("missing", 0),
        "flag_fabricated": o["field_status"]["flag"].get("fabricated", 0),
        "fields_fabricated": sum(o["field_status"][f].get("fabricated", 0) for f in ("unit", "range")),
        "documents_perfect": o["n_documents_perfect"],
        "median_wall_s_per_page": round(statistics.median(walls), 2) if walls else None,
        "load_time_s": round(m["load_time_s"], 2) if m.get("load_time_s") else None,
        "vram_peak_mib_device": m.get("vram_peak_mib_overall"),
        "vram_idle_mib_device": m.get("idle_vram_mib_before_load"),
        "server_rss_peak_gib": round(m["server_rss_peak_bytes"] / 2**30, 2)
        if m.get("server_rss_peak_bytes")
        else None,
        "model_files_gb": round(disk / 1e9, 2) if disk else None,
    }
    inputs = [run_dir / "run.json", run_dir / "scores" / "aggregate.json", *preds]
    return row, inputs


def figure(rows: list[dict], out: Path, title: str) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    n = len(rows)
    fig, (a1, a2) = plt.subplots(
        1, 2, figsize=(11, 1.4 + 0.9 * n), facecolor=SURFACE, gridspec_kw={"width_ratios": [3, 2]}
    )
    labels = [r["label"] for r in rows]
    ys = list(range(n))[::-1]
    for ax in (a1, a2):
        ax.set_facecolor(SURFACE)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.tick_params(colors=INK2, length=0)
        ax.grid(axis="x", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        ax.set_yticks(ys, labels, color=INK)
    for y, r, c in zip(ys, rows, SERIES, strict=False):
        lo, hi = r["record_exact_pct"] or 0, r["record_correct_pct"] or 0
        a1.plot([lo, hi], [y, y], color=c, linewidth=2)
        a1.scatter([lo], [y], s=70, facecolor=SURFACE, edgecolor=c, linewidth=2, zorder=3)
        a1.scatter([hi], [y], s=70, color=c, edgecolor=SURFACE, linewidth=2, zorder=3)
        a1.annotate(
            f"{hi:.1f}% correct",
            (hi, y),
            xytext=(8, 4),
            textcoords="offset points",
            color=INK,
            fontsize=9,
            va="bottom",
        )
        a1.annotate(
            f"{lo:.1f}% exact",
            (lo, y),
            xytext=(-8, -12),
            textcoords="offset points",
            color=INK2,
            fontsize=8,
            ha="right",
            va="top",
        )
        a2.barh(y, r["median_wall_s_per_page"] or 0, height=0.45, color=c)
        a2.annotate(
            f"{r['median_wall_s_per_page']} s",
            (r["median_wall_s_per_page"] or 0, y),
            xytext=(5, 0),
            textcoords="offset points",
            va="center",
            color=INK,
            fontsize=9,
        )
    a1.set_xlim(0, 112)
    a1.set_ylim(-0.7, n - 0.3)
    a1.set_xlabel(
        "Result rows reproduced (% of ground-truth rows)\n"
        "hollow = exact transcription, filled = correct after declared normalisation",
        color=INK2,
        fontsize=8.5,
    )
    a2.set_xlabel("Median wall time per page (s)", color=INK2, fontsize=8.5)
    a2.set_ylim(-0.7, n - 0.3)
    a2.set_yticklabels([])
    a2.set_xlim(0, max((r["median_wall_s_per_page"] or 0) for r in rows) * 1.35 or 1)
    fig.suptitle(title, x=0.01, ha="left", color=INK, fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out, dpi=150, facecolor=SURFACE)
    plt.close(fig)


COLUMNS = [
    ("label", "Configuration"),
    ("pipeline", "Pipeline"),
    ("n_documents", "Docs"),
    ("n_gt_records", "GT rows"),
    ("record_correct_pct", "Correct %"),
    ("record_exact_pct", "Exact %"),
    ("critical_value_wrong", "Value err"),
    ("critical_unit_wrong", "Unit err"),
    ("critical_range_wrong", "Range err"),
    ("critical_misattribution", "Misattrib."),
    ("n_omitted", "Omitted"),
    ("n_hallucinated", "Invented"),
    ("flag_missing", "Flags missed"),
    ("median_wall_s_per_page", "Median s/page"),
    ("load_time_s", "Load s"),
    ("vram_peak_mib_device", "Peak VRAM MiB*"),
    ("server_rss_peak_gib", "Peak RSS GiB"),
    ("model_files_gb", "Model files GB"),
]


def _fmt(v) -> str:
    return "n/a" if v is None else str(v)


def build_report(run_dirs: list[Path], out: Path, title: str, caveat: str) -> dict:
    out.mkdir(parents=True, exist_ok=False)  # never overwrite a published report
    rows, inputs = [], []
    for d in run_dirs:
        r, ins = collect(d)
        rows.append(r)
        inputs.extend(ins)
    prov = [{"path": p.as_posix(), "sha256": _sha(p)} for p in inputs]
    (out / "results.json").write_text(
        json.dumps({"title": title, "caveat": caveat, "rows": rows, "provenance": prov}, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    with (out / "results.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    figure(rows, out / "figure.png", title)
    vram_note = (
        "*Peak VRAM is whole-device memory.used sampled by nvidia-smi (Windows/WDDM "
        "does not expose per-process VRAM); idle device usage before load is in results.json."
    )
    md = [
        f"# {title}",
        "",
        f"> {caveat}",
        "",
        "![figure](figure.png)",
        "",
        "| " + " | ".join(h for _, h in COLUMNS) + " |",
        "|" + "|".join("---" for _ in COLUMNS) + "|",
    ]
    md += ["| " + " | ".join(_fmt(r[k]) for k, _ in COLUMNS) + " |" for r in rows]
    md += [
        "",
        vram_note,
        "",
        "Correct = value, unit, reference range and flag all equivalent to ground truth under the "
        "declared normalisation rules (ADR-0005); Exact = identical strings.",
        "",
        "Generated by `omai report` from: " + ", ".join(f"`{r['run_id']}`" for r in rows),
        "",
    ]
    (out / "report.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    img = base64.b64encode((out / "figure.png").read_bytes()).decode()
    th = "".join(f"<th>{html.escape(h)}</th>" for _, h in COLUMNS)
    trs = "".join(
        "<tr>" + "".join(f"<td>{html.escape(_fmt(r[k]))}</td>" for k, _ in COLUMNS) + "</tr>" for r in rows
    )
    (out / "report.html").write_text(
        f"<!doctype html><html lang='en'><meta charset='utf-8'><title>{html.escape(title)}</title>"
        f"<style>body{{font-family:system-ui,sans-serif;max-width:1100px;margin:2rem auto;color:{INK};"
        f"background:{SURFACE}}}table{{border-collapse:collapse;font-size:.85rem}}td,th{{border-bottom:"
        f"1px solid {GRID};padding:.3rem .5rem;text-align:right}}td:first-child,th:first-child"
        f"{{text-align:left}}.c{{color:{INK2}}}</style><h1>{html.escape(title)}</h1>"
        f"<p class='c'>{html.escape(caveat)}</p><img alt='Accuracy and latency per configuration' "
        f"style='max-width:100%' src='data:image/png;base64,{img}'><table><tr>{th}</tr>{trs}</table>"
        f"<p class='c'>{html.escape(vram_note)}</p></html>\n",
        encoding="utf-8",
        newline="\n",
    )
    return {"rows": rows}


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
