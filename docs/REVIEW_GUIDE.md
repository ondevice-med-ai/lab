# Review guide (state on 2026-11-30, before any official run)

Review rounds and responses: `docs/review/2026-11-26_response-to-reviews.md`,
`docs/review/2026-11-26_response-to-reviews-round-2.md`.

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
- `src/omai/scoring/normalize.py`, `score.py`, `cli.py`, `provenance.py`; tests in
  `tests/test_scoring.py` and `tests/test_provenance.py`
  (each test injects a known error and asserts its classification).
- Verify: `uv run pytest -q`.

## 4. Execution (15 min)
- `src/omai/runner.py` (`omai run`), `src/omai/runtime/llamacpp.py`, `src/omai/fetch.py`,
  run configs in `experiments/EXP-001/configs/`, prompt `prompts/extract-v0.3.md`.
- `experiments/EXP-001/RUNBOOK.md`: every command, in order.

## 5. Results so far (feasibility only, not official)
`experiments/EXP-001/runs/feasibility/` and `reports/2026-11-25_feasibility-smoke-A/` (v0.1 data).
v0.2 smokes: `reports/2026-11-25_feasibility-smoke-A-v0.2/` (generated from the two `*_smoke-A_*`
run directories dated 20261125T14*Z).

## Known gaps and open items
1. Pipelines A, B-textlayer, B-OCR and C-ocr-rules are runnable; D is deferred. Official runs wait for
   the shared-OCR dev check, human review and freeze.
2. Clinician review of a sample of labsynth v0.2 reports is required before publication.
3. True cold-disk load time is not measured (model files may be in the OS cache).
4. labsynth v0.1 was removed from the main branch (kept at tag `labsynth-v0.1`). Its blobs remain in the
   local git history; the published history will be squashed or rebuilt at publication time.
5. Git history was rebuilt locally before any publication (2026-11-25: references to an unrelated
   project removed; 2026-11-26: author/committer/tagger e-mail set to the owner's chosen public address).
6. Linux: tests, dataset determinism and runtime verification pass on WSL2 Ubuntu 22.04; inference needs
   glibc >= 2.38 (Ubuntu 24.04+) and has not been run on Linux yet.
7. Prompt v0.3 narrows "inconsistencies" (false alarms reduced on dev); further prompt iteration is a
   dev-phase decision before freezing.
8. B-textlayer results depend strongly on the text extraction mode (layout vs plain); layout is the
   default and is recorded in each run config.
9. B-OCR persists a validated, hashed RapidOCR 3.10/ONNX Runtime artefact and passed a real local dev run.
   C consumes that identical artefact. Both read the same skew-corrected lines (`ocr-lines-0.2`); before/after
   dev evidence for that fix is in ADR-0009. The OCR engine is fixed for EXP-001 (no error-driven selection).
10. eGFR reference printed as ">60" (better ">=60"): queued for labsynth v0.3 with the clinician review.
