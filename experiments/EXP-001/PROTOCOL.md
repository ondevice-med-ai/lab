# EXP-001 - Benchmarking local AI pipelines for clinical laboratory report extraction

Protocol version 1.0 (2026-12-01), the first public version. It consolidates the pre-release drafts written
between 2026-11-25 and 2026-12-01 (internal versions 0.1-0.6, see the lab notebook); all components it uses are
at their first public version too: labsynth v1, prompt v1, output contract `extraction-1`, scorer 1.0.
### Owner decisions (2026-12-01)
- **Q1 is answered by design, not by a row-level heuristic.** The cost of reading is the difference between
  B-textlayer (digital text, no OCR) and B-OCR on the same contents with the same model; the effect of the
  structuring step is the difference between B-OCR and C on the very same OCR artefact. The row-level attribution
  of scorer 1.0 (`scoring/attribution.py`) assigns one cause per row, loses mixed causes and locates rows by
  name prefixes; it stays in the scores as an **exploratory diagnostic** and is not part of any official report
  (section 6).
- **Official attempts are reserved atomically** before any model is loaded; an aborted attempt stays recorded
  and blocks a repeat under the same freeze; `omai report --publication` lists every official attempt under the
  freeze, including configurations not shown in that publication (section 7).
- **Pre-registered official plan:** the seven configurations of batch 1 are listed in the tracked
  `experiments/EXP-001/configs/official-plan.json`; a configuration outside it cannot run on holdout, and no
  official result is published until every planned configuration has a completed or aborted official attempt.
- **Frozen scorer:** each official run records the digests of the scorer code and output schema of the freeze;
  publication accepts only official scores produced by exactly that scorer. A scorer change after the holdout run
  is an amendment: the frozen-scorer results stay the official ones and amended scores are reported next to them,
  labelled post hoc.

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
- Q1. Where do errors originate: reading (OCR/vision) or structuring (row/column assignment)? Answered by
  the paired comparisons B-textlayer vs B-OCR (same model) and B-OCR vs C (same OCR artefact), see section 6.
- Q2. Do generative models introduce errors that deterministic pipelines do not (invented rows,
  normalised units, values from the "Previous" column, invented ranges) and vice versa?
- Q3. How much do layout and rendition (native PDF / clean image / scan) change the ranking?
- Q4. When is an LLM worth its cost: everywhere, nowhere, or only on rows that rules fail (D)?

This is an **exploratory pilot**. No confirmatory hypotheses; observations will motivate
confirmatory tests in later experiments.

## 2. Data
- `datasets/labsynth/v1` (ADR-0002): 16 contents x 4 layouts x 3 renditions; 1,744 GT rows;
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

Prompt: `experiments/EXP-001/prompts/extract-v1.md` (it restricts `inconsistencies` to contradictions), contract `extraction-1` (frozen for the
batch; text pipelines use the same instructions with "attached report" replaced by the text block).
Deterministic pipelines may fill `inconsistencies` with rule-based checks (D uses them to decide
when to call an LLM).

Not in this batch: unconstrained decoding, other quantisations (EXP-004), other models (EXP-002),
fine-tuning (only if error analysis justifies it).

## 4. Measurements
Quality (ADR-0005, scorer 1.0): detection and correct-record P/R/F1; per-field exact/equivalent/
missing/fabricated/wrong (analyte, panel, value, unit, range, flag, comment); **critical error counts**
(value wrong/missing, unit and range wrong/missing/fabricated, misattribution, wrong context) with
subtypes, including printed rows omitted (`row_omitted`) and rows never printed (`row_fabricated`);
flag errors (missing, wrong, fabricated) next to them; omissions, invented and duplicate rows; record levels clinical core / full fidelity / core
exact / row exact; document fields; notes; schema validity; documents all-rows-correct and full
fidelity; page traceability (A only: text pipelines and C send the whole document in one request, so their
rows carry no page); anomaly fidelity and row/panel flag localization; false alarms. Explanations
are retained for optional human review, not automatically judged as clinically correct. Strict
end-to-end (headline) and lenient views; 95% cluster bootstrap by content.

Cost (per run, implemented in `omai run`): model load time (server start -> healthy); first request,
first document and warm per-document / per-page end-to-end time; preprocessing time; in-session warm
repeats; prompt and output tokens and decode tok/s; peak device VRAM with idle baseline and delta;
peak RSS of llama-server and of the whole pipeline process tree (sampled together); model files used,
runtime directory and OCR models, whose sum is the deployment size (the harness Python environment is
reported separately and never added: its size depends on what happens to be installed); model/runtime download
subset separately (total download is unknown without package-download accounting); timeouts, OOM and crashes as
outcomes, with the number of failed jobs and of requests truncated at max_tokens next to the latency medians
(which use successful jobs only). Model file size is not reported as memory. Runs that reuse OCR artefacts carry
the OCR time and OCR process peak of the run that produced them, labelled as such.

Load-time caveat: the runner hashes every model file just before starting the server, so model files are
in the operating-system file cache and reported load times are warm-cache, best-case figures (observed 6-9 s
cached vs 16.9 s uncached for Gemma). A cold-disk measurement (first run after reboot) is optional and, if
done, labelled as such. Other measurement limits: one laptop, GPU temperature and clocks not controlled
(AC power is recorded), configurations run one after another; a request that times out on the client may
keep the single server slot busy, which would slow the next request (timeouts are recorded as failures).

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
- Q1 (origin of errors) by paired comparison on the same contents and rendition-compatible inputs:
  B-textlayer (pdf) vs B-OCR (png) with the same model estimates the cost of reading with OCR instead of a
  digital text layer; B-OCR vs C on the same rendition reads the byte-identical OCR artefact, so their
  difference is due to the structuring step only. The two arms of each pair are shown side by side
  (`record_correct` with its headline interval, critical error counts); no interval for the paired difference
  is computed in this batch, so only large differences are interpreted. B-textlayer (pdf) vs B-OCR (png) is the
  one declared cross-rendition comparison: the png is the rendering of that pdf, so content and layout coincide.
- Row-level OCR/structuring attribution (`scoring/attribution.py`, scorer 1.0) is an **exploratory diagnostic**:
  it is computed and stored in the scores but is not shown in official reports, because it assigns one cause
  per row (mixed causes are lost), locates rows by analyte-name prefix and treats every invented row as a
  structuring error even when the OCR text already contained it. A field-level redesign (mixed causes, rows
  located by layout annotations, OCR-originated inventions) may be developed on dev data and reported later,
  labelled post hoc. An analyte name with a reading error is an error (`analyte_wrong`), never a correct row
  (owner decision, 2026-11-30).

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

Family asymmetries that are part of the design: A reads one page per request, so a panel heading printed
only on page 1 is not visible to A on page 2 (panel accuracy is not in the headline); B and C read the whole
document. C fills result rows only (document fields, row comments and inconsistencies are "not attempted"),
and its header words, footers and qualitative-value vocabulary were written for the labsynth templates.

Failure policy (holdout): a job that fails is a result and stays in every denominator. If OCR fails on a
document (no OCR artefact), every OCR family records that job as failed, so they keep the same job set. If
only the first B-OCR arm's model fails on a document (timeout, invalid JSON), that is that model's result: the
OCR artefact is valid and the other arms still process it. A run is never repeated to replace a worse one:
holdout runs write only to `experiments/EXP-001/runs/official/`; before any model is loaded the runner
creates, with exclusive file creation, a reservation for (freeze commit, configuration) in
`runs/official/_reservations/`, so a second attempt (also a concurrent one) is refused; the reservation records
the run id and ends as `completed` or `aborted` and is never deleted. A repeat needs a new freeze tag and is
reported. `omai report --publication` requires a completed reservation for every official run it shows and lists
every official attempt under the freeze, including aborted ones and configurations not in that publication. It
also refuses official results while a configuration of `configs/official-plan.json` has no completed or aborted
attempt (an arm cannot be dropped by never starting it), and official scores whose scorer code or output schema
differs from the digests frozen in the run's `run.json` (`freeze.scoring`).

Other declared limits: preprocessing time of runs that reuse OCR artefacts is the stored OCR engine time plus
their own artefact loading, while the run that creates them also times integrity bookkeeping (hashing, saving);
the difference is a fraction of a second per document. C drops qualitative values outside its vocabulary
(e.g. urine colour "Dark Yellow" in labsynth) and can promote a line to a panel heading when OCR loses every
cell but the analyte.

Threats: synthetic, generator-specific layouts (mitigated by GritWorks external check);
small n; mild synthetic scans (rotation and noise only: no folds, bleed-through or camera lighting);
reference intervals of one example laboratory, not stratified by sex or age; single machine;
device-level VRAM.

Inconsistency detection is measured under targeted prompting: prompt v1 lists the kinds of internal
contradiction to report (flag vs value and range, implausible or tenfold values, unit vs value, values
that should agree), which are the kinds injected by the generator. Results show whether a model finds
these contradictions when told what to look for; they do not measure unprompted clinical scrutiny,
and the explanations are not judged automatically.

## 8. Feasibility status (not official)
Pipeline A smoke on 4 dev pages: both models load in 6 GB, honour the schema and return zero rows on a
blank page. These smokes and the later development checks of all families are summarised in the lab notebook;
their run directories and reports are not published, and none of them is a benchmark result.

## 9. Open questions
- Q-open-1: Docling version pin and whether its default OCR on Windows needs torch CUDA or runs
  acceptably on CPU.
- Q-open-2 (closed 2026-11-27): RapidOCR 3.10 / ONNX Runtime 1.32, fixed for EXP-001 (ADR-0009).
- Q-open-3: whether to cap output length or use a compact output format (decode dominates latency).
- Q-open-4 (closed): page traceability is scored for A (per-page requests); other families send the
  whole document in one request and report no page (ADR-0005).
