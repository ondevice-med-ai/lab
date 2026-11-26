"""Analyte catalogue for labsynth v0.2.

Every printed reference interval has a declared source (``RANGE_SOURCES``). The FHIR files are
versioned in ``datasets/sources/hl7-fhir-r4`` (members of the R4 ``examples-json.zip``; sha256 below are
of those members) and a test checks every sourced interval against them:

* ``FHIR-GHP``   HL7 FHIR R4 example "diagnosticreport-example-ghp" (General Health Profile),
                 sha256 6c7b7d2e16b14a280b978b71610f0f006aa37378870dbc868c4a38cf4a8f4901. CC0 1.0.
* ``FHIR-LIPID`` HL7 FHIR R4 example "diagnosticreport-example-lipids",
                 sha256 978961180aa062ff68339ce186b04b91b9ffc0a61145a57e00cf0daa74fadf9f. CC0 1.0.
* ``FHIR-GEN``   HL7 FHIR R4 example "diagnosticreport-examples-general" (iron),
                 sha256 9050833463e060428a81fc5d99b37dcb68ad943f530bd99125a120a17c95a45e. CC0 1.0.
* ``ADA-2025``   American Diabetes Association, Standards of Care: HbA1c < 5.7% (< 39 mmol/mol)
                 is below the prediabetes threshold (decision limit, cited as a fact).
* ``KDIGO-2024`` KDIGO CKD guideline: GFR < 60 mL/min/1.73 m2 is a CKD criterion (decision limit).
* ``CONVENTION`` qualitative "Negative" expected result for urine dipstick tests.

The FHIR intervals are SI. Conventional (US) intervals are the same interval converted with
standard factors (listed per row) and rounded to the printed precision - they are a unit
conversion of the sourced interval, not a separate source. Intervals are those of an example
laboratory: plausible and citable, not clinical guidance.

Spec = (unit_key, ref_low, ref_high, decimals). ref_low/ref_high None = one-sided; both None =
no interval printed (as in the FHIR GHP example for differential percentages).
"""

from __future__ import annotations

from dataclasses import dataclass, field

RANGE_SOURCES = {
    "FHIR-GHP": "HL7 FHIR R4 diagnosticreport-example-ghp (CC0 1.0)",
    "FHIR-LIPID": "HL7 FHIR R4 diagnosticreport-example-lipids (CC0 1.0)",
    "FHIR-GEN": "HL7 FHIR R4 diagnosticreport-examples-general (CC0 1.0)",
    "ADA-2025": "American Diabetes Association Standards of Care, HbA1c decision limit",
    "KDIGO-2024": "KDIGO 2024 CKD guideline, GFR decision limit",
    "CONVENTION": "qualitative expected result",
    None: "no reference interval printed",
}


@dataclass(frozen=True)
class NumSpec:
    unit_key: str | None
    ref_low: float | None
    ref_high: float | None
    decimals: int


@dataclass(frozen=True)
class Analyte:
    key: str
    name_conv: str                  # printed name, conventional-unit reports
    panel: str
    kind: str = "numeric"           # numeric | qualitative | text
    conv: NumSpec | None = None
    si: NumSpec | None = None
    source: str | None = None       # key of RANGE_SOURCES
    name_si: str | None = None      # printed name on SI reports when different
    derived: str | None = None      # formula id when computed from other analytes
    qual_reference: str | None = None
    aliases: tuple[str, ...] = field(default_factory=tuple)

    def spec(self, system: str) -> NumSpec | None:
        return self.conv if system == "conventional" else self.si

    def name(self, system: str) -> str:
        return self.name_si if (system == "si" and self.name_si) else self.name_conv


PANELS: dict[str, str] = {
    "CBC": "Complete Blood Count",
    "DIFF": "WBC Differential",
    "CHEM": "Chemistry Panel",
    "LIVER": "Liver Function",
    "LIPID": "Lipid Panel",
    "DIAB": "Diabetes Monitoring",
    "IRON": "Iron Studies",
    "UA": "Urinalysis",
}

N = NumSpec
A = Analyte

ANALYTES: tuple[Analyte, ...] = (
    # --- CBC (FHIR-GHP). Hb g/L -> g/dL /10. MCHC/RDW/MPV are not printed: no open interval source.
    A("WBC", "WBC", "CBC", conv=N("10^3/uL", 4.0, 11.0, 1), si=N("10^9/L", 4.0, 11.0, 1),
      source="FHIR-GHP", name_si="White Cell Count", aliases=("White Blood Cells", "Leukocytes")),
    A("RBC", "RBC", "CBC", conv=N("10^6/uL", 4.20, 6.00, 2), si=N("10^12/L", 4.20, 6.00, 2),
      source="FHIR-GHP", name_si="Red Cell Count", aliases=("Red Blood Cells", "Erythrocytes"),
      derived="rbc_from_hct_mcv"),
    A("HGB", "Hemoglobin", "CBC", conv=N("g/dL", 13.5, 18.0, 1), si=N("g/L", 135, 180, 0),
      source="FHIR-GHP", name_si="Haemoglobin", aliases=("Hgb", "Hb", "HGB")),
    A("HCT", "Hematocrit", "CBC", conv=N("%", 38.0, 52.0, 1), si=N("%", 38.0, 52.0, 1),
      source="FHIR-GHP", name_si="Haematocrit", aliases=("Hct", "HCT"), derived="hct_from_hgb_mchc"),
    A("MCV", "MCV", "CBC", conv=N("fL", 80.0, 98.0, 1), si=N("fL", 80.0, 98.0, 1),
      source="FHIR-GHP", name_si="Mean Cell Volume", aliases=("Mean Corpuscular Volume",)),
    A("MCH", "MCH", "CBC", conv=N("pg", 27.0, 35.0, 1), si=N("pg", 27.0, 35.0, 1),
      source="FHIR-GHP", name_si="Mean Cell Haemoglobin", aliases=("Mean Corpuscular Hemoglobin",),
      derived="mch_from_hgb_rbc"),
    A("PLT", "Platelets", "CBC", conv=N("10^3/uL", 150, 450, 0), si=N("10^9/L", 150, 450, 0),
      source="FHIR-GHP", name_si="Platelet Count", aliases=("Platelet Count", "PLT")),
    # --- Differential: % printed without interval (as in FHIR-GHP); absolute counts with interval.
    A("NEUT_PCT", "Neutrophils %", "DIFF", conv=N("%", None, None, 1), si=N("%", None, None, 1),
      aliases=("Neutrophils",)),
    A("LYMPH_PCT", "Lymphocytes %", "DIFF", conv=N("%", None, None, 1), si=N("%", None, None, 1),
      aliases=("Lymphocytes",)),
    A("MONO_PCT", "Monocytes %", "DIFF", conv=N("%", None, None, 1), si=N("%", None, None, 1),
      aliases=("Monocytes",)),
    A("EOS_PCT", "Eosinophils %", "DIFF", conv=N("%", None, None, 1), si=N("%", None, None, 1),
      aliases=("Eosinophils",)),
    A("BASO_PCT", "Basophils %", "DIFF", conv=N("%", None, None, 1), si=N("%", None, None, 1),
      aliases=("Basophils",)),
    A("NEUT_ABS", "Neutrophils, Absolute", "DIFF", conv=N("10^3/uL", 2.00, 7.50, 2),
      si=N("10^9/L", 2.00, 7.50, 2), source="FHIR-GHP", derived="abs_from_wbc_pct",
      aliases=("Absolute Neutrophils", "ANC")),
    A("LYMPH_ABS", "Lymphocytes, Absolute", "DIFF", conv=N("10^3/uL", 1.10, 4.00, 2),
      si=N("10^9/L", 1.10, 4.00, 2), source="FHIR-GHP", derived="abs_from_wbc_pct",
      aliases=("Absolute Lymphocytes",)),
    A("MONO_ABS", "Monocytes, Absolute", "DIFF", conv=N("10^3/uL", 0.20, 1.00, 2),
      si=N("10^9/L", 0.20, 1.00, 2), source="FHIR-GHP", derived="abs_from_wbc_pct",
      aliases=("Absolute Monocytes",)),
    A("EOS_ABS", "Eosinophils, Absolute", "DIFF", conv=N("10^3/uL", 0.04, 0.40, 2),
      si=N("10^9/L", 0.04, 0.40, 2), source="FHIR-GHP", derived="abs_from_wbc_pct",
      aliases=("Absolute Eosinophils",)),
    A("BASO_ABS", "Basophils, Absolute", "DIFF", conv=N("10^3/uL", None, 0.21, 2),
      si=N("10^9/L", None, 0.21, 2), source="FHIR-GHP", derived="abs_from_wbc_pct",
      aliases=("Absolute Basophils",)),
    # --- Chemistry (FHIR-GHP). Factors: glucose 18.016; urea N 2.801; creatinine 1/88.42;
    #     calcium 4.008; phosphate 3.097.
    A("NA", "Sodium", "CHEM", conv=N("mmol/L", 137, 147, 0), si=N("mmol/L", 137, 147, 0),
      source="FHIR-GHP", aliases=("Na",)),
    A("K", "Potassium", "CHEM", conv=N("mmol/L", 3.5, 5.0, 1), si=N("mmol/L", 3.5, 5.0, 1),
      source="FHIR-GHP", aliases=("K",)),
    A("CL", "Chloride", "CHEM", conv=N("mmol/L", 96, 109, 0), si=N("mmol/L", 96, 109, 0),
      source="FHIR-GHP", aliases=("Cl",)),
    A("HCO3", "Bicarbonate", "CHEM", conv=N("mmol/L", 25, 33, 0), si=N("mmol/L", 25, 33, 0),
      source="FHIR-GHP", aliases=("HCO3", "CO2", "Total CO2")),
    A("AGAP", "Anion Gap", "CHEM", conv=N("mmol/L", 4, 17, 0), si=N("mmol/L", 4, 17, 0),
      source="FHIR-GHP", derived="anion_gap_4", aliases=("AG",)),
    A("GLU", "Glucose", "CHEM", conv=N("mg/dL", 54, 139, 0), si=N("mmol/L", 3.0, 7.7, 1),
      source="FHIR-GHP", aliases=("Glucose, Serum", "Blood Glucose")),
    A("UREA", "Urea Nitrogen (BUN)", "CHEM", conv=N("mg/dL", 6, 20, 0), si=N("mmol/L", 2.0, 7.0, 1),
      source="FHIR-GHP", name_si="Urea", aliases=("BUN", "Urea Nitrogen", "Urea")),
    A("CREA", "Creatinine", "CHEM", conv=N("mg/dL", 0.45, 1.24, 2), si=N("umol/L", 40, 110, 0),
      source="FHIR-GHP", aliases=("Creat", "Serum Creatinine")),
    A("EGFR", "eGFR", "CHEM", conv=N("mL/min/1.73m2", 60, None, 0), si=N("mL/min/1.73m2", 60, None, 0),
      source="KDIGO-2024", derived="ckd_epi_2021", aliases=("Estimated GFR", "eGFR (CKD-EPI)")),
    A("CA", "Calcium", "CHEM", conv=N("mg/dL", 9.0, 10.6, 1), si=N("mmol/L", 2.25, 2.65, 2),
      source="FHIR-GHP", aliases=("Ca", "Calcium, Total")),
    A("PHOS", "Phosphate", "CHEM", conv=N("mg/dL", 2.5, 4.6, 1), si=N("mmol/L", 0.80, 1.50, 2),
      source="FHIR-GHP", aliases=("Phosphorus", "PO4")),
    # --- Liver (FHIR-GHP). Bilirubin 1/17.1; protein g/L -> g/dL /10.
    A("TP", "Protein, Total", "LIVER", conv=N("g/dL", 6.0, 8.2, 1), si=N("g/L", 60, 82, 0),
      source="FHIR-GHP", aliases=("Total Protein",)),
    A("ALB", "Albumin", "LIVER", conv=N("g/dL", 3.5, 5.0, 1), si=N("g/L", 35, 50, 0),
      source="FHIR-GHP", aliases=("Alb",)),
    A("GLOB", "Globulin", "LIVER", conv=N("g/dL", 2.0, 4.0, 1), si=N("g/L", 20, 40, 0),
      source="FHIR-GHP", derived="globulin", aliases=("Globulin, calculated",)),
    A("TBIL", "Bilirubin, Total", "LIVER", conv=N("mg/dL", 0.1, 1.2, 1), si=N("umol/L", 2, 20, 0),
      source="FHIR-GHP", aliases=("Total Bilirubin",)),
    A("ALP", "Alkaline Phosphatase", "LIVER", conv=N("U/L", 30, 115, 0), si=N("U/L", 30, 115, 0),
      source="FHIR-GHP", aliases=("ALP",)),
    A("GGT", "GGT", "LIVER", conv=N("U/L", 0, 45, 0), si=N("U/L", 0, 45, 0),
      source="FHIR-GHP", aliases=("Gamma-Glutamyl Transferase", "Gamma GT")),
    A("ALT", "ALT", "LIVER", conv=N("U/L", 0, 45, 0), si=N("U/L", 0, 45, 0),
      source="FHIR-GHP", aliases=("Alanine Aminotransferase", "SGPT")),
    A("AST", "AST", "LIVER", conv=N("U/L", 0, 41, 0), si=N("U/L", 0, 41, 0),
      source="FHIR-GHP", aliases=("Aspartate Aminotransferase", "SGOT")),
    A("LDH", "LDH", "LIVER", conv=N("U/L", 80, 250, 0), si=N("U/L", 80, 250, 0),
      source="FHIR-GHP", aliases=("Lactate Dehydrogenase",)),
    # --- Lipids (FHIR-LIPID). Cholesterol 38.67; triglycerides 88.57.
    A("CHOL", "Cholesterol, Total", "LIPID", conv=N("mg/dL", None, 174, 0), si=N("mmol/L", None, 4.5, 1),
      source="FHIR-LIPID", aliases=("Total Cholesterol", "Cholesterol")),
    A("TRIG", "Triglycerides", "LIPID", conv=N("mg/dL", None, 177, 0), si=N("mmol/L", None, 2.0, 1),
      source="FHIR-LIPID", aliases=("Triglyceride", "TG")),
    A("HDL", "HDL Cholesterol", "LIPID", conv=N("mg/dL", 58, None, 0), si=N("mmol/L", 1.5, None, 1),
      source="FHIR-LIPID", aliases=("HDL", "HDL-C")),
    A("LDL", "LDL Cholesterol (calc)", "LIPID", conv=N("mg/dL", None, 116, 0), si=N("mmol/L", None, 3.0, 1),
      source="FHIR-LIPID", derived="friedewald", aliases=("LDL", "LDL-C", "LDL Chol. (Calc)")),
    # --- Diabetes (ADA-2025). IFCC mmol/mol = (NGSP% - 2.15) * 10.929.
    A("HBA1C", "Hemoglobin A1c", "DIAB", conv=N("%", None, 5.7, 1), si=N("mmol/mol", None, 39, 0),
      source="ADA-2025", aliases=("HbA1c", "A1c", "Glycated Hemoglobin")),
    A("EAG", "Estimated Average Glucose", "DIAB", conv=N("mg/dL", None, None, 0),
      si=N("mmol/L", None, None, 1), derived="adag_eag", aliases=("eAG",)),
    # --- Iron (FHIR-GEN). Iron 5.585.
    A("FE", "Iron", "IRON", conv=N("ug/dL", 56, 184, 0), si=N("umol/L", 10, 33, 0),
      source="FHIR-GEN", aliases=("Serum Iron", "Iron, Total")),
    # --- Urinalysis. Dipstick reference "Negative" by convention; SG, pH and microscopy counts are
    #     printed without an interval (no open source); values are kept consistent with dipstick results.
    A("U_COLOR", "Color", "UA", kind="text", aliases=("Colour",)),
    A("U_APPEAR", "Appearance", "UA", kind="text", aliases=("Clarity",)),
    A("U_SG", "Specific Gravity", "UA", conv=N(None, None, None, 3), si=N(None, None, None, 3), aliases=("SG",)),
    A("U_PH", "pH", "UA", conv=N(None, None, None, 1), si=N(None, None, None, 1)),
    A("U_PROT", "Protein", "UA", kind="qualitative", qual_reference="Negative", source="CONVENTION",
      aliases=("Urine Protein",)),
    A("U_GLU", "Glucose", "UA", kind="qualitative", qual_reference="Negative", source="CONVENTION",
      aliases=("Urine Glucose",)),
    A("U_KET", "Ketones", "UA", kind="qualitative", qual_reference="Negative", source="CONVENTION"),
    A("U_BLD", "Blood", "UA", kind="qualitative", qual_reference="Negative", source="CONVENTION",
      aliases=("Occult Blood",)),
    A("U_NIT", "Nitrite", "UA", kind="qualitative", qual_reference="Negative", source="CONVENTION"),
    A("U_LEU", "Leukocyte Esterase", "UA", kind="qualitative", qual_reference="Negative",
      source="CONVENTION"),
    A("U_WBC", "WBC", "UA", conv=N("/HPF", None, None, 0), si=N("/HPF", None, None, 0),
      aliases=("WBC, Urine", "Leukocytes, Urine")),
    A("U_RBC", "RBC", "UA", conv=N("/HPF", None, None, 0), si=N("/HPF", None, None, 0),
      aliases=("RBC, Urine", "Erythrocytes, Urine")),
)

BY_KEY: dict[str, Analyte] = {a.key: a for a in ANALYTES}


def panel_analytes(panel: str) -> list[Analyte]:
    return [a for a in ANALYTES if a.panel == panel]


DOC_NOTES: tuple[str, ...] = (
    "Reference intervals are method-specific and apply to adults.",
    "Results should be interpreted in conjunction with clinical findings.",
    "Specimen received at ambient temperature.",
    "This report supersedes any previously issued preliminary report.",
    "Critical values were communicated to the requesting clinician.",
    "eGFR calculated using the CKD-EPI 2021 creatinine equation.",
    "LDL cholesterol calculated using the Friedewald equation.",
)

ROW_COMMENTS: dict[str, tuple[str, ...]] = {
    "K": ("Specimen slightly hemolyzed; potassium may be falsely elevated.",),
    "GLU": ("Fasting status not provided.", "Non-fasting specimen."),
    "PLT": ("Platelet clumps seen; count may be underestimated.",),
    "TRIG": ("Non-fasting specimen; interpret with caution.",),
    "CREA": ("Result confirmed by repeat analysis.",),
    "HBA1C": ("Method: HPLC, NGSP certified.",),
    "U_BLD": ("Microscopy performed on request.",),
}
