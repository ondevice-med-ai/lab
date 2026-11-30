# EXP-001 - Benchmarking local AI pipelines for clinical laboratory report extraction

Protocol version 0.5 (2026-11-27: shared RapidOCR baseline and provenance; see the lab notebook).
### Owner decisions (2026-11-26)
- **Perimeter of batch 1:** A (Gemma 4 E2B, Qwen3.5-4B), B-textlayer (near-oracle control), **B-OCR** and
  **C (deterministic)** sharing one OCR engine. D is deferred to a second batch designed from the B/C errors.
  Official runs wait until the shared-OCR dev check, human review and freeze are complete.
- **OCR engine:** RapidOCR 3.10.0 with ONNX Runtime 1.32.0 (default bundled models), chosen for its small
  dependency footprint after a dev feasibility check; no comparative test against PaddleOCR or Docling was run;
  package versions, input pages, model hashes and the canonical intermediate digest are recorded (ADR-0009).
- **No error-driven OCR selection (2026-11-30):** the engine stays fixed for EXP-001. Its observed weaknesses
  (e.g. unit strings misread) are characterised and reported as findings, never used to search for an engine or
  model that minimises them on dev, which would overfit the choice to this dataset. Another engine may only enter
  a later experiment as a separately pre-registered arm, chosen on criteria fixed in advance and evaluated on
  data not used to choose it. Fixes to the harness are limited to generic defects (e.g. rotation handling in
  line grouping), documented with before/after dev evidence.
- **Holdout ground truth:** published only after the official runs.
- **Headline metric:** `record_correct` (clinical core, strict end-to-end, coherent docs); full fidelity
  always reported next to it.
- **Models:** both vision-language models stay in batch 1; the same two models are the text LLMs of B.
- **Clinical review:** experiments proceed without a clinician; the dataset stays labelled "not clinically
  reviewed" and clinician contributions are invited before or after publication.
- **Publication:** several circumscribed posts per experiment (one finding / figure each), all generated
  from the same run data. Changes after the first official run require a new version
and a dated note in `docs/LAB_NOTEBOOK.md`.

## 1. Question
On a consumer laptop (RTX 4050 6 GB, 16 GB RAM, Windows 11), how do four pipeline families
compare in **faithful extraction** of laboratory results (analyte, value, unit, reference range,
flag, comments, dates, issuer) and in **cost** (latency, memory, disk)?

Sub-questions:
- Q1. Where do errors originate: reading (OCR/vision) or structuring (row/column assignment)?
- Q2. Do generative models introduce errors that deterministic pipelines do not (invented rows,
  normalised units, values from the "Previous" column, invented ranges) and vice versa?
- Q3. How much do layout and rendition (native PDF / clean image / scan) change the ranking?
- Q4. When is an LLM worth its cost: everywhere, nowhere, or only on rows that rules fail (D)?

This is an **exploratory pilot**. No confirmatory hypotheses; observations will motivate
confirmatory tests in later experiments.

## 2. Data
- `datasets/labsynth/v0.2` (ADR-0002): 16 contents x 4 layouts x 3 renditions; 1,744 GT rows;
  reference intervals from CC0/cited sources; derived analytes computed with cited formulas.
  **Dev** C001-C006 + X001-X002, **holdout** C007-C012 + X003-X004 (sealed until freeze).
- **Anomaly subset** X001-X004 (ADR-0007): 20 labelled implausibilities x 4 layouts. Reported
  separately: transcription fidelity (faithful / corrected / other) and detection (flagged, false
  alarms). Correcting a printed value is an error, never credit.
- External smoke: GritWorks synthetic lab-report sample (CC BY 4.0), after writing an adapter
  to the output contract. Reported separately, never pooled with labsynth (ADR-0008).
- Controls: blank page (expected: zero results).

## 3. Pipelines - first batch (circumscribed)
All emit the contract in ADR-0003. Multi-page documents: A processes each page independently
and concatenates results in page order (document fields: first non-null). Others process the
whole document.

| ID | Family | Input | Components | Notes |
|---|---|---|---|---|
| A-gemma | A | PNG / scan JPEG | Gemma 4 E2B UD-Q4_K_XL + mmproj F16, llama.cpp | native PDF rendition = its 200-DPI PNG |
| A-qwen | A | PNG / scan JPEG | Qwen3.5-4B UD-Q4_K_XL + mmproj F16, llama.cpp | idem |
| B-textlayer-{gemma,qwen} | B | native PDF | pypdfium2 text layer, column-preserving layout text -> LLM (text only) | "perfect OCR" control for digital PDFs (isolates structuring, Q1). Text mode is a declared preprocessing choice: on 2 dev docs, plain reading-order text gave 26/56 correct rows with 30 critical errors (units merged with flags/values), layout text 54/56 with 0. |
| B-OCR-{gemma,qwen} | B | rendered pages | RapidOCR 3.10 / ONNX Runtime 1.32 -> persisted layout artefact -> LLM | exact optional dependencies and all ONNX model hashes recorded |
| C-ocr-rules | C | same rendered pages | exact persisted B-OCR artefact -> conservative row/column rules | no generative model, GT or clinical catalogue; abstains on ambiguous lines |

D-hybrid is deferred to batch 2. Docling, PaddleOCR and RapidOCR are OCR candidates, not separate
mandatory arms of batch 1. B-OCR and C are implemented; the first batch is not frozen until the shared
artefact workflow has passed the defined dev check and human review.

Prompt: `experiments/EXP-001/prompts/extract-v0.3.md` (v0.3 narrows `inconsistencies`), contract `extraction-0.2` (frozen for the
batch; text pipelines use the same instructions with "attached report" replaced by the text block).
Deterministic pipelines may fill `inconsistencies` with rule-based checks (D uses them to decide
when to call an LLM).

Not in this batch: unconstrained decoding, other quantisations (EXP-004), other models (EXP-002),
fine-tuning (only if error analysis justifies it).

## 4. Measurements
Quality (ADR-0005, scorer 0.6): detection and correct-record P/R/F1; per-field exact/equivalent/
missing/fabricated/wrong (analyte, panel, value, unit, range, flag, comment); **critical error counts**
(value wrong/missing, unit and range wrong/missing/fabricated, misattribution, wrong context) with
subtypes; omissions, invented and duplicate rows; record levels clinical core / full fidelity / core
exact / row exact; document fields; notes; schema validity; documents all-rows-correct and full
fidelity; page traceability (A only: text pipelines and C send the whole document in one request, so their
rows carry no page); anomaly fidelity and row/panel flag localization; false alarms. Explanations
are retained for optional human review, not automatically judged as clinically correct. Strict
end-to-end (headline) and lenient views; 95% cluster bootstrap by content.

Cost (per run, implemented in `omai run`): model load time (server start -> healthy); first request,
first document and warm per-document / per-page end-to-end time; preprocessing time; in-session warm
repeats; prompt and output tokens and decode tok/s; peak device VRAM with idle baseline and delta;
peak RSS of llama-server and of the whole pipeline process tree (sampled together); model files used,
runtime directory, Python environment and their combined deployment size; model/runtime download subset
separately (total download is unknown without package-download accounting); timeouts, OOM and crashes as
outcomes. Model file size is not reported as memory.

Load-time caveat: model files may already be in the operating-system file cache (observed load 6-9 s
cached vs 16.9 s uncached for Gemma). Load times are reported as observed; a controlled cold-disk
measurement (first run after reboot) is optional and, if done, labelled as such.

Implemented today: A, B-textlayer, B-OCR (both models configured) and C-ocr-rules. B-textlayer is a
near-oracle control (digital text, no OCR), not the OCR + LLM family. C consumes an explicitly supplied
B-OCR artefact set and refuses mismatched input hashes. D is not implemented and remains deferred.

Every run also: writes the job ledger before inference (failed / not-run jobs stay in the denominator),
ends with a blank-page / empty-text negative control (rows and fabricated document fields), records
source pages of predicted rows (A), and verifies selected input-document, runtime and model hashes.
Each page response is persisted immediately, before parsing, including warm-repeat responses. RAM sampling
starts before server load; available resource peaks and failure outcomes are saved on interruption too.

## 5. Procedure
1. Develop pipelines on **dev** documents only. Record every prompt/rule change in git.
2. Freeze: tag `exp001-freeze-N`; configs, prompt, dataset manifest hash and code commit are
   recorded in each `run.json`.
3. Official run: every pipeline on dev + holdout, all applicable renditions, one pass
   (greedy decoding; determinism checked by re-running 4 documents).
   Latency: first request after load recorded separately; warm repetitions with `--repeats 3` on 4
   dev documents (same server session; output identity across repeats recorded).
4. Score (`omai score`), report (`omai report`), error analysis on `records.jsonl`.
5. Holdout results are reported as obtained, even if worse; no post-hoc tuning on holdout.

## 6. Analysis plan
- Report per pipeline x rendition, plus per layout. Headline numbers on holdout coherent documents;
  dev in appendix; anomaly subset in its own table (fidelity quadrants, flag recall, false alarms
  per coherent document).
- Headline metric: `record_correct` rate, strict end-to-end, coherent documents, per rendition, with 95%
  cluster bootstrap over contents (6 holdout contents: wide intervals; only large differences are
  interpretable). Full fidelity and exact rates are reported next to it.
- Never rank pipelines on a single aggregate; critical error counts are shown next to every
  accuracy figure. Cost/quality shown as separate panels (no dual axes).
- Negative results (e.g. "LLM adds nothing over rules on native PDFs") are first-class findings.

## 7. Validity safeguards
GT generated before rendering; systems read only `docs/`; raw outputs stored before scoring;
scorer validated with injected errors; same documents, prompt, decoding and hardware for all
pipelines; differences in preprocessing are documented per pipeline; runs execute one at a time
with no other GPU workload; all failures kept in denominators (strict view).

Holdout scope: a *content* holdout. Dev and holdout share the four layout templates, so the holdout
does not test unseen layouts; the external GritWorks document is the unseen-layout check. This favours
template-dependent methods: C's header and footer rules were developed on these same four templates, so
its holdout score is an upper bound for unseen layouts and must be reported next to its GritWorks result. Holdout GT is
present in the local repository and sealed procedurally (runner guard + freeze tag); it must not be
opened before the freeze.

Threats: synthetic, generator-specific layouts (mitigated by GritWorks external check);
small n; physiologically incoherent values; mild synthetic scans; single machine; device-level VRAM.

## 8. Feasibility status (2026-11-25, not official)
Pipeline A smoke on 4 dev pages: both models load in 6 GB, honour the schema, return zero rows
on a blank page. Gemma: 96.1% correct / 72.4% exact rows, 1 critical (range), median 25.7 s/page,
peak VRAM 3.3 GB. Qwen: 100% / 96.1%, 0 critical, 38.0 s/page, 4.4 GB.
Source: `experiments/EXP-001/reports/2026-11-25_feasibility-smoke-A/` (generated).

## 9. Open questions
- Q-open-1: Docling version pin and whether its default OCR on Windows needs torch CUDA or runs
  acceptably on CPU.
- Q-open-2: PaddleOCR on Windows (paddlepaddle CPU vs GPU wheel) vs RapidOCR (same PP-OCR models
  via ONNX Runtime) - pick the one that installs reproducibly; document the substitution.
- Q-open-3: whether to cap output length or use a compact output format (decode dominates latency).
- Q-open-4: traceability metric (page/bbox provenance) - contract v0.2?
