# Response to the second review round (2026-11-26)

Reviewed state: tag `review-round-2`. Reviewer 1: ready once B-OCR and C exist, three minor points.
Reviewer 2: not ready (B-OCR/C missing, as decided), plus fourteen findings. Every finding was reproduced
before acting; "verified" means reproduced locally.

## Fixed

| # | Finding | Verified | Action |
|---|---|---|---|
| R2-2 | `>60` and `>=60` treated as equivalent | yes | `Range` carries inclusive/exclusive bounds; a changed bound type is `range_wrong` (critical). Test. |
| R2-3 | Strict headline: 0% correct with zero omissions/errors for schema-invalid jobs | yes (by code) | Headline reconciles: `correct + incorrect + omitted + rows_in_failed_jobs = gt_rows`; error counts only from scored jobs, labelled as such. Test with a schema-invalid rendition. |
| R2-4 | Report could merge dev and holdout in one headline row | yes (by code) | Headline key is (configuration, split, rendition); a report mixing splits shows a warning. Test. |
| R2-5 | Pipeline RAM, Python env, download, throughput missing | yes | Runner samples the RSS of the whole process tree (runner + llama-server + children) together; records Python environment size and total download of pinned artefacts; report adds median decode tok/s and output tokens per page. |
| R2-6 | "First request" could be the whole first multi-page document | yes (by code) | `first_request_s` = the single first request; `first_document_s` reported separately. Test. |
| R2-7 | `record_exact` ignored panel and comment | yes | Split into `record_core_exact` and `record_row_exact`; analyte status added to field aggregates. Test. |
| R2-8 | Report omitted computed metrics | yes | New "reliability details" table: detection and correct-record P/R/F1, duplicates, flags missing/fabricated, panel/comment rates, documents all-rows-correct / full-fidelity, page traceability, score verification status. |
| R2-9 | Panel-level items saturated anomaly detection | yes (5/5 with generic items) | Two levels never merged: `flagged` (specific) and `flagged_panel_only`; one-to-one item assignment; extra items `redundant`. Tests. |
| R2-10 | Report could publish stale scores | yes (by code) | Scorer records sha256 of ledger, predictions, schema and its version; report refuses mismatches ("stale scores") and labels legacy scores. Test. |
| R2-11 | Holdout allowed partial runs after the freeze | yes (by code) | Holdout runs refuse `--docs`, `--limit`, `--renditions` and `--repeats`. Tests. |
| R2-13 | Docs not realigned (scorer version, pending decision, ADR-0006, ADR-0007) | yes | README, runbook, ADR-0005/0006/0007 updated. |
| R2-14 | Runtime manifest ignored extra files; `uv sync` not frozen; no CI | yes | Extra runtime files are rejected; `uv sync --frozen` in README/runbook; GitHub Actions workflow (ruff, pytest, synth-verify) for when the repository is published. Test for injected runtime file. |
| R1-1 | Flaky test on Windows in repo-local pytest temp dir | partially (cleanup error seen by R2) | pytest base temp is now a fresh unique directory outside the repository per session (`tests/conftest.py`). |

## Not changed (by decision or pending)
- R2-1 B-OCR and C missing: next step after the OCR pre-test (owner decision, batch 1).
- R2-12 clinical review and eGFR `>=60`: queued for labsynth v0.3 (no clinician available now).
- R1-3 / R2 git identity: settled by the owner; author, committer and tagger e-mail rewritten in the local history (2026-11-26).
- R2 Linux test (WSL2 Ubuntu 22.04, RTX 4050 visible): `uv sync --frozen`, ruff and all tests pass;
  `synth-verify` rebuilds the dataset with 0 strict mismatches (PDF and GT byte-identical to Windows) and 150
  raster warnings (PNG/JPEG differ across OS, confirming that rasters must be versioned); runtime download
  and verification pass after a fix (symbolic links of the Linux `.so` files are now part of the manifest).
  Inference could not run: the official Linux build requires glibc >= 2.38 (Ubuntu 24.04+). The failure also
  exercised the job ledger: the crashed job was recorded as `not_run` and kept in the denominator.

## Owner questions raised by reviewer 2 that were settled by default (reversible)
- `>60` vs `>=60` always different in fidelity metrics: yes (transcription principle).
- Panel-level detection: reported as a separate, weaker result; never counted as specific detection.
- Partial holdout runs: technically blocked.
- Python environment: recorded separately from the model deployment (relevant for in-process OCR).
