# Lab notebook

Chronological, newest first. Each entry: what was done, what was observed, what changed.

## 2026-11-26 (later) - Second review round; scorer 0.4

Reviewer 1: ready once B-OCR and C exist. Reviewer 2: fourteen findings, all reproduced; mapping in
`docs/review/2026-11-26_response-to-reviews-round-2.md`.

Done: inclusive/exclusive bounds; core vs row exact; two-level, one-to-one anomaly detection; reconciled
strict headline split by (split, rendition); reliability details table; first request vs first document;
process-tree RSS, Python env size, download size, decode tok/s; stale-score refusal; holdout runs complete
only; runtime extra files rejected; pytest temp outside the repo; `uv sync --frozen`; CI workflow;
labsynth v0.1 removed from the main branch (tag `labsynth-v0.1`).

Linux (WSL2 Ubuntu 22.04): tests pass; dataset rebuild byte-identical for PDF/GT, rasters differ (150 warnings);
runtime verification needed symlink support (fixed); official Linux llama.cpp build needs glibc >= 2.38, so
inference did not start on 22.04 (ledger recorded the job as not_run).

Git history rewritten locally: author/committer/tagger e-mail set to the owner's public address.

Observed in a check run: Gemma again invents three document fields on the blank control page; a load
time of 16.9 s when model files were not in the OS cache (vs 6-9 s before) - cold-disk effects are real
and not yet controlled.

## 2026-11-26 - First independent review round; scorer 0.3, runner ledger, prompt v0.3, new report

Two independent reviews (R1: ready after fixes; R2: not ready for official runs). Every finding was
reproduced before acting; mapping of findings to actions: `docs/review/2026-11-26_response-to-reviews.md`.

Done
- Scorer 0.3.0: identity-only alignment; critical taxonomy with missing/fabricated fields and context;
  full-fidelity record and document metrics; unambiguous dates only; ranges with trailing units;
  conservative misattribution; panel-level inconsistency matching; job ledger; cluster bootstrap CI.
- Runner: ledger + terminal record per job; preprocessing/inference/end-to-end timing per document and
  per page; `--repeats` in the same session; blank/empty negative control (rows and document fields);
  source pages of rows (A); runtime manifest re-verified every run; disk and VRAM delta; Linux config.
- Report rewritten (strict headline per rendition with CI, anomaly, layout and cost tables).
- FHIR sources versioned with a test that checks every catalogue interval against them.
- Prompt v0.3 (narrow definition of inconsistencies).

Observed (dev, 6 single-page docs, png, prompt v0.3, `--repeats 2`)
- Qwen3.5-4B: 173/173 rows correct, 0 critical; anomalies 10/10 faithful, 8 flagged; false alarms 25 -> 7
  (13 -> 2 on coherent docs) vs prompt v0.2.
- Gemma 4 E2B: 163/173 correct, 3 critical (urinalysis column shifts: flag "A" in the unit, "/HPF" in the
  range); anomalies 9/10 faithful, 0 flagged, 1 dropped flag (other_error). On the blank page it returns no
  rows but invents a lab name ("Unknown") and dates.
- Repeats produced byte-identical outputs; page traceability 100%.

Issues

## 2026-11-25 (evening) - labsynth v0.2, anomaly subset, runner, external smoke adapter

Owner decisions: 80/20, no physiological simulator; cited formulas and open reference intervals;
labelled implausible subset with fidelity and detection scored separately; external datasets
reported separately; owner reviews everything and launches official runs.

Done
- Evaluated Synthea's added value and pre-generated sets (ADR-0002): not adopted for EXP-001.
- Reference intervals from HL7 FHIR R4 CC0 examples (+ ADA/KDIGO decision limits); analytes without
  an open source dropped. Derived analytes computed with cited formulas (`formulas.py`).
- Coherence QA gate; anomaly injection (6 types, no shared rows); contract and prompt v0.2
  (`inconsistencies`); scorer 0.2.0 (prior_correction, anomaly quadrants, false alarms).
- labsynth v0.2 built: 64 docs, 1,744 rows, 80 anomaly instances; 8,146 PDF/GT field checks pass;
  bit-identical rebuild. v0.1 generator preserved at tag `labsynth-v0.1`.
- GritWorks adapter (pinned revision, sha256, not redistributed). Finding: its "clean" PDF has no
  content text layer, so it is exposed only as images; lab name added by the adapter (visually verified).
- `omai run` (A and B-textlayer), `omai fetch-runtime`, `omai fetch-model`, runbook, review guide.

Observed (feasibility, 6 dev docs + blank, v0.2, prompt v0.2)
- Gemma 4 E2B: 165/173 rows correct, 149 exact, 0 critical errors; anomalies 10/10 transcribed
  faithfully, 0 flagged; 0 inconsistency items on coherent docs.
- Qwen3.5-4B: 173/173 correct, 172 exact, 0 critical; anomalies 10/10 faithful, 8 flagged; but 34
  inconsistency items, 25 not matching an anomaly (13 on 4 coherent docs): it lists merely abnormal
  values and sometimes reasons wrongly (calls MCV 76.5 "within 80-98"). Median 61 s/page vs 33 s for Gemma.
  Report: `experiments/EXP-001/reports/2026-11-25_feasibility-smoke-A-v0.2/`.
- Prompt v0.2 does not distinguish "abnormal" from "inconsistent"; refining it is a dev-phase decision
  left to the owner (not changed).

Runner verification (`.tmp`, not committed): A on a 2-page scan merges pages correctly; errors were
reference ranges shifted from the neighbouring row and the page-2 column header extracted as a row.
B-textlayer: plain pdfium text merged empty-flag columns into units (26/56 correct, 30 critical);
column-preserving layout text (now the default, `text_mode` in the run config): 54/56, 0 critical.
GritWorks external (A, Gemma): 48/48 rows exact on clean and low-light images. Holdout guard refuses
runs without `--allow-holdout`.

## 2026-11-25 (later) - Generator choice re-opened; labsynth v0.1 fails clinical coherence

Owner feedback: prefer building the public dataset on existing third-party work; question whether
duplicate blood/urine analyte cases are clinically sensible.

Done
- Installed and ran OpenMed 3.3.0 and Synthea (master 2026-11-20); reviewed MedExtract Lab
  Generator. Evidence and scripts: `docs/evidence/2026-11-25-synthetic-generator-evaluation/`.
- Audited cross-analyte coherence of labsynth v0.1 and of Synthea output with the same checks.

Observed
- The earlier rejection of OpenMed was based on documentation only; the hands-on check confirms
  it has no lab-report generator (its `lab_report` fixture is one hard-coded test), but its lab
  parsers are reusable.
- labsynth v0.1: blood and urine panels co-occur realistically, but values are independent:
  WBC differential sums 66-157%, red-cell indices inconsistent in 6/7 reports, "LDL (calc)" not
  computed, urine dipstick vs microscopy inconsistent in 2/5 checks. Not publishable as realistic.
- Synthea has the same defect class (red-cell indices 71/89, globulin 45/54, constant urinalysis).

Changed
- labsynth v0.1 marked as an internal engineering pilot (README); ADR-0002 status set to
  "under revision". No official EXP-001 run had used it.

## 2026-11-25 - Repository initialised; labsynth v0.1; scorer; pipeline-A feasibility smoke

Done
- Reviewed the brief and external resources: Gemma 4 E2B card + Unsloth GGUF, Qwen3.5-4B GGUF, OpenMed fixtures/renderer,
  GritWorks sample, Docling, PaddleOCR, RapidOCR, llama.cpp releases + multimodal docs,
  ClinOCR-Bench abstract/repo, Soma site.
- Decisions ADR-0001..0006.
- Built `labsynth v0.1`: 48 documents, 1,064 GT rows, 4 layouts, 3 renditions; QA 5,365 field
  checks, 0 failures; `synth-verify` 327/327 files bit-identical on rebuild.
- Scorer v0.1.0 with injected-error tests (43 tests pass).
- Downloaded llama.cpp b12686 (CUDA 12.4) and Gemma 4 E2B UD-Q4_K_XL + mmproj F16.
- Feasibility smoke, pipeline A, 4 dev pages + blank control, both models
  (`experiments/EXP-001/reports/2026-11-25_feasibility-smoke-A/`).

Observed
- Both models fit in 6 GB (peak device VRAM: Gemma 3,273 MiB; Qwen 4,355 MiB) at ctx 16k with
  image cap 1,120 tokens. Load: 8.6 s / 6.0 s (files likely in OS cache - not a true cold disk load).
- Gemma E2B: 73/76 rows correct, 55/76 exact; errors: missed `LL` and `A` flags, one column
  shift (flag "A" written as reference range), one fabricated `H` flag; transcription
  "normalisations" (`fl` for `fL`, `10^3/uL` for `10*3/uL`, dropped `%` in analyte names).
- Qwen3.5-4B: 76/76 correct, 73/76 exact; ~1.5x slower (decode 45 vs 69 tok/s).
- Both returned zero rows on a blank page.
- Decode of verbose JSON (900-2,100 tokens) is ~70% of wall time; prefill of the image ~1-2 s.

Issues / deviations
- Qwen smoke `idle_vram_mib_before_load` is null: nvidia-smi sampler started too late (fixed in
  the script afterwards; the run was not repeated).
- The QA contact sheet shows thumbnails of all 48 first pages, holdout included; it was viewed
  only to check rendering. No prompt or rule had been developed. Future contact sheets should be
  split by split.
- Load times were measured with model files probably in the OS file cache; true cold-disk load
  needs a reboot or cache flush and is not claimed.
- Absolute paths in the two smoke `run.json` files and server logs were redacted after the run
  (home directory -> `~`, repository root -> `<repo>`); scores and the report were regenerated.
  Predictions were not touched. Redaction is now automatic (`omai.envinfo.redact_home`).
