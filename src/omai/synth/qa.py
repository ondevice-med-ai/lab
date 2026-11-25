"""Automated document <-> ground-truth correspondence checks.

For every annotated field the text inside its bounding box is read back from the
PDF text layer (pypdfium2) and must contain the expected GT string. Independently,
the set of annotated paths must cover every printed GT field, so a field that the
renderer forgot to draw cannot go unnoticed.
"""

from __future__ import annotations

import re
from pathlib import Path

import pypdfium2 as pdfium
from PIL import Image

_WS = re.compile(r"\s+")


def _norm(s: str) -> str:
    return _WS.sub(" ", s.replace("\r", " ").replace("\n", " ").replace("\x02", "")).strip()


def expected_paths(gt: dict) -> set[str]:
    doc = gt["document"]
    paths = {f"document/{k}" for k in ("lab_name", "collection_date", "collection_time",
                                        "report_date", "report_time", "accession", "physician")}
    paths |= {f"document/lab_address/{i}" for i in range(len(doc["lab_address"]))}
    if doc.get("previous_date"):
        paths.add("document/previous_date")
    paths |= {f"patient/{k}" for k in ("name", "sex", "date_of_birth", "mrn")}
    n_panels = 0
    last = None
    for r in gt["results"]:
        if r["panel"] != last:
            paths.add(f"panels/{n_panels}")
            n_panels += 1
            last = r["panel"]
        for k in ("analyte", "value", "unit", "reference_range", "flag", "comment", "previous_value"):
            if r.get(k) is not None:
                paths.add(f"results/{r['row_id']}/{k}")
    paths |= {f"notes/{i}" for i in range(len(gt.get("notes", [])))}
    return paths


def check_pdf_against_annotation(pdf_path: Path, annotation: dict, gt: dict, pad: float = 1.5) -> dict:
    failures = []
    pdf = pdfium.PdfDocument(str(pdf_path))
    try:
        n_pages = len(pdf)
        textpages = {i: pdf[i].get_textpage() for i in range(n_pages)}
        H = annotation["page_size_pt"][1]
        for f in annotation["fields"]:
            x0, y0, x1, y1 = f["bbox_pt"]
            tp = textpages[f["page"] - 1]
            got = _norm(tp.get_text_bounded(left=x0 - pad, bottom=H - y1 - pad,
                                            right=x1 + pad, top=H - y0 + pad))
            if _norm(f["text"]) not in got:
                failures.append({"path": f["path"], "expected": f["text"], "found": got})
    finally:
        pdf.close()
    annotated = {f["path"] for f in annotation["fields"]}
    exp = expected_paths(gt)
    missing = sorted(exp - annotated)
    unexpected = sorted(annotated - exp)
    # Annotated text must equal the GT string it claims to represent.
    mismatched = [f["path"] for f in annotation["fields"] if _gt_value(gt, f["path"]) != f["text"]]
    return {"doc_id": gt["doc_id"], "ok": not (failures or missing or unexpected or mismatched
                                                or n_pages != annotation["n_pages"]),
            "n_fields": len(annotation["fields"]), "n_pages": n_pages, "failures": failures,
            "missing_paths": missing, "unexpected_paths": unexpected, "text_mismatch": mismatched}


def _gt_value(gt: dict, path: str) -> str | None:
    parts = path.split("/")
    if parts[0] == "panels":
        panels, last = [], None
        for r in gt["results"]:
            if r["panel"] != last:
                panels.append(r["panel"])
                last = r["panel"]
        return panels[int(parts[1])]
    if parts[0] == "results":
        row = next(r for r in gt["results"] if r["row_id"] == parts[1])
        return row[parts[2]]
    if parts[0] == "notes":
        return gt["notes"][int(parts[1])]
    node = gt[parts[0]][parts[1]]
    return node[int(parts[2])] if len(parts) == 3 else node


def contact_sheet(png_paths: list[Path], out_path: Path, thumb_width: int = 300, cols: int = 4) -> None:
    thumbs = []
    for p in png_paths:
        im = Image.open(p).convert("L")
        im.thumbnail((thumb_width, thumb_width * 2))
        thumbs.append(im)
    if not thumbs:
        return
    th = max(t.height for t in thumbs)
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("L", (cols * (thumb_width + 10) + 10, rows * (th + 10) + 10), 200)
    for i, t in enumerate(thumbs):
        sheet.paste(t, (10 + (i % cols) * (thumb_width + 10), 10 + (i // cols) * (th + 10)))
    sheet.save(out_path, optimize=True)
