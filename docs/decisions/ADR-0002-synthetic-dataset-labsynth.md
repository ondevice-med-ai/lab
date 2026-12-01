# ADR-0002 - Synthetic benchmark data: labsynth v1

Status: accepted (2026-11-25); labsynth v1 is the first public release of the generator (internal
pre-release v0.2; an earlier internal pilot is described below as the pre-release pilot).
Evidence: `docs/evidence/2026-11-25-synthetic-generator-evaluation/`.

## Context
EXP-001 measures document extraction, not physiology. The public dataset must nevertheless be
credible to a clinical reader, have value-level ground truth generated before rendering, offer
controlled variation (layout x rendition x content), be reproducible, and carry clear licenses.
The owner prefers reusing established third-party work over custom builds where it pays off.

## Options evaluated hands-on
| Option | Added value for EXP-001 | Cost / risk | Verdict |
|---|---|---|---|
| **Synthea** (run locally; pre-generated sets considered) | LOINC/UCUM-coded labs; disease-driven glucose, HbA1c, creatinine/eGFR | Same cross-analyte incoherence class as the labsynth pre-release pilot (red-cell indices 71/89, globulin 45/54); urinalysis constant in the run (brown, glucose ++, 192/192); no reference intervals or flags; needs Java (or multi-GB downloads) plus LOINC-to-print mapping; **no license statement for generated data** in the FAQ; official download page unreachable (TLS error), Hugging Face mirrors of unverified licence | **Not adopted** for EXP-001. Re-evaluate for EXP-007 (longitudinal), where its timelines matter. |
| **OpenMed** 3.3.0 | `lab_values` / `lab_panels` parsers (ranges, flags, analyte aliases) | No lab-report generator (`lab_report` fixture = one hard-coded test); renderer is for redaction | **Reuse as a component** for pipelines C/D and EXP-005, not for data. |
| **MedExtract** starter (HF) | 1,000 lab-report pages, row/cell boxes, CC BY 4.0 annotations | Spanish print names, decimal commas, reference intervals intentionally empty, flags null; repository two days old | External test set for **EXP-003** (multilingual), not EXP-001. |
| **GritWorks** sample | Independent generator, English, value-level GT with boxes, CC BY 4.0 | 1 lab report x 2 variants; third-party logos excluded from licence | **External smoke test** for EXP-001 (download script, not redistributed). |
| **labsynth** (own generator) | Full control of GT, layouts, renditions, hard cases, anomalies | Content realism must come from cited sources | **Kept**, upgraded (released as v1). |

## Decision: labsynth v1 (80/20)
1. **Reference intervals from open, citable sources, with per-row provenance** (`range_source` in GT):
   HL7 FHIR R4 example reports (CC0 1.0: General Health Profile, lipid profile, iron) for CBC,
   absolute differential, electrolytes, renal, liver, calcium/phosphate, proteins, lipids, iron;
   decision limits for HbA1c (ADA) and eGFR (KDIGO); "Negative" for dipstick tests by convention.
   Conventional-unit intervals are the same intervals converted with standard factors.
   Analytes without an open interval source in this iteration (TSH, FT4, ferritin, vitamins,
   coagulation, MCHC, RDW, MPV, CRP, ESR) are **dropped** rather than invented. Differential
   percentages, urine SG/pH and microscopy are printed **without** intervals, as in the FHIR example.
2. **Arithmetic coherence by construction, not physiological simulation.** Primary analytes are drawn
   independently; derived analytes are computed from the printed primaries with cited formulas
   (red-cell indices, differential sums and absolute counts, anion gap 4, globulin, Friedewald LDL,
   CKD-EPI 2021, IFCC/NGSP HbA1c, ADAG eAG); urinalysis obeys three consistency rules. A glycaemic
   state (normal/prediabetes/diabetes) links glucose and HbA1c. Nothing else is correlated.
3. **Labelled anomaly subset** (ADR-0007): contents X001-X004 carry 5 deliberate implausibilities
   each, written into the document and recorded in the GT with the plausible counterfactual.
4. **Coherence QA gate** in the build (`omai.synth.coherence`): coherent contents must satisfy every
   rule; anomalous contents may violate rules only on anomaly rows, and every anomaly must be
   detectable by at least one rule. Tested on 500 coherent and 300 anomalous generated contents.
5. Design otherwise unchanged from the pre-release pilot: GT before rendering, 4 layouts x 3 renditions, split by
   content (dev C001-C006 + X001-X002; holdout C007-C012 + X003-X004), bbox-level PDF/GT QA,
   bit-identical rebuild (`synth-verify`), per-split contact sheets.

v1: 16 contents, 64 documents, 1,744 GT rows, 80 anomaly instances (20 anomalies x 4 layouts).
The pre-release pilot (internal v0.1) was an engineering test only and is not published; the current
generator refuses configurations of other generator versions.

## Known limitations
- Primary analytes are independent: profiles can be clinically unusual (e.g. low haemoglobin with
  normal MCV) though never arithmetically inconsistent. Acceptable for a transcription benchmark.
- One example laboratory's intervals, not sex/age specific.
- English only, printed only, mild synthetic scans, pilot size.
- Clinical plausibility has been checked by rules, not by a clinician. Per the owner's
  2026-11-26 decision, experiments may proceed with the explicit label "not clinically
  reviewed"; clinician contributions are invited before or after publication.
