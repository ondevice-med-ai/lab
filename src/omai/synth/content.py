"""Deterministic synthetic lab-report content and ground truth (labsynth v0.2).

Pipeline (all before rendering):
1. ``generate_content``: primary analytes are drawn independently (normal or abnormal);
   derived analytes are COMPUTED from the printed primary values with standard formulas
   (``formulas.py``), so every report is arithmetically coherent on paper. Urinalysis follows a
   few consistency rules (dipstick vs microscopy, glycosuria vs serum glucose). This is not a
   physiological simulator: no disease model, no correlations beyond the formulas.
2. ``inject_anomalies`` (anomaly subset only): deliberate, labelled implausibilities are written
   INTO the document. The printed value remains the transcription ground truth; the pre-injection
   value is kept as the "plausible counterfactual" that a correcting model might output.
3. ``format_ground_truth``: exact printed strings for one layout.

Standard library only; results depend on the seed and these files.
"""

from __future__ import annotations

import datetime as dt
import random
from dataclasses import asdict, dataclass, field
from decimal import ROUND_HALF_UP, Decimal

from . import formulas as fx
from .catalog import BY_KEY, DOC_NOTES, PANELS, RANGE_SOURCES, ROW_COMMENTS, Analyte, NumSpec
from .coherence import PLAUSIBLE
from .layouts import LAYOUTS, unit_display

GT_SCHEMA_VERSION = "omai.labsynth.gt/0.2"

FIRST_NAMES = (
    "Avery", "Jordan", "Morgan", "Riley", "Casey", "Quinn", "Rowan", "Elliot", "Harper",
    "Emerson", "Finley", "Sawyer", "Reese", "Dakota", "Hayden", "Marlowe", "Arden", "Lennox",
)
LAST_NAMES = (
    "Ashdown", "Brightwater", "Calloway", "Delacroix", "Everhart", "Fairbanks", "Galloway",
    "Holloway", "Ingram", "Juniper", "Kestrel", "Lockwood", "Merriweather", "Northcott",
    "Oakhurst", "Pendleton", "Quillfeather", "Ravensworth", "Stanmore", "Thistlewood",
)
LABS = (
    ("Northgate Clinical Laboratory", ("1200 Harbor View Road", "Lakemont, NS 40021")),
    ("Riverbend Diagnostics", ("48 Mill Street, Suite 3", "Eastbrook, WL 77310")),
    ("St. Aurelia General Hospital - Laboratory Medicine", ("9 Cathedral Way", "Port Linden, KV 10458")),
    ("Harbor Point Medical Laboratory", ("310 Quay Lane", "Saltmarsh, OR 55102")),
    ("Meridian Pathology Services", ("77 Observatory Drive", "Greywell, TN 30817")),
    ("Cedar Hollow Community Lab", ("5 Orchard Close", "Cedar Hollow, ME 21944")),
)
PANEL_ORDER = ("CBC", "DIFF", "CHEM", "LIVER", "LIPID", "DIAB", "IRON", "UA")
PANEL_WEIGHTS = (("CBC", 0.8), ("CHEM", 0.8), ("LIVER", 0.45), ("LIPID", 0.5), ("DIAB", 0.4),
                 ("IRON", 0.25))
ABNORMAL_RATE = 0.2
HIGH_ONLY = frozenset({"ALT", "AST", "GGT", "ALP", "TBIL", "LDH", "TRIG", "CHOL"})
MAX_ROWS = 36


@dataclass
class ContentRow:
    key: str
    panel: str
    kind: str
    unit_key: str | None
    value_num: str | None          # Decimal as string (printed precision)
    comparator: str | None
    qual_value: str | None
    flag_code: str | None          # H, L, HH, LL, A or None
    ref_low: str | None
    ref_high: str | None
    ref_text: str | None
    decimals: int
    comment: str | None = None
    previous_num: str | None = None


@dataclass
class Anomaly:
    anomaly_id: str
    type: str
    row_key: str
    rationale: str
    original: dict                 # ContentRow fields before injection (plausible counterfactual)
    related_keys: tuple[str, ...] = ()


@dataclass
class Content:
    content_id: str
    seed: int
    kind: str                      # coherent | anomalous
    unit_system: str
    lab_name: str
    lab_address: tuple[str, ...]
    patient_name: str
    patient_sex: str
    patient_dob: str
    patient_age: int
    patient_mrn: str
    physician: str
    accession: str
    collection_dt: str
    report_dt: str
    previous_date: str | None
    rows: list[ContentRow] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    anomalies: list[Anomaly] = field(default_factory=list)

    def row(self, key: str) -> ContentRow | None:
        return next((r for r in self.rows if r.key == key), None)


# --------------------------------------------------------------------------- numeric helpers
def q(x: float, decimals: int) -> Decimal:
    return Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP)


def fmt(x: float | Decimal | None, decimals: int) -> str | None:
    return None if x is None else f"{q(float(x), decimals):.{decimals}f}"


def flag_for(v: Decimal, spec: NumSpec, critical: bool = False) -> str | None:
    lo = None if spec.ref_low is None else q(spec.ref_low, spec.decimals)
    hi = None if spec.ref_high is None else q(spec.ref_high, spec.decimals)
    if hi is not None and v > hi:
        return "HH" if critical else "H"
    if lo is not None and v < lo:
        return "LL" if critical else "L"
    return None


def _draw(rng: random.Random, a: Analyte, spec: NumSpec) -> tuple[Decimal, str | None]:
    """Primary value: in range with prob 1-ABNORMAL_RATE, else outside (rarely critical)."""
    lo, hi, dec = spec.ref_low, spec.ref_high, spec.decimals
    if lo is not None and hi is not None:
        width = hi - lo
    else:
        width = hi * 0.5 if hi is not None else lo * 0.5
    abnormal = rng.random() < ABNORMAL_RATE
    critical = abnormal and rng.random() < 0.1
    for _ in range(200):
        if not abnormal:
            if lo is not None and hi is not None:
                x = rng.uniform(lo + 0.06 * width, hi - 0.06 * width)
            elif hi is not None:
                x = rng.uniform(0.45 * hi, 0.95 * hi)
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
                x = hi + width * rng.uniform(*((1.2, 2.0) if critical else (0.08, 0.9)))
            else:
                x = max(lo - width * rng.uniform(*((0.55, 0.75) if critical else (0.06, 0.45))),
                        lo * rng.uniform(0.25, 0.5))
        v = q(x, dec)
        if v <= 0:
            continue
        flag = flag_for(v, spec, critical)
        if (flag is None) == (not abnormal):
            return v, flag
    raise RuntimeError(f"could not draw {a.key}")


def _num_row(a: Analyte, system: str, v: Decimal, flag: str | None,
             comparator: str | None = None) -> ContentRow:
    spec = a.spec(system)
    assert spec is not None
    return ContentRow(key=a.key, panel=a.panel, kind="numeric", unit_key=spec.unit_key,
                      value_num=str(v), comparator=comparator, qual_value=None, flag_code=flag,
                      ref_low=fmt(spec.ref_low, spec.decimals), ref_high=fmt(spec.ref_high, spec.decimals),
                      ref_text=None, decimals=spec.decimals)


def _derived(a: Analyte, system: str, x: float, cap: float | None = None) -> ContentRow:
    spec = a.spec(system)
    assert spec is not None
    v = q(x, spec.decimals)
    if cap is not None and v > q(cap, spec.decimals):
        return _num_row(a, system, q(cap, spec.decimals), None, ">")
    return _num_row(a, system, v, flag_for(v, spec))


def _qual_row(a: Analyte, value: str, abnormal: bool) -> ContentRow:
    return ContentRow(key=a.key, panel=a.panel, kind=a.kind, unit_key=None, value_num=None,
                      comparator=None, qual_value=value,
                      flag_code="A" if (abnormal and a.kind == "qualitative") else None,
                      ref_low=None, ref_high=None, ref_text=a.qual_reference, decimals=0)


# --------------------------------------------------------------------------- panel builders
def _primary(rng: random.Random, key: str, system: str) -> ContentRow:
    """Independent draw; values outside the QA plausibility envelope are redrawn."""
    a = BY_KEY[key]
    env = PLAUSIBLE.get(key, (None, None))[1 if system == "si" else 0]
    for _ in range(100):
        v, flag = _draw(rng, a, a.spec(system))
        if env is None or env[0] <= float(v) <= env[1]:
            return _num_row(a, system, v, flag)
    raise RuntimeError(f"no plausible draw for {key}")


def _cbc(rng, system) -> list[ContentRow]:
    hgb = _primary(rng, "HGB", system)
    mcv = _primary(rng, "MCV", system)
    hgb_gdl = fx.hgb_gdl(float(hgb.value_num), system)
    mchc = rng.uniform(32.0, 36.0)                          # hidden, not printed
    hct = _derived(BY_KEY["HCT"], system, fx.hct_from_hgb_mchc(hgb_gdl, mchc))
    rbc = _derived(BY_KEY["RBC"], system, fx.rbc_from_hct_mcv(float(hct.value_num), float(mcv.value_num)))
    mch = _derived(BY_KEY["MCH"], system, fx.mch_from_hgb_rbc(hgb_gdl, float(rbc.value_num)))
    return [_primary(rng, "WBC", system), rbc, hgb, hct, mcv, mch, _primary(rng, "PLT", system)]


def _diff(rng, system, wbc: ContentRow) -> list[ContentRow]:
    means = {"NEUT": 0.60, "LYMPH": 0.30, "MONO": 0.065, "EOS": 0.03, "BASO": 0.005}
    if rng.random() < 0.25:
        means[rng.choice(("NEUT", "LYMPH", "EOS"))] *= rng.uniform(1.4, 2.2)
    raw = {k: m * rng.uniform(0.7, 1.3) for k, m in means.items()}
    total = sum(raw.values())
    pct = fx.percentages_summing_to_100({k: v / total * 100 for k, v in raw.items()}, 1)
    rows = [_num_row(BY_KEY[f"{k}_PCT"], system, Decimal(p), None) for k, p in pct.items()]
    w = float(wbc.value_num)
    rows += [_derived(BY_KEY[f"{k}_ABS"], system, fx.absolute_count(w, float(p))) for k, p in pct.items()]
    return rows


def _glucose(rng, system, glycemic) -> ContentRow:
    lo, hi = {"normal": (4.0, 6.2), "prediabetes": (5.6, 7.6), "diabetes": (7.0, 16.0)}[glycemic]
    mmol = rng.uniform(lo, hi)
    a = BY_KEY["GLU"]
    spec = a.spec(system)
    v = q(mmol if system == "si" else mmol * fx.GLUCOSE_MGDL_PER_MMOL, spec.decimals)
    return _num_row(a, system, v, flag_for(v, spec))


def _chem(rng, system, age: int, sex: str, glycemic: str) -> list[ContentRow]:
    na, k, cl, hco3 = (_primary(rng, x, system) for x in ("NA", "K", "CL", "HCO3"))
    agap = _derived(BY_KEY["AGAP"], system,
                    fx.anion_gap_4(*(float(r.value_num) for r in (na, k, cl, hco3))))
    glu = _glucose(rng, system, glycemic)
    crea = _primary(rng, "CREA", system)
    egfr = _derived(BY_KEY["EGFR"], system,
                    fx.ckd_epi_2021(fx.creatinine_mgdl(float(crea.value_num), system), age, sex), cap=90)
    return [na, k, cl, hco3, agap, glu, _primary(rng, "UREA", system), crea, egfr,
            _primary(rng, "CA", system), _primary(rng, "PHOS", system)]


def _liver(rng, system) -> list[ContentRow]:
    for _ in range(100):
        tp, alb = _primary(rng, "TP", system), _primary(rng, "ALB", system)
        if float(tp.value_num) > float(alb.value_num) * 1.25:
            break
    glob = _derived(BY_KEY["GLOB"], system, float(tp.value_num) - float(alb.value_num))
    return [tp, alb, glob] + [_primary(rng, x, system) for x in ("TBIL", "ALP", "GGT", "ALT", "AST", "LDH")]


def _lipid(rng, system) -> list[ContentRow]:
    for _ in range(200):
        chol, trig, hdl = (_primary(rng, x, system) for x in ("CHOL", "TRIG", "HDL"))
        tg_mmol = float(trig.value_num) / (1 if system == "si" else fx.TG_MGDL_PER_MMOL)
        ldl = fx.friedewald(float(chol.value_num), float(hdl.value_num), float(trig.value_num), system)
        if tg_mmol < 4.5 and ldl > (0.5 if system == "si" else 20):
            return [chol, trig, hdl, _derived(BY_KEY["LDL"], system, ldl)]
    raise RuntimeError("could not draw a valid lipid profile")


def _diab(rng, system, glycemic) -> list[ContentRow]:
    pct = rng.uniform(*{"normal": (4.6, 5.6), "prediabetes": (5.7, 6.4), "diabetes": (6.5, 10.5)}[glycemic])
    a = BY_KEY["HBA1C"]
    spec = a.spec(system)
    v = q(pct if system == "conventional" else fx.ngsp_to_ifcc(pct), spec.decimals)
    a1c = _num_row(a, system, v, flag_for(v, spec))
    pct_printed = float(v) if system == "conventional" else fx.ifcc_to_ngsp(float(v))
    return [a1c, _derived(BY_KEY["EAG"], system, fx.adag_eag(pct_printed, system))]


def _urinalysis(rng, system, serum_glu_mmol: float | None) -> list[ContentRow]:
    blood = rng.choices(("Negative", "Trace", "1+", "2+"), (0.8, 0.08, 0.07, 0.05))[0]
    leu = rng.choices(("Negative", "Trace", "1+", "2+"), (0.78, 0.08, 0.08, 0.06))[0]
    nitrite = "Positive" if leu in ("1+", "2+") and rng.random() < 0.5 else "Negative"
    glu = fx.urine_glucose_from_serum(serum_glu_mmol)
    prot = rng.choices(("Negative", "Trace", "1+"), (0.85, 0.1, 0.05))[0]
    ket = rng.choices(("Negative", "Trace", "1+"), (0.9, 0.07, 0.03))[0]
    cloudy = leu in ("1+", "2+") or nitrite == "Positive"
    rows = [
        _qual_row(BY_KEY["U_COLOR"], rng.choice(("Yellow", "Straw", "Dark Yellow")), False),
        _qual_row(BY_KEY["U_APPEAR"], "Cloudy" if cloudy else "Clear", False),
        _num_row(BY_KEY["U_SG"], system, q(rng.uniform(1.005, 1.030), 3), None),
        _num_row(BY_KEY["U_PH"], system, q(rng.choice((5.0, 5.5, 6.0, 6.5, 7.0, 7.5)), 1), None),
    ]
    for key, val in (("U_PROT", prot), ("U_GLU", glu), ("U_KET", ket), ("U_BLD", blood),
                     ("U_NIT", nitrite), ("U_LEU", leu)):
        rows.append(_qual_row(BY_KEY[key], val, val != "Negative"))
    rows.append(_num_row(BY_KEY["U_WBC"], system, Decimal(rng.randint(*fx.URINE_WBC_HPF[leu])), None))
    rows.append(_num_row(BY_KEY["U_RBC"], system, Decimal(rng.randint(*fx.URINE_RBC_HPF[blood])), None))
    return rows


def _choose_panels(rng: random.Random, idx: int, kind: str = "coherent") -> list[str]:
    panels = [p for p, w in PANEL_WEIGHTS if rng.random() < w]
    if kind == "anomalous":         # enough rows and formulas to host several anomaly types
        panels = list(dict.fromkeys(["CBC", "DIFF", "CHEM", "LIVER", *panels]))
    if "CBC" in panels and rng.random() < 0.6:
        panels.append("DIFF")
    for p in ("CBC", "CHEM"):
        if len(panels) < 2 and p not in panels:
            panels.append(p)
    if idx % 3 == 0:        # urinalysis (names collide with serum/CBC analytes) in 1/3 of reports
        panels.append("UA")
    return [p for p in PANEL_ORDER if p in panels]


def generate_content(content_id: str, idx: int, seed: int, kind: str = "coherent") -> Content:
    rng = random.Random(seed)
    system = "si" if idx % 2 == 0 else "conventional"
    lab_name, lab_address = LABS[rng.randrange(len(LABS))]
    sex = rng.choice(("F", "M"))
    collected = dt.datetime(2025, 1, 6, 6, 0) + dt.timedelta(days=rng.randrange(0, 600),
                                                           minutes=rng.randrange(0, 6 * 60))
    dob = collected.date() - dt.timedelta(days=rng.randrange(18 * 365 + 5, 85 * 365))
    age = fx.age_years(dob, collected.date())
    reported = collected + dt.timedelta(hours=rng.randrange(3, 60))
    previous = (collected.date() - dt.timedelta(days=rng.randrange(60, 400))) if rng.random() < 0.7 else None
    glycemic = rng.choices(("normal", "prediabetes", "diabetes"), (0.6, 0.2, 0.2))[0]

    panels = _choose_panels(rng, idx, kind)
    rows: list[ContentRow] = []
    for p in panels:
        if p == "CBC":
            rows += _cbc(rng, system)
        elif p == "DIFF":
            rows += _diff(rng, system, next(r for r in rows if r.key == "WBC"))
        elif p == "CHEM":
            rows += _chem(rng, system, age, sex, glycemic)
        elif p == "LIVER":
            rows += _liver(rng, system)
        elif p == "LIPID":
            rows += _lipid(rng, system)
        elif p == "DIAB":
            rows += _diab(rng, system, glycemic)
        elif p == "IRON":
            rows.append(_primary(rng, "FE", system))
        elif p == "UA":
            glu = next((r for r in rows if r.key == "GLU"), None)
            serum = None if glu is None else fx.glucose_mmol(float(glu.value_num), system)
            rows += _urinalysis(rng, system, serum)
    while len(rows) > MAX_ROWS:          # drop optional panels from the end, never CBC/CHEM/UA
        drop = next(p for p in reversed(panels) if p not in ("CBC", "CHEM", "UA"))
        panels.remove(drop)
        rows = [r for r in rows if r.panel != drop]

    for r in rows:
        primary_numeric = r.kind == "numeric" and BY_KEY[r.key].derived is None and r.comparator is None
        if primary_numeric and previous is not None and r.panel not in ("UA", "DIFF") and rng.random() < 0.5:
            for _ in range(20):
                pv = q(float(r.value_num) * rng.uniform(0.82, 1.18), r.decimals)
                if pv != Decimal(r.value_num) and pv > 0:
                    r.previous_num = str(pv)
                    break
        opts = ROW_COMMENTS.get(r.key)
        if opts and rng.random() < 0.5 and (r.key != "K" or r.flag_code in ("H", "HH")):
            r.comment = rng.choice(opts)

    notes = rng.sample(list(DOC_NOTES[:4]), rng.randint(0, 2))
    if any(r.key == "EGFR" for r in rows):
        notes.append(DOC_NOTES[5])
    if any(r.key == "LDL" for r in rows):
        notes.append(DOC_NOTES[6])
    c = Content(
        content_id=content_id, seed=seed, kind=kind, unit_system=system, lab_name=lab_name,
        lab_address=lab_address,
        patient_name=f"{rng.choice(LAST_NAMES).upper()}, {rng.choice(FIRST_NAMES)}",
        patient_sex=sex, patient_dob=dob.isoformat(), patient_age=age,
        patient_mrn=f"SYN{rng.randrange(10**6, 10**7)}",
        physician=f"Dr. {rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}",
        accession=f"{rng.choice('ABCDEFGHJKLMNPQRSTUVWXYZ')}{rng.randrange(10**7, 10**8)}",
        collection_dt=collected.isoformat(timespec="minutes"),
        report_dt=reported.isoformat(timespec="minutes"),
        previous_date=previous.isoformat() if previous else None, rows=rows, notes=notes)
    if kind == "anomalous":
        inject_anomalies(c, rng)
    if any(r.flag_code in ("HH", "LL") for r in c.rows):
        c.notes.append(DOC_NOTES[4])
    return c


# --------------------------------------------------------------------------- anomaly injection
ANOMALY_TYPES = ("decimal_misplacement", "unit_value_mismatch", "flag_contradiction",
                 "arithmetic_inconsistency", "derived_inconsistency", "implausible_value")


# Formula inputs related to each derived/checked analyte (both directions are blocked).
RELATED = {"NEUT_PCT": ("LYMPH_PCT", "MONO_PCT", "EOS_PCT", "BASO_PCT", "NEUT_ABS", "WBC"),
           "GLOB": ("TP", "ALB"), "AGAP": ("NA", "K", "CL", "HCO3"), "LDL": ("CHOL", "HDL", "TRIG"),
           "MCH": ("HGB", "RBC"), "EGFR": ("CREA",), "ALB": ("TP", "GLOB")}
for _k, _deps in list(RELATED.items()):
    for _d in _deps:
        RELATED.setdefault(_d, ())
        RELATED[_d] = tuple(sorted(set(RELATED[_d]) | {_k}))


def _set_value(c: Content, r: ContentRow, v: Decimal, keep_flag: bool = False) -> None:
    r.value_num, r.comparator, r.previous_num = str(v), None, None
    if not keep_flag:
        r.flag_code = flag_for(v, BY_KEY[r.key].spec(c.unit_system))


def _candidates(c: Content) -> dict[str, list[str]]:
    keys = {r.key for r in c.rows}
    flaggable = [r.key for r in c.rows if r.kind == "numeric" and (r.ref_low or r.ref_high)
                 and BY_KEY[r.key].derived is None]
    return {
        "decimal_misplacement": [k for k in ("K", "NA", "HGB", "CA", "ALB") if k in keys],
        "unit_value_mismatch": [k for k in ("GLU", "CREA", "HGB") if k in keys],
        "flag_contradiction": flaggable,
        "arithmetic_inconsistency": [k for k in ("NEUT_PCT", "GLOB", "AGAP", "LDL", "MCH") if k in keys],
        # anchored on creatinine; only when eGFR is printed as ">90" so that eGFR itself is untouched
        "derived_inconsistency": ["CREA"] if ({"EGFR", "CREA"} <= keys and c.row("EGFR").comparator == ">") else [],
        "implausible_value": [k for k in ("K", "HCT", "U_PH") if k in keys]
        + (["ALB"] if {"ALB", "TP"} <= keys else []),
    }


def inject_anomalies(c: Content, rng: random.Random, n: int = 5) -> None:
    """Write up to n labelled implausibilities into the document: distinct rows, types round-robin."""
    pools = {t: rng.sample(v, len(v)) for t, v in _candidates(c).items()}
    order = list(ANOMALY_TYPES)
    rng.shuffle(order)
    used: set[str] = set()
    while len(c.anomalies) < n and any(pools[t] for t in order):
        for typ in order:
            if len(c.anomalies) >= n:
                break
            while pools[typ] and pools[typ][0] in used:
                pools[typ].pop(0)
            if not pools[typ]:
                continue
            key = pools[typ].pop(0)
            # Anomalies never share rows (incl. formula inputs): two anomalies could cancel out.
            if ({key} | set(RELATED.get(key, ()))) & used:
                continue
            if _inject_one(c, typ, key):
                an = c.anomalies[-1]
                used |= {key, *an.related_keys}
    if len(c.anomalies) < 3:
        raise RuntimeError(f"{c.content_id}: too few anomaly candidates")


def _inject_one(c: Content, typ: str, key: str) -> bool:
    r = c.row(key)
    original = asdict(r)
    v = Decimal(r.value_num)
    related: tuple[str, ...] = ()
    if typ == "decimal_misplacement":
        _set_value(c, r, q(float(v) / 10 if v >= 50 else float(v) * 10, r.decimals))
        why = "value differs from a plausible one by a factor of 10 (misplaced decimal point)"
    elif typ == "unit_value_mismatch":
        other = BY_KEY[key].spec("conventional" if c.unit_system == "si" else "si")
        if other.unit_key == r.unit_key:
            return False
        r.unit_key = other.unit_key
        why = "value magnitude and reference interval correspond to a different unit than the printed one"
    elif typ == "flag_contradiction":
        if r.flag_code:
            r.flag_code = None
            why = "value outside the printed reference interval but not flagged"
        else:
            r.flag_code = "H"
            why = "value inside the printed reference interval but flagged high"
    elif typ == "arithmetic_inconsistency":
        si = c.unit_system == "si"
        delta = {"NEUT_PCT": 12.0, "GLOB": 15 if si else 1.5, "AGAP": 9, "LDL": 1.6 if si else 60,
                 "MCH": 6.0}[key]
        _set_value(c, r, q(float(v) + delta, r.decimals))
        related = {"NEUT_PCT": ("LYMPH_PCT", "MONO_PCT", "EOS_PCT", "BASO_PCT"), "GLOB": ("TP", "ALB"),
                   "AGAP": ("NA", "K", "CL", "HCO3"), "LDL": ("CHOL", "HDL", "TRIG"),
                   "MCH": ("HGB", "RBC")}[key]
        why = {"NEUT_PCT": "differential percentages no longer sum to 100%",
               "GLOB": "globulin does not equal total protein minus albumin",
               "AGAP": "anion gap does not equal (Na + K) - (Cl + HCO3)",
               "LDL": "calculated LDL does not match the Friedewald equation",
               "MCH": "MCH does not equal hemoglobin / RBC"}[key]
    elif typ == "derived_inconsistency":
        _set_value(c, r, q(3.4 if c.unit_system == "conventional" else 300, r.decimals))
        related = ("EGFR",)
        why = "markedly elevated creatinine is incompatible with the printed eGFR >90"
    else:  # implausible_value
        nv = {"K": 12.8, "HCT": 95.0, "U_PH": 11.5}.get(key)
        if key == "ALB":
            nv = float(c.row("TP").value_num) * 1.4
            related = ("TP",)
        _set_value(c, r, q(nv, r.decimals))
        why = {"K": "potassium value incompatible with life", "HCT": "hematocrit above physical limits",
               "U_PH": "urine pH outside the physiologically possible range",
               "ALB": "albumin exceeds total protein"}[key]
    c.anomalies.append(Anomaly(f"{c.content_id}-a{len(c.anomalies) + 1}", typ, key, why, original, related))
    return True


# --------------------------------------------------------------------------- formatting (per layout)
def _date(iso: str, layout_id: str) -> str:
    st = LAYOUTS[layout_id]
    s = dt.date.fromisoformat(iso[:10]).strftime(st.date_fmt)
    return s.upper() if st.upper_dates else s


def _value_string(r: dict) -> str:
    if r["kind"] != "numeric":
        return r["qual_value"]
    return f"{r['comparator'] or ''}{r['value_num']}"


def _range_string(r: dict, layout_id: str) -> str | None:
    st = LAYOUTS[layout_id]
    if r["ref_text"] is not None:
        return st.range_qual.format(ref=r["ref_text"])
    if r["ref_low"] is not None and r["ref_high"] is not None:
        return st.range_two.format(lo=r["ref_low"], hi=r["ref_high"])
    if r["ref_high"] is not None:
        return st.range_upper.format(hi=r["ref_high"])
    if r["ref_low"] is not None:
        return st.range_lower.format(lo=r["ref_low"])
    return None


def _printed(r: dict, layout_id: str) -> dict:
    st = LAYOUTS[layout_id]
    return {"value": _value_string(r), "unit": unit_display(r["unit_key"], st.unit_style),
            "reference_range": _range_string(r, layout_id),
            "flag": st.flags[r["flag_code"]] if r["flag_code"] else None}


def format_ground_truth(c: Content, layout_id: str, split: str, dataset_version: str) -> dict:
    st = LAYOUTS[layout_id]
    results, row_ids = [], {}
    for i, r in enumerate(c.rows, start=1):
        a = BY_KEY[r.key]
        name = a.name(c.unit_system)
        row_ids[r.key] = f"r{i:02d}"
        has_range = bool(r.ref_low or r.ref_high or r.ref_text)
        results.append({
            "row_id": f"r{i:02d}",
            "panel": PANELS[r.panel].upper() if st.upper_names else PANELS[r.panel],
            "analyte": name.upper() if st.upper_names else name,
            **_printed(asdict(r), layout_id),
            "comment": r.comment,
            "catalog_key": r.key, "value_kind": r.kind, "value_num": r.value_num,
            "comparator": r.comparator, "unit_key": r.unit_key, "ref_low": r.ref_low,
            "ref_high": r.ref_high, "ref_text": r.ref_text, "flag_code": r.flag_code,
            "derived": a.derived, "range_source": RANGE_SOURCES[a.source if has_range else None],
            "previous_value": r.previous_num if st.shows_previous else None,
        })
    anomalies = []
    for an in c.anomalies:
        now, before = _printed(asdict(c.row(an.row_key)), layout_id), _printed(an.original, layout_id)
        anomalies.append({
            "anomaly_id": an.anomaly_id, "type": an.type, "row_id": row_ids[an.row_key],
            "catalog_key": an.row_key,
            "related_row_ids": [row_ids[k] for k in an.related_keys if k in row_ids],
            "fields": {f: {"printed": now[f], "counterfactual": before[f]} for f in now if now[f] != before[f]},
            "rationale": an.rationale})
    shows_prev = st.shows_previous and c.previous_date is not None
    return {
        "schema_version": GT_SCHEMA_VERSION, "dataset": "labsynth", "dataset_version": dataset_version,
        "doc_id": f"{c.content_id}-{layout_id}", "content_id": c.content_id, "content_kind": c.kind,
        "layout_id": layout_id, "layout_name": st.name, "split": split, "language": "en",
        "unit_system": c.unit_system, "content_seed": c.seed,
        "document": {
            "lab_name": c.lab_name, "lab_address": list(c.lab_address),
            "collection_date": _date(c.collection_dt, layout_id), "collection_date_iso": c.collection_dt[:10],
            "collection_time": c.collection_dt[11:16],
            "report_date": _date(c.report_dt, layout_id), "report_date_iso": c.report_dt[:10],
            "report_time": c.report_dt[11:16], "accession": c.accession, "physician": c.physician,
            "previous_date": _date(c.previous_date, layout_id) if shows_prev else None,
        },
        "patient": {"name": c.patient_name.upper() if st.upper_names else c.patient_name,
                    "sex": c.patient_sex, "date_of_birth": _date(c.patient_dob, layout_id),
                    "mrn": c.patient_mrn, "synthetic": True},
        "results": results, "notes": list(c.notes), "anomalies": anomalies,
    }


def content_to_dict(c: Content) -> dict:
    return asdict(c)
