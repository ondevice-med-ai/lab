"""GritWorks synthetic lab-report sample -> omai ground-truth format (external smoke test, ADR-0008).

Source: https://huggingface.co/datasets/Gritworks/synthetic-lab-report-ocr-sample (CC BY 4.0,
attribution "GritWorks (gritworks.ai)"; third-party logos excluded from the licence). Files are
downloaded at a pinned revision, verified by sha256 and kept OUTSIDE the repository (not redistributed).

Mapping choices (documented, applied once, never to predictions):
* result rows come from ``fields["results.N.*"]``; their ``value`` equals the printed
  ``display_value`` in the boxes file for every result field (checked at conversion);
* ``flag`` is annotated only where printed ("H"); absent means no flag printed;
* the single printed panel heading ``panel_name`` is the panel of every row;
* dates: the printed "Collected:/Reported: MM/DD/YYYY hh:mm" strings are reduced to the date part
  (the omai prompt asks for the date only); ISO dates derived with the US format of the document;
* ``lab_name`` is NOT annotated by GritWorks; the adapter adds the printed name, verified visually on
  the clean page image on 2026-11-25 (``annotation_source`` records this);
* the "clean" PDF has no text layer for the report content (only a watermark line), so it is not a
  native digital PDF; only the two page images are exposed as renditions (``png``, ``lowlight``);
* document notes are not annotated -> not scored.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import urllib.request
from pathlib import Path

import pypdfium2 as pdfium

REPO = "Gritworks/synthetic-lab-report-ocr-sample"
REVISION = "0fb271f447ec97c492790875653d448318ad8536"
FILES = {
    "ground_truth/lab_report_clean.json": "cd6a30884c532f7e2fb2aeccbdba3cf328b7d6967ffeecbb1fc32e8b45cd0487",
    "ground_truth/lab_report_clean.boxes.json": "41f113f31cad1084af051da3bd5905bbd65fd726de6c38a477fc56ba3bbbcea3",
    "images/lab_report_clean.png": "2149397417679ecabff71c0c8ca7fc58272bcaa71e86e1841f9e1f32ed5ec4d5",
    "images/lab_report__low_light.png": "18b6b614a22c51945983d7ac591a4f9597b41219d5f9689a92ec26bb3f17a44f",
    "pdf/lab_report_clean.pdf": "22b1d843e3d596a98ac84f5b907e96dfcf3c5e78acced9ff0b8923217e6c6e2b",
}
LAB_NAME = "REDWOOD DIAGNOSTICS"
DOC_ID = "GW-LAB"


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def fetch(src: Path) -> None:
    for rel, digest in FILES.items():
        dst = src / rel
        if not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            url = f"https://huggingface.co/datasets/{REPO}/resolve/{REVISION}/{rel}"
            with urllib.request.urlopen(url, timeout=120) as r:
                dst.write_bytes(r.read())
        if _sha(dst) != digest:
            raise SystemExit(f"sha256 mismatch for {dst}")


def _date_part(printed: str) -> tuple[str, str]:
    m = re.search(r"(\d{2})/(\d{2})/(\d{4})", printed)
    if not m:
        raise ValueError(printed)
    mm, dd, yyyy = m.groups()
    return m.group(0), dt.date(int(yyyy), int(mm), int(dd)).isoformat()


def convert(src: Path, out: Path) -> dict:
    gt_src = json.loads((src / "ground_truth/lab_report_clean.json").read_text(encoding="utf-8"))
    boxes = json.loads((src / "ground_truth/lab_report_clean.boxes.json").read_text(encoding="utf-8"))
    f = gt_src["fields"]
    display = {b["key"]: b["display_value"] for b in boxes["fields"]}
    n = max(int(k.split(".")[1]) for k in f if k.startswith("results."))
    rows = []
    for i in range(1, n + 1):
        for part in ("test", "value", "unit", "reference", "flag"):
            key = f"results.{i}.{part}"
            if key in f and display.get(key) != f[key]:
                raise SystemExit(f"{key}: expected value differs from printed display value")
        rows.append({
            "row_id": f"r{i:02d}", "panel": f["panel_name"], "analyte": f[f"results.{i}.test"],
            "value": f[f"results.{i}.value"], "unit": f.get(f"results.{i}.unit"),
            "reference_range": f.get(f"results.{i}.reference"), "flag": f.get(f"results.{i}.flag"),
            "comment": None, "catalog_key": None,
            "value_kind": "numeric" if re.fullmatch(r"[<>]?\d+(\.\d+)?", f[f"results.{i}.value"]) else "text",
            "previous_value": None,
        })
    pdf = pdfium.PdfDocument(str(src / "pdf/lab_report_clean.pdf"))
    try:
        text_layer = pdf[0].get_textpage().get_text_range()
    finally:
        pdf.close()
    if f["results.1.test"] in text_layer:
        raise SystemExit("unexpected: the PDF now has a content text layer; revisit the rendition mapping")
    coll, coll_iso = _date_part(f["collected_at"])
    rep, rep_iso = _date_part(f["reported_at"])
    gt = {
        "schema_version": "omai.external.gt/0.1", "dataset": "gritworks-sample", "dataset_version": REVISION,
        "doc_id": DOC_ID, "content_id": gt_src["case_id"], "content_kind": "external", "layout_id": "GW",
        "split": "external", "language": "en",
        "document": {"lab_name": LAB_NAME, "collection_date": coll, "collection_date_iso": coll_iso,
                     "report_date": rep, "report_date_iso": rep_iso},
        "document_fields_annotated": ["lab_name", "collection_date", "report_date"],
        "notes_annotated": False,
        "annotation_source": {"results": "GritWorks fields (value == printed display_value, checked)",
                              "lab_name": "added by omai adapter, verified visually on the clean page image",
                              "dates": "date part of GritWorks collected_at / reported_at"},
        "results": rows, "notes": [], "anomalies": [],
        "attribution": "GritWorks (gritworks.ai), CC BY 4.0",
    }
    (out / "gt").mkdir(parents=True, exist_ok=True)
    (out / "gt" / f"{DOC_ID}.json").write_text(json.dumps(gt, indent=2, ensure_ascii=False) + "\n",
                                               encoding="utf-8", newline="\n")
    links = {"png": ("images/lab_report_clean.png", f"{DOC_ID}_p1.png"),
             "lowlight": ("images/lab_report__low_light.png", f"{DOC_ID}_p1.png")}
    for rendition, (rel, name) in links.items():
        d = out / "docs" / rendition
        d.mkdir(parents=True, exist_ok=True)
        (d / name).write_bytes((src / rel).read_bytes())
    # Same manifest format as labsynth ("files": [{path, sha256, bytes}]) so the scorer can verify the GT it reads.
    generated = sorted(f for d in ("gt", "docs") for f in (out / d).rglob("*") if f.is_file())
    manifest = {"dataset": "gritworks-sample", "source": f"https://huggingface.co/datasets/{REPO}",
                "revision": REVISION, "source_files": FILES,
                "files": [{"path": f.relative_to(out).as_posix(), "sha256": _sha(f), "bytes": f.stat().st_size}
                          for f in generated],
                "license": "CC BY 4.0 (third-party logos excluded)",
                "notes": "source PDFs are image-only (no content text layer); not exposed as a native-PDF rendition",
                "documents": [{"doc_id": DOC_ID, "split": "external", "n_pages": 1, "n_results": len(rows),
                               "renditions": list(links)}]}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    return manifest


def _cmd(args) -> int:
    base = Path(args.dir).expanduser()
    fetch(base / "source")
    m = convert(base / "source", base / "omai")
    print(f"converted {m['documents'][0]['n_results']} rows into {base / 'omai'}")
    return 0


def register(sub) -> None:
    p = sub.add_parser("external-gritworks", help="download (pinned) and convert the GritWorks lab-report sample")
    p.add_argument("--dir", default="~/.cache/ondevice-med-ai/external/gritworks")
    p.set_defaults(func=_cmd)
