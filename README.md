# OnDevice Med AI — Research Lab

**Open science for local medical-document AI on modest, consumer-grade hardware.**

Our central research question: **How accurately, reliably and efficiently can openly available AI models and local software process medical documents without relying on cloud inference or high-end computing hardware?**

OnDevice Med AI is an independent, incremental, reproducible research initiative. This repository (`ondevice-med-ai/lab`) is its public experimental lab: benchmark protocols, synthetic datasets, local inference pipelines, independent evaluation tools and published results.

## Research objectives

- Evaluate open-source and open-weight language models, vision-language models, OCR engines and document readers under explicit hardware and resource constraints; check each component's actual licence separately.
- Establish which combinations of models, deterministic methods and quantisation provide the best trade-offs between extraction fidelity, critical errors, latency, memory and deployment footprint.
- Make experiments reproducible with versioned datasets, frozen configurations, independent ground truth, raw outputs and scoring code.
- Investigate robustness across document formats, layouts and hardware profiles, including CPU-only and low-memory configurations where feasible.
- Build evidence and reusable components for privacy-preserving, fully local medical information processing. Future research directions are conditional on experimental findings.

The initial task is faithful extraction of laboratory report data. The research is not restricted to a particular model vendor, and a model-free baseline is essential: a larger model is not automatically a better solution.

This is research software, not a health application or a clinically validated medical device. No real patient documents or clinical decision-making are part of the current benchmark. Model and runtime downloads may require connectivity; inference is local.

## Start here

| If you want to understand… | Read |
|---|---|
| Mission, scope and current research status | This README and [research index](docs/INDEX.md) |
| Agent guidance and evidence hierarchy | [AGENTS.md](AGENTS.md) |
| Compact machine-readable navigation | [llms.txt](llms.txt) |
| The current experiment and planned modular selection | [EXP-001 overview](experiments/EXP-001/README.md) |
| Official findings, caveats and measured configurations | [EXP-001 results](experiments/EXP-001/RESULTS.md) and [full holdout report](experiments/EXP-001/reports/2026-12-02_exp001-holdout/report.md) |
| Dataset and independent ground truth | [LabSynth v1](datasets/labsynth/v1/README.md) |
| Reproduce or critically review the experiment | [Protocol](experiments/EXP-001/PROTOCOL.md), [runbook](experiments/EXP-001/RUNBOOK.md), [review guide](docs/REVIEW_GUIDE.md) |
| Future research directions | [Indicative roadmap](docs/ROADMAP.md) |

## Modular candidate selection

EXP-001 is moving toward two extensible selection tracks: LLMs by input mode and document readers/parsers, followed by a configurable hybrid D. See the [selection programme, component contracts and reporting criteria](experiments/EXP-001/README.md#modular-selection-programme-direction-agreed-2026-12-05). This is the intended next architecture; existing frozen results remain the evidence baseline and the new interfaces are not yet implemented.

## Current focus: EXP-001

**Benchmarking local AI pipelines for clinical laboratory report extraction.**
Four pipeline families read identical synthetic documents and are scored independently against the same
ground truth:

![EXP-001: inputs, four pipeline families, shared OCR artefact and independent scoring](docs/assets/exp-001/exp001-workflow.png)

**Design, results table and how to read them: [`experiments/EXP-001`](experiments/EXP-001/).**

**Results (holdout, official), in short:** On synthetic
reports with layouts its rules were written for, a plain OCR + rules pipeline read about 91% of rows fully correctly in
about 4 s per report on CPU; small local LLMs (Gemma 4 E2B, Qwen3.5-4B) reached 77-97% in 32-59 s per report (medians) on a 6 GB laptop GPU,
with overlapping intervals. Reading the native PDF text beat OCR on the page image. Limitations and next tests:
[`experiments/EXP-001/RESULTS.md`](experiments/EXP-001/RESULTS.md).

| Family | Path |
|---|---|
| A - Multimodal | page image -> vision-language model -> structured JSON |
| B - OCR + LLM | document -> OCR / layout parser -> text -> language model -> JSON |
| C - Specialised parser | document -> parser / OCR -> deterministic rules -> JSON |
| D - Hybrid | rules first, selective LLM calls only where rules fail validation |

Protocol: [`experiments/EXP-001/PROTOCOL.md`](experiments/EXP-001/PROTOCOL.md) - Runbook: [`experiments/EXP-001/RUNBOOK.md`](experiments/EXP-001/RUNBOOK.md) - Review guide: [`docs/REVIEW_GUIDE.md`](docs/REVIEW_GUIDE.md) -
Status: labsynth v1 built (cited reference intervals, formula-coherent derived analytes,
labelled anomaly subset), scorer 1.0 with injected and adversarial regression tests, runner with job ledger
and atomic reservation of official runs, pipelines A, B-textlayer, B-OCR and conservative C-ocr-rules runnable
(batch 1 = A + B-textlayer + B-OCR + C); protocol 1.0; official runs completed under `exp001-freeze-1` (2026-12-02).
See [`docs/LAB_NOTEBOOK.md`](docs/LAB_NOTEBOOK.md).

## MedGemma 2 follow-up

This follow-up is reported separately from the original frozen EXP-001 results. The figures below are a README-level summary; consult the corresponding versioned run and scoring artefacts before treating them as independently reproducible evidence.

We tested MedGemma 2 E4B (`UD-IQ2_M`) locally on the same synthetic LabSynth v1 holdout used for the
[original benchmark](experiments/EXP-001/RESULTS.md). With native PDF text as input, it read **653 of 656
rows correctly (99.5%)** across 24 reports, with a warm median of **52 seconds per report**.

**Blank-page control.** With direct vision input, MedGemma returned **47 fabricated result rows** on a
blank page. The PDF-text and OCR-text paths returned **zero result rows** on their empty-input controls.
All three paths fabricated three document fields. The control was scored separately from the reports
above.

## Repository map

```
src/omai/              Python package (CLI: `uv run omai ...`)
  synth/               labsynth generator: content (+ formulas, anomalies) -> ground truth -> PDF/PNG/scan -> QA
  scoring/             output contract validation, normalisation, alignment, error taxonomy
  runtime/             llama.cpp server lifecycle + resource sampling
  runner.py, rules.py  `omai run` (A, B-textlayer, B-OCR, C-ocr-rules), deterministic C parser
  fetch.py             pinned model/runtime downloads with sha256
  external/            adapters for external datasets (GritWorks)
  report.py            scores -> results.json/csv, figure.png, report.md, report.html
  schemas/             output contract (JSON Schema) shared by all pipelines
datasets/labsynth/     versioned synthetic datasets (config, GT, documents, manifest, QA)
experiments/EXP-001/   protocol, runbook, configs, prompt, runs (official, dev, external), reports, RESULTS.md
docs/                  decisions (ADRs), roadmap, environment, prior work, lab notebook
tests/                 generator tests + scorer tests with known injected errors (fixtures: test inputs only)
```

## Reproduce

Requirements: Windows/Linux/macOS, [uv](https://docs.astral.sh/uv/), Python 3.12 (uv installs it).
Model runtimes are only needed for inference (see `experiments/EXP-001/configs/`).

```bash
uv sync --frozen                          # core dependencies, exactly as locked
uv run pytest                             # generator + scorer validation
uv run omai synth-verify --config datasets/labsynth/v1/config.json   # dataset rebuilds bit-identically
uv run omai score <run_dir> --dataset datasets/labsynth/v1           # (re)score raw predictions
uv run omai report <run_dir>... --out <new_dir> --title "..." --publication --dataset datasets/labsynth/v1
uv run omai env                           # environment snapshot (stored in every run)
```

For the local model-to-PNG integration check, follow the runbook. B-OCR is an optional stack installed
with `uv sync --frozen --extra ocr`; scoring and reporting do not require it.

## Principles

- Synthetic data only: no real patient documents.
- Local inference only. Downloads of weights/runtimes are allowed; remote inference is not.
- Development uses the dev split only; the holdout is run once, on frozen configurations from a tagged
  commit. Frozen datasets, prompts and configs are versioned, never changed in place.
- Weaknesses of a model or engine are reported, not used to select alternatives on the same data.
- Ground truth is generated *before* rendering and never shown to a system under test.
- Raw outputs are stored unmodified and scored separately; nothing is repaired silently.
- Transcription, normalisation and clinical interpretation are kept distinct.
- Critical errors (wrong value, unit, reference range, analyte attribution) are always
  reported as counts, never hidden inside an aggregate score.
- Negative results are results.
- Every published number, table and figure is generated from versioned data
  (`omai report`); a human reviews before publication.

## Licensing

Code: Apache-2.0 ([LICENSE](LICENSE)). Original datasets, ground truth, reports, figures and
documentation: CC BY 4.0 ([LICENSES/CC-BY-4.0.txt](LICENSES/CC-BY-4.0.txt)). Third-party
models, code and data keep their own licenses. Details: [LICENSING.md](LICENSING.md).

## Disclaimer

Research software on synthetic data. Not a medical device, not validated for clinical use,
not a source of medical advice. Reference intervals in the synthetic data are illustrative.
