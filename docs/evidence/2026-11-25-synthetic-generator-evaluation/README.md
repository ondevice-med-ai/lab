# Hands-on evaluation of third-party synthetic lab-data generators (2026-11-25)

Question: can EXP-001's public dataset be built on existing, recognised work instead of a
custom generator? Each tool was installed and run locally; claims below are reproducible with
the scripts in this folder. "labsynth v0.1" below is the internal pre-release pilot of the generator (not
published); the released dataset is labsynth v1 (ADR-0002).

| Tool | Version / date | License | What it actually generates for labs (verified) | Verdict |
|---|---|---|---|---|
| OpenMed (`pip install "openmed[multimodal]"`) | 3.3.0 | Apache-2.0 | `eval.clinical_fixtures` profile `lab_report`: **one** test chosen from three hard-coded rows (sodium 139 mmol/L, hemoglobin 13.4 g/dL, creatinine 0.9 mg/dL), no reference range, no table - an NER/de-identification fixture. `multimodal.render_pdf` is a *redaction* renderer for existing PDFs. `training.synthetic.lab_timeseries` produces single-analyte numeric series from caller-declared bounds ("never a clinical reference interval"). `structured.lab_panels` / `clinical.lab_values` **parse** panels, ranges and flags. | Not a report generator. Its lab parsers are candidates for pipeline C/D and EXP-005. |
| Synthea (MITRE) | master-branch-latest 2026-11-20 | Apache-2.0 | 42 patients (seed 20261125): 9,992 LOINC-coded lab observations, UCUM units - BMP/CMP, CBC, lipids, HbA1c, urinalysis, iron, coagulation, ABG, troponin, NT-proBNP. No reference intervals, no flags. | Best coverage, but values are **not coherent across analytes** (below). |
| MedExtract Lab Generator | repo created 2026-11-23 | MIT (+ LOINC terms) | Spanish-default lab-report PDFs/JPEGs with LOINC, row/cell boxes; 32 quantitative codes; values sampled within fixed envelopes; reference intervals and flags omitted by default. Single author, no adoption yet. (README reviewed, not run.) | Close in purpose, not in scope (language, ranges, flags, maturity). |
| GritWorks sample | HF dataset | CC BY 4.0 | 1 lab report x 2 visual variants with JSON GT. | External smoke test only. |

## Cross-analyte coherence (`audit_*.py`, outputs in `*.out.txt`)

Failures / applicable encounters or reports:

| Check | labsynth v0.1 | Synthea |
|---|---|---|
| MCV, MCH consistent with RBC/HGB/HCT (+-10%) | 6/7 | 71/89 |
| WBC differential sums to ~100% | 5/5 | 2/2 |
| Absolute neutrophils = WBC x neutrophil % | 5/5 | 2/2 |
| LDL consistent with Friedewald | 1/1 | 29/112 |
| Globulin = total protein - albumin | n/a | 45/54 |
| Transferrin saturation = iron / TIBC | n/a | 5/5 |
| eGFR vs creatinine grossly inconsistent | 1/4 | 4/185 |
| Glycosuria with serum glucose < 180 mg/dL | 0/0 | 192/192 |
| Urine dipstick blood vs urine RBC/HPF | 1/2 | n/a |

Synthea urinalysis appears in 5-7 of 43 patients and is constant: colour "Brown" 192/192,
clarity "Translucent" 192/192, glucose "++" 192/192.

## Conclusions
1. No evaluated tool generates complete, clinically coherent lab reports with printed reference
   intervals and flags. Synthea's disease-driven analytes (glucose, HbA1c, creatinine/eGFR) are
   coherent; most other analytes are sampled independently.
2. labsynth v0.1 has the same class of defect and is **not fit for publication** as a realistic dataset.
3. Any public dataset needs explicit coherence rules (derived indices from standard formulas,
   consistent urinalysis) and a clinical review step, whichever generator supplies the base values.
