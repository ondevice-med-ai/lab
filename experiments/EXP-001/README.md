# EXP-001 - Local AI pipelines for laboratory report extraction

**Question.** On a consumer laptop, how faithfully and at what cost do different local pipelines extract the
results printed on a laboratory report (analyte, value, unit, reference range, flag)?

## Design

![EXP-001 design: inputs, four pipeline families, shared OCR artefact, independent scoring](../../docs/assets/exp-001/exp001-workflow.png)

- **Data:** synthetic lab reports from [labsynth v1](../../datasets/labsynth/v1/README.md), 16 contents x 4 layouts, each
  as a native PDF, a clean page image (PNG) and a simulated scan. Ground truth is generated before rendering.
- **Pipelines:** **A** a vision-language model reads the page image; **B-text** the same models read the PDF's native
  text layer (a control without OCR); **B-OCR** the same models read OCR text; **C** deterministic rules read the very
  same OCR text, without any LLM. Models: Gemma 4 E2B and Qwen3.5-4B (4-bit), llama.cpp; OCR: RapidOCR.
- **Hardware:** one laptop, NVIDIA RTX 4050 Laptop GPU (6 GB VRAM), 16 GB RAM, Windows 11; one run at a time.
- **Procedure:** development on 8 contents (dev split); configuration frozen (tag `exp001-freeze-1`); one official run
  per configuration on the 8 held-out contents (holdout split), scored automatically.
- Details: [protocol](PROTOCOL.md) - [runbook](RUNBOOK.md) - [decisions](../../docs/decisions/).

## Results (holdout, official runs)

24 coherent synthetic reports per row (656 result rows). Strict end-to-end: a job that failed counts as rows missed.

| Pipeline | Model | Input | Rows read correctly, % [95% interval] | Critical errors | Reports < 50% correct | Failed jobs | Seconds per report |
|---|---|---|---|---|---|---|---|
| B-text | Gemma 4 E2B | PDF | 96.8 [92.7-99.4] | 21 | 0 / 24 | 0 | 32 |
| B-text | Qwen3.5-4B | PDF | 87.5 [79.0-95.9] | 54 | 3 / 24 | 1 | 52 |
| A | Gemma 4 E2B | PNG | 93.6 [90.7-96.6] | 16 | 0 / 24 | 0 | 34 |
| A | Qwen3.5-4B | PNG | 87.7 [64.0-99.5] | 80 | 3 / 24 | 0 | 53 |
| B-OCR | Gemma 4 E2B | PNG | 87.3 [82.5-92.4] | 84 | 0 / 24 | 0 | 35 |
| B-OCR | Qwen3.5-4B | PNG | 76.7 [64.8-87.8] | 99 | 4 / 24 | 2 | 56 |
| C (rules, no LLM) | - | PNG | 91.6 [87.0-95.4] | 57 | 0 / 24 | 0 | 4 |
| A | Gemma 4 E2B | Scan | 88.6 [86.3-91.3] | 54 | 0 / 24 | 0 | 33 |
| A | Qwen3.5-4B | Scan | 92.5 [85.0-98.9] | 49 | 1 / 24 | 0 | 56 |
| B-OCR | Gemma 4 E2B | Scan | 87.3 [84.5-91.3] | 86 | 0 / 24 | 0 | 36 |
| B-OCR | Qwen3.5-4B | Scan | 87.5 [77.7-94.2] | 88 | 1 / 24 | 0 | 59 |
| C (rules, no LLM) | - | Scan | 91.3 [87.4-95.0] | 59 | 0 / 24 | 0 | 4 |

![Rows read correctly and seconds per report, holdout](../../docs/assets/exp-001/social/post1-need-an-llm.png)

## How to read these results

- **Rows read correctly:** share of the printed result rows for which value, unit, reference range and flag are all
  right. A row with a single wrong field counts as wrong.
- **Compare within the same input.** Each input gives the pipelines different material (text layer, clean image, scan),
  so rows with different inputs answer different questions. The PNG of a report is the rendering of its PDF.
- **Intervals.** The 95% interval comes from resampling the 6 holdout contents; it is wide. When two intervals overlap,
  the data do not show a clear difference between those rows.
- **Critical errors** count error events that could change the meaning of a result (wrong or missing value, unit or
  range, value attributed to the wrong analyte, rows omitted or invented), among the reports that were scored; one row
  can carry more than one. Missing or invented high/low flags are counted separately in the full report.
- **Reports < 50% correct** shows whether errors are spread out or concentrated in a few reports read badly; a failed
  job counts as 0%. **Failed jobs** are requests that produced no valid output and are kept in the denominator.
- **Seconds per report:** median end-to-end time on this laptop for warm, successful jobs. LLM pipelines run on the GPU;
  C runs on the CPU. Peak memory is in the full report.
- **Context to keep in mind:** the reports are synthetic and not clinically reviewed; the holdout uses new contents but
  the same 4 layouts, for which C's rules were written; the "scan" is a mild simulation (small rotation and noise);
  the models are small and quantised; the LLM prompt also asked to report inconsistencies, a task C does not do.

## More

- [Findings and limitations](RESULTS.md) - our reading of the results and what the design favours.
- Full machine-generated reports: [holdout](reports/2026-12-02_exp001-holdout/report.md) (tables, anomaly subset,
  per-layout results, cost and memory, provenance) - [dev appendix](reports/2026-12-02_exp001-dev-appendix/report.md) -
  [external check on an unseen layout (GritWorks)](reports/2026-12-02_exp001-external-gritworks/report.md).
- Raw runs: [`runs/official/`](runs/official/), [`runs/dev/`](runs/dev/), [`runs/external/`](runs/external/).
- One report replayed by three pipelines (video): [`replay-one-report.mp4`](../../docs/assets/exp-001/social/replay-one-report.mp4).
- Communication plan, frozen before the holdout was read: [`communication/`](communication/README.md).
