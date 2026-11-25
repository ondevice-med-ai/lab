# ADR-0002 - Synthetic benchmark data: build `labsynth`, use GritWorks as external smoke test

Status: **under revision** (2026-11-25). Hands-on evaluation of OpenMed and Synthea and a clinical
coherence audit showed that v0.1 values are not coherent across analytes; see
`docs/evidence/2026-11-25-synthetic-generator-evaluation/`. v0.1 is an internal engineering pilot only.

## Context
EXP-001 needs realistic English lab reports with value-level ground truth that is
independent of the systems under test and generated before rendering, multiple layouts of
the same content, native PDFs, clean images and scans, versioning, and a dev/holdout split.

## Options evaluated (2026-11-25)
| Option | Findings | Verdict |
|---|---|---|
| **OpenMed** clinical fixtures + document rendering | `lab_report` fixture exists (coded test, quantity, unit, interpretation; offset spans), deterministic stdlib generator, Apache-2.0 code. Renderer has no lab grammar, no table layout, PNG only (no PDF); no documented bridge between fixtures and renderer; reference ranges/flags not documented; docs disclaim clinical realism. | Not used for EXP-001 rendering (integration cost > building a focused generator). Re-evaluate for EXP-005/007 (normalisation, longitudinal lab time series). |
| **GritWorks** synthetic-lab-report-ocr-sample | CC BY 4.0, English, 1 lab report (24 rows) x 2 variants (clean, low light) + 1 registration form; JSON GT with boxes; card says "not a validated benchmark". | Adopt as **external smoke test** only (independent generator -> guards against overfitting to our own templates). Adapter to our contract is a next step. |
| **ClinOCR-Bench** | 384 scans, synthetic, MIT data; full-text transcription GT; lab-report coverage unconfirmed. | Candidate for EXP-003 (robustness), not EXP-001. |
| **Build own generator** | Full control of GT, hard cases, layouts and renditions; ~1 day. | **Chosen.** |

## Decision: labsynth v0.1
- **Two-stage generation, GT first.** `content.py` draws semantic content (stdlib RNG, seeded);
  `format_ground_truth` produces the exact printed strings per layout. The renderer only draws
  those strings. GT never depends on rendering or on any evaluated system.
- **Fully crossed design:** 12 contents x 4 layouts x 3 renditions (native PDF; clean 200-DPI PNG;
  simulated scan JPEG) = 48 document instances, 1,064 result rows, 144 inputs per pipeline.
- **Split by content:** C001-C006 dev, C007-C012 holdout. Layout and rendition never leak
  content across splits. Holdout is drawn from the same generator (in-distribution); the
  GritWorks sample is the out-of-generator check.
- **Stratified hard cases:** urinalysis in every 3rd content (analyte names colliding with serum/CBC:
  Glucose, WBC, RBC, Protein); SI vs conventional units alternate; "Previous" result column (L3) as
  misattribution distractor; comparators (`<0.3`, `>90`); qualitative values; a derived analyte with
  NO reference range (tests fabrication); critical flags; row comments and document notes;
  two-page documents (12/48).
- **Layouts:** L1 hospital ruled grid (A4), L2 private compact serif (A4), L3 US cumulative with
  previous column (Letter), L4 legacy LIS Courier with dot leaders (A4). Each layout also changes
  date format, unit spelling (`10^3/uL`, `x10³/µL`, `K/uL`, `10*3/uL`), range and flag notation.
- **Reproducibility:** standard-14 PDF fonts, `invariant=1`, seeds derived by sha256; `manifest.json`
  with sha256 of every file; `omai synth-verify` rebuilds and compares (0 mismatches on 327 files).
- **Correspondence QA:** every GT field's bounding box is read back from the PDF text layer and must
  contain the GT string; the set of drawn fields must equal the set of printed GT fields
  (5,365 field checks, 0 failures).
- Renders are committed (~39 MB) so inputs are identical across platforms even if rasterisers differ.

## Known limitations (accepted for a pilot)
- Values are drawn independently per analyte: profiles are not physiologically coherent
  (e.g. high MCV with very low MCH). This tests faithful transcription against model priors, but it
  is not realistic clinical content.
- Reference intervals are illustrative, not sex/age specific.
- Single-language (English), printed only; no handwriting, stamps, logos, photos of paper,
  multi-column page layouts or tables spanning pages with split rows.
- Scan simulation is mild and synthetic (no real scanner/camera).
- 12 contents is a pilot: confidence intervals will be wide; results are exploratory.
