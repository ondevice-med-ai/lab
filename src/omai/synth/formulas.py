"""Standard formulas used to derive analytes from printed primary values.

Citations (formulas are facts; references given for verification):
* Red-cell indices (Wintrobe): MCV[fL] = Hct[%] x 10 / RBC[10^12/L]; MCH[pg] = Hb[g/dL] x 10 / RBC;
  MCHC[g/dL] = Hb[g/dL] / Hct[%] x 100. Wintrobe MM, Am J Med Sci 1929;177:513-523.
* Absolute differential count = WBC x percentage / 100 (definition).
* Anion gap 4 (LOINC 1863-0) = (Na + K) - (Cl + HCO3); verified on the HL7 FHIR R4 GHP example
  (140 + 4.2 - 105 - 26 = 13.2, printed 13).
* Globulin = total protein - albumin (LOINC 10834-0 "by calculation").
* Friedewald LDL: TC - HDL - TG/5 [mg/dL], TG/2.2 [mmol/L]; valid for TG < 4.5 mmol/L (400 mg/dL).
  Friedewald WT et al., Clin Chem 1972;18:499-502.
* eGFR CKD-EPI 2021 (race-free): 142 x min(Scr/k,1)^a x max(Scr/k,1)^-1.200 x 0.9938^age x 1.012[F],
  k = 0.7 F / 0.9 M, a = -0.241 F / -0.302 M, Scr in mg/dL. Inker LA et al., NEJM 2021;385:1737-1749.
* HbA1c NGSP <-> IFCC master equation: IFCC[mmol/mol] = (NGSP[%] - 2.15) x 10.929.
  Hoelzel W et al., Clin Chem 2004;50:166-174.
* eAG (ADAG): eAG[mg/dL] = 28.7 x A1c[%] - 46.7; eAG[mmol/L] = 1.59 x A1c[%] - 2.59.
  Nathan DM et al., Diabetes Care 2008;31:1473-1478.
* Unit factors: glucose 18.016 mg/dL per mmol/L (M = 180.16 g/mol); creatinine 88.42 umol/L per mg/dL;
  triglycerides 88.57 mg/dL per mmol/L.

Heuristic consistency rules (NOT sourced, documented as simplifications): renal glucose threshold
~10 mmol/L for dipstick glycosuria grades; urine microscopy counts consistent with dipstick grades.
"""

from __future__ import annotations

import datetime as dt
import math

GLUCOSE_MGDL_PER_MMOL = 18.016
CREATININE_UMOL_PER_MGDL = 88.42
TG_MGDL_PER_MMOL = 88.57

URINE_RBC_HPF = {"Negative": (0, 2), "Trace": (3, 5), "1+": (6, 15), "2+": (16, 40)}
URINE_WBC_HPF = {"Negative": (0, 4), "Trace": (5, 10), "1+": (11, 25), "2+": (26, 60)}


def age_years(dob: dt.date, on: dt.date) -> int:
    return on.year - dob.year - ((on.month, on.day) < (dob.month, dob.day))


def hgb_gdl(v: float, system: str) -> float:
    return v if system == "conventional" else v / 10.0


def hct_from_hgb_mchc(hgb_g_dl: float, mchc_g_dl: float) -> float:
    return hgb_g_dl / mchc_g_dl * 100.0


def rbc_from_hct_mcv(hct_pct: float, mcv_fl: float) -> float:
    return hct_pct * 10.0 / mcv_fl


def mch_from_hgb_rbc(hgb_g_dl: float, rbc: float) -> float:
    return hgb_g_dl * 10.0 / rbc


def percentages_summing_to_100(shares: dict[str, float], decimals: int) -> dict[str, str]:
    """Round to `decimals` with the largest-remainder method so printed values sum to exactly 100."""
    unit = 10 ** decimals
    scaled = {k: v * unit for k, v in shares.items()}
    floors = {k: math.floor(v) for k, v in scaled.items()}
    missing = 100 * unit - sum(floors.values())
    for k in sorted(scaled, key=lambda k: scaled[k] - floors[k], reverse=True)[:missing]:
        floors[k] += 1
    return {k: f"{v / unit:.{decimals}f}" for k, v in floors.items()}


def absolute_count(wbc: float, pct: float) -> float:
    return wbc * pct / 100.0


def anion_gap_4(na: float, k: float, cl: float, hco3: float) -> float:
    return na + k - cl - hco3


def creatinine_mgdl(v: float, system: str) -> float:
    return v if system == "conventional" else v / CREATININE_UMOL_PER_MGDL


def ckd_epi_2021(scr_mgdl: float, age: int, sex: str) -> float:
    k, a = (0.7, -0.241) if sex == "F" else (0.9, -0.302)
    r = scr_mgdl / k
    return 142 * min(r, 1) ** a * max(r, 1) ** -1.200 * 0.9938 ** age * (1.012 if sex == "F" else 1.0)


def friedewald(tc: float, hdl: float, tg: float, system: str) -> float:
    return tc - hdl - tg / (2.2 if system == "si" else 5.0)


def ngsp_to_ifcc(pct: float) -> float:
    return (pct - 2.15) * 10.929


def ifcc_to_ngsp(mmol_mol: float) -> float:
    return mmol_mol / 10.929 + 2.15


def adag_eag(a1c_pct: float, system: str) -> float:
    return 28.7 * a1c_pct - 46.7 if system == "conventional" else 1.59 * a1c_pct - 2.59


def glucose_mmol(v: float, system: str) -> float:
    return v if system == "si" else v / GLUCOSE_MGDL_PER_MMOL


def urine_glucose_from_serum(serum_mmol: float | None) -> str:
    if serum_mmol is None or serum_mmol < 10.0:
        return "Negative"
    if serum_mmol < 14.0:
        return "Trace"
    return "1+" if serum_mmol < 17.0 else "2+"
