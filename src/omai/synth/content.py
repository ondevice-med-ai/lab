"""Deterministic synthetic lab-report *content* and ground-truth generation.

Two stages, both executed before any rendering:

1. ``generate_content(content_id, seed)`` draws the semantic content of one report
   (panels, analytes, numeric values, semantic flags, comments, dates). It is
   layout-independent.
2. ``format_ground_truth(content, layout_id)`` turns the content into the exact
   strings a given layout will print. The result is the ground truth of one
   document instance; the renderer only draws these strings.

Only the Python standard library is used, so results depend only on the seed and
on this file (plus the Python version, recorded in the dataset manifest).
"""

from __future__ import annotations

import datetime as dt
import random
from dataclasses import asdict, dataclass, field
from decimal import ROUND_HALF_UP, Decimal

from .catalog import BY_KEY, DOC_NOTES, PANELS, ROW_COMMENTS, Analyte, NumSpec, panel_analytes
from .layouts import LAYOUTS, unit_display

GT_SCHEMA_VERSION = "omai.labsynth.gt/0.1"

FIRST_NAMES = (
    "Avery", "Jordan", "Morgan", "Riley", "Casey", "Quinn", "Rowan", "Elliot", "Harper",
    "Emerson", "Finley", "Sawyer", "Reese", "Dakota", "Hayden", "Marlowe", "Arden", "Lennox",
)
LAST_NAMES = (
    "Ashdown", "Brightwater", "Calloway", "Delacroix", "Everhart", "Fairbanks", "Galloway",
    "Holloway", "Ingram", "Juniper", "Kestrel", "Lockwood", "Merriweather", "Northcott",
    "Oakhurst", "Pendleton", "Quillfeather", "Ravensworth", "Stanmore", "Thistlewood",
)
# Fictional laboratories and places.
LABS = (
    ("Northgate Clinical Laboratory", ("1200 Harbor View Road", "Lakemont, NS 40021")),
    ("Riverbend Diagnostics", ("48 Mill Street, Suite 3", "Eastbrook, WL 77310")),
    ("St. Aurelia General Hospital - Laboratory Medicine", ("9 Cathedral Way", "Port Linden, KV 10458")),
    ("Harbor Point Medical Laboratory", ("310 Quay Lane", "Saltmarsh, OR 55102")),
    ("Meridian Pathology Services", ("77 Observatory Drive", "Greywell, TN 30817")),
    ("Cedar Hollow Community Lab", ("5 Orchard Close", "Cedar Hollow, ME 21944")),
)
CORE_PANEL_WEIGHTS = (("CBC", 0.75), ("CMP", 0.7))
EXTRA_PANEL_WEIGHTS = (
    ("LIPID", 0.5), ("THYROID", 0.35), ("DIAB", 0.35), ("IRON", 0.25), ("INFLAM", 0.3),
    ("VIT", 0.3), ("COAG", 0.2),
)
PANEL_ORDER = ("CBC", "DIFF", "CMP", "LIPID", "DIAB", "THYROID", "IRON", "INFLAM", "VIT", "COAG", "UA")
# Analytes for which a *low* abnormal value is clinically implausible or uninteresting.
HIGH_ONLY = frozenset({"HBA1C", "ALT", "AST", "TBIL", "GGT", "ESR"})
MAX_ROWS = 34
MIN_ROWS = 10


@dataclass
class ContentRow:
    key: str
    panel: str
    kind: str
    unit_key: str | None
    value_num: str | None          # Decimal as string; None for qualitative/text
    comparator: str | None         # "<" / ">" / None
    qual_value: str | None
    flag_code: str | None          # H, L, HH, LL, A or None (semantic)
    ref_low: str | None
    ref_high: str | None
    ref_text: str | None           # qualitative reference
    decimals: int
    comment: str | None = None
    previous_num: str | None = None


@dataclass
class Content:
    content_id: str
    seed: int
    unit_system: str
    lab_name: str
    lab_address: tuple[str, ...]
    patient_name: str
    patient_sex: str
    patient_dob: str
    patient_mrn: str
    physician: str
    accession: str
    collection_dt: str             # ISO datetime
    report_dt: str                 # ISO datetime
    previous_date: str | None      # ISO date of previous results
    rows: list[ContentRow] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


def _q(x: float, decimals: int) -> Decimal:
    return Decimal(repr(x)).quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP)


def _fmt(d: Decimal | float | int | None, decimals: int) -> str | None:
    if d is None:
        return None
    return f"{_q(float(d), decimals):.{decimals}f}"


def _draw_numeric(rng: random.Random, a: Analyte, spec: NumSpec) -> tuple[Decimal, str | None, str | None]:
    """Return (value, comparator, semantic flag)."""
    lo, hi, dec = spec.ref_low, spec.ref_high, spec.decimals
    if lo is not None and hi is not None:
        width = hi - lo
    elif hi is not None:
        width = hi * 0.5
    else:
        assert lo is not None
        width = lo * 0.5
    abnormal = rng.random() < a.abnormal_rate
    critical = abnormal and rng.random() < 0.12
    for _ in range(100):
        direction = None
        if not abnormal:
            if lo is not None and hi is not None:
                x = rng.uniform(lo + 0.06 * width, hi - 0.06 * width)
            elif hi is not None:
                x = rng.uniform(0.45 * hi, 0.94 * hi)
            else:
                x = rng.uniform(1.06 * lo, 1.9 * lo)
        else:
            can_low = lo is not None and lo > 0 and a.key not in HIGH_ONLY
            can_high = hi is not None
            if can_low and can_high:
                direction = rng.choice(("low", "high"))
            else:
                direction = "low" if can_low else "high"
            if direction == "high":
                span = (1.2, 2.0) if critical else (0.08, 0.9)
                x = hi + width * rng.uniform(*span)
            else:
                span = (0.55, 0.75) if critical else (0.06, 0.45)
                x = max(lo - width * rng.uniform(*span), lo * rng.uniform(0.25, 0.5))
        v = _q(x, dec)
        if v <= 0:
            continue
        # The flag is derived from the *printed* (rounded) value so it is always consistent.
        if hi is not None and v > _q(hi, dec):
            flag = "HH" if (critical and direction == "high") else "H"
        elif lo is not None and v < _q(lo, dec):
            flag = "LL" if (critical and direction == "low") else "L"
        else:
            flag = None
        if abnormal and flag is None:
            continue
        if not abnormal and flag is not None:
            continue
        comparator = None
        if spec.lod is not None and not abnormal and rng.random() < 0.35:
            v, comparator = _q(spec.lod, dec), "<"
        if a.key == "EGFR" and v > 90:
            v, comparator = _q(90, dec), ">"
        return v, comparator, flag
    raise RuntimeError(f"could not draw a value for {a.key}")


def _derived_row(a: Analyte, rows: list[ContentRow], unit_system: str) -> ContentRow:
    """Estimated average glucose from HbA1c (ADAG: eAG[mg/dL] = 28.7 * A1c[%] - 46.7)."""
    assert a.key == "EAG"
    a1c = next(r for r in rows if r.key == "HBA1C")
    pct = float(a1c.value_num) if unit_system == "conventional" else float(a1c.value_num) / 10.929 + 2.15
    mgdl = 28.7 * pct - 46.7
    spec = a.spec(unit_system)
    assert spec is not None
    value = _q(mgdl if unit_system == "conventional" else mgdl / 18.016, spec.decimals)
    return ContentRow(key=a.key, panel=a.panel, kind="numeric", unit_key=spec.unit_key,
                      value_num=str(value), comparator=None, qual_value=None, flag_code=None,
                      ref_low=None, ref_high=None, ref_text=None, decimals=spec.decimals)


def _choose_panels(rng: random.Random, idx: int) -> list[str]:
    panels = [p for p, w in CORE_PANEL_WEIGHTS if rng.random() < w]
    if not panels:
        panels = [rng.choice(("CBC", "CMP"))]
    if "CBC" in panels and rng.random() < 0.5:
        panels.append("DIFF")
    extras = [p for p, w in EXTRA_PANEL_WEIGHTS if rng.random() < w]
    rng.shuffle(extras)
    panels.extend(extras[:2])
    # Stratified hard case: every third report contains urinalysis, whose analyte
    # names ("Glucose", "WBC", "RBC", "Protein") collide with serum/CBC analytes.
    if idx % 3 == 0:
        panels.append("UA")
    return [p for p in PANEL_ORDER if p in panels]


def _choose_analytes(rng: random.Random, panel: str) -> list[Analyte]:
    items = panel_analytes(panel)
    if panel in ("CMP", "UA") and len(items) > 8:
        k = rng.randint(8, len(items))
        keep = set(a.key for a in rng.sample(items, k))
        return [a for a in items if a.key in keep]
    if panel == "CBC" and rng.random() < 0.4:
        keep = set(a.key for a in rng.sample(items, 8))
        return [a for a in items if a.key in keep]
    return items


def generate_content(content_id: str, idx: int, seed: int) -> Content:
    rng = random.Random(seed)
    unit_system = "si" if idx % 2 == 0 else "conventional"   # stratified, balanced
    lab_name, lab_address = LABS[rng.randrange(len(LABS))]
    sex = rng.choice(("F", "M"))
    dob = dt.date(1940, 1, 1) + dt.timedelta(days=rng.randrange(0, 365 * 62))
    collected = dt.datetime(2025, 1, 6, 6, 0) + dt.timedelta(
        days=rng.randrange(0, 600), minutes=rng.randrange(0, 6 * 60))
    reported = collected + dt.timedelta(hours=rng.randrange(3, 60))
    has_previous = rng.random() < 0.7
    previous = (collected.date() - dt.timedelta(days=rng.randrange(60, 400))) if has_previous else None

    panels = _choose_panels(rng, idx)
    selected: list[Analyte] = []
    for p in panels:
        selected.extend(_choose_analytes(rng, p))
    # Respect the row budget by dropping whole optional panels from the end (never UA).
    while len(selected) > MAX_ROWS:
        droppable = [p for p in panels if p not in ("UA",)]
        drop = droppable[-1]
        panels.remove(drop)
        selected = [a for a in selected if a.panel != drop]
    if len(selected) < MIN_ROWS:
        for p in ("CMP", "CBC"):
            if p not in panels:
                panels.append(p)
                selected.extend(_choose_analytes(rng, p))
            if len(selected) >= MIN_ROWS:
                break
        selected.sort(key=lambda a: PANEL_ORDER.index(a.panel))

    rows: list[ContentRow] = []
    for a in selected:
        if a.kind == "derived":
            rows.append(_derived_row(a, rows, unit_system))
            continue
        if a.kind == "numeric":
            spec = a.spec(unit_system)
            assert spec is not None
            v, comp, flag = _draw_numeric(rng, a, spec)
            prev = None
            if previous is not None and comp is None and rng.random() < 0.5:
                for _ in range(20):
                    pv = _q(float(v) * rng.uniform(0.82, 1.18), spec.decimals)
                    if pv != v and pv > 0:
                        prev = str(pv)
                        break
            row = ContentRow(
                key=a.key, panel=a.panel, kind="numeric", unit_key=spec.unit_key,
                value_num=str(v), comparator=comp, qual_value=None, flag_code=flag,
                ref_low=_fmt(spec.ref_low, spec.decimals), ref_high=_fmt(spec.ref_high, spec.decimals),
                ref_text=None, decimals=spec.decimals, previous_num=prev)
        else:
            abnormal = rng.random() < a.abnormal_rate
            val = rng.choice(a.abnormal_values if abnormal else a.normal_values)
            row = ContentRow(
                key=a.key, panel=a.panel, kind=a.kind, unit_key=None, value_num=None,
                comparator=None, qual_value=val, flag_code="A" if abnormal else None,
                ref_low=None, ref_high=None, ref_text=a.qual_reference, decimals=0)
        options = ROW_COMMENTS.get(a.key)
        if options:
            applicable = True
            if a.key == "CRP":
                applicable = row.comparator == "<"
            if a.key == "K":
                applicable = row.flag_code in ("H", "HH")
            if applicable and rng.random() < 0.6:
                row.comment = rng.choice(options)
        rows.append(row)

    notes: list[str] = []
    pool = [n for n in DOC_NOTES if "Critical" not in n and "eGFR" not in n]
    if any(r.key == "EGFR" for r in rows):
        pool.append(next(n for n in DOC_NOTES if "eGFR" in n))
    notes.extend(rng.sample(pool, rng.randint(0, 2)))
    if any(r.flag_code in ("HH", "LL") for r in rows):
        notes.append(next(n for n in DOC_NOTES if "Critical" in n))

    return Content(
        content_id=content_id, seed=seed, unit_system=unit_system,
        lab_name=lab_name, lab_address=lab_address,
        patient_name=f"{rng.choice(LAST_NAMES).upper()}, {rng.choice(FIRST_NAMES)}",
        patient_sex=sex, patient_dob=dob.isoformat(),
        patient_mrn=f"SYN{rng.randrange(10**6, 10**7)}",
        physician=f"Dr. {rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}",
        accession=f"{rng.choice('ABCDEFGHJKLMNPQRSTUVWXYZ')}{rng.randrange(10**7, 10**8)}",
        collection_dt=collected.isoformat(timespec="minutes"),
        report_dt=reported.isoformat(timespec="minutes"),
        previous_date=previous.isoformat() if previous else None,
        rows=rows, notes=notes,
    )


def _date(iso: str, layout_id: str) -> str:
    st = LAYOUTS[layout_id]
    d = dt.date.fromisoformat(iso[:10])
    s = d.strftime(st.date_fmt)
    return s.upper() if st.upper_dates else s


def _value_string(r: ContentRow) -> str:
    if r.kind != "numeric":
        assert r.qual_value is not None
        return r.qual_value
    return f"{r.comparator or ''}{r.value_num}"


def _range_string(r: ContentRow, layout_id: str) -> str | None:
    st = LAYOUTS[layout_id]
    if r.ref_text is not None:
        return st.range_qual.format(ref=r.ref_text)
    if r.ref_low is not None and r.ref_high is not None:
        return st.range_two.format(lo=r.ref_low, hi=r.ref_high)
    if r.ref_high is not None:
        return st.range_upper.format(hi=r.ref_high)
    if r.ref_low is not None:
        return st.range_lower.format(lo=r.ref_low)
    return None


def format_ground_truth(c: Content, layout_id: str, split: str, dataset_version: str) -> dict:
    """Exact printed strings for one (content, layout) document instance."""
    st = LAYOUTS[layout_id]
    results = []
    for i, r in enumerate(c.rows, start=1):
        a = BY_KEY[r.key]
        name = a.name.upper() if st.upper_names else a.name
        panel = PANELS[r.panel].upper() if st.upper_names else PANELS[r.panel]
        results.append({
            "row_id": f"r{i:02d}",
            "panel": panel,
            "analyte": name,
            "value": _value_string(r),
            "unit": unit_display(r.unit_key, st.unit_style),
            "reference_range": _range_string(r, layout_id),
            "flag": st.flags[r.flag_code] if r.flag_code else None,
            "comment": r.comment,
            # --- semantic annotations (not printed as such) -----------------------
            "catalog_key": r.key,
            "value_kind": r.kind,
            "value_num": r.value_num,
            "comparator": r.comparator,
            "unit_key": r.unit_key,
            "ref_low": r.ref_low,
            "ref_high": r.ref_high,
            "ref_text": r.ref_text,
            "flag_code": r.flag_code,
            "previous_value": r.previous_num if st.shows_previous else None,
        })
    shows_prev = st.shows_previous and c.previous_date is not None
    return {
        "schema_version": GT_SCHEMA_VERSION,
        "dataset": "labsynth",
        "dataset_version": dataset_version,
        "doc_id": f"{c.content_id}-{layout_id}",
        "content_id": c.content_id,
        "layout_id": layout_id,
        "layout_name": st.name,
        "split": split,
        "language": "en",
        "unit_system": c.unit_system,
        "content_seed": c.seed,
        "document": {
            "lab_name": c.lab_name,
            "lab_address": list(c.lab_address),
            "collection_date": _date(c.collection_dt, layout_id),
            "collection_date_iso": c.collection_dt[:10],
            "collection_time": c.collection_dt[11:16],
            "report_date": _date(c.report_dt, layout_id),
            "report_date_iso": c.report_dt[:10],
            "report_time": c.report_dt[11:16],
            "accession": c.accession,
            "physician": c.physician,
            "previous_date": _date(c.previous_date, layout_id) if shows_prev else None,
        },
        "patient": {
            "name": c.patient_name.upper() if st.upper_names else c.patient_name,
            "sex": c.patient_sex,
            "date_of_birth": _date(c.patient_dob, layout_id),
            "mrn": c.patient_mrn,
            "synthetic": True,
        },
        "results": results,
        "notes": list(c.notes),
    }


def content_to_dict(c: Content) -> dict:
    return asdict(c)
