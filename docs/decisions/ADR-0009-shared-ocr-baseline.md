# ADR-0009 - Shared OCR baseline for B-OCR and C

Status: accepted (2026-11-27); part of the frozen EXP-001 batch-1 configuration (`exp001-freeze-1`, 2026-12-01)

## Context

EXP-001 must distinguish OCR errors from downstream structuring errors. Running a separate OCR pass for
B-OCR and C would add avoidable variance and make the family comparison harder to interpret. Docling and
PaddleOCR add considerably larger dependency/runtime surfaces than needed for the first bounded baseline.

## Decision

- Use RapidOCR 3.10.0 with ONNX Runtime 1.32.0 as the first CPU OCR baseline. Both are exact optional
  dependencies in the `ocr` extra and in `uv.lock`; package metadata declares Apache-2.0 and MIT,
  respectively.
- Persist one JSON OCR artefact containing page hashes and dimensions, normalized token polygons,
  confidence values, timings, engine/runtime versions, hashes of every ONNX model and a canonical artefact
  digest. Loading is fail-closed; paths must be relative and traversal-free.
- B-OCR consumes only the deterministic layout-text projection of this artefact. Pipeline C consumes
  the same artefact, not an independent OCR pass. A first B-OCR run creates the artefact set; later B-OCR
  arms and C receive it explicitly through `--ocr-artifacts`. Every loaded artefact is validated, rebound
  to the selected input page hashes, and copied into the consumer run without changing its digest.
  No analyser catalogue or ground truth is available
  at this boundary.
- Keep OCR optional: importing, generating datasets, scoring and reporting must work without the OCR extra.

- Line grouping is part of the shared boundary (`ocr.text_lines`, version `ocr-lines-1`): B-OCR's layout
  text and C's rules read the same lines. Token centres are rotated by the page skew (median top-edge angle
  of wide OCR boxes) and joined when their corrected vertical centre is within half the median text height.
  A pre-release version grouped on unrotated box centres with a fixed tolerance and merged adjacent rows on rotated
  scans (labsynth scans are rotated by up to 1.5 degrees), shifting values onto the wrong analytes.
- The engine uses RapidOCR's default bundled models. No comparison with PaddleOCR or Docling was run: the
  choice rests on dependency footprint and the feasibility check below, not on a comparative accuracy test.
- Reuse checks (2026-11-30): the consumer refuses a source made with a different line-grouping version
  (`ocr_lines_version`) or, on holdout, under a different freeze commit. A job the source planned but has no
  artefact for (an OCR or infrastructure failure there) becomes a failed job in the consumer, recorded in
  `run.json` (`ocr_source.unavailable_artifacts`), instead of blocking the whole run. Detection boxes that cross
  the page border by up to 2% are clamped (geometry only); further out is a malformed result. The estimated
  skew of each page is stored next to each artefact reference (`page_skew_deg`) for auditing.
- C rules `ocr-rules-1`: ornament-only cells (`* * *`) are empty, so decorated headings become panels;
  decorated footers (`*** END OF REPORT ***`) are skipped; LIS-style `>>` comment lines go to notes and never
  become panels or rows. Dev effect (64 artefacts, lenient): L4 png 95.3 -> 96.3 %, L4 scan 94.9 -> 95.8 %,
  other layouts unchanged.

## Evidence

Line grouping, dev only, C rules on all 64 dev OCR artefacts (8 contents x 4 layouts x png/scan; lenient,
coherent and anomalous documents, 1,712 GT rows), same artefacts before/after (2026-11-30):

| rendition | before (unrotated grouping) | after (`ocr-lines-1`) |
|---|---|---|
| scan, L1 / L2 / L3 / L4 | 62.6 / 91.6 / 80.8 / 92.5 % | 92.5 / 91.6 / 93.0 / 94.9 % |
| png, L1 / L2 / L3 / L4 | 91.6 / 94.9 / 88.8 / 95.3 % | unchanged |

Rows invented by merged lines fell from 31 to 1. Remaining errors are mostly OCR misreadings of units
(`mg/dL` read as `m9dl`, `g/dL` as `7p/6`), also on clean PNG pages.

On the reference Windows laptop, a local pre-test on two dev scans completed in 5.04 s and 4.04 s and
returned 153 and 131 text lines. A subsequent real integration check built, atomically saved, reloaded and
validated an artefact for `C003-L1` with 131 tokens; it recorded all three bundled ONNX model hashes and
produced column-preserving layout text. These checks establish feasibility only, not extraction accuracy.

## Consequences and deferred work

The first OCR comparison is intentionally one-engine, not a search for the best OCR system. A different
engine is a later, separately configured experiment. A real dev check confirmed identical document and
blank-control digests across an originating B-OCR run, a reusing B-OCR run, and C. The official run must
use this explicit shared-artifact sequence.
