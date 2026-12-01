# labsynth v1 - synthetic English laboratory reports for EXP-001

License: CC BY 4.0. Entirely synthetic: no real patients, laboratories or clinicians.
Design: `docs/decisions/ADR-0002-synthetic-dataset-labsynth.md`, anomaly subset:
`docs/decisions/ADR-0007-anomaly-subset-fidelity-vs-detection.md`.

| | |
|---|---|
| Contents | 12 coherent (C001-C012) + 4 with labelled anomalies (X001-X004) |
| Splits | **dev** C001-C006, X001-X002 - **holdout** C007-C012, X003-X004 (do not use for development) |
| Layouts | L1 hospital grid (A4), L2 private compact (A4), L3 US cumulative with "Previous" column (Letter), L4 legacy LIS monospace (A4) |
| Renditions | `docs/pdf` native vector PDF; `docs/png` clean 200-DPI raster; `docs/scan` simulated scan (JPEG) |
| Documents | 64 (9 two-page) |
| Result rows | 1,744 |
| Anomaly instances | 80 (20 anomalies x 4 layouts) |
| Panels | CBC, WBC differential, chemistry (electrolytes, anion gap, glucose, urea, creatinine, eGFR, Ca, PO4), liver, lipids, HbA1c/eAG, iron, urinalysis |

Content
- Reference intervals: HL7 FHIR R4 example reports (CC0 1.0) for most analytes; ADA (HbA1c) and
  KDIGO (eGFR) decision limits; "Negative" for dipstick tests. Each GT row has `range_source`.
- Derived analytes are computed from printed primaries with cited formulas (`src/omai/synth/formulas.py`).
- Primary analytes are drawn independently: no disease model. Values are arithmetically coherent,
  not necessarily clinically typical.
- X contents contain deliberate implausibilities. The printed strings are the transcription truth;
  `anomalies[*].fields[*].counterfactual` is the plausible value a correcting system might output.

Files
- `config.json` - generation parameters (the only hand-written file besides this README).
- `content/<content_id>.json` - semantic content (incl. anomaly records).
- `gt/<doc_id>.json` - ground truth: printed strings, semantic annotations, `anomalies`.
- `annotations/<doc_id>.layout.json` - bounding box of every printed GT field (PDF points, top-left).
- `annotations/<doc_id>.scan.json` - scan degradation parameters per page.
- `qa/qa_report.json` (PDF text layer vs GT, 8,147 field checks), `qa/coherence_report.json`
  (rule checks per content), `qa/contact_sheet_<split>_<rendition>.png`.
- `manifest.json` - sha256 and size of every generated file, generator and library versions.

Rebuild / verify: `uv run omai synth-build --config datasets/labsynth/v1/config.json`;
`uv run omai synth-verify --config datasets/labsynth/v1/config.json`.
Systems under test must read only `docs/`.

Not done: clinician review of a sample of reports (invited; rules are not a substitute). The dataset is
labelled "not clinically reviewed".

Known issue queued for the next dataset version (together with clinician feedback): the eGFR reference is printed as ">60";
the KDIGO decision limit is better expressed as ">=60" (60 is not flagged in the data).
