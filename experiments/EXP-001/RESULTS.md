# EXP-001 results - local pipelines for laboratory report extraction

Official holdout runs under the freeze `exp001-freeze-1` (protocol 1.0, labsynth v1, prompt v1, scorer 1.0.0).
Full machine-generated report with all tables, intervals and provenance:
[`reports/2026-12-02_exp001-holdout/report.md`](reports/2026-12-02_exp001-holdout/report.md).
Development-split appendix: [`reports/2026-12-02_exp001-dev-appendix/`](reports/2026-12-02_exp001-dev-appendix/report.md);
external check on an unseen layout: [`reports/2026-12-02_exp001-external-gritworks/`](reports/2026-12-02_exp001-external-gritworks/report.md).

**Setting.** 24 coherent synthetic reports per configuration and input (6 contents x 4 layouts, 656 result rows),
never used during development; one laptop (NVIDIA RTX 4050 Laptop GPU, 6 GB VRAM; 16 GB RAM; Windows 11);
llama.cpp b12686, models in 4-bit Unsloth UD-Q4_K_XL; RapidOCR 3.10. Synthetic data, not clinically reviewed.

![Accuracy and seconds per report, holdout](../../docs/assets/exp-001/social/post1-need-an-llm.png)

## Headline: rows read correctly (strict end-to-end)

A row is correct when value, unit, reference range and flag are all right. Failed jobs count as missed rows.
95% interval: cluster bootstrap over the 6 contents (wide; only large differences are interpretable).

| Configuration | PDF | PNG | Scan | Seconds / report | Peak VRAM (GiB) |
|---|---|---|---|---|---|
| A - vision, Gemma 4 E2B | - | 93.6 [90.7-96.6] | 88.6 [86.3-91.3] | 33-34 | 3.2 |
| A - vision, Qwen3.5-4B | - | 87.7 [64.0-99.5] | 92.5 [85.0-98.9] | 53-56 | 4.3 |
| B-text - PDF text layer, Gemma | 96.8 [92.7-99.4] | - | - | 32 | 1.8 |
| B-text - PDF text layer, Qwen | 87.5 [79.0-95.9] (1 failed job) | - | - | 52 | 3.5 |
| B-OCR - OCR + LLM, Gemma | - | 87.3 [82.5-92.4] | 87.3 [84.5-91.3] | 35-36 | 1.8 |
| B-OCR - OCR + LLM, Qwen | - | 76.7 [64.8-87.8] (2 failed jobs) | 87.5 [77.7-94.2] | 56-59 | 3.5 |
| C - OCR + deterministic rules | - | 91.6 [87.0-95.4] | 91.3 [87.4-95.0] | 4 | none (CPU) |

Seconds: median end-to-end per report over the coherent reports of that input, warm successful jobs (the report's
cost table pools all documents and inputs, up to 61 s). Peak VRAM: whole device, per configuration.

## Findings

1. **Rules matched small local LLMs on these layouts, at about a tenth of the time and without a GPU.**
   C's intervals overlap with those of the LLM pipelines on PNG and scan; it needs about 4 s per report on CPU against
   32-59 s for the LLM pipelines. C's errors are almost all OCR misreadings of units, which B-OCR shares because it reads
   the identical OCR text.
2. **Reading the native PDF text layer beat OCR on the page image** (same model, Gemma: 96.8% vs 87.3%), the only pair
   whose intervals do not overlap. The difference includes how the text is reconstructed, not OCR alone.
3. **Averages hide whole-document failures.** No Gemma or C configuration had a report below 50% of rows correct; every
   Qwen configuration had 1-4 of 24, counting its 3 failed jobs on coherent reports as 0% (6 failed jobs in the whole
   holdout, including anomalous reports; all exceeded the output-token limit): all values left empty on a whole
   report, or units appended to every value. This is why Qwen's intervals are wide.
4. **Mild simulated scans** cost A-Gemma about 5 points (93.6 to 88.6) and left OCR + rules unchanged; Qwen's higher
   scan figure reflects where its whole-document failures fell, not a robustness gain.
5. **Targeted anomaly prompt.** Qwen flagged 50/80 (A) and 26/80 (B-OCR) injected anomalies with 2.4-3.5 false alarms per
   normal report; Gemma flagged none. Silent corrections of printed values were nearly absent (1 in 80 for A-Gemma).
   Not a general safety evaluation.
6. **Blank-page control.** Gemma invented document fields (laboratory name, dates) on an empty page in all three of its
   pipelines and 5 result rows in the text pipelines; Qwen and C returned nothing.
7. **External check (GritWorks, one unseen third-party layout, 24 rows, clean and low-light):** A 24/24 with both models;
   B-OCR and C 24/24 clean, 23/24 low light. One document only.

## Limitations (read before citing)

- **Known layouts.** The holdout changes contents, not layouts. C's header, footer and vocabulary rules were written for
  these four synthetic layouts, so its score is an upper bound for layouts it has not seen; the advantage usually
  attributed to LLMs - adapting to new formats - is tested here only by the single GritWorks document.
- **Mild, synthetic degradation.** "Scan" means rotation up to 1.5 degrees plus noise on clean digital renders: no
  photographs, perspective, shadows, folds, blur or low light on paper. OCR line grouping was developed for this
  rotation range. Printed and photographed reports are the planned next test.
- **The task rewards literal copying.** Scoring is exact transcription of value, unit, range and flag; rules copy by
  construction, LLMs also normalise or interpret (missed flags, units appended to values).
- **LLMs did more work per request.** The prompt also asked them to list internal inconsistencies, which C does not do;
  this costs time and output tokens (Qwen's failed jobs hit the token limit there) and earns no headline credit.
- **Small models, one machine.** 2-4 B parameter models at 4 bits on a 6 GB GPU; one laptop, one run per configuration,
  GPU clocks and temperature not controlled. Results do not generalise to larger models or other hardware.
- **Asymmetric development.** Rules and OCR line grouping were refined on dev errors; the LLMs used one generic prompt.
- **Small sample.** 6 holdout contents; layouts and renditions of one content are not independent.

## What next

A pre-registered experiment where rules are expected to break: unseen layouts with frozen rules, printed and
photographed reports (perspective, light, blur, folds), and an LLM arm asked only to extract, without the
inconsistency task. The hybrid family D (rules first, an LLM only where rules fail validation) is batch 2.
