# Review guide (state on 2026-11-25, before any official run)

Suggested order, with what to check and how to verify it yourself.

## 1. Scientific design (30 min)
| Read | Check |
|---|---|
| `experiments/EXP-001/PROTOCOL.md` | questions, pipelines, metrics, holdout procedure, analysis plan |
| `docs/decisions/ADR-0002` | dataset choice (labsynth v0.2 vs Synthea/OpenMed/MedExtract), sources of intervals, limits |
| `docs/decisions/ADR-0007` | anomaly subset: fidelity vs detection, "correction is never credit" |
| `docs/decisions/ADR-0003`, `ADR-0005` | output contract v0.2; normalisation rules and error taxonomy |
| `docs/decisions/ADR-0004`, `ADR-0008` | runtime/model choices; external datasets and licences |
| `docs/evidence/2026-11-25-synthetic-generator-evaluation/` | hands-on evaluation of OpenMed and Synthea, coherence audits (scripts + outputs) |

## 2. Data (30 min)
- Open a few `datasets/labsynth/v0.2/docs/png/*` pages (dev: C001-C006, X001-X002) and the matching
  `gt/*.json`. Check plausibility as a clinician would; anomalies are listed in `gt[...]["anomalies"]`.
- `qa/coherence_report.json`: rule violations per content (none for C*, only anomaly rows for X*).
- `qa/qa_report.json`: every printed GT field read back from the PDF text layer.
- Verify: `uv run omai synth-verify --config datasets/labsynth/v0.2/config.json`.
- Code: `src/omai/synth/catalog.py` (analytes, intervals, sources), `formulas.py` (citations),
  `content.py` (generation, anomaly injection), `coherence.py` (QA rules), `layouts.py`, `render.py`.

## 3. Scoring (30 min)
- `src/omai/scoring/normalize.py`, `score.py`, `cli.py`; tests in `tests/test_scoring.py`
  (each test injects a known error and asserts its classification).
- Verify: `uv run pytest -q`.

## 4. Execution (15 min)
- `src/omai/runner.py` (`omai run`), `src/omai/runtime/llamacpp.py`, `src/omai/fetch.py`,
  run configs in `experiments/EXP-001/configs/`, prompt `prompts/extract-v0.2.md`.
- `experiments/EXP-001/RUNBOOK.md`: every command, in order.

## 5. Results so far (feasibility only, not official)
`experiments/EXP-001/runs/feasibility/` and `reports/2026-11-25_feasibility-smoke-A/` (v0.1 data).
v0.2 smokes: `reports/2026-11-25_feasibility-smoke-A-v0.2/` (generated from the two `*_smoke-A_*`
run directories dated 20261125T14*Z).

## Known gaps and open items
1. Pipelines B-OCR (Docling/PaddleOCR/RapidOCR), C and D are not implemented; A and B-textlayer are.
2. Clinician review of a sample of labsynth v0.2 reports is required before publication.
3. Latency repetitions are manual (see runbook); true cold-disk load time is not measured.
4. labsynth v0.1 (internal pilot) is still in the repository for the first smoke's reproducibility
   (~39 MB); decide whether to keep it in the public repository.
5. Git history: the first commit contains references to an unrelated private project that were later
   removed from the files; commits are authored with an institutional e-mail address. Decide before
   publishing (rewrite history, publish a fresh squashed history, or keep).
6. The pinned runtime config is Windows-only; Linux users must add their asset (runbook step 0).
7. Prompt v0.2 asks for "inconsistencies" but does not say that merely abnormal values are not
   inconsistencies; Qwen produced many such items (false alarms). Decide during dev iteration
   whether to refine it (new prompt version) before freezing.
8. B-textlayer results depend strongly on the text extraction mode (layout vs plain); layout is the
   default and is recorded in each run config.
