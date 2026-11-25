"""Rule-based coherence checks on generated content (dataset QA gate).

``check(content)`` returns violations as (rule, row keys involved, detail). The build requires:
* coherent contents: zero violations;
* anomalous contents: every violation involves an injected anomaly row (or its related rows),
  and the result is recorded (``detectable_by_rules`` per anomaly) - useful to know which anomalies
  a deterministic validator could catch, independently of any model.

Plausibility envelopes are QA heuristics only (not dataset content, not clinical limits).
"""

from __future__ import annotations

from decimal import Decimal

from . import formulas as fx
from .catalog import BY_KEY

PLAUSIBLE = {  # (conventional, si) envelopes for decimal / implausible-value detection
    "K": ((1.5, 9.0), (1.5, 9.0)),
    "NA": ((100, 180), (100, 180)),
    "HCT": ((10, 75), (10, 75)),
    "U_PH": ((4.5, 9.0), (4.5, 9.0)),
    "HGB": ((3, 22), (30, 220)),
    "CA": ((4, 18), (1.0, 4.5)),
    "ALB": ((1, 7), (10, 70)),
}


def _v(c, key) -> float | None:
    r = c.row(key)
    return float(r.value_num) if r is not None and r.value_num is not None else None


def check(c) -> list[tuple[str, tuple[str, ...], str]]:
    out: list[tuple[str, tuple[str, ...], str]] = []
    si = c.unit_system == "si"
    sys_idx = 1 if si else 0

    def bad(rule, keys, detail):
        out.append((rule, tuple(keys), detail))

    for r in c.rows:
        a = BY_KEY[r.key]
        spec = a.spec(c.unit_system)
        if r.kind == "numeric":
            if spec is not None and r.unit_key != spec.unit_key:
                bad("unit_matches_system", [r.key], f"{r.unit_key} != {spec.unit_key}")
            if r.comparator is None and (r.ref_low or r.ref_high):
                v = Decimal(r.value_num)
                exp = None
                if r.ref_high is not None and v > Decimal(r.ref_high):
                    exp = "H"
                elif r.ref_low is not None and v < Decimal(r.ref_low):
                    exp = "L"
                got = {"HH": "H", "LL": "L"}.get(r.flag_code, r.flag_code)
                if got != exp:
                    bad("flag_matches_range", [r.key], f"value {v} flag {r.flag_code}")
            env = PLAUSIBLE.get(r.key)
            if env and r.value_num is not None:
                lo, hi = env[sys_idx]
                if not lo <= float(r.value_num) <= hi:
                    bad("plausible_envelope", [r.key], f"{r.value_num} outside {lo}-{hi}")
        elif r.kind == "qualitative" and (r.qual_value != "Negative") != (r.flag_code == "A"):
            bad("flag_matches_qualitative", [r.key], f"{r.qual_value} flag {r.flag_code}")

    hgb, rbc, hct, mcv, mch = (_v(c, k) for k in ("HGB", "RBC", "HCT", "MCV", "MCH"))
    if None not in (hgb, rbc, hct, mcv, mch):
        if abs(fx.rbc_from_hct_mcv(hct, mcv) - rbc) / rbc > 0.015:
            bad("rbc_hct_mcv", ["RBC", "HCT", "MCV"], "RBC != Hct*10/MCV")
        if abs(fx.mch_from_hgb_rbc(fx.hgb_gdl(hgb, c.unit_system), rbc) - mch) / mch > 0.015:
            bad("mch_hgb_rbc", ["MCH", "HGB", "RBC"], "MCH != Hb*10/RBC")
    pct_keys = [k for k in ("NEUT", "LYMPH", "MONO", "EOS", "BASO") if c.row(f"{k}_PCT")]
    if pct_keys:
        s = sum(_v(c, f"{k}_PCT") for k in pct_keys)
        if abs(s - 100.0) > 0.05:
            bad("differential_sum", [f"{k}_PCT" for k in pct_keys], f"sum {s:.1f}")
        wbc = _v(c, "WBC")
        for k in pct_keys:
            absv = _v(c, f"{k}_ABS")
            if wbc is not None and absv is not None and abs(fx.absolute_count(wbc, _v(c, f"{k}_PCT")) - absv) > 0.006:
                bad("absolute_count", [f"{k}_ABS", f"{k}_PCT", "WBC"], f"{k} abs")
    vals = [_v(c, k) for k in ("NA", "K", "CL", "HCO3", "AGAP")]
    if None not in vals and abs(fx.anion_gap_4(*vals[:4]) - vals[4]) > 0.51:
        bad("anion_gap", ["AGAP", "NA", "K", "CL", "HCO3"], "AG mismatch")
    tp, alb, glob = _v(c, "TP"), _v(c, "ALB"), _v(c, "GLOB")
    if None not in (tp, alb, glob) and abs(tp - alb - glob) > (0.51 if si else 0.051):
        bad("globulin", ["GLOB", "TP", "ALB"], "TP-ALB != GLOB")
    if None not in (tp, alb) and alb >= tp:
        bad("albumin_le_total_protein", ["ALB", "TP"], "albumin >= total protein")
    tc, hdl, tg, ldl = (_v(c, k) for k in ("CHOL", "HDL", "TRIG", "LDL"))
    if None not in (tc, hdl, tg, ldl) and abs(fx.friedewald(tc, hdl, tg, c.unit_system) - ldl) > (
        0.051 if si else 0.51
    ):
        bad("friedewald", ["LDL", "CHOL", "HDL", "TRIG"], "LDL mismatch")
    crea, egfr_r = _v(c, "CREA"), c.row("EGFR")
    if crea is not None and egfr_r is not None:
        calc = fx.ckd_epi_2021(fx.creatinine_mgdl(crea, c.unit_system), c.patient_age, c.patient_sex)
        ok = calc > 89.5 if egfr_r.comparator == ">" else abs(calc - float(egfr_r.value_num)) <= 0.51
        if not ok:
            bad("ckd_epi_2021", ["EGFR", "CREA"], f"calc {calc:.1f} vs {egfr_r.comparator or ''}{egfr_r.value_num}")
    a1c, eag = _v(c, "HBA1C"), _v(c, "EAG")
    if None not in (a1c, eag):
        pct = a1c if not si else fx.ifcc_to_ngsp(a1c)
        if abs(fx.adag_eag(pct, c.unit_system) - eag) > (0.051 if si else 0.51):
            bad("adag_eag", ["EAG", "HBA1C"], "eAG mismatch")
    glu, uglu = _v(c, "GLU"), c.row("U_GLU")
    if uglu is not None:
        serum = None if glu is None else fx.glucose_mmol(glu, c.unit_system)
        if uglu.qual_value != fx.urine_glucose_from_serum(serum):
            bad("glycosuria", ["U_GLU", "GLU"], "urine glucose vs serum")
    for dip, micro, table in (("U_BLD", "U_RBC", fx.URINE_RBC_HPF), ("U_LEU", "U_WBC", fx.URINE_WBC_HPF)):
        d, m = c.row(dip), _v(c, micro)
        if d is not None and m is not None:
            lo, hi = table[d.qual_value]
            if not lo <= m <= hi:
                bad("dipstick_microscopy", [dip, micro], f"{d.qual_value} vs {m}")
    return out
