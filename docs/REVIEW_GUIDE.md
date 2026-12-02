# Review guide (state on 2026-12-03, after the official EXP-001 runs)

Review rounds and responses: `docs/review/2026-11-26_response-to-reviews.md`,
`docs/review/2026-11-26_response-to-reviews-round-2.md`.

Suggested order, with what to check and how to verify it yourself.

## 1. Scientific design (30 min)
| Read | Check |
|---|---|
| `experiments/EXP-001/PROTOCOL.md` | questions, pipelines, metrics, holdout procedure, analysis plan |
| `docs/decisions/ADR-0002` | dataset choice (labsynth v1 vs Synthea/OpenMed/MedExtract), sources of intervals, limits |
| `docs/decisions/ADR-0007` | anomaly subset: fidelity vs detection, "correction is never credit" |
| `docs/decisions/ADR-0003`, `ADR-0005` | output contract v1; normalisation rules and error taxonomy |
| `docs/decisions/ADR-0004`, `ADR-0008` | runtime/model choices; external datasets and licences |
| `docs/evidence/2026-11-25-synthetic-generator-evaluation/` | hands-on evaluation of OpenMed and Synthea, coherence audits (scripts + outputs) |

## 2. Data (30 min)
- Open a few `datasets/labsynth/v1/docs/png/*` pages (dev: C001-C006, X001-X002) and the matching
  `gt/*.json`. Check plausibility as a clinician would; anomalies are listed in `gt[...]["anomalies"]`.
- `qa/coherence_report.json`: rule violations per content (none for C*, only anomaly rows for X*).
- `qa/qa_report.json`: every printed GT field read back from the PDF text layer.
- Verify: `uv run omai synth-verify --config datasets/labsynth/v1/config.json`.
- Code: `src/omai/synth/catalog.py` (analytes, intervals, sources), `formulas.py` (citations),
  `content.py` (generation, anomaly injection), `coherence.py` (QA rules), `layouts.py`, `render.py`.

## 3. Scoring (30 min)
- `src/omai/scoring/normalize.py`, `score.py`, `cli.py`, `provenance.py`; tests in
  `tests/test_scoring.py` and `tests/test_provenance.py`
  (each test injects a known error and asserts its classification).
- Verify: `uv run pytest -q`.

## 4. Execution (15 min)
- `src/omai/runner.py` (`omai run`), `src/omai/runtime/llamacpp.py`, `src/omai/fetch.py`,
  run configs in `experiments/EXP-001/configs/`, prompt `prompts/extract-v1.md`.
- `experiments/EXP-001/RUNBOOK.md`: every command, in order.

## 5. Results
`experiments/EXP-001/RESULTS.md` (summary, findings, limitations); machine-generated reports in
`experiments/EXP-001/reports/` (holdout = headline, dev appendix, GritWorks external check); raw runs in
`experiments/EXP-001/runs/{official,dev,external}/`. Verify: `uv run omai report <official runs> --out <new dir>
--publication --dataset datasets/labsynth/v1` must pass and reproduce the tables. Pre-freeze feasibility and
development checks are summarised in `docs/LAB_NOTEBOOK.md`; `tests/fixtures/runs/` holds two run directories used
as test inputs only.

## Known gaps and open items
1. Batch 1 (A, B-textlayer, B-OCR, C) is complete: official runs under `exp001-freeze-1`. D is deferred to batch 2.
2. Clinician review of labsynth v1 is invited, not a prerequisite (owner decision 2026-11-26, PROTOCOL and
   ADR-0002): the dataset and every result stay labelled "not clinically reviewed".
3. True cold-disk load time is not measured (model files may be in the OS cache).
4. Pre-release material (the internal labsynth pilot, feasibility runs, superseded prompts) is not in the
   current tree; it remains visible in the git history, which is published as it is so that the freeze commit
   recorded in every official run can be checked out and verified.
5. Git history was rebuilt locally before any publication (2026-11-25: references to an unrelated
   project removed; 2026-11-26: author/committer/tagger e-mail set to the owner's chosen public address).
6. Linux: tests, dataset determinism and runtime verification pass on WSL2 Ubuntu 22.04; inference needs
   glibc >= 2.38 (Ubuntu 24.04+) and has not been run on Linux yet.
7. Prompt v1 restricts "inconsistencies" to contradictions (false alarms reduced on dev); it is the only
   prompt of EXP-001.
8. B-textlayer results depend strongly on the text extraction mode (layout vs plain); layout is the
   default and is recorded in each run config.
9. B-OCR persists a validated, hashed RapidOCR 3.10/ONNX Runtime artefact and passed a real local dev run.
   C consumes that identical artefact. Both read the same skew-corrected lines (`ocr-lines-1`); before/after
   dev evidence for that fix is in ADR-0009. The OCR engine is fixed for EXP-001 (no error-driven selection).
10. eGFR reference printed as ">60" (better ">=60"): queued for the next labsynth version with the clinician review.
