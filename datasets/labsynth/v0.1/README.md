# labsynth v0.1 - synthetic English laboratory reports (pilot)

> **Internal engineering pilot - not for publication as a realistic dataset.** Values are drawn
> independently per analyte and are not clinically coherent (e.g. WBC differentials not summing to
> 100%, inconsistent red-cell indices). See `docs/evidence/2026-11-25-synthetic-generator-evaluation/`.

License: CC BY 4.0. Entirely synthetic: no real patients, laboratories or clinicians.
Design rationale: `docs/decisions/ADR-0002-synthetic-dataset-labsynth.md`.

| | |
|---|---|
| Contents | 12 (C001-C006 **dev**, C007-C012 **holdout - do not use for development**) |
| Layouts | L1 hospital grid (A4), L2 private compact (A4), L3 US cumulative with "Previous" column (Letter), L4 legacy LIS monospace (A4) |
| Renditions | `docs/pdf` native vector PDF with text layer; `docs/png` clean 200-DPI raster; `docs/scan` simulated scan (JPEG) |
| Documents | 48 (12 two-page) |
| Result rows | 1,064 |

Files
- `config.json` - generation parameters (the only hand-written file).
- `content/<content_id>.json` - semantic, layout-independent content.
- `gt/<doc_id>.json` - ground truth: exact printed strings + semantic annotations
  (`catalog_key`, `value_num`, `comparator`, `unit_key`, `ref_low/high`, `flag_code`, `previous_value`).
- `annotations/<doc_id>.layout.json` - bounding box (PDF points, top-left origin) of every printed GT field.
- `annotations/<doc_id>.scan.json` - degradation parameters per page.
- `qa/qa_report.json` - document <-> GT correspondence checks; `qa/contact_sheet_*.png` - visual overview.
- `manifest.json` - sha256 and size of every generated file, generator and library versions.

Rebuild / verify: `uv run omai synth-build --config datasets/labsynth/v0.1/config.json`;
`uv run omai synth-verify --config datasets/labsynth/v0.1/config.json`.

Limitations: values are drawn independently per analyte (not physiologically coherent);
illustrative reference intervals; English only; printed only; mild synthetic scan artefacts;
pilot size. Systems under test must read only `docs/`.
