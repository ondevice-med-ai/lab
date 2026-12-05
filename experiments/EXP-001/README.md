# EXP-001 - Local AI pipelines for laboratory report extraction

**Question.** On a consumer laptop, how faithfully and at what cost do different local pipelines extract the
results printed on a laboratory report (analyte, value, unit, reference range, flag)?


## Modular selection programme (direction agreed 2026-12-05)

The next stage uses two candidate-selection tracks before evaluating a new hybrid D. This is a documented design, not an implemented plugin API or a completed benchmark. Existing frozen results below remain unchanged.

| Track | Candidates and comparison | Selection output |
|---|---|---|
| LLM extraction | Interchangeable model configurations, separately for native PDF text, OCR text, images/scans, and later image plus preliminary extraction | Preferred configuration per input mode and hardware profile, with field-level errors and trade-offs |
| Document readers/parsers | Existing RapidOCR + rules; planned Granite Docling V2 500M and, subject to feasibility, 2B with a deterministic extraction adapter | Preferred complete reader-to-extraction pipeline, including mapping failures and resource costs |
| Hybrid D | Selected reader + selected LLM + explicit routing and merge policies | Evidence that the combination improves accuracy, coverage or cost over its individual components |

Granite is a specialised generative document reader, not a model-free parser. Its DocLang output needs an adapter to the common extraction contract. No candidate is declared a winner here. A result in one modality does not establish superiority in another; individually strongest components may share errors and fail to form the best hybrid.

### Intended interchangeable contracts

1. **ReaderAdapter:** source → versioned document structure (text, tables, reading order, available page/geometry provenance), immutable raw output, diagnostics and measured costs.
2. **ExtractionAdapter:** document structure → extraction-1 plus ambiguity signals. Deterministic mapping has its own version and never reads ground truth.
3. **LLMAdapter:** source and/or preliminary extraction under an explicit input profile → candidate extraction, raw output and available provenance.
4. **RoutingPolicy:** observable structural signals → fallback decision and reason. Truncation, unparsed rows or ambiguous cell associations are candidates; clinically unusual printed values are not transcription errors.
5. **MergePolicy:** validate and retain, integrate, flag conflict or abstain. Invalid/truncated model output cannot replace the first stage; agreement is not proof; numeric disagreements are not resolved by self-reported confidence. Preserve both readings.
6. **Local orchestrator:** per-document ID/hash and stage ledger, attempts, versions, raw artefacts, routing/merge decisions, failures, cancellation/resume and resource costs. The independent scorer alone reads ground truth.

Pipeline configuration selects versioned reader_id, extraction_adapter_id, llm_id, input_profile, routing_policy_id and merge_policy_id. A registry must declare input/schema capabilities, runtime, precision, context limits, licence and hardware requirements. Adding a reader or LLM means a compatible adapter, contract tests and a new pinned configuration, not hardcoding a model into D. No current implementation is claimed for these interfaces.

### Selection and reporting

Use the same inputs and scorer within each comparison; report native-text and image paths separately. Select on dev using criteria fixed before evaluation, then freeze components and policies. Reusing an already observed reference set is retrospective evaluation, not a new blind holdout. Preserve the original official plan, freeze, runs and scores; extensions require their own registered configurations.

The comparison report should expose, per modality and hardware profile: candidate/version, evidence links, status (measured / smoke only / planned / blocked), record and field accuracy, omissions, hallucinations, failures, latency and resource footprint, selected candidate or no conclusive winner, alternatives and reasons. New data categories require explicit dataset/schema coverage; laboratory-field results do not establish competence on every medical document.

Before hybrid evaluation, inspect complementary errors on dev. Compare the reader alone, the LLM alone under the relevant input profile, and D on matched documents. Measure recoveries versus regressions, fallback frequency, automatic coverage/abstention and full-denominator accuracy. Ground truth must never route or choose outputs at inference time. Image plus reader output is a separate hypothesis: it can help or propagate errors and increase context costs.

### Reusable extraction path

The same component contracts are intended to support downstream local applications while this repository remains the benchmarking reference. Promoting a candidate requires regression checks, resource/runtime/licence compatibility, a pinned deployment configuration and rollback. New releases never silently replace a deployed model. Experimental extraction quality is not clinical validation.

Immediate order: finish the Granite 500M adapter and dev checks; assess 2B feasibility; compare standalone readers; select candidates per mode; register and evaluate a new modular D. No new dataset, clinical task or production deployment is introduced by this document.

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
