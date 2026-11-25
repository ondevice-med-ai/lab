"""Build a labsynth dataset version from its config.json.

Order of operations (ground truth always precedes rendering):
    content -> ground truth -> native PDF (+ field boxes) -> QA -> clean PNG -> scan.
The build fails loudly if any correspondence check fails.
"""

from __future__ import annotations

import hashlib
import json
import platform
import shutil
from importlib.metadata import version
from pathlib import Path

import numpy as np

from .coherence import check as check_coherence
from .content import content_to_dict, format_ground_truth, generate_content
from .qa import check_pdf_against_annotation, contact_sheet
from .raster import degrade_scan, rasterize_pdf
from .render import render_pdf

GENERATED_DIRS = ("content", "gt", "annotations", "docs", "qa")
GENERATOR_ID = "labsynth-0.2"     # code version; configs built by other generator versions are refused


def seed_for(master_seed: int, *parts: str) -> int:
    h = hashlib.sha256(":".join([str(master_seed), *parts]).encode()).hexdigest()
    return int(h[:8], 16)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _dump(obj: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def _coherence_gate(c) -> dict:
    """Coherent contents must satisfy every rule; anomalous contents may violate rules only on
    rows involved in an injected anomaly, and every anomaly must be detectable by some rule."""
    violations = check_coherence(c)
    involved = {k for a in c.anomalies for k in (a.row_key, *a.related_keys)}
    errors = []
    if c.kind == "coherent" and violations:
        errors.append(f"coherent content violates rules: {violations}")
    for rule, keys, detail in violations:
        if c.kind == "anomalous" and not set(keys) & involved:
            errors.append(f"violation outside anomalies: {rule} {keys} {detail}")
    detectable = {a.anomaly_id: any(a.row_key in keys for _, keys, _ in violations) for a in c.anomalies}
    if not all(detectable.values()):
        errors.append(f"anomalies not detectable by rules: {detectable}")
    if errors:
        raise RuntimeError(f"{c.content_id}: " + "; ".join(errors))
    return {"content_id": c.content_id, "kind": c.kind,
            "violations": [{"rule": r, "keys": list(k), "detail": d} for r, k, d in violations],
            "anomalies_detectable_by_rules": detectable}


def build_dataset(config_path: Path, out_dir: Path | None = None) -> dict:
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    if cfg.get("generator", "labsynth-0.1") != GENERATOR_ID:
        raise SystemExit(f"{config_path} targets generator {cfg.get('generator', 'labsynth-0.1')}; this code is "
                         f"{GENERATOR_ID}. Rebuild old versions from their git tag (e.g. labsynth-v0.1).")
    out = out_dir or config_path.parent
    for d in GENERATED_DIRS:
        if (out / d).exists():
            shutil.rmtree(out / d)
    split_of = {cid: s for s, ids in cfg["splits"].items() for cid in ids}
    docs, qa_results, coherence_results = [], [], []
    firsts: dict[tuple[str, str], list[Path]] = {}

    for idx, spec in enumerate(cfg["contents"], start=1):
        cid, kind = spec["id"], spec["kind"]
        content = generate_content(cid, idx, seed_for(cfg["master_seed"], cid), kind)
        coherence_results.append(_coherence_gate(content))
        _dump(content_to_dict(content), out / "content" / f"{cid}.json")
        for lid in cfg["layouts"]:
            gt = format_ground_truth(content, lid, split_of[cid], cfg["version"])
            doc_id = gt["doc_id"]
            _dump(gt, out / "gt" / f"{doc_id}.json")
            pdf_path = out / "docs" / "pdf" / f"{doc_id}.pdf"
            ann = render_pdf(gt, pdf_path)
            _dump(ann, out / "annotations" / f"{doc_id}.layout.json")
            qa = check_pdf_against_annotation(pdf_path, ann, gt)
            qa_results.append(qa)

            pages = rasterize_pdf(pdf_path, cfg["raster_dpi"])
            rng = np.random.default_rng(seed_for(cfg["master_seed"], doc_id, "scan"))
            scan_params = []
            for p, img in enumerate(pages, start=1):
                png = out / "docs" / "png" / f"{doc_id}_p{p}.png"
                png.parent.mkdir(parents=True, exist_ok=True)
                img.save(png, optimize=True, dpi=(cfg["raster_dpi"], cfg["raster_dpi"]))
                _scan, used, jpeg = degrade_scan(img, rng, cfg["scan"])
                sp = out / "docs" / "scan" / f"{doc_id}_p{p}.jpg"
                sp.parent.mkdir(parents=True, exist_ok=True)
                sp.write_bytes(jpeg)
                scan_params.append({"page": p, **used})
                if p == 1:
                    firsts.setdefault((split_of[cid], "png"), []).append(png)
                    firsts.setdefault((split_of[cid], "scan"), []).append(sp)
            _dump({"doc_id": doc_id, "seed": seed_for(cfg["master_seed"], doc_id, "scan"),
                   "pages": scan_params}, out / "annotations" / f"{doc_id}.scan.json")
            docs.append({"doc_id": doc_id, "content_id": cid, "content_kind": kind, "layout_id": lid,
                         "split": split_of[cid], "n_pages": ann["n_pages"],
                         "n_results": len(gt["results"]), "n_anomalies": len(gt["anomalies"])})

    qa_dir = out / "qa"
    qa_dir.mkdir(parents=True, exist_ok=True)
    n_fail = sum(not q["ok"] for q in qa_results)
    _dump({"n_documents": len(qa_results), "n_failed": n_fail,
           "n_fields_checked": sum(q["n_fields"] for q in qa_results), "documents": qa_results},
          qa_dir / "qa_report.json")
    _dump({"rule_set": "omai.synth.coherence", "contents": coherence_results}, qa_dir / "coherence_report.json")
    # One sheet per split, so that reviewing dev renders never exposes holdout content.
    for (split, rendition), paths in sorted(firsts.items()):
        contact_sheet(paths, qa_dir / f"contact_sheet_{split}_{rendition}.png")
    if n_fail:
        bad = [q["doc_id"] for q in qa_results if not q["ok"]]
        raise RuntimeError(f"QA failed for {n_fail} documents: {bad}; see {qa_dir / 'qa_report.json'}")

    files = []
    for d in GENERATED_DIRS:
        for f in sorted((out / d).rglob("*")):
            if f.is_file():
                files.append({"path": f.relative_to(out).as_posix(), "sha256": sha256(f),
                              "bytes": f.stat().st_size})
    manifest = {
        "dataset": cfg["dataset"], "version": cfg["version"],
        "config_sha256": sha256(config_path),
        "generator": {"package": "omai", "package_version": version("omai"),
                      "python": platform.python_version(),
                      "libraries": {k: version(k) for k in ("reportlab", "pypdfium2", "pillow", "numpy")}},
        "generator_id": GENERATOR_ID,
        "n_documents": len(docs),
        "n_anomalies": sum(d["n_anomalies"] for d in docs),
        "n_results": sum(d["n_results"] for d in docs),
        "documents": docs,
        "files": sorted(files, key=lambda f: f["path"]),
    }
    _dump(manifest, out / "manifest.json")
    return manifest
