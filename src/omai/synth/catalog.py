"""Analyte catalogue for the labsynth generator.

Reference intervals are *illustrative adult intervals* chosen to look realistic.
They are NOT clinical guidance and must not be used for interpretation.

Each numeric analyte has a conventional-unit (US-style) and an SI spec. A spec is
(unit_key, ref_low, ref_high, decimals, lod):
  * ref_low/ref_high may be None for one-sided intervals ("<200", ">40");
  * both None means "no reference interval printed";
  * lod (limit of detection) produces values like "<0.3" when the draw is below it.
unit_key is a canonical id; printed spellings are chosen per layout (units.py).
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class NumSpec:
    unit_key: str | None
    ref_low: float | None
    ref_high: float | None
    decimals: int
    lod: float | None = None


@dataclass(frozen=True)
class Analyte:
    key: str
    name: str                       # printed name (layouts may upper-case it)
    panel: str                      # panel key, see PANELS
    kind: str = "numeric"           # numeric | qualitative | text
    conv: NumSpec | None = None
    si: NumSpec | None = None
    # qualitative/text analytes: normal values, abnormal values, printed reference
    normal_values: tuple[str, ...] = ()
    abnormal_values: tuple[str, ...] = ()
    qual_reference: str | None = None
    aliases: tuple[str, ...] = field(default_factory=tuple)
    abnormal_rate: float = 0.25

    def spec(self, system: str) -> NumSpec | None:
        return self.conv if system == "conventional" else self.si


PANELS: dict[str, str] = {
    "CBC": "Complete Blood Count",
    "DIFF": "WBC Differential",
    "CMP": "Comprehensive Metabolic Panel",
    "LIPID": "Lipid Panel",
    "THYROID": "Thyroid Function",
    "DIAB": "Diabetes Monitoring",
    "IRON": "Iron Studies",
    "INFLAM": "Inflammation Markers",
    "VIT": "Vitamins",
    "COAG": "Coagulation",
    "UA": "Urinalysis",
}

N = NumSpec  # brevity

ANALYTES: tuple[Analyte, ...] = (
    # --- CBC -------------------------------------------------------------------
    Analyte("WBC", "WBC", "CBC", conv=N("10^3/uL", 4.0, 11.0, 1), si=N("10^9/L", 4.0, 11.0, 1),
            aliases=("White Blood Cell Count", "White Blood Cells", "Leukocytes")),
    Analyte("RBC", "RBC", "CBC", conv=N("10^6/uL", 4.20, 5.90, 2), si=N("10^12/L", 4.20, 5.90, 2),
            aliases=("Red Blood Cell Count", "Red Blood Cells", "Erythrocytes")),
    Analyte("HGB", "Hemoglobin", "CBC", conv=N("g/dL", 12.0, 17.5, 1), si=N("g/L", 120, 175, 0),
            aliases=("Haemoglobin", "Hgb", "HGB", "Hb")),
    Analyte("HCT", "Hematocrit", "CBC", conv=N("%", 36.0, 52.0, 1), si=N("L/L", 0.36, 0.52, 2),
            aliases=("Haematocrit", "Hct", "HCT")),
    Analyte("MCV", "MCV", "CBC", conv=N("fL", 80.0, 100.0, 1), si=N("fL", 80.0, 100.0, 1),
            aliases=("Mean Corpuscular Volume",)),
    Analyte("MCH", "MCH", "CBC", conv=N("pg", 27.0, 33.0, 1), si=N("pg", 27.0, 33.0, 1),
            aliases=("Mean Corpuscular Hemoglobin",)),
    Analyte("MCHC", "MCHC", "CBC", conv=N("g/dL", 32.0, 36.0, 1), si=N("g/L", 320, 360, 0),
            aliases=("Mean Corpuscular Hemoglobin Concentration",)),
    Analyte("RDW", "RDW", "CBC", conv=N("%", 11.5, 14.5, 1), si=N("%", 11.5, 14.5, 1),
            aliases=("Red Cell Distribution Width", "RDW-CV")),
    Analyte("PLT", "Platelets", "CBC", conv=N("10^3/uL", 150, 400, 0), si=N("10^9/L", 150, 400, 0),
            aliases=("Platelet Count", "PLT")),
    Analyte("MPV", "MPV", "CBC", conv=N("fL", 7.5, 11.5, 1), si=N("fL", 7.5, 11.5, 1),
            aliases=("Mean Platelet Volume",)),
    # --- Differential ------------------------------------------------------------
    Analyte("NEUT_PCT", "Neutrophils %", "DIFF", conv=N("%", 40.0, 75.0, 1), si=N("%", 40.0, 75.0, 1),
            aliases=("Neutrophils", "Neut %")),
    Analyte("LYMPH_PCT", "Lymphocytes %", "DIFF", conv=N("%", 20.0, 45.0, 1), si=N("%", 20.0, 45.0, 1),
            aliases=("Lymphocytes", "Lymph %")),
    Analyte("MONO_PCT", "Monocytes %", "DIFF", conv=N("%", 2.0, 10.0, 1), si=N("%", 2.0, 10.0, 1),
            aliases=("Monocytes", "Mono %")),
    Analyte("EOS_PCT", "Eosinophils %", "DIFF", conv=N("%", 0.0, 6.0, 1), si=N("%", 0.0, 6.0, 1),
            aliases=("Eosinophils", "Eos %")),
    Analyte("NEUT_ABS", "Neutrophils, Absolute", "DIFF", conv=N("10^3/uL", 1.80, 7.70, 2),
            si=N("10^9/L", 1.80, 7.70, 2), aliases=("Absolute Neutrophils", "ANC")),
    Analyte("LYMPH_ABS", "Lymphocytes, Absolute", "DIFF", conv=N("10^3/uL", 1.00, 4.80, 2),
            si=N("10^9/L", 1.00, 4.80, 2), aliases=("Absolute Lymphocytes",)),
    # --- Comprehensive metabolic panel -----------------------------------------
    Analyte("GLU", "Glucose", "CMP", conv=N("mg/dL", 70, 99, 0), si=N("mmol/L", 3.9, 5.5, 1),
            aliases=("Glucose, Fasting", "Fasting Glucose", "Blood Glucose"), abnormal_rate=0.35),
    Analyte("BUN", "Urea Nitrogen (BUN)", "CMP", conv=N("mg/dL", 7, 20, 0),
            si=N("mmol/L", 2.5, 7.1, 1), aliases=("BUN", "Urea Nitrogen", "Urea")),
    Analyte("CREA", "Creatinine", "CMP", conv=N("mg/dL", 0.60, 1.20, 2), si=N("umol/L", 53, 106, 0),
            aliases=("Creat", "Serum Creatinine")),
    Analyte("EGFR", "eGFR", "CMP", conv=N("mL/min/1.73m2", 60, None, 0),
            si=N("mL/min/1.73m2", 60, None, 0), aliases=("Estimated GFR", "eGFR (CKD-EPI)")),
    Analyte("NA", "Sodium", "CMP", conv=N("mmol/L", 136, 145, 0), si=N("mmol/L", 136, 145, 0),
            aliases=("Na",)),
    Analyte("K", "Potassium", "CMP", conv=N("mmol/L", 3.5, 5.1, 1), si=N("mmol/L", 3.5, 5.1, 1),
            aliases=("K",)),
    Analyte("CL", "Chloride", "CMP", conv=N("mmol/L", 98, 107, 0), si=N("mmol/L", 98, 107, 0),
            aliases=("Cl",)),
    Analyte("CO2", "Carbon Dioxide, Total", "CMP", conv=N("mmol/L", 22, 29, 0),
            si=N("mmol/L", 22, 29, 0), aliases=("CO2", "Bicarbonate", "Total CO2")),
    Analyte("CA", "Calcium", "CMP", conv=N("mg/dL", 8.6, 10.2, 1), si=N("mmol/L", 2.15, 2.55, 2),
            aliases=("Ca", "Calcium, Total")),
    Analyte("TP", "Protein, Total", "CMP", conv=N("g/dL", 6.0, 8.3, 1), si=N("g/L", 60, 83, 0),
            aliases=("Total Protein",)),
    Analyte("ALB", "Albumin", "CMP", conv=N("g/dL", 3.5, 5.0, 1), si=N("g/L", 35, 50, 0),
            aliases=("Alb",)),
    Analyte("TBIL", "Bilirubin, Total", "CMP", conv=N("mg/dL", 0.2, 1.2, 1),
            si=N("umol/L", 3, 21, 0), aliases=("Total Bilirubin", "T. Bilirubin")),
    Analyte("ALP", "Alkaline Phosphatase", "CMP", conv=N("U/L", 40, 129, 0), si=N("U/L", 40, 129, 0),
            aliases=("ALP", "Alk Phos")),
    Analyte("AST", "AST", "CMP", conv=N("U/L", 10, 40, 0), si=N("U/L", 10, 40, 0),
            aliases=("Aspartate Aminotransferase", "SGOT", "AST (SGOT)")),
    Analyte("ALT", "ALT", "CMP", conv=N("U/L", 7, 56, 0), si=N("U/L", 7, 56, 0),
            aliases=("Alanine Aminotransferase", "SGPT", "ALT (SGPT)")),
    # --- Lipids ------------------------------------------------------------------
    Analyte("CHOL", "Cholesterol, Total", "LIPID", conv=N("mg/dL", None, 200, 0),
            si=N("mmol/L", None, 5.2, 1), aliases=("Total Cholesterol",), abnormal_rate=0.35),
    Analyte("HDL", "HDL Cholesterol", "LIPID", conv=N("mg/dL", 40, None, 0),
            si=N("mmol/L", 1.0, None, 1), aliases=("HDL", "HDL-C")),
    Analyte("LDL", "LDL Cholesterol (calc)", "LIPID", conv=N("mg/dL", None, 100, 0),
            si=N("mmol/L", None, 2.6, 1), aliases=("LDL", "LDL-C", "LDL Cholesterol"),
            abnormal_rate=0.4),
    Analyte("TRIG", "Triglycerides", "LIPID", conv=N("mg/dL", None, 150, 0),
            si=N("mmol/L", None, 1.7, 1), aliases=("TG", "Triglyceride")),
    Analyte("NONHDL", "Non-HDL Cholesterol", "LIPID", conv=N("mg/dL", None, 130, 0),
            si=N("mmol/L", None, 3.4, 1), aliases=("Non HDL Cholesterol", "Non-HDL-C")),
    # --- Thyroid -----------------------------------------------------------------
    Analyte("TSH", "TSH", "THYROID", conv=N("uIU/mL", 0.40, 4.00, 2), si=N("mIU/L", 0.40, 4.00, 2),
            aliases=("Thyroid Stimulating Hormone", "Thyrotropin")),
    Analyte("FT4", "Free T4", "THYROID", conv=N("ng/dL", 0.80, 1.80, 2), si=N("pmol/L", 10.0, 23.0, 1),
            aliases=("FT4", "Thyroxine, Free", "Free Thyroxine")),
    # --- Diabetes ------------------------------------------------------------------
    Analyte("HBA1C", "Hemoglobin A1c", "DIAB", conv=N("%", 4.0, 5.6, 1), si=N("mmol/mol", 20, 38, 0),
            aliases=("HbA1c", "A1c", "Glycated Hemoglobin"), abnormal_rate=0.35),
    # Derived from HbA1c by the generator (ADAG formula); printed WITHOUT a reference
    # interval and without a flag, to test that systems do not invent missing fields.
    Analyte("EAG", "Estimated Average Glucose", "DIAB", kind="derived",
            conv=N("mg/dL", None, None, 0), si=N("mmol/L", None, None, 1), aliases=("eAG",)),
    # --- Iron ----------------------------------------------------------------------
    Analyte("FERR", "Ferritin", "IRON", conv=N("ng/mL", 15, 150, 0), si=N("ug/L", 15, 150, 0),
            aliases=("Serum Ferritin",)),
    Analyte("FE", "Iron", "IRON", conv=N("ug/dL", 60, 170, 0), si=N("umol/L", 10.7, 30.4, 1),
            aliases=("Serum Iron", "Iron, Total")),
    Analyte("TSAT", "Transferrin Saturation", "IRON", conv=N("%", 20, 50, 0), si=N("%", 20, 50, 0),
            aliases=("% Saturation", "Iron Saturation", "TSAT")),
    # --- Inflammation ------------------------------------------------------------
    Analyte("CRP", "C-Reactive Protein", "INFLAM", conv=N("mg/L", None, 5.0, 1, lod=0.3),
            si=N("mg/L", None, 5.0, 1, lod=0.3), aliases=("CRP",), abnormal_rate=0.3),
    Analyte("ESR", "Sedimentation Rate", "INFLAM", conv=N("mm/h", 0, 20, 0), si=N("mm/h", 0, 20, 0),
            aliases=("ESR", "Erythrocyte Sedimentation Rate", "Sed Rate")),
    # --- Vitamins ----------------------------------------------------------------
    Analyte("VITD", "Vitamin D, 25-Hydroxy", "VIT", conv=N("ng/mL", 30, 100, 0),
            si=N("nmol/L", 75, 250, 0), aliases=("25-OH Vitamin D", "Vitamin D"), abnormal_rate=0.4),
    Analyte("B12", "Vitamin B12", "VIT", conv=N("pg/mL", 200, 900, 0), si=N("pmol/L", 148, 664, 0),
            aliases=("Cobalamin", "B12")),
    # --- Coagulation -------------------------------------------------------------
    Analyte("PT", "Prothrombin Time", "COAG", conv=N("s", 11.0, 13.5, 1), si=N("s", 11.0, 13.5, 1),
            aliases=("PT",)),
    Analyte("INR", "INR", "COAG", conv=N(None, 0.9, 1.1, 1), si=N(None, 0.9, 1.1, 1),
            aliases=("International Normalized Ratio",)),
    Analyte("APTT", "aPTT", "COAG", conv=N("s", 25.0, 35.0, 1), si=N("s", 25.0, 35.0, 1),
            aliases=("APTT", "PTT", "Activated Partial Thromboplastin Time")),
    # --- Urinalysis (names deliberately collide with serum/CBC analytes) ---------------
    Analyte("U_COLOR", "Color", "UA", kind="text", normal_values=("Yellow", "Straw"),
            abnormal_values=("Amber", "Red"), qual_reference="Yellow", aliases=("Colour",),
            abnormal_rate=0.1),
    Analyte("U_APPEAR", "Appearance", "UA", kind="text", normal_values=("Clear",),
            abnormal_values=("Cloudy", "Slightly Cloudy"), qual_reference="Clear", abnormal_rate=0.15),
    Analyte("U_SG", "Specific Gravity", "UA", conv=N(None, 1.005, 1.030, 3),
            si=N(None, 1.005, 1.030, 3), aliases=("SG",), abnormal_rate=0.1),
    Analyte("U_PH", "pH", "UA", conv=N(None, 5.0, 8.0, 1), si=N(None, 5.0, 8.0, 1), abnormal_rate=0.1),
    Analyte("U_PROT", "Protein", "UA", kind="qualitative", normal_values=("Negative",),
            abnormal_values=("Trace", "1+", "2+"), qual_reference="Negative",
            aliases=("Urine Protein",)),
    Analyte("U_GLU", "Glucose", "UA", kind="qualitative", normal_values=("Negative",),
            abnormal_values=("Trace", "1+", "3+"), qual_reference="Negative",
            aliases=("Urine Glucose",), abnormal_rate=0.15),
    Analyte("U_KET", "Ketones", "UA", kind="qualitative", normal_values=("Negative",),
            abnormal_values=("Trace", "1+"), qual_reference="Negative", abnormal_rate=0.15),
    Analyte("U_BLD", "Blood", "UA", kind="qualitative", normal_values=("Negative",),
            abnormal_values=("Trace", "1+", "2+"), qual_reference="Negative",
            aliases=("Occult Blood",), abnormal_rate=0.2),
    Analyte("U_NIT", "Nitrite", "UA", kind="qualitative", normal_values=("Negative",),
            abnormal_values=("Positive",), qual_reference="Negative", abnormal_rate=0.15),
    Analyte("U_LEU", "Leukocyte Esterase", "UA", kind="qualitative", normal_values=("Negative",),
            abnormal_values=("Trace", "1+", "2+"), qual_reference="Negative", abnormal_rate=0.2),
    Analyte("U_WBC", "WBC", "UA", conv=N("/HPF", 0, 5, 0), si=N("/HPF", 0, 5, 0),
            aliases=("WBC, Urine", "Leukocytes, Urine"), abnormal_rate=0.2),
    Analyte("U_RBC", "RBC", "UA", conv=N("/HPF", 0, 2, 0), si=N("/HPF", 0, 2, 0),
            aliases=("RBC, Urine", "Erythrocytes, Urine"), abnormal_rate=0.2),
)

BY_KEY: dict[str, Analyte] = {a.key: a for a in ANALYTES}


def panel_analytes(panel: str) -> list[Analyte]:
    return [a for a in ANALYTES if a.panel == panel]


ROW_COMMENTS: dict[str, tuple[str, ...]] = {
    "K": ("Specimen slightly hemolyzed; potassium may be falsely elevated.",),
    "GLU": ("Fasting status not provided.", "Non-fasting specimen."),
    "PLT": ("Platelet clumps seen; count may be underestimated.",),
    "TRIG": ("Non-fasting specimen; interpret with caution.",),
    "CREA": ("Result confirmed by repeat analysis.",),
    "HBA1C": ("Method: HPLC, NGSP certified.",),
    "CRP": ("Result below the limit of quantitation.",),
    "TSH": ("Third-generation assay.",),
    "INR": ("Therapeutic range on warfarin: 2.0-3.0.",),
    "U_BLD": ("Microscopy performed on request.",),
    "VITD": ("Total 25-OH vitamin D (D2 + D3).",),
}

DOC_NOTES: tuple[str, ...] = (
    "Reference intervals are method-specific and apply to adults.",
    "Results should be interpreted in conjunction with clinical findings.",
    "Specimen received at ambient temperature.",
    "This report supersedes any previously issued preliminary report.",
    "Critical values were communicated to the requesting clinician.",
    "eGFR calculated using the CKD-EPI 2021 equation.",
)
