# Data inventory for EXP-001 communication

Paths are relative to a run directory `experiments/EXP-001/runs/<kind>/<run_id>/` unless stated. Inspected on dev runs only.

## Where things are

| Source | Content |
|---|---|
| `results.json` (from `omai report`) | `tables.headline` (per configuration x rendition: jobs, jobs_scored, failed, gt_rows, correct/incorrect/omitted, `correct_pct`, `correct_pct_ci` as text "est [lo-hi]", full fidelity, core/row exact, all `critical_*` counts, flag errors, hallucinated, duplicates, blank control), `anomalies`, `layouts` (lenient, per layout), `details`, `cost` (per configuration), `notes`, `runs`, `provenance` |
| `scores/aggregate.json` | strict and lenient aggregates (overall, by rendition/layout/content_kind), `uncertainty` (estimate, ci95, n_clusters, resamples, seed; overall and by rendition) |
| `scores/records.jsonl` | one row per GT row or unmatched prediction: field statuses, `record_correct`, `critical` list, `gt`, `pred`, `page_correct` |
| `scores/documents.jsonl` | per document: counts, critical counts, page checks |
| `scores/anomalies.jsonl` | per anomaly: type, transcription class, `row_flagged`, `panel_flagged`, `flag_item` |
| `run.json` | configuration, model/runtime hashes, server args, decoding, environment (CPU, RAM, GPU, OS), measurements (disk, VRAM, RSS, load time) |
| `jobs.json` | job ledger (`jobs`, `repeats`) in run order |
| `predictions/<doc>__<rendition>.json` | status, parsed output, `pages[]` (per request: `wall_s`, `t0`, `t1` monotonic, `usage`, `timings` prefill/decode ms and tok/s, VRAM and RSS peaks, `phase`), `timing` (`preprocess_s`, `inference_s`, `end_to_end_s`, `end_to_end_s_per_page`, `first_request_after_load`, `warm_repeats_inference_s`), `repeats_outputs_identical`, `row_pages` |
| `responses/*.json` | raw per-page/attempt responses saved before parsing, including warm repeats |
| `controls/` | blank-page control |
| `llama-server.log` | server log (not used) |

## By figure

| Figure | Fields | Status |
|---|---|---|
| 0 Workflow | `configs/official-plan.json`, PROTOCOL.md section 3, `run.json` model ids and OCR/runtime versions | complete (static) |
| 1 Accuracy matrix | headline: `correct_pct`, `correct_pct_ci`, `correct`, `gt_rows`, `jobs_failed_or_invalid`, critical counts | complete. The CI is stored as a string in `results.json`; numeric `uncertainty.by_rendition` exists per run in `aggregate.json`. **Suggest** numeric `ci_lo/ci_hi` columns in `results.json` |
| 2 Latency (seconds per page) | per-prediction `timing.end_to_end_s_per_page`, `first_request_after_load`, `status` | **Not in `results.json` by rendition**: `tables.cost` is per configuration only. Computed by `omai_data.latency_table()` from predictions (same rule as `cost_row`: warm, successful). **Suggest** `cost_by_rendition` table with median, quartiles, n |
| 3 Trade-off | Figure 1 + Figure 2 values for the same configuration x rendition | complete after the suggested table; currently joined in the renderer |
| 4 Paired | headline rows of B-text (pdf), B-OCR (png, scan), C (png, scan) | complete. Pairing is design-based; no paired interval exists (as protocol) |
| 5 Robustness | headline rows png and scan | complete |
| 6 Critical errors | `critical_*` and `flag_*` columns, `rows_in_failed_jobs` | complete. Counts exclude failed jobs (documented) |
| 7 Anomaly | `tables.anomalies`: `n`, `faithful`, `row_flagged`, `panel_flagged`, `false_alarms_per_coherent_doc`, `corrected_silently` | complete but **pooled over renditions** (PNG+Scan; B-text has PDF only). Fidelity and detection per rendition are now computed from `anomalies.jsonl` (`omai_data.anomaly_by_rendition()`); false alarms per rendition are not tabulated, so they are shown pooled and labelled. **Suggest** per-rendition anomaly table |
| 8 Document reliability (new) | `scores/documents.jsonl`: `doc_id`, `content_kind`, `status`, `schema_valid`, `n_gt`, `n_record_correct` | complete; read by `omai_data.doc_reliability()`. **Suggest** a `documents_below_threshold` table in `omai report` (k below 50%, N, ids, failed). Failed jobs have `n_record_correct = 0` in the file |
| 9 Cost table | `tables.cost` | complete |

## Video

Available: per-job `end_to_end_s`; OCR phase (`preprocess_s`; for the second B-OCR arm and for C this is the OCR time stored in the shared
artefact plus loading, not a fresh measurement); per-request `wall_s`, `t0`, `t1` (monotonic clock, comparable within a run only),
prefill and decode milliseconds, completion tokens, first-request flag; parsed output and its row-level scoring (`records.jsonl`).
Per-page responses exist (A: one request per page; others one request per document). Not available: intermediate or streamed output,
token timestamps, wall-clock start time per job (only the run start `started_utc`), per-job GPU utilisation or power.
Consequence: the replay can show elapsed time, the OCR phase, per-request spans and completion; rows appear only at completion.

## Gaps for future experiments (no change to the frozen benchmark)

1. Latency, memory and decode speed per configuration x rendition in `results.json` (currently per configuration).
2. Numeric CI fields in the headline table, not only a formatted string.
3. Anomaly table per rendition.
4. Optional: wall-clock job start/end timestamps per job and, if streaming is enabled in a future runner, first-token and token timestamps.
5. Optional: GPU utilisation/power/temperature sampling (clock state is declared uncontrolled).
6. A manifest of display names and families (labels, model, family, marker) so renderers do not hard-code them; here `theme.CONFIGS` does it.
7. Page images of holdout documents must stay sealed until after publication of the official results (video scene 2).
8. Machine-readable list of failed job ids per run (available from the ledger, not in `results.json`).

## Verification notes

- Dev headline table reconciles (`correct + incorrect + omitted + rows_in_failed_jobs = gt_rows`; 632 per cell).
- Warm-latency rule: first request after load excluded only within the PNG/PDF rendition where it occurs (the first job of each run); the scan rendition then has no excluded job. n per cell is printed in the scientific latency figure.
- Dev scores are legacy-free (`publication_eligible` true for all seven runs).

## Revision 2026-12-02: additions to `omai report` results.json (reference implementations in scripts/omai_data.py)

Graphics should read one validated source. The renderer currently computes these from raw files; they should become `results.json` tables (the scripts are the reference implementation and can serve as golden values):

| Value | Reference function | Source fields |
|---|---|---|
| Seconds per report (median, quartiles, n, failed) per configuration x rendition; OCR phase seconds | `latency()` | `predictions/*.json` `timing.end_to_end_s`, `preprocess_s`, `first_request_after_load`, `status` |
| Seconds per GT row (median over documents; denominator = GT rows of the document) | `latency()` `row_median` | the above + `scores/documents.jsonl` `n_gt` |
| Latency fit `time = intercept + slope x GT rows` per configuration x rendition (descriptive) | `latency()` `intercept`, `slope` | same |
| Numeric CI bounds (`ci_lo`, `ci_hi`) next to `correct_pct_ci` | `headline()` (parses the string) | `scores/aggregate.json` `uncertainty` |
| Per-rendition anomaly table: n, faithful, corrected, other, flagged, **false alarms per input** | `anomaly_split()` (false alarms per input not yet derivable: only pooled in `tables.anomalies`) | `scores/anomalies.jsonl`, `documents.jsonl` `inconsistencies` |
| Documents below the 50% threshold (k, N, ids, failed) per configuration x rendition | `doc_reliability()` | `scores/documents.jsonl` |
| Strict record_correct by layout L1-L4 per configuration x rendition (current `tables.layouts` is lenient and pooled over renditions) | `layout_strict()` | `scores/documents.jsonl` |
| Blank-control fields (rows and document fields fabricated) as a table | `blank_control()` | `tables.headline` columns (already present) |
| External (GritWorks) result next to the layout table | `external()` | `runs/external/*/scores/documents.jsonl` |
| Per-request spans for the replay: reconstructed row times | `video_frames.build_lane()` | `pages[].t0`, `timings.prompt_ms`, `timings.predicted_ms`, raw output text, `row_pages` |

Observations from this revision: A-Qwen whole-document failures are visible only per document (Figure 8); dev has two documents at exactly 50% (A-Gemma scan); documents have 9 to 32 ground-truth rows; seconds per page depends on page count and row count (decode time scales with rows), hence the primary unit seconds per report plus the fit.
