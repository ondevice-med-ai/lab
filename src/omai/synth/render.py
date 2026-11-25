"""Render a labsynth ground-truth document instance to a native (vector, text-layer) PDF.

Principles
* The renderer only DRAWS strings found in the GT dict, plus fixed boilerplate labels.
  It never computes, rounds or reformats a value: formatting happened in content.py.
* Every GT field is drawn as one separate string on one line, and its bounding box is
  recorded (top-left origin, PDF points) in the returned annotation. qa.py checks each
  box against the PDF text layer, which proves document <-> GT correspondence.
* Only the 14 standard PDF fonts are used and the canvas is created with invariant=1,
  so the PDF bytes depend only on the GT and on the reportlab version.

Layout is done in two passes: rows are placed into pages as drawing operations, then
everything is drawn once the total page count ("Page X of Y") is known.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from reportlab.lib.pagesizes import A4, LETTER
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

FOOTER = "SYNTHETIC TEST DOCUMENT - NOT A REAL PATIENT - FOR RESEARCH ONLY"
MIN_FONT = 6.0


@dataclass
class Op:
    kind: str                       # text | line | rect
    args: tuple
    font: str = "Helvetica"
    size: float = 9.0
    gray: float = 0.0


@dataclass
class Doc:
    """Page/operation collector working in top-left coordinates."""
    width: float
    height: float
    bottom_limit: float
    pages: list[list[Op]] = field(default_factory=lambda: [[]])
    fields: list[dict] = field(default_factory=list)

    @property
    def page_no(self) -> int:
        return len(self.pages)

    def new_page(self) -> None:
        self.pages.append([])

    def text(self, x: float, y: float, s: str | None, font: str = "Helvetica", size: float = 9.0,
             path: str | None = None, align: str = "left", max_width: float | None = None,
             gray: float = 0.0) -> float:
        """Draw ``s`` with its top at ``y``. Shrinks font (never wraps) to fit ``max_width``.
        Returns the drawn width."""
        if s is None or s == "":
            return 0.0
        w = stringWidth(s, font, size)
        while max_width is not None and w > max_width and size > MIN_FONT:
            size = round(size - 0.25, 2)
            w = stringWidth(s, font, size)
        x0 = x - w if align == "right" else (x - w / 2 if align == "center" else x)
        self.pages[-1].append(Op("text", (x0, y + size * 0.8, s), font, size, gray))
        if path is not None:
            self.fields.append({"path": path, "text": s, "page": self.page_no,
                                "bbox_pt": [round(x0, 2), round(y, 2), round(x0 + w, 2),
                                            round(y + size * 1.05, 2)]})
        return w

    def line(self, x0: float, y0: float, x1: float, y1: float, width: float = 0.5,
             gray: float = 0.0) -> None:
        self.pages[-1].append(Op("line", (x0, y0, x1, y1, width), gray=gray))

    def rect(self, x: float, y: float, w: float, h: float, gray: float = 0.9) -> None:
        self.pages[-1].append(Op("rect", (x, y, w, h), gray=gray))

    def save(self, out: Path, doc_id: str, footer_font: str) -> None:
        c = canvas.Canvas(str(out), pagesize=(self.width, self.height), invariant=1,
                          pageCompression=1)
        c.setTitle(f"labsynth {doc_id}")
        c.setAuthor("ondevice-med-ai labsynth generator")
        c.setSubject("Synthetic laboratory report - not a real patient")
        c.setCreator("omai.synth.render")
        n = len(self.pages)
        for i, ops in enumerate(self.pages, start=1):
            for op in ops:
                if op.kind == "rect":
                    x, y, w, h = op.args
                    c.setFillGray(op.gray)
                    c.rect(x, self.height - y - h, w, h, stroke=0, fill=1)
                elif op.kind == "line":
                    x0, y0, x1, y1, lw = op.args
                    c.setStrokeGray(op.gray)
                    c.setLineWidth(lw)
                    c.line(x0, self.height - y0, x1, self.height - y1)
                else:
                    x, base, s = op.args
                    c.setFillGray(op.gray)
                    c.setFont(op.font, op.size)
                    c.drawString(x, self.height - base, s)
            c.setFillGray(0.35)
            c.setFont(footer_font, 6.5)
            c.drawString(40, 24, FOOTER)
            c.drawRightString(self.width - 40, 24, f"Page {i} of {n}")
            c.setFillGray(0)
            c.showPage()
        c.save()


# --------------------------------------------------------------------------- layout specs
@dataclass(frozen=True)
class Col:
    key: str          # analyte | value | flag | previous_value | unit | reference_range
    header: str
    x: float
    width: float


@dataclass(frozen=True)
class Spec:
    page: tuple[float, float]
    font: str
    bold: str
    italic: str
    size: float
    row_h: float
    cols: tuple[Col, ...]
    grid: bool = False
    header_shade: float | None = None
    panel_shade: float | None = None
    dot_leaders: bool = False
    comment_label: str = "Comment:"
    comment_x: float = 50
    flag_bold: bool = False
    margin_left: float = 40


SPECS: dict[str, Spec] = {
    "L1": Spec(A4, "Helvetica", "Helvetica-Bold", "Helvetica-Oblique", 9, 15,
               (Col("analyte", "Test", 40, 172), Col("value", "Result", 216, 70),
                Col("flag", "Flag", 290, 36), Col("unit", "Units", 330, 82),
                Col("reference_range", "Reference Interval", 416, 140)),
               grid=True, header_shade=0.85),
    "L2": Spec(A4, "Times-Roman", "Times-Bold", "Times-Italic", 10, 15,
               (Col("analyte", "Test", 45, 190), Col("value", "Result", 240, 66),
                Col("unit", "Units", 310, 86), Col("reference_range", "Reference", 400, 96),
                Col("flag", "Flag", 500, 60)),
               comment_label="Note:", comment_x=60, flag_bold=True, margin_left=45),
    "L3": Spec(LETTER, "Helvetica", "Helvetica-Bold", "Helvetica-Oblique", 8.5, 14,
               (Col("analyte", "Test", 36, 160), Col("value", "Result", 200, 54),
                Col("flag", "Flag", 258, 30), Col("previous_value", "Previous", 292, 62),
                Col("unit", "Units", 358, 70), Col("reference_range", "Reference Range", 432, 144)),
               panel_shade=0.9, comment_x=46, flag_bold=True, margin_left=36),
    "L4": Spec(A4, "Courier", "Courier-Bold", "Courier-Oblique", 8.5, 12.5,
               (Col("analyte", "TEST", 40, 182), Col("value", "RESULT", 228, 58),
                Col("flag", "FLAG", 290, 28), Col("unit", "UNITS", 322, 86),
                Col("reference_range", "REFERENCE", 412, 140)),
               dot_leaders=True, comment_label=">>", comment_x=58),
}


# --------------------------------------------------------------------------- header blocks
def _header(d: Doc, gt: dict, sp: Spec, lid: str) -> float:
    doc, pt = gt["document"], gt["patient"]
    W = d.width
    L = sp.margin_left
    if lid == "L1":
        d.text(L, 40, doc["lab_name"], sp.bold, 13, "document/lab_name", max_width=330)
        for i, a in enumerate(doc["lab_address"]):
            d.text(L, 58 + 11 * i, a, sp.font, 8.5, f"document/lab_address/{i}")
        d.text(W - 40, 40, "LABORATORY REPORT", sp.bold, 12, align="right")
        y = 92
        d.rect(L, y - 4, W - 2 * L, 58, gray=0.95)
        left = (("Patient:", pt["name"], "patient/name"), ("Date of birth:", pt["date_of_birth"],
                "patient/date_of_birth"), ("Sex:", pt["sex"], "patient/sex"),
                ("MRN:", pt["mrn"], "patient/mrn"))
        right = (("Accession:", doc["accession"], "document/accession"),
                 ("Ordering physician:", doc["physician"], "document/physician"))
        for i, (lab, val, path) in enumerate(left):
            d.text(L + 6, y + 13 * i, lab, sp.bold, 8.5)
            d.text(L + 80, y + 13 * i, val, sp.font, 8.5, path)
        for i, (lab, val, path) in enumerate(right):
            d.text(310, y + 13 * i, lab, sp.bold, 8.5)
            d.text(400, y + 13 * i, val, sp.font, 8.5, path)
        for i, (lab, k) in enumerate((("Collected:", "collection"), ("Reported:", "report")), 2):
            d.text(310, y + 13 * i, lab, sp.bold, 8.5)
            w = d.text(400, y + 13 * i, doc[f"{k}_date"], sp.font, 8.5, f"document/{k}_date")
            d.text(400 + w + 6, y + 13 * i, doc[f"{k}_time"], sp.font, 8.5, f"document/{k}_time")
        return y + 70
    if lid == "L2":
        d.text(W / 2, 36, doc["lab_name"], sp.bold, 15, "document/lab_name", align="center",
               max_width=W - 100)
        for i, a in enumerate(doc["lab_address"]):
            d.text(W / 2, 56 + 11 * i, a, sp.italic, 9, f"document/lab_address/{i}", align="center")
        d.line(L, 84, W - L, 84, 1.0)
        y = 92
        rows = ((("Name", pt["name"], "patient/name"), ("Accession No.", doc["accession"],
                 "document/accession")),
                (("Born", pt["date_of_birth"], "patient/date_of_birth"), ("Requested by",
                 doc["physician"], "document/physician")),
                (("Sex", pt["sex"], "patient/sex"), ("Patient ID", pt["mrn"], "patient/mrn")))
        for i, pair in enumerate(rows):
            for j, (lab, val, path) in enumerate(pair):
                x = L + j * 260
                d.text(x, y + 13 * i, lab, sp.italic, 9.5)
                d.text(x + 78, y + 13 * i, val, sp.font, 9.5, path)
        yy = y + 39
        d.text(L, yy, "Sample collected", sp.italic, 9.5)
        w = d.text(L + 78, yy, doc["collection_date"], sp.font, 9.5, "document/collection_date")
        d.text(L + 78 + w + 5, yy, doc["collection_time"], sp.font, 9.5, "document/collection_time")
        d.text(L + 260, yy, "Report issued", sp.italic, 9.5)
        w = d.text(L + 338, yy, doc["report_date"], sp.font, 9.5, "document/report_date")
        d.text(L + 338 + w + 5, yy, doc["report_time"], sp.font, 9.5, "document/report_time")
        d.line(L, yy + 18, W - L, yy + 18, 1.0)
        return yy + 28
    if lid == "L3":
        d.rect(0, 0, W, 64, gray=0.2)
        d.text(L, 18, doc["lab_name"], sp.bold, 13, "document/lab_name", gray=1.0, max_width=360)
        d.text(L, 36, doc["lab_address"][0], sp.font, 8, "document/lab_address/0", gray=1.0)
        d.text(L, 47, doc["lab_address"][1], sp.font, 8, "document/lab_address/1", gray=1.0)
        d.text(W - L, 18, "CUMULATIVE RESULTS REPORT", sp.bold, 10, align="right", gray=1.0)
        y = 76
        cells = (("PATIENT", pt["name"], "patient/name"), ("DOB", pt["date_of_birth"],
                 "patient/date_of_birth"), ("SEX", pt["sex"], "patient/sex"),
                 ("PATIENT ID", pt["mrn"], "patient/mrn"))
        cells2 = (("SPECIMEN ID", doc["accession"], "document/accession"),
                  ("ORDERING PROVIDER", doc["physician"], "document/physician"))
        xs = (L, L + 200, L + 300, L + 360)
        for x, (lab, val, path) in zip(xs, cells, strict=True):
            d.text(x, y, lab, sp.font, 6.5, gray=0.4)
            d.text(x, y + 9, val, sp.bold, 9, path)
        for x, (lab, val, path) in zip((L, L + 200), cells2, strict=True):
            d.text(x, y + 26, lab, sp.font, 6.5, gray=0.4)
            d.text(x, y + 35, val, sp.font, 9, path)
        for x, lab, k in ((L + 360, "COLLECTED", "collection"), (L + 460, "REPORTED", "report")):
            d.text(x, y + 26, lab, sp.font, 6.5, gray=0.4)
            w = d.text(x, y + 35, doc[f"{k}_date"], sp.font, 9, f"document/{k}_date")
            d.text(x + w + 4, y + 35, doc[f"{k}_time"], sp.font, 9, f"document/{k}_time")
        d.line(L, y + 52, W - L, y + 52, 0.8)
        return y + 60
    # L4: legacy LIS printout, fixed-width.
    f, s = sp.font, 8.5
    d.text(L, 36, "*" * 78, f, s)
    d.text(L, 48, doc["lab_name"], sp.bold, 10,
           "document/lab_name", max_width=W - 2 * L)
    for i, a in enumerate(doc["lab_address"]):
        d.text(L, 61 + 11 * i, a, f, s, f"document/lab_address/{i}")
    d.text(L, 86, "*" * 78, f, s)
    y = 100
    pairs = ((("PATIENT  :", pt["name"], "patient/name"), ("ACCN     :", doc["accession"],
              "document/accession")),
             (("DOB      :", pt["date_of_birth"], "patient/date_of_birth"), ("DR       :",
              doc["physician"], "document/physician")),
             (("SEX      :", pt["sex"], "patient/sex"), ("MRN      :", pt["mrn"], "patient/mrn")))
    for i, pair in enumerate(pairs):
        for j, (lab, val, path) in enumerate(pair):
            x = L + j * 270
            d.text(x, y + 12 * i, lab, f, s)
            d.text(x + 60, y + 12 * i, val, f, s, path)
    yy = y + 36
    for j, (lab, k) in enumerate((("COLL     :", "collection"), ("RPTD     :", "report"))):
        x = L + j * 270
        d.text(x, yy, lab, f, s)
        w = d.text(x + 60, yy, doc[f"{k}_date"], f, s, f"document/{k}_date")
        d.text(x + 60 + w + 6, yy, doc[f"{k}_time"], f, s, f"document/{k}_time")
    d.text(L, yy + 14, "-" * 92, f, s)
    return yy + 26


# --------------------------------------------------------------------------- results table
def _column_header(d: Doc, sp: Spec, y: float, gt: dict) -> float:
    W = d.width
    h = sp.row_h + (8 if any(c.key == "previous_value" for c in sp.cols) else 0)
    if sp.header_shade is not None:
        d.rect(sp.margin_left, y - 2, W - 2 * sp.margin_left, h, gray=sp.header_shade)
    for c in sp.cols:
        d.text(c.x + 2, y + 1, c.header, sp.bold, sp.size)
        if c.key == "previous_value" and gt["document"].get("previous_date"):
            d.text(c.x + 2, y + 10, gt["document"]["previous_date"], sp.font, sp.size - 1.5,
                   "document/previous_date")
    if sp.grid:
        d.line(sp.margin_left, y + h - 2, W - sp.margin_left, y + h - 2, 0.8)
    elif not sp.dot_leaders:
        d.line(sp.margin_left, y + h - 2, W - sp.margin_left, y + h - 2, 0.6)
    return y + h + 1


def _row(d: Doc, sp: Spec, y: float, r: dict) -> float:
    rid = r["row_id"]
    top = y
    for c in sp.cols:
        s = r.get(c.key)
        if s is None:
            continue
        font = sp.bold if (c.key == "flag" and sp.flag_bold) else sp.font
        w = d.text(c.x + 2, y + 2, s, font, sp.size, f"results/{rid}/{c.key}", max_width=c.width - 4)
        if c.key == "analyte" and sp.dot_leaders:
            dots = int((c.x + c.width - (c.x + 2 + w) - 4) / stringWidth(".", sp.font, sp.size))
            if dots > 1:
                d.text(c.x + 4 + w, y + 2, "." * dots, sp.font, sp.size)
    y += sp.row_h
    if r.get("comment"):
        lw = d.text(sp.comment_x, y, sp.comment_label, sp.italic, sp.size - 1)
        d.text(sp.comment_x + lw + 4, y, r["comment"], sp.italic, sp.size - 1,
               f"results/{rid}/comment", max_width=d.width - sp.comment_x - lw - 50)
        y += sp.row_h - 2
    if sp.grid:
        d.line(sp.margin_left, y - 1, d.width - sp.margin_left, y - 1, 0.3, gray=0.5)
        for c in sp.cols[1:]:
            d.line(c.x - 2, top - 1, c.x - 2, top + sp.row_h - 1, 0.3, gray=0.5)
    return y


def _panel_heading(d: Doc, sp: Spec, y: float, text: str, idx: int) -> float:
    path = f"panels/{idx}"
    if sp.panel_shade is not None:
        d.rect(sp.margin_left, y, d.width - 2 * sp.margin_left, sp.row_h, gray=sp.panel_shade)
    if sp.dot_leaders:
        w = d.text(sp.margin_left, y + 3, "***", sp.font, sp.size)
        w2 = d.text(sp.margin_left + w + 5, y + 3, text, sp.bold, sp.size, path)
        d.text(sp.margin_left + w + w2 + 10, y + 3, "***", sp.font, sp.size)
    else:
        d.text(sp.margin_left + 2, y + 3, text, sp.bold, sp.size + 1, path)
        if not sp.grid and sp.panel_shade is None:
            d.line(sp.margin_left, y + sp.row_h + 1, sp.margin_left + 200, y + sp.row_h + 1, 0.4)
    return y + sp.row_h + 4


def render_pdf(gt: dict, out_path: Path) -> dict:
    lid = gt["layout_id"]
    sp = SPECS[lid]
    w, h = sp.page
    d = Doc(w, h, bottom_limit=h - 50)
    y = _header(d, gt, sp, lid)
    y = _column_header(d, sp, y, gt)

    def need(space: float) -> None:
        nonlocal y
        if y + space > d.bottom_limit:
            d.new_page()
            y = 40
            d.text(sp.margin_left, y, "(continued)", sp.italic, sp.size)
            y = _column_header(d, sp, y + 16, gt)

    current_panel = None
    panel_idx = 0
    for r in gt["results"]:
        row_space = sp.row_h * (2 if r.get("comment") else 1)
        if r["panel"] != current_panel:
            need(sp.row_h + 4 + row_space)
            y = _panel_heading(d, sp, y, r["panel"], panel_idx)
            current_panel = r["panel"]
            panel_idx += 1
        need(row_space)
        y = _row(d, sp, y, r)

    notes = gt.get("notes", [])
    need(20 + 13 * len(notes) + 20)
    y += 10
    if notes:
        d.text(sp.margin_left, y, "NOTES" if lid == "L4" else "Notes", sp.bold, sp.size)
        y += 13
        for i, n in enumerate(notes):
            d.text(sp.margin_left + 6, y, n, sp.font, sp.size - 0.5, f"notes/{i}",
                   max_width=w - 2 * sp.margin_left - 10)
            y += 12
    d.text(w / 2, y + 10, "*** END OF REPORT ***" if lid == "L4" else "End of report",
           sp.italic, sp.size - 1, align="center")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    d.save(out_path, gt["doc_id"], "Courier" if lid == "L4" else "Helvetica")
    return {"doc_id": gt["doc_id"], "layout_id": lid, "page_size_pt": [w, h],
            "n_pages": len(d.pages), "coordinate_system": "PDF points, origin top-left",
            "fields": d.fields}
