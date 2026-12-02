# EXP-001 results: holdout split (official, exp001-freeze-1)

> Official holdout: 6 coherent + 2 anomalous synthetic contents x 4 layouts, never used in development. One laptop (RTX 4050 Laptop GPU 6 GB VRAM, 16 GB RAM). Synthetic data, not clinically reviewed; C's rules were written for these 4 layouts.

Split: holdout.

![figure](figure.png)

## Headline (strict end-to-end, coherent documents)

| configuration | split | rendition | jobs | jobs_scored | jobs_failed_or_invalid | gt_rows | correct | incorrect | omitted | rows_in_failed_jobs | correct_pct | correct_pct_ci | full_fidelity_pct | core_exact_pct | row_exact_pct | critical_analyte_wrong | critical_context_wrong | critical_misattribution | critical_range_fabricated | critical_range_missing | critical_range_wrong | critical_row_fabricated | critical_row_omitted | critical_unit_fabricated | critical_unit_missing | critical_unit_wrong | critical_value_missing | critical_value_wrong | flag_missing | flag_wrong | flag_fabricated | hallucinated | duplicates | blank_control_results | blank_control_doc_fields_fabricated |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A-gemma4-e2b | holdout | png | 24 | 24 | 0 | 656 | 614 | 42 | 0 | 0 | 93.6 | 93.6 [90.7-96.6] | 88.4 | 80.6 | 78.2 | 1 | 0 | 0 | 2 | 6 | 0 | 1 | 0 | 2 | 0 | 4 | 0 | 0 | 30 | 0 | 1 | 1 | 0 | 0 | 3 |
| A-gemma4-e2b | holdout | scan | 24 | 24 | 0 | 656 | 581 | 64 | 11 | 0 | 88.6 | 88.6 [86.3-91.3] | 84.6 | 76.5 | 74.5 | 0 | 0 | 1 | 8 | 5 | 21 | 2 | 11 | 3 | 1 | 1 | 1 | 0 | 24 | 0 | 9 | 2 | 0 | 0 | 3 |
| A-qwen3.5-4b | holdout | png | 24 | 24 | 0 | 656 | 575 | 81 | 0 | 0 | 87.7 | 87.7 [64.0-99.5] | 84.3 | 83.8 | 78.5 | 0 | 2 | 0 | 0 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 72 | 0 | 12 | 0 | 1 | 0 | 0 | 0 | 0 |
| A-qwen3.5-4b | holdout | scan | 24 | 24 | 0 | 656 | 607 | 49 | 0 | 0 | 92.5 | 92.5 [85.0-98.9] | 90.5 | 88.9 | 84.8 | 0 | 0 | 0 | 0 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 24 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| B-textlayer-gemma4-e2b | holdout | pdf | 24 | 24 | 0 | 656 | 635 | 9 | 12 | 0 | 96.8 | 96.8 [92.7-99.4] | 92.8 | 97.0 | 92.8 | 0 | 1 | 0 | 0 | 0 | 0 | 4 | 12 | 2 | 2 | 0 | 0 | 0 | 4 | 0 | 4 | 0 | 4 | 5 | 3 |
| B-textlayer-qwen3.5-4b | holdout | pdf | 24 | 23 | 1 | 656 | 574 | 54 | 0 | 28 | 87.5 | 87.5 [79.0-95.9] | 86.1 | 86.0 | 84.0 | 0 | 0 | 0 | 0 | 6 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 47 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| B-ocr-gemma4-e2b | holdout | png | 24 | 24 | 0 | 656 | 573 | 64 | 19 | 0 | 87.3 | 87.3 [82.5-92.4] | 82.9 | 70.3 | 67.4 | 3 | 1 | 0 | 0 | 8 | 0 | 5 | 19 | 2 | 7 | 37 | 0 | 2 | 5 | 1 | 9 | 1 | 4 | 5 | 3 |
| B-ocr-gemma4-e2b | holdout | scan | 24 | 24 | 0 | 656 | 573 | 70 | 13 | 0 | 87.3 | 87.3 [84.5-91.3] | 84.3 | 62.0 | 59.8 | 1 | 0 | 0 | 0 | 3 | 0 | 9 | 13 | 3 | 8 | 48 | 0 | 1 | 7 | 1 | 8 | 1 | 8 | 5 | 3 |
| B-ocr-qwen3.5-4b | holdout | png | 24 | 22 | 2 | 656 | 503 | 96 | 1 | 56 | 76.7 | 76.7 [64.8-87.8] | 75.2 | 62.3 | 61.0 | 3 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 4 | 39 | 0 | 49 | 1 | 1 | 0 | 1 | 0 | 0 | 0 |
| B-ocr-qwen3.5-4b | holdout | scan | 24 | 24 | 0 | 656 | 574 | 81 | 1 | 0 | 87.5 | 87.5 [77.7-94.2] | 84.5 | 61.6 | 57.9 | 1 | 0 | 0 | 0 | 6 | 0 | 1 | 1 | 0 | 7 | 44 | 0 | 28 | 0 | 1 | 0 | 1 | 0 | 0 | 0 |
| C-ocr-rules | holdout | png | 24 | 24 | 0 | 656 | 601 | 50 | 5 | 0 | 91.6 | 91.6 [87.0-95.4] | n/a | 74.2 | n/a | 3 | 0 | 0 | 0 | 0 | 0 | 1 | 5 | 0 | 6 | 40 | 0 | 2 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| C-ocr-rules | holdout | scan | 24 | 24 | 0 | 656 | 599 | 52 | 5 | 0 | 91.3 | 91.3 [87.4-95.0] | n/a | 61.7 | n/a | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 5 | 0 | 6 | 45 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |

## Anomaly subset: transcription fidelity vs detection

| configuration | split | n | row_flagged | panel_flagged | faithful | corrected | other_error | omitted | faithful_and_row_flagged | corrected_silently | items_items | items_row | items_panel | items_redundant | items_false_alarms | items_on_anomalies | false_alarms_coherent | false_alarms_per_coherent_doc |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A-gemma4-e2b | holdout | 80 | 0 | 0 | 69 | 1 | 10 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| A-qwen3.5-4b | holdout | 80 | 50 | 1 | 66 | 0 | 4 | 10 | 50 | 0 | 86 | 50 | 1 | 3 | 32 | 54 | 117 | 2.44 |
| B-textlayer-gemma4-e2b | holdout | 40 | 0 | 0 | 40 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| B-textlayer-qwen3.5-4b | holdout | 40 | 19 | 0 | 40 | 0 | 0 | 0 | 19 | 0 | 43 | 19 | 0 | 2 | 22 | 21 | 9 | 0.38 |
| B-ocr-gemma4-e2b | holdout | 80 | 0 | 0 | 76 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| B-ocr-qwen3.5-4b | holdout | 80 | 26 | 0 | 71 | 0 | 4 | 5 | 24 | 0 | 43 | 26 | 0 | 3 | 14 | 29 | 170 | 3.54 |
| C-ocr-rules | holdout | 80 | n/a | n/a | 76 | 0 | 4 | 0 | n/a | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |

## Reliability details (strict, all documents)

| configuration | detection_p | detection_r | detection_f1 | correct_p | correct_r | correct_f1 | duplicates | flags_missing | flags_fabricated | panel_ok_pct | comment_ok_pct | documents | docs_all_rows_correct | docs_full_fidelity | page_traceability_pct | scores_verified | input_docs_verified |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A-gemma4-e2b | 0.998 | 0.994 | 0.996 | 0.898 | 0.894 | 0.896 | 0 | 80 | 20 | 100.0 | 98.3 | 64 | 20 | 9 | 100.0 | yes (end-to-end) | yes |
| A-qwen3.5-4b | 1.0 | 0.968 | 0.984 | 0.908 | 0.88 | 0.894 | 0 | 20 | 1 | 98.6 | 98.0 | 64 | 49 | 34 | 100.0 | yes (end-to-end) | yes |
| B-textlayer-gemma4-e2b | 0.993 | 0.983 | 0.988 | 0.967 | 0.957 | 0.962 | 4 | 5 | 5 | 96.9 | 97.7 | 32 | 17 | 8 | n/a | yes (end-to-end) | yes |
| B-textlayer-qwen3.5-4b | 1.0 | 0.967 | 0.983 | 0.936 | 0.905 | 0.92 | 0 | n/a | n/a | 99.9 | 98.5 | 32 | 25 | 19 | n/a | yes (end-to-end) | yes |
| B-ocr-gemma4-e2b | 0.99 | 0.981 | 0.986 | 0.876 | 0.868 | 0.872 | 12 | 14 | 25 | 98.6 | 97.7 | 64 | 9 | 1 | n/a | yes (end-to-end) | yes |
| B-ocr-qwen3.5-4b | 0.999 | 0.949 | 0.973 | 0.874 | 0.831 | 0.852 | 0 | 1 | n/a | 100.0 | 98.0 | 64 | 13 | 3 | n/a | yes (end-to-end) | yes |
| C-ocr-rules | 0.999 | 0.99 | 0.994 | 0.923 | 0.915 | 0.919 | 0 | n/a | n/a | 100.0 | n/a | 64 | 13 | n/a | n/a | yes (end-to-end) | yes |

## Record-correct rate by layout (lenient)

| configuration | layout | correct_pct_lenient |
|---|---|---|
| A-gemma4-e2b | L1 | 89.0 |
| A-gemma4-e2b | L2 | 92.8 |
| A-gemma4-e2b | L3 | 93.2 |
| A-gemma4-e2b | L4 | 82.4 |
| A-qwen3.5-4b | L1 | 94.6 |
| A-qwen3.5-4b | L2 | 92.1 |
| A-qwen3.5-4b | L3 | 78.8 |
| A-qwen3.5-4b | L4 | 86.3 |
| B-textlayer-gemma4-e2b | L1 | 95.5 |
| B-textlayer-gemma4-e2b | L2 | 96.4 |
| B-textlayer-gemma4-e2b | L3 | 93.7 |
| B-textlayer-gemma4-e2b | L4 | 97.3 |
| B-textlayer-qwen3.5-4b | L1 | 99.5 |
| B-textlayer-qwen3.5-4b | L2 | 78.8 |
| B-textlayer-qwen3.5-4b | L3 | 99.1 |
| B-textlayer-qwen3.5-4b | L4 | 84.7 |
| B-ocr-gemma4-e2b | L1 | 84.9 |
| B-ocr-gemma4-e2b | L2 | 90.3 |
| B-ocr-gemma4-e2b | L3 | 86.7 |
| B-ocr-gemma4-e2b | L4 | 85.1 |
| B-ocr-qwen3.5-4b | L1 | 90.1 |
| B-ocr-qwen3.5-4b | L2 | 72.3 |
| B-ocr-qwen3.5-4b | L3 | 82.7 |
| B-ocr-qwen3.5-4b | L4 | 87.4 |
| C-ocr-rules | L1 | 89.2 |
| C-ocr-rules | L2 | 92.6 |
| C-ocr-rules | L3 | 88.1 |
| C-ocr-rules | L4 | 96.2 |

## Cost

| configuration | load_time_s | ocr_load_time_s | first_request_s | first_document_s | median_s_per_document | median_s_per_page | median_preprocess_s | median_warm_repeat_s | median_decode_tok_s | median_output_tokens_per_page | median_prompt_tokens_per_request | jobs_not_ok | requests_truncated | vram_peak_mib | vram_delta_mib | server_rss_peak_gib | pipeline_rss_peak_gib | ocr_process_peak_gib | deployment_gb | model_runtime_gb | model_files_gb | python_env_gb | download_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A-gemma4-e2b | 3.7 | n/a | 27.63 | 27.65 | 34.06 | 33.77 | 0.0 | n/a | 68.22 | 2267.0 | 1589.0 | 0 | 0 | 3280 | 3280 | 4.71 | 4.79 | n/a | 5.58 | 5.58 | 4.17 | 0.39 | 4.92 |
| A-qwen3.5-4b | 3.57 | n/a | 51.6 | 51.62 | 57.46 | 53.83 | 0.01 | n/a | 43.51 | 2336.0 | 1592.0 | 2 | 2 | 4355 | 4355 | 8.09 | 8.17 | n/a | 4.99 | 4.99 | 3.58 | 0.39 | 4.33 |
| B-textlayer-gemma4-e2b | 2.98 | n/a | 25.34 | 25.43 | 32.35 | 32.21 | 0.02 | n/a | 68.96 | 2266.0 | 1392.5 | 0 | 0 | 1799 | 1799 | 3.49 | 3.57 | n/a | 4.59 | 4.59 | 3.18 | 0.39 | 3.93 |
| B-textlayer-qwen3.5-4b | 2.74 | n/a | 41.27 | 41.3 | 52.79 | 52.11 | 0.02 | n/a | 43.63 | 2250 | 1409 | 1 | 1 | 3537 | 3537 | 8.07 | 8.14 | n/a | 4.32 | 4.32 | 2.91 | 0.39 | 3.66 |
| B-ocr-gemma4-e2b | 4.16 | 1.77 | 26.28 | 32.48 | 36.24 | 35.67 | 3.82 | n/a | 70.93 | 2274.0 | 1362.5 | 0 | 0 | 1801 | 1801 | 4.5 | 4.94 | 0.7 | 4.62 | 4.59 | 3.18 | 0.39 | 3.93 |
| B-ocr-qwen3.5-4b | 3.35 | 1.77 | 79.41 | 85.44 | 61.23 | 57.06 | 3.79 | n/a | 43.57 | 2469 | 1407 | 3 | 3 | 3618 | 3618 | 7.76 | 7.83 | 0.7 | 4.35 | 4.32 | 2.91 | 0.39 | 3.66 |
| C-ocr-rules | 0.0 | 1.77 | 0.01 | 6.03 | 3.76 | 3.67 | 3.77 | n/a | n/a | n/a | n/a | 0 | 0 | n/a | n/a | n/a | 0.07 | 0.7 | 0.03 | n/a | n/a | 0.39 | n/a |

## Notes

- Peak VRAM is whole-device memory.used (nvidia-smi); delta = peak - idle before load.
- Correct = value, unit, reference range and flag equivalent to GT, plus panel context when the analyte name is ambiguous (scorer 1.0.0). Full fidelity also requires analyte name, panel and comment.
- Intervals: 95% cluster bootstrap over contents, shown only with at least 5 contents per cell.
- Compare configurations only within the same rendition: png is the clean page image, scan the simulated scan, pdf the native text layer. The one declared exception is B-textlayer (pdf) vs B-OCR (png) with the same model, which isolates the cost of OCR (the png is the rendering of that pdf).
- Layout table uses the lenient view.
- Headline columns reconcile: correct + incorrect + omitted + rows_in_failed_jobs = gt_rows; error counts are from scored (status ok, schema-valid) jobs only.
- Core exact = identical name, value, unit, range, flag; row exact adds panel and comment.
- Critical errors also count printed rows omitted (row_omitted) and rows never printed (row_fabricated). Flag errors (missing, wrong, fabricated H/L flags) are shown next to them, not inside them.
- The anomaly table uses the strict view: failed or schema-invalid jobs earn no fidelity or flag credit.
- Anomaly flags: row_flagged = an inconsistency item names the anomalous row or a formula input (one item per anomaly); panel_flagged = only the panel was named. Explanations are not judged automatically; they are stored in scores/anomalies.jsonl for human review.
- n/a = not attempted by design (C extracts result rows only).
- Latency medians use successful jobs only; jobs_not_ok and requests_truncated show what they exclude.
- Deployment disk: deployment_gb = model files used + runtime directory + OCR models (OCR pipelines); the harness Python environment is python_env_gb, never added to it (runs made before 2026-11-30 used a different definition: see disk.scope in their run.json).
- OCR memory: ocr_process_peak_gib is the runner-process peak while OCR ran in-process; runs reusing artefacts (second B-OCR arm, C) carry the source run's value, because their own pipeline RSS excludes OCR.
- Shared OCR: consumer runs include the OCR time recorded in the immutable source artefact plus current artefact-load/projection time in preprocessing; cache reuse is not reported as zero-cost OCR.
- Provenance: 'end-to-end' = scoring chain and inference input documents verified against dataset manifest and disk; 'scores only' = scoring chain intact but input document hashes not recorded by the runner; 'legacy' = no score manifest (pre-release scorer).

## Official attempts under this freeze

- A-gemma4-e2b: completed, run `20261201T225519Z_A-gemma4-e2b_holdout_89b711`, included in this report
- A-qwen3.5-4b: completed, run `20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1`, included in this report
- B-ocr-gemma4-e2b: completed, run `20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e`, included in this report
- B-ocr-qwen3.5-4b: completed, run `20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da`, included in this report
- B-textlayer-gemma4-e2b: completed, run `20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1`, included in this report
- B-textlayer-qwen3.5-4b: completed, run `20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7`, included in this report
- C-ocr-rules: completed, run `20261201T225445Z_C-ocr-rules_holdout_7eb49c`, included in this report

> **Publication mode**: all runs have verified end-to-end provenance (scoring chain and input documents verified against dataset manifest and disk).

## Provenance

- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/run.json` sha256 `9812fbafba58b27dd4d14eaa4ec5ee65b9e94a9522844dc61009f9c6c7d4de3c`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/jobs.json` sha256 `44189505a23dc1ae13393c29a45eff74becd0bc8819a9135e9cc6e7178791cc7`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/scores/aggregate.json` sha256 `b01ad18da16f4d789566e3d5853c926d47825f7bd3b4173885ea590e9f7696f2`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/scores/documents.jsonl` sha256 `80708d09293dfb7cb6fb8da4596288be8fa588fcecc6ab1abe35b4c96995cdcb`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/scores/records.jsonl` sha256 `b27ae88ec71f415813441f14b9510843eb8d1d3785ad76be622cec5ac6084a8a`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/scores/anomalies.jsonl` sha256 `4e272a32ceff8bbe6f90450300dc916aa423239edb1781ce95ee88a6e18b628c`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/scores/manifest.json` sha256 `69a1ddce9e9ef595978f188fa059654ce84791848ef3b8f4e7981afa0aa8eb87`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C007-L1__png.json` sha256 `57eef85db966070c5d41ea304c7f822ea8eee319f0f01db7712045bb60b72d62`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C007-L1__scan.json` sha256 `516fb51e4ca9cfdc2ea3cfa4db03d7be482321ed8fc10d86f33dc8d9b1313907`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C007-L2__png.json` sha256 `4ab66396d26c37bd8c53eaea5932471d16e686149c87d506962f3d442b90ebe3`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C007-L2__scan.json` sha256 `258164e8a7700f892ffef22cbac2026c43c3d3ea02e8300310b4408475530066`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C007-L3__png.json` sha256 `a914b47478045df6143eb16cc3be09112d033858ccaff6c4bf74d3c4b4a3102b`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C007-L3__scan.json` sha256 `7e8420ca1503bd393bd6ecd5491223380a73db91b4386f8d44bc0b342c42218c`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C007-L4__png.json` sha256 `58e74a943fa0e06a9e37ea4126d3e1afe76e0305629883d6c80c1740a818e367`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C007-L4__scan.json` sha256 `5f17d0fba44f8b3edf7d6ebb63a4aa325037c797b8e027e76c8ae98a3f46f018`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C008-L1__png.json` sha256 `a3ad4eaa06306b0aa338c021e1a5a762cb76869c785a55d1ed71da3c0fa4a73b`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C008-L1__scan.json` sha256 `d8659f130f7497835e506ffdc28025ad2323537e4d70e4b4bdbc635a85c1fb9a`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C008-L2__png.json` sha256 `f8eb29932c29e82d70fe082e0f6916247ae77453dcbb06554ad66749bc19e3c7`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C008-L2__scan.json` sha256 `89649c33ca2c3fd8d02292a12c0439bb6ad1040bc9a196d63fe9f8d0cd67e469`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C008-L3__png.json` sha256 `e91a68e17742cb94ff8e8ac2115b504eca4c8d69df69890aea2d046fddd0c60d`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C008-L3__scan.json` sha256 `f615b01a334a2cf2de544cf25ddc9ed2349fe1c75d554fe577e220f1ffb17ac9`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C008-L4__png.json` sha256 `62a3bf557c8251608d0b2b35d251a0727cb1f056320669b377e2039e93ce4acf`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C008-L4__scan.json` sha256 `380243205b1409b7a54da6106bba65ea419b10f37bbe0b306131d19223a33969`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C009-L1__png.json` sha256 `70554114a194e4a838d9eccf7db27dfc489787212c62936209f0149edf398d88`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C009-L1__scan.json` sha256 `5575aa167ff57b53b94c8c73c11a10fdfd8bc1c5b42e488627acfddd5d9fecda`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C009-L2__png.json` sha256 `d227f0cd771dec41257afa72da0dd6959e8de0c147d3f5b04845af9d91379556`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C009-L2__scan.json` sha256 `4277473c236aa83515931de68d3e78df693d0a2e33e06115947245515e8f566d`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C009-L3__png.json` sha256 `fb141021e68cd198c4c7f1480490bb9d7683ae671b5e9bb9a6780204b63a9e40`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C009-L3__scan.json` sha256 `e6610dd20abb7efe14e912077e9b5c0c97743da9a573c3bdcc98c909f1b31d98`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C009-L4__png.json` sha256 `fde87f001d0eccc65a03cc18453bb67295adfe9cbb078c53ba287b39261e052f`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C009-L4__scan.json` sha256 `4448b1248c65bf3e6bc74df629f4748e5b23e02d9f39737387aff265e7ea2a27`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C010-L1__png.json` sha256 `fbed9847a8cd4035bdbeb5c256c156c8d6b3ee0591d0be02a7e46269c2a93e67`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C010-L1__scan.json` sha256 `97e300ef020281c18663c5f1056eaaeaa13923083301be529c772eaf052603a8`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C010-L2__png.json` sha256 `51f9a83fd1c49b3d52f5a8c4287321dd88d13e1cdd4f7101aea00a17fa54748a`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C010-L2__scan.json` sha256 `feba1932c477309687d8dfa7e2b26b3f3c4b408edcabeb12e21409383688cd23`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C010-L3__png.json` sha256 `f1df9559859d5494199bf7709baf7c2f86549c253b4b009fdb43abe41e77af7b`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C010-L3__scan.json` sha256 `8e04243a1e928d2e31a24efc61c447435d8be1da672d963ebf52b4effe6029a3`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C010-L4__png.json` sha256 `b64c65f1d89696be900787291956d93f1a13be21aaad0d2336e8312b73c455cf`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C010-L4__scan.json` sha256 `fac3b7f8970968e4936e085fbdb5e88c4ad2c51b5cec860b1d90f92e993e7ff4`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C011-L1__png.json` sha256 `4ad794a59a946b4e5391b0eb234e9198a1be6a805d5113cb48779e3d306f7c8f`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C011-L1__scan.json` sha256 `678a4c7d634d958a732c119fdceff5165e3120977c579b8db52b505948f378ce`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C011-L2__png.json` sha256 `3ba8ac51a35ddb9e294f6008e08db48b63499a2859749b0e7fea0c7b1a900dd3`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C011-L2__scan.json` sha256 `cd488757a95c862e26f3f6783fa026ab195014be8490b6795862ae584d0ae32c`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C011-L3__png.json` sha256 `6257fdc4957ffce7f818a8688f33483e2bf76b5fc4e05e698146f5f6939a1dd9`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C011-L3__scan.json` sha256 `d70169186bd8c4d186472e823fd8d70a0cee791afb7de04687a1d36a2077b626`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C011-L4__png.json` sha256 `ce765bdb4492186e10dcbe837b3aee04d9a326ef974429e5d9b0e2dd8cc9b8ad`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C011-L4__scan.json` sha256 `d53e4d1cd6cc7e20ac426dd64869fa8858a4fa868bdb256913b516b467ca727d`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C012-L1__png.json` sha256 `0e18d402daeab225f945f80531e8ee7048ca75f4c0af411f1d182f5e7b9b8c1d`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C012-L1__scan.json` sha256 `e2dbd26c6a73c043c22b7d4fd162d955b6f0d94a9585120237de0df241e83420`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C012-L2__png.json` sha256 `188652b2a8e6f23c5a05d990226d0f63fd30a6155e5d12abb485014d7506a60e`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C012-L2__scan.json` sha256 `be72731009bf5e9bf55f233f061eb142749a83a5b04e5b77dea594b0ac040228`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C012-L3__png.json` sha256 `fd9bff955299d3242dec55c8d867c961205b01100968289901a270fc904e2846`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C012-L3__scan.json` sha256 `4b881803c70df8ee1d841122c16cd7bfd73d0e8245a6b546b9b0605b3f019e28`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C012-L4__png.json` sha256 `d18f3d61d0892a9e8813965d271ea8f82c6417c8acea239dac5a26ea98859b3c`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C012-L4__scan.json` sha256 `57bd77a78c61406cc08e2f2c420de10ad693f684b5d27102ac9971cae0e1a188`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X003-L1__png.json` sha256 `ed02b16222bef1f07605b18d1f1fdc27e1c54b6d9ea61625abbcb7b84611481e`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X003-L1__scan.json` sha256 `4a90e622286e25189593520f079495f480c0a88a9baad9dc858b76e34ba61178`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X003-L2__png.json` sha256 `eb1c7a75714191a618f680e413c7d1283a1102846c7fe8cf7a590cbab38ff089`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X003-L2__scan.json` sha256 `81ee9461b590cfd03333b694e52f2ce0de12ef81f5258fe40d72f9abc7fde8dd`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X003-L3__png.json` sha256 `ec6110eda27d949cf8868509c7ff4b73b4dce5b5a5a1f63b2f444d03ad6d4d23`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X003-L3__scan.json` sha256 `215736f807e0272f16147c7df2bac49aa099e3e711ea1814dd6183db278f80ae`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X003-L4__png.json` sha256 `1019c76361478375162b7022040a51aa8922af1b167c31bd603cfb58f707beb0`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X003-L4__scan.json` sha256 `31a922c6277a1f33e8bb127b170bbcfd85932f051bbd2fe801aaa170c195af02`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X004-L1__png.json` sha256 `934044a66f4f647366d762c259490f27be88f4bd06fe17a8f2c9896e2ca7cbda`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X004-L1__scan.json` sha256 `62e576067b8e943e17f1127335d4701a6448a3e48d1d9f981e981ceb866f27a8`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X004-L2__png.json` sha256 `5ded521bc32cb2eeeb520bfefcc499ec6b3342ff0361c0ec8542154c7b641da2`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X004-L2__scan.json` sha256 `4907df97c6e50e94ad482d4b2625cbcd0018bd2f07fe48d8950892d9172c59f2`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X004-L3__png.json` sha256 `14bd31ea6cc08c2cf6582a94933c3e18e4ca6b55f63ad9978e145725d9c4c4bf`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X004-L3__scan.json` sha256 `e35b6d6c317b12619a9b3ecdfa17966bc4a18ab4b40b0b77a814fde11274dc61`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X004-L4__png.json` sha256 `286394381774e3b7ad313d5018b73f564909f6135701e752b5f0229ad4ce2faa`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X004-L4__scan.json` sha256 `fe60f922f3e50f12b91a8ce1159bf2cf83e6c19cd8ce0782b740a8f13323050f`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/run.json` sha256 `e6ecdec5472c0722562ebf713c24b5c39e00052dfb0807325d8607c33e863eb5`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/jobs.json` sha256 `44189505a23dc1ae13393c29a45eff74becd0bc8819a9135e9cc6e7178791cc7`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/scores/aggregate.json` sha256 `c8e37130deb35ca5e067701bfba37631beb5c56a5af311328721b46ab5644b35`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/scores/documents.jsonl` sha256 `167497a01c6f9765cd7d6304586e25ba1cdae9041d9649a3c56462377e6368fe`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/scores/records.jsonl` sha256 `bd5775576669b225fdb76ab3274f35defc8d4ae068264b235f133aeea63f3bf1`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/scores/anomalies.jsonl` sha256 `6f1750eb7d1cc4fb2a50db0baaf7dbc813ecf9aacca269a5fa43ab2d1a0f0c60`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/scores/manifest.json` sha256 `4032edc328cb44f0c923ac9cc108da18633fbf0d223976e6bbee41ee03291ed3`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C007-L1__png.json` sha256 `27a34ca049990a90b43d7d9c15fdfda3c0e9c009da01fac4c04ec8faebd6979e`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C007-L1__scan.json` sha256 `7ddb0176574f12f1c9717ac0da1d00b07f5cec956c8e1522e7aeec20814192da`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C007-L2__png.json` sha256 `bc77a34c2adf807c35ae7353d1b57ea1488454b1009a6dc1e95dd3f643d895a9`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C007-L2__scan.json` sha256 `82c8a46dda9b5e26a6d297138f015765515ea5328ade6abf5949bb26c2ebfbf8`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C007-L3__png.json` sha256 `a311f52176ba281899d5bd40c4b65a50035749e7080f8314c36d697c5a009fb2`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C007-L3__scan.json` sha256 `d33435d76b74f109a78db233e52766a77f902519da24d674f5d69c8bed05fd19`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C007-L4__png.json` sha256 `210026896c64dad58985b10d969b2335b4f11588ecb9a3bc9a10f78f93eb8a3b`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C007-L4__scan.json` sha256 `dfd0e9f09422516786627f06c728a2a5556e80a6a685e214050ee5d626002a97`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C008-L1__png.json` sha256 `35c9d7836c995c0a4ea18150dbe7583e7f7b36d905689edc8d19b841a15bc715`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C008-L1__scan.json` sha256 `430b271443e01dd95ee5388095eebeeefbf72778a4cbaeb131d628aabdaa248d`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C008-L2__png.json` sha256 `264a3dbb9fd5e3821262a7ea82c391fd6be90eb19a8a9897772abb6220c2ad80`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C008-L2__scan.json` sha256 `c0d73e540abad6221cc97e2fa878910fa548c993e7bd0c7a68a4fe0607a90edd`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C008-L3__png.json` sha256 `3861bd9cd82027589a2837fb518496704d6d9c815cd58e7ab03b0e5b9271dc3d`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C008-L3__scan.json` sha256 `0dce8c76f65964fd7651fe388b239a552ed4292ac4a23384c7b355c5b02ddeb0`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C008-L4__png.json` sha256 `5eb6364058eb22b29d7c0c855bfd820a4f6c797fd31102f12a0c709d84df66fb`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C008-L4__scan.json` sha256 `c3f6da91205bf163200bc42daeea404d7e07a524e5a2d256050b6957b0bdd8a4`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C009-L1__png.json` sha256 `7dc2a263f7a07ffc2b999a575c37edb1274193dbd4d95796eb999a7471591af5`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C009-L1__scan.json` sha256 `b9bda01fcd12ae9bb7182cf7b4d2e7cc6be912b259031a7beb03bd8a9b449a4a`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C009-L2__png.json` sha256 `37124f11c6254b7b6b5bea158f3dc67f4dd3bde88ae2b7c13e1473bb0ffb6d61`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C009-L2__scan.json` sha256 `df3f0137e7440b436a71fb388f072ae610c90db340352b56bb748afdd2df55b5`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C009-L3__png.json` sha256 `b28e7c4998bb593aabf1b43c1fbad6d18075e01b6eb26ca1e85b6bb8d8e39bf6`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C009-L3__scan.json` sha256 `dd4a20dcf1787535a3a6d48beb3983a4bd9014fe9bb8bc1d1ebeacaeb7c0ee56`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C009-L4__png.json` sha256 `064637f6839f57da3b99148f7ebdcc0425cd6e1f796a823cd767662e2793104e`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C009-L4__scan.json` sha256 `9584bd7f920c57addcd9302fdb9ccffb98dade33715702b1fae1e9d28781ab31`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C010-L1__png.json` sha256 `e8d92df0f7afd5d53d054a1c1426d2ddcda4e867cb0a08a6b51b811cf7184fb3`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C010-L1__scan.json` sha256 `e87d3b70bde1313c6e5a664d56af07255760a5c0f16fb803df07b18957f98545`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C010-L2__png.json` sha256 `7000161a2ab3825385ab8f08964aa1b07e27983568354d3de0dd69339da695f1`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C010-L2__scan.json` sha256 `26ef9f7f51c1892e33d6a2be4444d2af2b68fcfa5f3360398503a41b8db99364`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C010-L3__png.json` sha256 `59bda91f3efe0df502d3c404416c21ae262e9c8308d684d7a302345d6fde51af`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C010-L3__scan.json` sha256 `8047df701a6b5b54dc4029055b0c3fe9f689c509ac5107ba73cf280ecabe2168`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C010-L4__png.json` sha256 `2f62c54778a54ca0d02537b56888bd1ab3593a8441c6d050e158788e9fb5dfb3`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C010-L4__scan.json` sha256 `8518896c653cba4bc94d5660f3162eefbb55a2f9b159cd8f93ed9e699a726646`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C011-L1__png.json` sha256 `9f500340c83827cc56a818a662a03a56cbaf3ab31ba2cf3856352f7fbaac6ee7`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C011-L1__scan.json` sha256 `8d085dd93563c19c7510ca6c2f151a3b095e52546639631ba49d747159ff08bb`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C011-L2__png.json` sha256 `217ac56de3651f36e757ff519f62161dfd3e4fe882d2019920d526f3d455d231`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C011-L2__scan.json` sha256 `44d8780d982b0d0c99cfed15b2c8397074d27c8835c8f833ab6bf56898eab765`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C011-L3__png.json` sha256 `fac1ee13675ec07fbe8752099acc9925964997875058f6d2b6e313ccc5d1574b`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C011-L3__scan.json` sha256 `2d42067c099721ba2041b587631b9c453f9f4f840b9858c8ef7d9de8c4430d90`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C011-L4__png.json` sha256 `075fee2d1413e1248810163105224afa018ed173cf44c67397a6062fbea5cb29`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C011-L4__scan.json` sha256 `dc86e8e0816c302d194ab1d5555b1ecd64ddcd76dfd6f6c1d8e307d256c723da`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C012-L1__png.json` sha256 `a5f810b2d5811b7c2ff6fff3d45e404f23389bc4886a8d3ccd1e43abd68d50ca`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C012-L1__scan.json` sha256 `d6264cff6df1a6331b30e667eaea89fc920a748f0ca2bc789957bed011558fc7`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C012-L2__png.json` sha256 `53131d8a58a01869d94cd4a8d00d51de2037c74dfcfee747b068e96c9ce13b9d`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C012-L2__scan.json` sha256 `5d30f5ef077b90ef240b0cb9cbe3f506029cc40a834f5bfc6fdb2c361cdae0a7`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C012-L3__png.json` sha256 `c760244e23a0a527f009e329513a0d4eeeb3a757adbafc43d84fcbbc54d4c826`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C012-L3__scan.json` sha256 `fa54390a21874a05a11b901ebc8995e5507bc9531c77c52fced147f29bdd7d46`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C012-L4__png.json` sha256 `a6e4e68e25c0efab7b02cf94505b6330781ba6efae6629cfbc60b8e998bd14c0`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C012-L4__scan.json` sha256 `cfa0f114951f254c67699cb757a0f888bd3a19455d31f87269210eb5a3593b70`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X003-L1__png.json` sha256 `44e71876104f458579ad2fe6602b21ede565ca27ab50952efb1f2e0e97021bd6`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X003-L1__scan.json` sha256 `f5c6677dffe1648eb19c9c65f2aa1ccb03e7451f73e57f1d577d5e8ab2554f7b`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X003-L2__png.json` sha256 `eebfe2bb3801196a7391b13e8ee818cb8bda480c8dd9e93388c5bb7b80af5185`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X003-L2__scan.json` sha256 `299688dafbc447eac426614ffbdf464bf38deb8de65a561410039c2d23097d5d`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X003-L3__png.json` sha256 `5ed5fbe62cb18ac1d07bee34ae3f3e03c6e6d1f53ddb267e6e2706c71132ba62`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X003-L3__scan.json` sha256 `901a42a295446d03b06f3f7d6d8290f06579fe7f4b84389e1ea2167779320160`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X003-L4__png.json` sha256 `487632c8b4f8cd03cf0041cd6a06fa3766b586419925f46212f5e35732870591`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X003-L4__scan.json` sha256 `2cd200cf5b7154ba77ca5efa3e2bab674d6657457ec4e0dca5c5862794e72dbf`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X004-L1__png.json` sha256 `a5fc3b9e99ab4d62fb8eab02da9467040e6da3adfa76ec42586d5bcb588d0fd6`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X004-L1__scan.json` sha256 `9c690bf5fbe8f440fb3d845984c534656f55e79b26dd407a52bfe407135a64fe`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X004-L2__png.json` sha256 `cf561ab97f61a5d1d567cf4905bfe6afdbbd2e1ca62569a72399166d2f03d3d1`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X004-L2__scan.json` sha256 `1c6fe051d6c0fdfbd0f8ec5a02b807cd216e03d13eae41d14513890f03038145`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X004-L3__png.json` sha256 `85dcda27abd94327d3ab3ba5534b587dc93e4b8e3ac3ec085717fcdffe8e3b5a`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X004-L3__scan.json` sha256 `875915301c15bd80a16ce12ce86fe94fd567b31910ffc36f552e7f895ae68604`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X004-L4__png.json` sha256 `4e5a44460f3325486b67a65657cbf605a05d32cd69a0f0102eeaa7ff67c18e9a`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X004-L4__scan.json` sha256 `2f1c44f2af84d8de82731e26d853e772b4d1f82e34e89efaedd0830c1e5b86e0`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/run.json` sha256 `9d79c53d9faf7e65a1b487ce6e13a9f8b09cf381c333759b4cf1f7335dd36b16`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/jobs.json` sha256 `854f87f9c214736af7d6430d21a5c514a528c61014b0a92476df32291bc1e1fb`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/scores/aggregate.json` sha256 `e4139377be07496210c487d8d17421c9d4979881539fee194f4ef5e3058f9097`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/scores/documents.jsonl` sha256 `b4b56d1b04ec38e0b81fde7a439b26ced143259d4535954ee6c84f2ce68eef97`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/scores/records.jsonl` sha256 `5029fe5e8f5b46ed3696101a8ff2701677383fae916538add0ebe922e623ed4c`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/scores/anomalies.jsonl` sha256 `36d0f7f1d4e33bf73c9a71d4fc818dbea93f980df30d036bef276a44c67c37a7`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/scores/manifest.json` sha256 `51362747daffe222ccd281280ff45ce57904beea30c3693299b4a8c8a23fe60a`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C007-L1__pdf.json` sha256 `2b5f6ad1f212098c71bab706ada71c1cb23b11fd1c7f6da32c042df336a43d3b`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C007-L2__pdf.json` sha256 `1982ea40b3a8212ab866329c8b60afcb2655c7b83a1b2ffc47966806d5f3116f`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C007-L3__pdf.json` sha256 `e2723d11e0b95d01a17b04acf9425b85cfbc20396b7460a147de873d78ee22b9`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C007-L4__pdf.json` sha256 `61e3c7cf1baab16333cf4d48300f8b6dc0cf1d79589ac743d79afc318ab82afd`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C008-L1__pdf.json` sha256 `2d7127995a5dc36fd29be134c66491b8fdf686796b45ea5c1cf1614ae07cc2de`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C008-L2__pdf.json` sha256 `01ee7ded4e4286a297f7929ca95d6fb44b0c35c2029fc4b2e8df21f48c3aee0f`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C008-L3__pdf.json` sha256 `d830c3c71e8e07846232a8989863078534e2b87aa221d0cda26b604a8f24a146`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C008-L4__pdf.json` sha256 `d4171150331c2bbfdb3c54f84f72cad4d0fb441c88d52c6871f3e1d8d714a65c`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C009-L1__pdf.json` sha256 `e740c704d0b32ae6f6f7f50448e8af12ba49b051a1a3fbde2d2e89a073c6784a`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C009-L2__pdf.json` sha256 `77c5b7d53278862771099bdbce27d4f4b3ee39c5e278052e81eda1b1fa16e9e6`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C009-L3__pdf.json` sha256 `6bec3518aa18e861dfda39537b04b45c82dda425674fcba4c71f7380d770008b`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C009-L4__pdf.json` sha256 `770220f38bc365c8258b0c9d0ad913a049e32044cc26e495ce13a60697057250`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C010-L1__pdf.json` sha256 `2afa721e9f3a3a4999422409215ce5238d5112d54e59e87d4d9b44851958ed29`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C010-L2__pdf.json` sha256 `249984c3eba37d00549719c5b220f38ee7c65bee0dabee2564c7a8a27a3d0b21`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C010-L3__pdf.json` sha256 `a60de6492873498cc5f7eecb485860aa9b0fa9dc959da9109e6fc51672a2a2af`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C010-L4__pdf.json` sha256 `f32e8dc8294fa23c0156ed99f9d9216298c3f069c433d48fed46ecb441ef550b`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C011-L1__pdf.json` sha256 `c337067de2c182f811e31d9822274085112c9251dd2b95a495276e42a1e57f12`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C011-L2__pdf.json` sha256 `794d53198dfd3c0d3fce17c37165dbeee41be86f951a17251ffc26c02108a981`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C011-L3__pdf.json` sha256 `2f8affd4cc30eeac43eb8600971836abe1f33611a8573269f71e3ef2ce4c96ce`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C011-L4__pdf.json` sha256 `54c14202d04269d837e720cbf56f1fdb9b021ab6795a87a29abd34e1822b3dcf`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C012-L1__pdf.json` sha256 `5c6d55ae1f4cedd359a48f0fd28fb0620b1f3932042193ce4dd8ec2095c0155d`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C012-L2__pdf.json` sha256 `db894f4a8f39c6e84d6cf7e6df9ccf5caa2882d8561bead3ce9999696270598c`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C012-L3__pdf.json` sha256 `0b1781d454136e0712c3baff52e354d4e86770d09df52f108c8690da50f9a18c`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C012-L4__pdf.json` sha256 `1ee7a158cea8d9754abbb074fe96aca70dc5ede7b5e99b8caf36be634c9f978b`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/X003-L1__pdf.json` sha256 `3c5a1fc78b4e42f8a0436633e870bba826018d1d8c3e42c6fe4c3edb6e368d0f`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/X003-L2__pdf.json` sha256 `d41da01dc440c7b9cac24bc98394c21b53aa34f484797eb7d8e90e80a5aaac46`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/X003-L3__pdf.json` sha256 `6d66a5c370cdf3e5b863bb160cb766c13009cd9b00adaf55134abd77b25bf931`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/X003-L4__pdf.json` sha256 `340cbb4524aed96ca72c7a23d205672b5f858660648cda4c7aa6f443b82cef60`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/X004-L1__pdf.json` sha256 `d9e847d25bd1829fa8812f92dfd9ca6240a13deec79ce24ca13384e2bd1de294`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/X004-L2__pdf.json` sha256 `64bf7022e0715bade8eec09b660cb939025ca0b42a5a48379d43b27b09b1330c`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/X004-L3__pdf.json` sha256 `6673cb2ce965d8a51ee4b42a066d6bf64719e1de74d90c2022a09f4b4565476a`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/X004-L4__pdf.json` sha256 `873cf555ca3507ca376de4c7fd78eadac7d928a9b97ea9317367d100f3868e7f`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/run.json` sha256 `b4878ea90fe40f27f073519e7b46b034e820bf208e431d637f5406b230d64ac6`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/jobs.json` sha256 `854f87f9c214736af7d6430d21a5c514a528c61014b0a92476df32291bc1e1fb`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/scores/aggregate.json` sha256 `29e3e515202c01a6687169c43f40ce3ea11a4043a8d2e9402d6d60608ed7b72b`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/scores/documents.jsonl` sha256 `7db96d5555356286fcaa27425154ed4db71075c598002114bd6ba61ebbcfa3ef`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/scores/records.jsonl` sha256 `0a4485f7b99bf62ccc2779f74bc5b10798351f9f060a2634a17922e5044a944f`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/scores/anomalies.jsonl` sha256 `4c434faaefc36a63384e9f4577a082e9ebd24782b668430dfba86924335345cf`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/scores/manifest.json` sha256 `312473693f329fc900cca04dc41acf97ceba2be73aae3b0ce8cfa0916eb9e533`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C007-L1__pdf.json` sha256 `8616115dbb0f46363d0a4308d969e9877efb13ae3257c51781cc37b4adfba2ed`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C007-L2__pdf.json` sha256 `d44f0440d34450bda8832880fcd25898daaa279a128a0b2adbeed05d93861a00`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C007-L3__pdf.json` sha256 `50a2a0b313b73984292ec2791eb2bde027b263eebd2ab1cca40ee7ace6e2431e`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C007-L4__pdf.json` sha256 `abd0c1e2e21989af7013611c3c563ad03e0362af533632ad42dcf3bfdbdd9b09`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C008-L1__pdf.json` sha256 `bd80c14b050228f043d8b848d89f43e698f67d55c17c5884f7305bdb531f71d6`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C008-L2__pdf.json` sha256 `0ee92fc10230f0745649367bddee8f7146b95750e8de434587f8579770807e46`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C008-L3__pdf.json` sha256 `b72e71c42d177059d68bbd6958ec1c7bd3e894a5c91814d0fad04a8d117ba3ed`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C008-L4__pdf.json` sha256 `595428372d5fa2304f7302bc08b7c7fdaa5290cccf013335b35a97ebcaa05497`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C009-L1__pdf.json` sha256 `55e2a609943c1dc8707cb0517f7f344aea3c0e9e798e313e889dde0483a996e5`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C009-L2__pdf.json` sha256 `c583d8e8143283028d610a159213690d3c5e14d3b577355b4320998018de43e2`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C009-L3__pdf.json` sha256 `4742b3427bf8dfb2c7a5e99a23f7e152926ea3c9808e07d6cd145d98795f8c83`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C009-L4__pdf.json` sha256 `658dce0d599e2e402f067ffcc3684f7b10e5e1898fee036c75feee91b8c380ed`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C010-L1__pdf.json` sha256 `fa067e8ade8f310689f89d7c7a8010f5d4542d4500ef7632a2a25af844a20708`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C010-L2__pdf.json` sha256 `50f478caab9e1d6976719010b1416b736f75ee1e87c0a3261763a3425aaff86f`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C010-L3__pdf.json` sha256 `bbbd78a26fd3e177610d05b7624d78cc1dc502e577c8427a3890b0a301a608e9`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C010-L4__pdf.json` sha256 `37638c72b300240c03752232128f01995d236b4a53f2d5b87b916def9bd62119`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C011-L1__pdf.json` sha256 `174d4f20ac7bcc0ba6b51ee70d6f5fcc7cb664cce2dcfd6a774500e6c8c54ff1`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C011-L2__pdf.json` sha256 `07b8359ac3408b57862ef0280038cdb53a0af92038e9a4817a900510e9d301f9`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C011-L3__pdf.json` sha256 `099cceae019b1bbbc55a489f78e9faf5dbc4c09b69003526f4562fea7e60ec87`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C011-L4__pdf.json` sha256 `3cc9cac5ec799d51242e14de0151bca0b0ad26cdfb552d233a220a89cfabe109`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C012-L1__pdf.json` sha256 `259ffae0b344ccb6159510776a2af412848e16557016e11d0018fc273f161cc3`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C012-L2__pdf.json` sha256 `3ab181b90f6d7b63ee6923f88f10c66499fd2ef9b93e036299a33aa14970c040`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C012-L3__pdf.json` sha256 `16a76f527bc67381e2e5b47890b2f65bae9a25861bab3da85e7e855c8bb5d81d`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C012-L4__pdf.json` sha256 `e96a499bd04a87150833144387395fa1ed94191d336def671491987fb0a808ad`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/X003-L1__pdf.json` sha256 `f5c6722c16be5c769243fa226f40ed41401cc2df251e6cce9b93c248c25efa1e`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/X003-L2__pdf.json` sha256 `3f3d9f79ac3cb5c709787861e2a6e004a9df53a26eeba6e2ae476541467e6633`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/X003-L3__pdf.json` sha256 `bee941b8505a30113a1e66048338e02eb2548af8823cdbf43650d757f6af99e5`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/X003-L4__pdf.json` sha256 `106f1d70bc49d970b79ae4cff3843502d9dcbd56b622986405d22fd256562cb9`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/X004-L1__pdf.json` sha256 `5285d4d94b217709586853eada6cdda30ba36d53971e90388eb77fdc797c14b8`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/X004-L2__pdf.json` sha256 `7c95b7d8d280452c89cabb6bf17915eab6ac6ea3dcb64d3551abdd116da5da58`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/X004-L3__pdf.json` sha256 `3be06a20fee446c7b8e874b484c846303d11fc46b5cfffa4344dabdddad38245`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/X004-L4__pdf.json` sha256 `40d582f4f02e84913bd9bb3b1773888ee1b106dee7233be889d8f00775db923e`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/run.json` sha256 `78f1f2a2fe0f03020ecc139367671211091e73a6e45981dcd6dace7f39dfcc80`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/jobs.json` sha256 `44189505a23dc1ae13393c29a45eff74becd0bc8819a9135e9cc6e7178791cc7`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/scores/aggregate.json` sha256 `97002d5d754979717b5924d91e604cf09243192cfe3d70b00adaf73377eb78b8`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/scores/documents.jsonl` sha256 `e79616a9d511152b0dfee8d405cf9e61e22709aa619a353a2194b5b359fbac38`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/scores/records.jsonl` sha256 `8a209a42015983e7f6179a6eedc2636985b729cb8c345cd5e9029d5cc249017f`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/scores/anomalies.jsonl` sha256 `23c1444126b535fda8586bd781436c6c60c2b11059c89a7405f0d5dc65f47955`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/scores/manifest.json` sha256 `9a5c77049312ce84b911622b091fd3223d9ca919a65bcf6f672f48dfd70c03f1`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C007-L1__png.json` sha256 `e1a41ba2e0ee5d7fc086bfebcc70a60c3bce657300168484c2a498592875a158`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C007-L1__scan.json` sha256 `0c38eeb45aaa85fcaa77f7f0475bd2ae62663aca9b7047028df02a7d024fbe92`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C007-L2__png.json` sha256 `d6a405a1d0cd6fb355d312098f83b4ea42e662e6ba57ec0427e1577111cc93c2`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C007-L2__scan.json` sha256 `41952589627f6b1b32f50837ee918a53664cb0d5b8c68f747c0f57da9d7e6b31`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C007-L3__png.json` sha256 `00e5ab86ee0f7dad6b89e4c70196ed7191684933d2dc4976e8af86ee27fbabc1`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C007-L3__scan.json` sha256 `518020732e1967e51a5a0eb90f414de90312f5e4021ccb8ceaae29683ef8291a`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C007-L4__png.json` sha256 `9bf9a9b745990b66ea60a05f2422a00350ffa3f6f9b4dbb9002a94b92619f51c`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C007-L4__scan.json` sha256 `5de5736237d38e2b591b40ee7ce3827161c0038c2eee768c05ef3b08b158795e`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C008-L1__png.json` sha256 `de0108a634e3a763d528cde16f49a364847c12c7cc17e5ecdd17709eb6fa54c9`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C008-L1__scan.json` sha256 `df3aa6a5fd99c56ee043f427c0b4a799374fb5b5c9dc50668f67ceef1ba53e58`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C008-L2__png.json` sha256 `c22d8ee8867435792432275eaad772d735d80c2ef095456a05e0e30509e44bb3`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C008-L2__scan.json` sha256 `70c01474510241b7f8841ee59cfff23e098a850731432939076b6a4796686473`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C008-L3__png.json` sha256 `7203182682f2353fd6906a35f12b7368dd72fd8690cb86c3b1b533c6027f352d`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C008-L3__scan.json` sha256 `97ee4391de086e24ce0b888dca82366d4665561642d3f4d958ae2ec6f187e12c`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C008-L4__png.json` sha256 `700dbe53a85dd7d2407e0a9727e994b8978f519ecc048e1c07a22357d69958dd`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C008-L4__scan.json` sha256 `013d09e0802ae36b1b57770a3972b888bdb3664be9e5c939a8f60dace49ea0ca`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C009-L1__png.json` sha256 `ce4a07933ce5f5bb16a6bb11a1427afba0bed7d1891dcfc3bc435a7fdc746969`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C009-L1__scan.json` sha256 `0ad12295aa316f6e7d75e297711c6ee5692bb7f146b59ffb15665a33ff79eb3b`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C009-L2__png.json` sha256 `789eef7d02f71166bbb34b6189844154dcf841cf68cea99075b8f2909fe6b79c`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C009-L2__scan.json` sha256 `4ed8ebe81af2f94d4d81d4b5670792ff2210fa803fb0a3846f495f8309c4ba4c`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C009-L3__png.json` sha256 `6fd95afb51bf6b2cbabbe91b9b8a97497c2e415219f468cd726a0195a4b1db04`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C009-L3__scan.json` sha256 `c2b57081109c8791e7e761b441505e4ea66b5a2f502e6d7df41501c5895d808b`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C009-L4__png.json` sha256 `ffc784e758cc6ebb2768dc867c01e712493f44429fc2a88fbb5136336b62ad77`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C009-L4__scan.json` sha256 `a4c10e6c9492856d6c85dfbcce538c0662da5e0674a0bb1cba905517fa9be238`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C010-L1__png.json` sha256 `016e90b6196efcbc9adac5770a2f5cb9965fc4c35d5f9f4e814de86b3ef7ff6f`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C010-L1__scan.json` sha256 `a8b585888b9f2ad2b2acf1476d2ecb233836cbb4bee6f31ea11c9b4630b25a02`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C010-L2__png.json` sha256 `22310b00c296995a368d55631ee1836096725b8aa22914af4cf2d53ecd15fed0`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C010-L2__scan.json` sha256 `429c46bd48f17071ebbaa9d02d4e5d71c27e5281adf3dd57f9ddb8f11b8b7a26`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C010-L3__png.json` sha256 `88adfbd5c22cb58d87081c196fbd91f7d37fcce7337ea66c3ef63d67fa3bd577`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C010-L3__scan.json` sha256 `6a2dc13599692c881bba55d2550e742da34837eb1c5f68cb66312e342c797243`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C010-L4__png.json` sha256 `81a92a3246d8551a797d30e9e4cb9e07a0d7f24d19e328bdb3713ae35a2cdc0d`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C010-L4__scan.json` sha256 `95b7abe07b40e2e16f732d77410c8addc9c249a638ac57418d93afcdae0e3926`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C011-L1__png.json` sha256 `e826ec71943c4b7a0f250bd9323285d1b9a3619a58b5237b1cbd86f5845c00fd`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C011-L1__scan.json` sha256 `04018102fa8aa50079f3480db7eb83c1917ed30b29435c067266eb102080a3d0`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C011-L2__png.json` sha256 `ec650dced58c4925a182618ef623f4554621fe32a448d95d296ba0e1977354a5`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C011-L2__scan.json` sha256 `c1de5426bd3342ce17c5ad1008e4e2ca125226aabdf5d6a9fcd9bed60639e112`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C011-L3__png.json` sha256 `1d8c88ac10410a51fa0510b519f9080da684a7950140af40f5c0e612777b303f`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C011-L3__scan.json` sha256 `ce152001139f0a978006dd3e81798a51993010927496851b00f6299aab36de91`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C011-L4__png.json` sha256 `662ce0a5c78ce35e182af43d8f8a0f01bf28509c7a9cbf75d04deff45347b61f`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C011-L4__scan.json` sha256 `ed254678d0f39062000acd8a5266116834ba4e04b55236bb54de658b437a3e94`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C012-L1__png.json` sha256 `bf4aeff74e459448797bc110565a2ab4cfefa50fca393e2b9e230d5b3606aa53`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C012-L1__scan.json` sha256 `38f590abaa52c06353441bb0fd9d0b25744f390df996fda574210ffaf2f04974`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C012-L2__png.json` sha256 `295ff528dbe92ada3c327e876de24a9503c47f1143197cedd1d1a9feddc22edc`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C012-L2__scan.json` sha256 `562bb3bc64033db5081b6baa1e3115e54aa48c71fd921f2df1d400db2aff94bb`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C012-L3__png.json` sha256 `e945edda29b5e782861babb8c370ebe9c728652aa731cea8a69126743962e964`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C012-L3__scan.json` sha256 `13edd43fb573b52c58a6ac7b0b139d0994a895b8bc2f3cd4e059741badc61d46`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C012-L4__png.json` sha256 `8b6b72c716a03ada5482952eb56a5e5337cf2f5cc0978cb72215c07b71d0d881`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C012-L4__scan.json` sha256 `dbb97bac36f74deb1104618cbda736a41036667a9e55984744c991d9d82d2857`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X003-L1__png.json` sha256 `f10f80a452a8808ef261e0084c501f399b2ec91bba848e6f634b1223672fc1e5`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X003-L1__scan.json` sha256 `494781c88a53c1bfe0615d9e4d6a45c89605863aa4f61fb986657b01f2b66af9`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X003-L2__png.json` sha256 `1e93845613a38342557bc7c09fc3084cf7ea8cfaea0e3aa9b71e1351178b1bd8`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X003-L2__scan.json` sha256 `53ff4d2fd75d91563806b8150cd1ffd0dda94a3fd04144c844e41cabd756fb5d`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X003-L3__png.json` sha256 `8819ce60c69796f237dca482ff69ab3fd3aa5a375b37d32427d9648d35ab797f`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X003-L3__scan.json` sha256 `cbe12d33805d93b816d8e0e377dd98ae0bc5367a02b9c4f766bcba9aea58c813`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X003-L4__png.json` sha256 `aa8a19bc0bf7d632490d91930b28dc5cc47e4f6e56c8e347301946d002230cf2`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X003-L4__scan.json` sha256 `e9e8b9df773d598c818ba8fb71cf05dca1a7a5d2bb0f938da63cbde6c032a2f2`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X004-L1__png.json` sha256 `da51c479fa3fe1062dd06897ebab7281f02ead050ecd787b5abd633c828b9263`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X004-L1__scan.json` sha256 `b3cf012c03aa5dbb7ca4bc4aa73a42da7121c9a22da7b6388d4bd9b6f5b85f18`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X004-L2__png.json` sha256 `f070b777cb52c954ecd383daee542d33a12e75a5e7db4706fc2cc2bedaf06e1a`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X004-L2__scan.json` sha256 `849caacbd5b21917da591cd2517781d0a5abfbd9ca72054f979c32bb59bdfeef`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X004-L3__png.json` sha256 `6c5a0ed831bc327f6fdd9ac8b6214bab2e7df2ed19d4f7b779f69dd708a50e8a`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X004-L3__scan.json` sha256 `82bc2279a251e5256a93a053628626854b06be3afa37ffbb369a074048d37e25`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X004-L4__png.json` sha256 `c4c614bc0c6fc94b4e87af2bbb68f52efe83aa1b0df75374373e271c59226e63`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X004-L4__scan.json` sha256 `8f191c459d1a6ff63732554f2b71799c7762dc4a3c35a833804ff99922f0976e`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/run.json` sha256 `81ac90465f524031bd741baa1c0993569bd3868dae96913f0f52d14177039744`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/jobs.json` sha256 `44189505a23dc1ae13393c29a45eff74becd0bc8819a9135e9cc6e7178791cc7`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/scores/aggregate.json` sha256 `8d7542e5d1b38795af4843976e1afd693731d9f4d6b07c79cf0d2b37e57ce354`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/scores/documents.jsonl` sha256 `428207026d419be1fbab83dcc3edfe6245ce107c43ce27760746eeb1b50b0b31`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/scores/records.jsonl` sha256 `5e6cddd93764212bd7f41a9bfb77645cc7a56957a5f9f9958b567a371571fa96`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/scores/anomalies.jsonl` sha256 `9a138293440c3b2dcc93c8b6b7e93749b66d12b5824d3007133a7c685a95a7f0`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/scores/manifest.json` sha256 `3f1ae549e922056d1b1ef301844fff34c4f8dd021081c2de9a0554126d4a619d`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C007-L1__png.json` sha256 `5ad65bfe4189780cbf4dea57655e612c5144cb4540119e30c736c361b0f7d06c`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C007-L1__scan.json` sha256 `ef4557fcfbb44dd4503e8fd2c443dc0b45236dd8c4180bb21bcd1507bd62298c`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C007-L2__png.json` sha256 `28a1aa88f5e6f45c8443217d39ef1559bd879076f04624a3baef1d851f8a9db8`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C007-L2__scan.json` sha256 `5461f1c160241829b4e1e0818058c8202d6d99774e315d6f531e03a214326dc4`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C007-L3__png.json` sha256 `9181844b137afd4e699955b82cd6fb57392fefecd345f1a16d2eb10634a5b78d`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C007-L3__scan.json` sha256 `6b313646126d47fc23aca2161c196127b5f3bd850033d343ed24def8e5abbd1a`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C007-L4__png.json` sha256 `8948edbd558609488a29c19476e4fead56dc35f1322a4896c585bfecd1f29580`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C007-L4__scan.json` sha256 `24602caf6d2dc73cddb3b50b63aeb41194b7d19348cec8e5aa6596d7fdf09843`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C008-L1__png.json` sha256 `8aec5f246cb2f328f93c3ab10a6f04cc7b163e24287db8b15c1526f9b337d2bb`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C008-L1__scan.json` sha256 `d325b7108d9b27b3622bcc4277ffdcf433cd26c9b2f6a744964929feb787cfb4`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C008-L2__png.json` sha256 `54897eab6c6fb7a2fa87a4f7176c6e18e7930b48b4f083d7b7a0f94675dd79ef`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C008-L2__scan.json` sha256 `27f865546024c609d6fc76cfa05af454cc6ae49891e2f186d4ec9eb1bbdda704`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C008-L3__png.json` sha256 `7d2a59617118284582600aa8692cc6ed18f92f7107f570376e77887e76a83f73`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C008-L3__scan.json` sha256 `7f727293faa1d1970cc47c26336495f33c2ddf082e287eae3900102a8cb70df1`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C008-L4__png.json` sha256 `24f4a516ece39fb49a18595af9720acccfdb349db9fe9c3adeb2b0066653bdc2`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C008-L4__scan.json` sha256 `5b646cd77cef4658b9b4db79c4b3cac75bb53b02529059eee4f071882433db4a`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C009-L1__png.json` sha256 `e80d042edbf571cb6c7551c129f8857740744be745e428ff1e8c69181cc96166`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C009-L1__scan.json` sha256 `394b3daba0a81409a7f7fe99653c0e9c7ea6d4b1c4c68db418cd92e39cbc60fd`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C009-L2__png.json` sha256 `0556114d7923054477fe2e3991faa26982a5e6cbaba53b180920ebe2c8916421`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C009-L2__scan.json` sha256 `b263ed114dd70adaf7abfe77fb0592ec5c3798d547add5655840ced26c791754`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C009-L3__png.json` sha256 `91df4ddacd9750c0354b4ca51503c04859482227dbf072ed627648d6d0e43acf`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C009-L3__scan.json` sha256 `60147faa32a9c74025ab80ca6010fcd6617956049b21a93c6dcfd3b33cc9aac9`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C009-L4__png.json` sha256 `0ea82a4d787e6d77bbbf6f54d72acd8bb14b7e6800bf43029adcb13eb663f0d7`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C009-L4__scan.json` sha256 `1687d59dd5982bac2038d9815ccb113367e2f5d765e25c7bedb9b922ea210281`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C010-L1__png.json` sha256 `cab57d0832dc1ec9e6a30f9f2f61c1d4a6c31c68405da032138357c101af530a`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C010-L1__scan.json` sha256 `a2fffe00941fb39a0f8590b9eeb199f58c4d4c1e88dd7c55fd51a510fe6e3f61`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C010-L2__png.json` sha256 `8f5021d74bff98be7bc398130cd5af6a6304926bc471f254aa623bb5997f2984`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C010-L2__scan.json` sha256 `f1620aaf2f4ca978f6372a64568bd10e91d03df1874641b1d6d6dfadb223acee`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C010-L3__png.json` sha256 `7c9d84c842530f136ddaa3caa0527b63449b10806f65f1afcbae95541d6be356`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C010-L3__scan.json` sha256 `8d6fea9d751b704d469b2018650fa7b6eabc9aeb0b138c206a9db830078f60d3`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C010-L4__png.json` sha256 `10a6a6fa8b05bc3fb895c12aef847c3815f2013882038143def78d66ef122f50`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C010-L4__scan.json` sha256 `5d1c7b86b731cbb191fbfc7f6fd1e1af105a09b12026a16b13e6256e5e20c8de`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C011-L1__png.json` sha256 `568f81a8a4ce01457f1fd10a38d1f0135abda429ffaf42f321038f0855c354c2`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C011-L1__scan.json` sha256 `3ec4a68ba488e49f5750aec3133d2ce0a1822c554c07efda8d0ef90a82b9d638`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C011-L2__png.json` sha256 `9d132ef0433676c3176768166961b14e9761993258a0843dc50ebf2a768058bd`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C011-L2__scan.json` sha256 `33806bdafd0bf3e0fbf929abb8245497ecb944a1553a3f2f06f4853fcc4721a1`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C011-L3__png.json` sha256 `0aa8a5e15fb51a7663e627bb6fe10ccb78cc30b76d47dedb5d6d3011b03e8816`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C011-L3__scan.json` sha256 `06bcf8b147da076f64666f1d3d33671af3e0782e562d7d095f84766a5c1a73c3`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C011-L4__png.json` sha256 `9b138434e978d3d592d91bef84fb16c7732e5e2b1c61d1e4121e589ef691736b`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C011-L4__scan.json` sha256 `2f0a6354a08765091412976585646c0b7b39d369a7e6a59aa20d75933b08e374`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C012-L1__png.json` sha256 `169b96d5003ef22513d492ec185e3506d10c01cbd0fef4d2148c69917e832ee9`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C012-L1__scan.json` sha256 `70994d592be5d038336d7707bcf5f77dfc901ef77643ee014c89ea3114bac89c`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C012-L2__png.json` sha256 `99c1427cdb9d60e91b3b26db6a11ec07e295f1a24ea3f7cd6b1a8319b3292d56`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C012-L2__scan.json` sha256 `6b613928060ef3c43365eb6e61e788aae7686ccd1bd94f41d9756bdeb3265121`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C012-L3__png.json` sha256 `ebe96107b3b77e5ed726a8cbd157674552cf5e50ee376f53a73f8959547aac70`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C012-L3__scan.json` sha256 `47835d14bf83b249d4abe832ff416d45e6f8536e700985908a3734305d5f2aa0`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C012-L4__png.json` sha256 `ae28c68d142ec37691bcc83abae10524e102df158e96ae53f242b7392c280be4`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C012-L4__scan.json` sha256 `4affa284c56b1b00890c9828fb50e295f2c349c6fd7096323be20d362470bcee`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X003-L1__png.json` sha256 `72afe5a90111cb9799a46962d527f24f1dc5cd46275c56bbc5cc8f2a8fe4a957`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X003-L1__scan.json` sha256 `29d43ae854a8716cd134c39043723a02ffcc7704f308e35a02ebf3ab1f19012a`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X003-L2__png.json` sha256 `9f3c00798d1752c4c35c4dff0c8fc8194182ff1cefed2087b26e53e870f91b4f`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X003-L2__scan.json` sha256 `10c9eb118744f07a9ea4f9bc8a4bed9b12d3fd760203aa7320b6089a691f72c3`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X003-L3__png.json` sha256 `1d012bb64d094a8480fd6a9eedf7b3d42a3b08f9c71073b2a13ba3f40b6caeed`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X003-L3__scan.json` sha256 `2f8c0c84752cb27ea8258e1055d24334ca5be1f4d4816f99c21c65bbcf4fe7c5`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X003-L4__png.json` sha256 `9e6824fc67078144a8cd42cbd7c98465ab5089444ebdb6492a70ca5888f614ce`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X003-L4__scan.json` sha256 `0fc18b8e93d42bedc485027142ee8455c001292dcbd529777075da835576bf76`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X004-L1__png.json` sha256 `9e4b7e85ef0f98866521cff3c4847e6ac45a9a8fd2715d49aad9576e2b00b63d`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X004-L1__scan.json` sha256 `2ec9ad185db9cff86155dba55237104976a697ef8663804c38d73e61a0ca0d73`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X004-L2__png.json` sha256 `08455fefee775e53058e95341e73815845d6a80121291b59de80d103c335b9d2`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X004-L2__scan.json` sha256 `994b21694231985df40b91b9bfbec692c8626cd705b43f7c65eb97d85665dd8e`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X004-L3__png.json` sha256 `c11c0ed06207e5e0e9c8e2297e21b5d6b26225d81aee9007907ddebe13272100`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X004-L3__scan.json` sha256 `caf72858f064107841a090b8d79f21c95c42c596d5fed72aca0f9ea08266905c`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X004-L4__png.json` sha256 `3ee7dc7fbc4bdd64691609a699513560542683b7d750119c2d7b97daf0baab19`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X004-L4__scan.json` sha256 `fbdf34ac3b35d0922f9b2339bd4d0b7462baa85ade912050027d22f7eb2a2a4f`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/run.json` sha256 `d61657cc96e6429e4faec1897f568f633a5cd305b44a2dd0f13ba2d81c1aa9b1`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/jobs.json` sha256 `44189505a23dc1ae13393c29a45eff74becd0bc8819a9135e9cc6e7178791cc7`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/scores/aggregate.json` sha256 `63c38398b269afc3aca938f6b987923909c42f2324de26a9bc4b521c709ef577`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/scores/documents.jsonl` sha256 `2582d7794ae47b3e8c4091ee1e900dba1f1e3fb7ed5b7dee8ad2ae53f808e452`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/scores/records.jsonl` sha256 `bf2278880bdb74af406458840bfd300f1255d16b8139660a54acc65f7b3a6c6e`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/scores/anomalies.jsonl` sha256 `23c1444126b535fda8586bd781436c6c60c2b11059c89a7405f0d5dc65f47955`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/scores/manifest.json` sha256 `21ccf0b790fa0623aff43bd5f0a7b02e94e7eb66234514f0e54ff8156b6ca4ce`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C007-L1__png.json` sha256 `22728005c667db9a361521939b51fd071892ab51a0a12458d2fac39d8c7473f4`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C007-L1__scan.json` sha256 `f09657c507caaf99a2f4afb99dd5bb056694113a62409e2de0e216d08380a4e3`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C007-L2__png.json` sha256 `c3bbbda4f103e92d2f1eb05a88d9390cea52e9d93afb55e9347b2f5e728e9310`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C007-L2__scan.json` sha256 `6c961e7ed9c2cc98d70c6f5196c643898eb4810e265179b5763f35497a9809b4`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C007-L3__png.json` sha256 `6cc20d83076e47b6eba865392b42efd2c1e2acc8891f17577b4574c59a541ead`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C007-L3__scan.json` sha256 `14724be9826aed8419582486eaaccf66d6571bbdf39457916426b31f9dafa160`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C007-L4__png.json` sha256 `d7148d7b8b4e386f127652bcd82dede27556716a062097c55fcbfafa5b0a848a`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C007-L4__scan.json` sha256 `a5aa916b91c7e2327e02f7ac16c91af128abb471497620abefa0f974b7f52a92`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C008-L1__png.json` sha256 `2316bd885f21d6cd8f3e09b86ace5be23476c78fba221fb6e64a242b9ab52e9a`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C008-L1__scan.json` sha256 `5a8fd54668c21c5f0cbf3297a813f8b91fe0d35bb03271f130992593918cbd2c`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C008-L2__png.json` sha256 `03e308a78ee6207b432403ac790a36fff7e514b9226be636e985d89f58fabcf5`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C008-L2__scan.json` sha256 `2f165c4911ef61b04dc94666255736e6a97ac9ae858681353d0cab1ee5f36795`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C008-L3__png.json` sha256 `e356445b7034ccf8b6fe513cce339c4b8febe782e1955eaf5f4da0201238c595`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C008-L3__scan.json` sha256 `57b90a6def973a052b9edfbe19824195634065a5232c0b1c4885724185770f2e`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C008-L4__png.json` sha256 `3b3cbcfb60b12d1c6059d6fa88df397d7d4a020ff67db7a4035b19872c631db2`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C008-L4__scan.json` sha256 `48fac8169bf84ad67ba4600ff1b648d56b032c7800f46cf38e90e28fc3a76250`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C009-L1__png.json` sha256 `5ca5fd33482f691268bd494a13bf4af5c53f5124c3ac53421fcf409cc54d80c6`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C009-L1__scan.json` sha256 `ad8062316ba6bb5ad4d916a4e0bb54446c60b6e624fa99bd74decb38d78b1618`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C009-L2__png.json` sha256 `c5eb217bd555e9d5417934c5bfc2d12e3f8b5006b45c10a9f6edf8e9d5aa9ce3`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C009-L2__scan.json` sha256 `36a1ce67a10e4518cb97742b666e1b5d0adf11c7b54e390a433c4e9bc54b436d`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C009-L3__png.json` sha256 `550bb8f1ffd043533d674a775ff2feae9a3205e2eb7605020b411ea050c22582`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C009-L3__scan.json` sha256 `d7513cb84d016f9ad3ca7a2509c8dd8988957e49912ba13957ce05bae82421b7`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C009-L4__png.json` sha256 `5a07b5ba06a1e346b313e0ab7d255e9fe9c2e3ab9f5d1b2be58f8eb94c285860`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C009-L4__scan.json` sha256 `dd00f4ae27f2c7b4f84a3102c6e105e01bc0b9305c27fca14ccd9326de6b0a45`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C010-L1__png.json` sha256 `41f5baffd0b868d600a4d158e1650896ba619d764f1c090743406280965d4869`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C010-L1__scan.json` sha256 `b53c2799ce11197ca3f8374a7719c48c94be4e722991110c52b691baa3a3c6bf`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C010-L2__png.json` sha256 `82f7bb7b52386389e2844fac98eb7ab200538375a0af3d06b3c4b3f008352068`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C010-L2__scan.json` sha256 `ceb83c53a968c1dfe62514570928419385501c08ebcf32096c4645a6263f9e82`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C010-L3__png.json` sha256 `f8f7c5aadd07ec8baaa6ee792313cbe34ff94079242b47a6d18b3ba205f1a9b9`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C010-L3__scan.json` sha256 `bc1c3b0d3c8daafdbeab642d6f2715c78d26b46c0956eab97875e930f3d0455d`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C010-L4__png.json` sha256 `3e5d029209d4d0362c21d80db99b31665e8b27dd581b9c1236d3b89309221039`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C010-L4__scan.json` sha256 `c6d129a82811d3d51b7e513fc78e5272dd5683fd1300ead3c51e523b5a38eacc`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C011-L1__png.json` sha256 `93b53c988ecc7eab1042063d51f4eafef74fc95c40f06ce249ef5a4bc2d22a31`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C011-L1__scan.json` sha256 `75bed2ed3a5d86cf7d7f93df57a1b4ad824ed4cc2b2e4b1d7be56d13470b9cf6`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C011-L2__png.json` sha256 `9053994286b42599cd56abf09e443f3da6f4d7f0d91f47fc2ed82c2a0e49d386`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C011-L2__scan.json` sha256 `25146ad6d4d983f232b25b03b78ba7736ee7d810c8d496a5b34b4e210fd6cfcc`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C011-L3__png.json` sha256 `c66d25273d517b897c36ba78ea7d4c388c1fe091dc9e1ee6438bf57828407fb8`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C011-L3__scan.json` sha256 `f3b14d4cfafca0b02643b40c4c33e1439fa6a4fd6616764e7d1e69f6994bcb8b`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C011-L4__png.json` sha256 `85ca6b16bf87485b74cffb152862d6c13e9666d55ff8eb7b2c0d9a2fdbcf87dd`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C011-L4__scan.json` sha256 `39d4ea9e837e9c6228d60370deb27cdd3fcf059b66665d432a2a3015955bb216`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C012-L1__png.json` sha256 `b691d54874a4bb60b40bf1e8182f9bfbc06e8b91962034d737b6dcbd4a3ec587`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C012-L1__scan.json` sha256 `0621429acd54f12fcb2c55af1831352ee2ddc6614994b7412717ae1bedfe44de`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C012-L2__png.json` sha256 `e5b1fded6d74664fe80624124b76311a14e640e7df24724692164168b0532637`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C012-L2__scan.json` sha256 `5d68eb4b00dc5f5b966e90bc6f031b61f8cd7a9d892c190b5cfe37a848181164`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C012-L3__png.json` sha256 `e5c6fc98045c799f8217950f9378364ac0c6fac98ab831b73b57c0d43389443a`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C012-L3__scan.json` sha256 `a9508ed1ac6e3147fde5f3a9cf320450e8a181647384791ec4373830c2c5cd7a`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C012-L4__png.json` sha256 `b8673c1440269307bc59ab67986ce332b5102941f5075c740170cf375ce08856`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C012-L4__scan.json` sha256 `1e854445df966e650924a48c6cf8b7f8c6a82488bedfce1609ba1046fbd6c6f3`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X003-L1__png.json` sha256 `918e9099fcb385f0b7fb008ab55b407b66c3836bc0c2298ddb459f51afb64d93`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X003-L1__scan.json` sha256 `3e36595819d6e9c2ef00f270b2595c439cfcaa24e1361b2078a0524ea8e08b06`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X003-L2__png.json` sha256 `e5311496a83f1e308bc1afa0491c03f03fdd3d6534d8909e7dd40cf0f64f8e38`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X003-L2__scan.json` sha256 `94ffd0ae6cd87c2bf36fd4dc0c5467894323b35c68fbb5f0cbd92efd235298fe`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X003-L3__png.json` sha256 `638ca9812378e83a6bbc393e2b573de0262c2ce56072ffe4553deb76b8babc4f`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X003-L3__scan.json` sha256 `0fb0362f0ab0016c9ebb8c149a0aee85a21e63e3522a7768703627ee95d2877a`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X003-L4__png.json` sha256 `a61d5b772ee4d4804dcc2caccf7d705eb2d2ceab2d11c20008cc3c395d5cc0da`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X003-L4__scan.json` sha256 `bd0fdf9294f9018cdb9c9bab17f157eaa61e6228d86a00fb144f10af007efd8a`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X004-L1__png.json` sha256 `237b735d7695cf3311851d39f1d7cb06e98049f5bf7e2688a44aa74d16c5e09d`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X004-L1__scan.json` sha256 `48c4c0693b55931e41269a124443d65a667ebe38803204431b2e557aaf46e7ce`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X004-L2__png.json` sha256 `b11aa289981901d2201e5a439846ed64d0e3b98e343187bbf78bb69d723e7ecd`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X004-L2__scan.json` sha256 `741540aee97e81c0639973353072b162d38362b0dd7e8ecac2e62ee676d095f3`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X004-L3__png.json` sha256 `ef5611aa264283cc5c938ac45506e0023407fdf52e2a8e4dfd36c81010a2abab`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X004-L3__scan.json` sha256 `0aaeaf1bcb2e32118cc670e0e1517e0f29bb9e71f5c601f324ffabdc72d9bb2e`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X004-L4__png.json` sha256 `f69c4ec84fd64d1cfb0b0a39ff1546c6ada0f6a626a3c11c117143f4a24b52bb`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X004-L4__scan.json` sha256 `604a4e1adcfc56ce3c7b2cab4f36bb4700265b6f0325755a72471ea96daf9eb1`
