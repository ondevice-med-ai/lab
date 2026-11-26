# Response to the first two independent reviews (2026-11-26)

Reviewer 1 verdict: ready after fixes. Reviewer 2 verdict: not ready for official runs. Each finding was
checked before acting; "verified" means the claim was reproduced locally.

## Fixed

| # | Finding (reviewer) | Verified | Action |
|---|---|---|---|
| 1 | Alignment used value/unit agreement, i.e. the fields it then evaluates (R2) | yes | Scorer 0.3.0: alignment uses identity and context only (name tier, panel, relative order). Test: all values wrong -> rows still aligned. |
| 2 | `record_correct` / `document_perfect` ignored context, metadata, notes, schema (R2) | partly (lab/notes/schema not in `document_perfect`) | `record_correct` now requires panel context when the analyte name is ambiguous; new `record_full_fidelity` (name, panel, comment) and `document_full_fidelity` (schema, metadata, notes, no extra rows); `document_perfect` renamed `all_rows_correct`. |
| 3 | Missing/fabricated value, unit, range not critical (R2) | yes | Critical taxonomy: `value_wrong/missing`, `unit_wrong/missing/fabricated`, `range_wrong/missing/fabricated`, `misattribution`, `context_wrong`. |
| 4 | Crashes/missing jobs could leave the denominator (R2) | yes (by code reading) | Runner writes `jobs.json` (ledger) before inference, a terminal record per job (`error`, `not_run`), and the scorer scores every planned job (`missing` if no file). Test added. |
| 5 | Ambiguous dates accepted in both readings (R2) | yes | A predicted date is equivalent only if it parses unambiguously to the GT date. |
| 6 | `parse_range` failed with trailing units (R1) | yes | Trailing unit tokens ignored for bound comparison (strict level still differs). |
| 7 | Panel-level inconsistency items ("WBC Differential") not matched (R1) | yes | Items match an anomaly by involved row names, the anomalous row's panel, or (no analyte) description mentions. |
| 8 | Coincidental values labelled misattribution (R1) | yes | Order: previous result, comparator, decimal shift, then other-row match only for a distinctive non-trivial value appearing in exactly one other row. |
| 9 | Latency "per page" was per document (R1, R2) | yes | Per job: `preprocess_s`, `inference_s`, `end_to_end_s`, `end_to_end_s_per_page`; report shows both, never a per-document time on a per-page axis. |
| 10 | Preprocessing outside timers; projector counted for B; raw VRAM only (R2) | yes | Preprocessing timed separately; disk counts only files used (+ runtime); VRAM idle, peak and delta recorded. |
| 11 | "Warm repetitions" restarted the server (R2) | yes | `--repeats N` repeats each job inside the same server session; output identity across repeats recorded (all identical in the first test). |
| 12 | Report: lenient-only, no CI, 4 colours with silent truncation (R2) | yes | Report rewritten: strict headline on coherent docs per (configuration, rendition) with 95% cluster bootstrap over contents; separate anomaly, layout and cost tables; 8-colour validated palette, error beyond 8. |
| 13 | FHIR source hashes not reproducible (R2) | yes | Hashes referred to `examples-json.zip` members (not stated). Files now versioned in `datasets/sources/hl7-fhir-r4/` with provenance; web copies differ only in `meta`; a test checks every catalogue interval against the files. |
| 14 | Blank control not part of official runs (R2) | yes | Every run ends with a blank-page (A) / empty-text (B) control in the same session; counts results AND fabricated document fields. First finding: Gemma returns no rows but invents lab name and dates on a blank page. |
| 15 | Traceability not measured (R2) | yes | Pipeline A: source page of every predicted row known by construction (`row_pages`); scorer compares with the render annotations (`page_traceability`). B: not measured (documented). |
| 16 | Runtime binary not re-verified per run; Linux not turnkey (R2) | yes | `fetch-runtime` writes a manifest after checking every extracted file against the verified archives; every run re-hashes all runtime files (2 s) and records `--version`. Linux CUDA 12.8 config with GitHub-published digests, `.tar.gz` support (`filter="data"`), `--runtime-config` override. Linux path untested. |
| 17 | `synth-verify` did not check files on disk (R2) | yes | It now checks current files against the manifest and then rebuilds. |
| 18 | Prompt v0.2: "inconsistencies" confused abnormal with inconsistent (R1) | yes | Prompt v0.3 defines inconsistencies narrowly. Dev check (6 docs): Qwen false alarms 25 -> 7 (on coherent docs 13 -> 2) with 8/10 anomalies still flagged. |
| 19 | Ruff exit code 1 on `docs/evidence` (R1) | yes | Excluded (one-off evidence scripts kept verbatim). |
| 20 | Doc inconsistencies: 8,146 vs 8,147 checks; max_tokens 4096 vs 6144 (R2) | yes | Corrected. |

Additional change found while fixing: a dropped field whose counterfactual is null (e.g. omitting a flag)
is no longer called a "correction" (indistinguishable from an omission); corrections require producing
the non-null plausible value.

## Not changed, documented

- **Holdout governance (R2 #9).** The holdout is a *content* holdout (same four templates); GT is in the
  local repository and sealed procedurally (runner refuses holdout without flag, clean tree and freeze tag).
  Unseen-layout robustness is measured on the external GritWorks document. Stated in the protocol.
- **eGFR printed as ">60" (R2 #13).** The KDIGO limit is better printed as ">=60"; changing it changes
  the dataset. Queued for labsynth v0.3 together with the clinician review findings (single dataset bump).
- **Interval clinical review (R2 #12).** Required before publication; needs a qualified person.

## Decisions for the owner (both reviewers)

1. EXP-001 perimeter: (a) publish batch 1 as "A vs B-textlayer feasibility" now, or (b) first implement one
   shared OCR, a deterministic C and B-OCR (+ optional D later). Reviewer 2 considers (b) necessary.
2. OCR engine to support on Windows and Linux.
3. Whether the holdout GT is published before or only after the freeze runs.
4. Headline metric: clinical core (`record_correct`) or full fidelity.
5. Public git identity; whether `labsynth/v0.1` stays on the main branch; clinician availability;
   whether both VLMs stay in the first batch.

## Owner decisions taken after this review (2026-11-26)
Recorded in `experiments/EXP-001/PROTOCOL.md` ("Owner decisions"): batch 1 = A + B-textlayer + B-OCR + C
(D deferred); OCR engine chosen by a bounded pre-test; holdout GT published after official runs; headline
metric `record_correct` with full fidelity alongside; both VLMs kept; no clinician before the experiments;
labsynth v0.1 removed from the main branch (tag `labsynth-v0.1`).
