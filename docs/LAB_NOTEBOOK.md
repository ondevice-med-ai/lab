# Lab notebook

Chronological, newest first. Each entry: what was done, what was observed, what changed.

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
