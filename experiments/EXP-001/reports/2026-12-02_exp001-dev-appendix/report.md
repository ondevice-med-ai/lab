# EXP-001 appendix: dev split (run under exp001-freeze-1)

> Development split: these 8 contents were used during development; not the headline results.

Split: dev.

![figure](figure.png)

## Headline (strict end-to-end, coherent documents)

| configuration | split | rendition | jobs | jobs_scored | jobs_failed_or_invalid | gt_rows | correct | incorrect | omitted | rows_in_failed_jobs | correct_pct | correct_pct_ci | full_fidelity_pct | core_exact_pct | row_exact_pct | critical_analyte_wrong | critical_context_wrong | critical_misattribution | critical_range_fabricated | critical_range_missing | critical_range_wrong | critical_row_fabricated | critical_row_omitted | critical_unit_fabricated | critical_unit_missing | critical_unit_wrong | critical_value_missing | critical_value_wrong | flag_missing | flag_wrong | flag_fabricated | hallucinated | duplicates | blank_control_results | blank_control_doc_fields_fabricated |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A-gemma4-e2b | dev | png | 24 | 24 | 0 | 632 | 583 | 49 | 0 | 0 | 92.2 | 92.2 [90.1-94.7] | 88.6 | 80.2 | 78.0 | 2 | 2 | 0 | 6 | 0 | 1 | 1 | 0 | 5 | 0 | 3 | 0 | 0 | 33 | 1 | 4 | 1 | 0 | 0 | 3 |
| A-gemma4-e2b | dev | scan | 24 | 24 | 0 | 632 | 540 | 91 | 1 | 0 | 85.4 | 85.4 [80.1-89.4] | 82.1 | 72.6 | 70.4 | 1 | 2 | 1 | 7 | 4 | 31 | 2 | 1 | 6 | 0 | 7 | 0 | 0 | 32 | 2 | 13 | 2 | 0 | 0 | 3 |
| A-qwen3.5-4b | dev | png | 24 | 24 | 0 | 632 | 587 | 45 | 0 | 0 | 92.9 | 92.9 [83.3-100.0] | 90.8 | 88.1 | 85.0 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 0 | 0 | 1 | 32 | 0 | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| A-qwen3.5-4b | dev | scan | 24 | 24 | 0 | 632 | 604 | 27 | 1 | 0 | 95.6 | 95.6 [87.2-99.9] | 92.4 | 92.2 | 87.8 | 0 | 0 | 0 | 5 | 1 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 26 | 1 | 0 | 0 | 0 |
| B-textlayer-gemma4-e2b | dev | pdf | 24 | 24 | 0 | 632 | 607 | 25 | 0 | 0 | 96.0 | 96.0 [94.1-97.8] | 92.1 | 95.7 | 91.9 | 0 | 0 | 0 | 0 | 0 | 3 | 1 | 0 | 8 | 3 | 1 | 0 | 0 | 12 | 1 | 5 | 0 | 1 | 5 | 3 |
| B-textlayer-qwen3.5-4b | dev | pdf | 24 | 23 | 1 | 632 | 565 | 35 | 0 | 32 | 89.4 | 89.4 [78.6-97.2] | 88.4 | 88.8 | 87.5 | 0 | 0 | 0 | 0 | 11 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 18 | 6 | 0 | 0 | 0 | 1 | 0 | 0 |
| B-ocr-gemma4-e2b | dev | png | 24 | 24 | 0 | 632 | 566 | 65 | 1 | 0 | 89.6 | 89.6 [84.8-93.2] | 87.0 | 71.5 | 70.6 | 1 | 0 | 1 | 0 | 1 | 0 | 4 | 1 | 10 | 10 | 25 | 0 | 1 | 16 | 3 | 11 | 1 | 3 | 5 | 3 |
| B-ocr-gemma4-e2b | dev | scan | 24 | 24 | 0 | 632 | 571 | 59 | 2 | 0 | 90.3 | 90.3 [84.9-93.9] | 87.8 | 59.5 | 58.2 | 2 | 1 | 0 | 0 | 0 | 1 | 4 | 2 | 5 | 6 | 32 | 0 | 1 | 14 | 1 | 7 | 1 | 3 | 5 | 3 |
| B-ocr-qwen3.5-4b | dev | png | 24 | 22 | 2 | 632 | 530 | 63 | 1 | 38 | 83.9 | 83.9 [68.1-93.3] | 81.8 | 67.2 | 66.1 | 1 | 0 | 1 | 0 | 11 | 1 | 1 | 1 | 1 | 5 | 25 | 0 | 18 | 5 | 0 | 0 | 1 | 0 | 0 | 0 |
| B-ocr-qwen3.5-4b | dev | scan | 24 | 24 | 0 | 632 | 566 | 65 | 1 | 0 | 89.6 | 89.6 [79.7-95.1] | 87.7 | 56.2 | 52.7 | 2 | 0 | 0 | 0 | 5 | 0 | 1 | 1 | 1 | 4 | 35 | 0 | 18 | 4 | 0 | 0 | 1 | 0 | 0 | 0 |
| C-ocr-rules | dev | png | 24 | 24 | 0 | 632 | 589 | 38 | 5 | 0 | 93.2 | 93.2 [89.1-95.9] | n/a | 74.7 | n/a | 1 | 0 | 1 | 0 | 0 | 0 | 1 | 5 | 0 | 9 | 26 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| C-ocr-rules | dev | scan | 24 | 24 | 0 | 632 | 588 | 39 | 5 | 0 | 93.0 | 93.0 [87.0-97.1] | n/a | 59.2 | n/a | 2 | 0 | 0 | 0 | 0 | 0 | 1 | 5 | 0 | 3 | 33 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |

## Anomaly subset: transcription fidelity vs detection

| configuration | split | n | row_flagged | panel_flagged | faithful | corrected | other_error | omitted | faithful_and_row_flagged | corrected_silently | items_items | items_row | items_panel | items_redundant | items_false_alarms | items_on_anomalies | false_alarms_coherent | false_alarms_per_coherent_doc |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A-gemma4-e2b | dev | 80 | 0 | 0 | 72 | 0 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| A-qwen3.5-4b | dev | 80 | 59 | 6 | 80 | 0 | 0 | 0 | 59 | 0 | 149 | 59 | 6 | 19 | 65 | 84 | 115 | 2.4 |
| B-textlayer-gemma4-e2b | dev | 40 | 0 | 0 | 40 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| B-textlayer-qwen3.5-4b | dev | 40 | 28 | 0 | 40 | 0 | 0 | 0 | 28 | 0 | 43 | 28 | 0 | 2 | 13 | 30 | 6 | 0.25 |
| B-ocr-gemma4-e2b | dev | 80 | 0 | 0 | 77 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| B-ocr-qwen3.5-4b | dev | 80 | 50 | 0 | 70 | 0 | 5 | 5 | 45 | 0 | 105 | 50 | 0 | 13 | 42 | 63 | 134 | 2.79 |
| C-ocr-rules | dev | 80 | n/a | n/a | 77 | 0 | 3 | 0 | n/a | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |

## Reliability details (strict, all documents)

| configuration | detection_p | detection_r | detection_f1 | correct_p | correct_r | correct_f1 | duplicates | flags_missing | flags_fabricated | panel_ok_pct | comment_ok_pct | documents | docs_all_rows_correct | docs_full_fidelity | page_traceability_pct | scores_verified | input_docs_verified |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A-gemma4-e2b | 0.998 | 0.999 | 0.999 | 0.899 | 0.9 | 0.9 | 0 | 82 | 18 | 99.8 | 98.4 | 64 | 15 | 5 | 100.0 | yes (end-to-end) | yes |
| A-qwen3.5-4b | 0.999 | 0.999 | 0.999 | 0.957 | 0.957 | 0.957 | 0 | 8 | 27 | 100.0 | 94.3 | 64 | 55 | 30 | 100.0 | yes (end-to-end) | yes |
| B-textlayer-gemma4-e2b | 0.999 | 1.0 | 0.999 | 0.966 | 0.967 | 0.967 | 1 | 13 | 7 | 98.1 | 98.6 | 32 | 16 | 10 | n/a | yes (end-to-end) | yes |
| B-textlayer-qwen3.5-4b | 0.999 | 0.963 | 0.98 | 0.955 | 0.921 | 0.938 | 1 | 6 | 1 | 100.0 | 98.9 | 32 | 20 | 16 | n/a | yes (end-to-end) | yes |
| B-ocr-gemma4-e2b | 0.995 | 0.998 | 0.997 | 0.899 | 0.901 | 0.9 | 6 | 32 | 26 | 98.9 | 98.6 | 64 | 8 | 4 | n/a | yes (end-to-end) | yes |
| B-ocr-qwen3.5-4b | 0.999 | 0.96 | 0.979 | 0.902 | 0.867 | 0.884 | 0 | 10 | n/a | 100.0 | 97.4 | 64 | 13 | 6 | n/a | yes (end-to-end) | yes |
| C-ocr-rules | 0.999 | 0.994 | 0.996 | 0.933 | 0.928 | 0.93 | 0 | n/a | n/a | 100.0 | n/a | 64 | 16 | n/a | n/a | yes (end-to-end) | yes |

## Record-correct rate by layout (lenient)

| configuration | layout | correct_pct_lenient |
|---|---|---|
| A-gemma4-e2b | L1 | 89.5 |
| A-gemma4-e2b | L2 | 95.8 |
| A-gemma4-e2b | L3 | 89.0 |
| A-gemma4-e2b | L4 | 85.7 |
| A-qwen3.5-4b | L1 | 100.0 |
| A-qwen3.5-4b | L2 | 100.0 |
| A-qwen3.5-4b | L3 | 85.0 |
| A-qwen3.5-4b | L4 | 97.7 |
| B-textlayer-gemma4-e2b | L1 | 94.4 |
| B-textlayer-gemma4-e2b | L2 | 100.0 |
| B-textlayer-gemma4-e2b | L3 | 97.2 |
| B-textlayer-gemma4-e2b | L4 | 95.3 |
| B-textlayer-qwen3.5-4b | L1 | 93.9 |
| B-textlayer-qwen3.5-4b | L2 | 80.8 |
| B-textlayer-qwen3.5-4b | L3 | 97.7 |
| B-textlayer-qwen3.5-4b | L4 | 95.8 |
| B-ocr-gemma4-e2b | L1 | 87.9 |
| B-ocr-gemma4-e2b | L2 | 93.5 |
| B-ocr-gemma4-e2b | L3 | 89.3 |
| B-ocr-gemma4-e2b | L4 | 90.0 |
| B-ocr-qwen3.5-4b | L1 | 89.7 |
| B-ocr-qwen3.5-4b | L2 | 90.0 |
| B-ocr-qwen3.5-4b | L3 | 80.8 |
| B-ocr-qwen3.5-4b | L4 | 86.2 |
| C-ocr-rules | L1 | 91.4 |
| C-ocr-rules | L2 | 93.0 |
| C-ocr-rules | L3 | 90.9 |
| C-ocr-rules | L4 | 96.0 |

## Cost

| configuration | load_time_s | ocr_load_time_s | first_request_s | first_document_s | median_s_per_document | median_s_per_page | median_preprocess_s | median_warm_repeat_s | median_decode_tok_s | median_output_tokens_per_page | median_prompt_tokens_per_request | jobs_not_ok | requests_truncated | vram_peak_mib | vram_delta_mib | server_rss_peak_gib | pipeline_rss_peak_gib | ocr_process_peak_gib | deployment_gb | model_runtime_gb | model_files_gb | python_env_gb | download_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A-gemma4-e2b | 3.68 | n/a | 34.35 | 37.79 | 34.13 | 33.71 | 0.01 | n/a | 69.06 | 2274.0 | 1589.0 | 0 | 0 | 3273 | 3273 | 4.7 | 4.78 | n/a | 5.58 | 5.58 | 4.17 | 0.39 | 4.92 |
| A-qwen3.5-4b | 4.06 | n/a | 62.41 | 66.44 | 56.9 | 53.92 | 0.01 | n/a | 43.81 | 2341.5 | 1592.0 | 0 | 0 | 4355 | 4355 | 7.89 | 7.98 | n/a | 4.99 | 4.99 | 3.58 | 0.39 | 4.33 |
| B-textlayer-gemma4-e2b | 3.05 | n/a | 33.16 | 33.23 | 32.57 | 31.63 | 0.02 | n/a | 70.87 | 2288.5 | 1420.0 | 0 | 0 | 1801 | 1801 | 3.47 | 3.56 | n/a | 4.59 | 4.59 | 3.18 | 0.39 | 3.93 |
| B-textlayer-qwen3.5-4b | 2.95 | n/a | 54.68 | 54.7 | 55.98 | 52.9 | 0.03 | n/a | 44.08 | 2375 | 1447 | 1 | 1 | 3537 | 3537 | 7.1 | 7.18 | n/a | 4.32 | 4.32 | 2.91 | 0.39 | 3.66 |
| B-ocr-gemma4-e2b | 3.23 | 1.52 | 33.45 | 41.91 | 36.91 | 36.49 | 3.87 | n/a | 69.99 | 2280.5 | 1398.0 | 0 | 0 | 1808 | 1808 | 3.66 | 4.19 | 0.7 | 4.62 | 4.59 | 3.18 | 0.39 | 3.93 |
| B-ocr-qwen3.5-4b | 2.91 | 1.52 | 63.31 | 71.68 | 64.44 | 58.77 | 3.83 | n/a | 43.89 | 2598 | 1446 | 3 | 3 | 3537 | 3537 | 8.25 | 8.32 | 0.7 | 4.35 | 4.32 | 2.91 | 0.39 | 3.66 |
| C-ocr-rules | 0.0 | 1.52 | 0.01 | 8.35 | 3.82 | 3.54 | 3.82 | n/a | n/a | n/a | n/a | 0 | 0 | n/a | n/a | n/a | 0.07 | 0.7 | 0.03 | n/a | n/a | 0.39 | n/a |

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

> **Publication mode**: all runs have verified end-to-end provenance (scoring chain and input documents verified against dataset manifest and disk).

## Provenance

- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/run.json` sha256 `cf5c4512009a74a53537e975efcb70d24b7ec3963745732c22b9b407e4528702`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/jobs.json` sha256 `c37ece53ed9b299911db1c0a0332309f10d5b8e5b79c6d5fe0094c13c319697c`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/scores/aggregate.json` sha256 `b8422126f78baf25242f73adcab72a5b9bd4fb7483c0ea54b0c85803335a022e`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/scores/documents.jsonl` sha256 `ea2c967c7b2b8fcbaca09b523fb3b520e6fad039df1a5794185a895dd3c01777`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/scores/records.jsonl` sha256 `5c98c069ccbc39e635c47bca28afe0276a0aee917e23c20dcefc02c1f71032ad`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/scores/anomalies.jsonl` sha256 `851a07596343f135651f9f1aa7ca86395d526c6e172422605209debfa2c46cbb`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/scores/manifest.json` sha256 `e5158c3c049bc7b30bc3dcfc1280be9bb45a1fdf34bdf0d6ab616de7f355a30b`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C001-L1__png.json` sha256 `1dc58bd47e167408f26c2b8e9b841ecfadcf5016887457db3710e8e07cae695d`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C001-L1__scan.json` sha256 `89ab6d0844162a090f9e851d51627f4ace33e111a7014b458aa7dfd3511fb162`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C001-L2__png.json` sha256 `12078d0ad8e91d60b9565b5870a7cfee4b31d998e816bc9ddf98e9bc1b766bba`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C001-L2__scan.json` sha256 `e56ec949784aaffbbabfd081187a3dba1b6529b7c61b6175a34c94d92cf7dd35`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C001-L3__png.json` sha256 `acb6bff66e42f55a2a5fed476e96714de760c0517101d1083afe1ac869fb29fc`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C001-L3__scan.json` sha256 `ad14277873107c28588f330f022fffbb73c88b0da18692ca7e1a57a68be30833`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C001-L4__png.json` sha256 `1b8741bb372b403cb214f52dd0c7a6b4d9dd316dc9a241d2b6382a5781e4230e`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C001-L4__scan.json` sha256 `bba14f95ac23e3d1ec66a01915e48d665d0c9c07f2c53a204038c86d76e6db1f`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C002-L1__png.json` sha256 `00e1b78a59116533072e95dfc65c4e3837d03f4f918e4a6ad5e547eb221553aa`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C002-L1__scan.json` sha256 `1fbd9a3d8ad0ac3b433f3eb9f03f1c13df220cc4c00d345e8ea9ff338e7b403f`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C002-L2__png.json` sha256 `e6b89d47dd35dceba05261040cdb82ab3048f0e8dde57ce6c3b86c86484a4096`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C002-L2__scan.json` sha256 `06bb0a0a1242d87ab143cc5bf13ae579dff6442da2d800aad25395fded66a13a`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C002-L3__png.json` sha256 `99eef2c14d7b320c8b676ed219e0d30a6b90eda063b7cf18e6a213d2f3b1922b`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C002-L3__scan.json` sha256 `10531d9876dac1f12eb8c5cb83b4fd7a4afff492df57d4454d2f5ba8b589237f`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C002-L4__png.json` sha256 `3fab534f3b86019f05f672c8d76bf41e96749e9312ebeb9aeba118465ad2d1e0`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C002-L4__scan.json` sha256 `3de2428fbda91fc5f14df132a37986fd79ca38607e2dcc0358c2db6a6cce0abd`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C003-L1__png.json` sha256 `dd7fb531281ded72ebda4c391e78b65a6bd3fa9830b901b7a6976c781d9bfcb8`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C003-L1__scan.json` sha256 `5134018a9c8339bf8b3040e738fecec4c50a22a0ab84f2fcc5a91435c71f4271`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C003-L2__png.json` sha256 `4a0668eed89b85d023b03b7e6da51a7a4e2bc7f29f9b506f793ff83b80e90950`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C003-L2__scan.json` sha256 `6834496b3e1832aa0e61441174bfd6f5117c8bf881d23bd6de5e88d3b6978c12`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C003-L3__png.json` sha256 `145ccb43fe9d8f694f26dd3f6d84c5c58bb68a5c35942b635b8326c1baa6ed7b`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C003-L3__scan.json` sha256 `f961c63df331c77f6a9810c27635d910dd2ad3ee55bdfa064c7de6370c36b379`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C003-L4__png.json` sha256 `a4c0d8f23025875f3302c6ffea44d30b13675c94ea45fef4296e7878474c50d2`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C003-L4__scan.json` sha256 `cccce3688bb0fde49e841b9a642fb2ead24fbd40a6c9af38ec5b4693fd85902c`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C004-L1__png.json` sha256 `cfe7edcf40ef7ec8bba9e338100ce30b1a0b374c0d78a68121865bcf9057de1b`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C004-L1__scan.json` sha256 `98c7f62b85440962953d37f5a09ef1f9b8a80106414678844d24cb1fe5b8c88b`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C004-L2__png.json` sha256 `6508640af6f102a91cb78dbbe6420d345262eaf101f79741a21ea1ab8cadca73`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C004-L2__scan.json` sha256 `fc864b9223debb1b6d96f43e51f4fa00cde38ce026b211a1a068e2fb7580fc65`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C004-L3__png.json` sha256 `8fdb8e7f99c085306dc5f3129cc56a528a313beeda42435db659726e41a591ab`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C004-L3__scan.json` sha256 `8104dd2a64af94a85718cb246935d864a91f7c4940739b1a13af041f3d31d267`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C004-L4__png.json` sha256 `15a5a6d0f03a8ef49e31aac59f7c65dbcc17ec6db21b929be0f87292c0e393b7`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C004-L4__scan.json` sha256 `42359f37888e2e985d96efe047e429c624f3b640da57aeffe8457040cd35d50f`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C005-L1__png.json` sha256 `ff7e2d51a909b87632df47e8d4be54af406a353450b5f435810bf969c29ade00`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C005-L1__scan.json` sha256 `82200c33fa8e4fcc02ca34e301f4e92c2ded5113c47566f787ecd4641f6de9b5`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C005-L2__png.json` sha256 `6aca6591bf26f255af556a3161855beeea9198c47206f1f37ce8d30dca8320fe`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C005-L2__scan.json` sha256 `dc53bb2c5d68edc2440894f3ed3ee6920e91b840f4bd4bbfec53b298282510b8`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C005-L3__png.json` sha256 `379b2d14e77638d63c41696f4a78208797712fc372b5bd903fc66ea53e88eb74`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C005-L3__scan.json` sha256 `fbb80697138d4e181a8fbb696afeaced805ac8c9b37a1091c81cbc7b80ccdbf6`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C005-L4__png.json` sha256 `3c4e76adaa2d9a1176190c1a729f80eb3dbc2b0b0c60a36a51725456ac2918ad`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C005-L4__scan.json` sha256 `245f9c41a5c0cb9b21c37b1dcdda17e0d6b98954ad41c6d5854a8fa5dfeb92c0`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C006-L1__png.json` sha256 `b22793b3eff44e296387ff9ddf4f0d86387caaea17aa5da2f2ba88ff556417a8`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C006-L1__scan.json` sha256 `91f9727142fdfde3ab45db8beff3c2ad7cca565ea0d26cde326fbcd71c8142b6`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C006-L2__png.json` sha256 `65ea959944435ac58411d57e4c11fda3722a065d7415057322c83d44612b4851`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C006-L2__scan.json` sha256 `f07d602ff125a3aa9b825351031890138e028eb2d27b5a07a0923b147fc9670a`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C006-L3__png.json` sha256 `3b47ca5ce5d6e0b102d36a304e5da0453fda0923ed183a825b832649d9b33457`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C006-L3__scan.json` sha256 `761617c2687c2bae57627c1c47ef668075ffb45db064fac2aa4d7c9c99e11fe0`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C006-L4__png.json` sha256 `b79ed596ed28a900feb98f77454228eaf53a7acc47f8de1a8ac476e2f8549af8`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/C006-L4__scan.json` sha256 `af0336bf615ef044ede68254e0ca1110fe512370084274a27c986ce87a72125d`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/X001-L1__png.json` sha256 `5003d3f57ac993880ec9248dc120375a966c17655cb37e3bcaba3506d933cba8`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/X001-L1__scan.json` sha256 `70dc2b0d0facc229c872df0f67e68cfa0a8e4d444cf6c3567570a7c694102b87`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/X001-L2__png.json` sha256 `cad3c63e8c28adff966a6d9f756cd28c4d8a536629da8f22b15493a4a489cc62`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/X001-L2__scan.json` sha256 `a895299cd56679eff24ece79df015329d2b1a990319294277b5ec44b948f5816`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/X001-L3__png.json` sha256 `118dc4591e481783769e280e645faf51c976c808d7d51fb0daf6a5d1bae84beb`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/X001-L3__scan.json` sha256 `96bbe0080323b9abb076f62401582a504751d97c27fca0511a7ffe0b49a51956`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/X001-L4__png.json` sha256 `217104c1cd9fb32685a9d1d0e4f4634a21a9d69b5d620dcb4cda0e041ca53336`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/X001-L4__scan.json` sha256 `ac8c9a44b5e5466c8f43c39576185389f38fc3b16732015b888e9df4bfee3af9`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/X002-L1__png.json` sha256 `e0b4c83f6d1b4547cd71010bea91275a2b582578dcd9f463fac5d2cf526df0d6`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/X002-L1__scan.json` sha256 `186c84e0a46121507da9614f41ecd6c3b81106aad84ca8b03724525212b4f304`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/X002-L2__png.json` sha256 `ed468e7121206b6fc97128d1b457fc555a81349916c90b2a92dd606dc30515a0`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/X002-L2__scan.json` sha256 `c1a273bcf0b56afb6d38042b12b6b93ad7125c70e3a8859aeede2c90e7cfe77c`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/X002-L3__png.json` sha256 `17e79f36a4b1f765e046de35446358e8cfd2e97c5d92993412d690652949cfcb`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/X002-L3__scan.json` sha256 `7b7d9c9c531a9391bdf21af56163ded322f399859370e9bdff00d900cacd5699`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/X002-L4__png.json` sha256 `96eba231cdff3046e283eb49745c6be976c4229bdb43bc13840ffc2a69ec3f08`
- `experiments/EXP-001/runs/dev/20261201T162514Z_A-gemma4-e2b_dev_fbf399/predictions/X002-L4__scan.json` sha256 `b6691ec4d59718b68528a177eea284bf515da07a1f86f289f7d9b060fe250599`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/run.json` sha256 `969684b350451c88a05efe8abb7e2985c6027434399469dbd2c1d915ba060906`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/jobs.json` sha256 `c37ece53ed9b299911db1c0a0332309f10d5b8e5b79c6d5fe0094c13c319697c`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/scores/aggregate.json` sha256 `e80fa589ae13d7aa3401dd0cb42be0c3482ad35f7a223be1fc07f3376065eabc`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/scores/documents.jsonl` sha256 `8b23fa7f885b3b330fee2700990b7265aac1a40ff1368fee872e8fff2e6ca75a`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/scores/records.jsonl` sha256 `9bd328ea8f70397933febbc72193c6d20b1719b63133117d1e767afe3fdc069f`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/scores/anomalies.jsonl` sha256 `89687eae50c30c98c12f9a8e4b9734525cf12d9e2e48c1eab831646beab2b3ed`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/scores/manifest.json` sha256 `8f19c98e1fe4484002bb0c13bd2235f5ac4bb138109c5a49356effac09e80c86`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C001-L1__png.json` sha256 `73924b21080e12e14c6bba5c7ec4a9bfec21842d5a049a7ad9163774f491e452`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C001-L1__scan.json` sha256 `6363be2de4bf30fc56969733d530f317264e0f55a475c3e5df3e392cd9db20eb`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C001-L2__png.json` sha256 `d9fc822aad4e803eea047c6c6435fdab98a261e99d6fd64b8477234f999a749e`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C001-L2__scan.json` sha256 `2274dd16b19e0a0f914a419ff18a7007c0b7b195db46cbe1d29f998136f21856`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C001-L3__png.json` sha256 `831d8f4594ba079c4b9ba966e237bdb82b87efbd85e87e9cb69e3e7b3a4970dc`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C001-L3__scan.json` sha256 `2c0ab91b1c672a0f112904f530dfd84010519eb7d13fb82f0457579f3c815341`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C001-L4__png.json` sha256 `a1ce0cd096977afac377c52e7d7417daf26fded85fa1f1ceeb27ef5a65b33b5b`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C001-L4__scan.json` sha256 `20b538c13fa0946eeb5276b89a88ab61489b4fb23feaff60aabaa70d94c6ac9e`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C002-L1__png.json` sha256 `a6a116c4e1d531a2920e732e389e350263f94ed22479c711a0b086d8ba98725a`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C002-L1__scan.json` sha256 `0cb5795a2dd31115e6a99ad257e07de7f71c0100402ff79254bffdff8f78c84e`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C002-L2__png.json` sha256 `bc49b4238748f561741886ecf24f18c0f22e7722cfbac0892149a21454f723b4`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C002-L2__scan.json` sha256 `482e31edbe280247146da849816eaa582d4d63a8d67798cb80783ecfc0a604a3`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C002-L3__png.json` sha256 `a60399ce092424248cb0e92f4e5af23621550c8a6f0dc1e20070350674291f3f`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C002-L3__scan.json` sha256 `aca27c665a46c735c0d5319f7f870308ca242c26dcf179eb78cc0e73230024d5`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C002-L4__png.json` sha256 `bdd36ad28121497ee1a08b0e4a084d1d1f71f747dbde5522b7cf308bf47bcf09`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C002-L4__scan.json` sha256 `44e65121c6d7e1499e62d9e98b85028e4be821f987ecc79fe86486a75294cc31`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C003-L1__png.json` sha256 `abecca949480057fa4b9e9a13bd981989beaf44e5622c39f05723045ed6f9397`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C003-L1__scan.json` sha256 `3b58b9ea2fb7941a84bac43546ae995583a91e88bdbe7396813b2e57c230b59b`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C003-L2__png.json` sha256 `10fd2d9773c2326a46797055c9c1edd9a7f0a1787c2da118751430c435fef066`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C003-L2__scan.json` sha256 `0ca0fbca42456b7d7195cce7e2401df6351e03d6e94d75c24458b6e018ecbac3`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C003-L3__png.json` sha256 `633fe2e85492a3e0d952bbd8c725f197b4d3d7b9e98b7c9e6019fb759f45267b`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C003-L3__scan.json` sha256 `f16169c2fc32c2d75ef97828d738dfa521ce7499938a0f5c29b50e23ca808762`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C003-L4__png.json` sha256 `1284012f7fae6f9313a0d1fc5ed2db693612a31a7f93befd97f29e6ef9e562ac`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C003-L4__scan.json` sha256 `5624c26974e3092ff29333a9154294e5317e78a63652b4de4108909470b5919a`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C004-L1__png.json` sha256 `208b62736492d52f0b612de116627e8e1ebf249e5e2e117d377d809b6bc54227`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C004-L1__scan.json` sha256 `bba18bdf1be69de48c564f753868b068a639e564c102add6bc81b510062f202c`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C004-L2__png.json` sha256 `c108a5b810f567bae5c161d5e7212cbe3770f8fe1e66ec174ce11249582da313`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C004-L2__scan.json` sha256 `c694d1f4a1dec258f02405c0527ca08582d96343b44855c82c34c3ed478e08d4`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C004-L3__png.json` sha256 `d89b25cf29467cc040faf68b7db4ce0974fbe3cefc043fcb41446b0ccf03a248`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C004-L3__scan.json` sha256 `e6d2c29b7ea0ab87bb18d54d1593d32d514dfb1b777bb9f387ab910cec326788`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C004-L4__png.json` sha256 `1695d6aa4fadf5b3f8d3d29f6e7f37302b800a66b88c84ef8eaada9fdec1d3c6`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C004-L4__scan.json` sha256 `36284e84e55e53cf76efc5cc8545fa3320ee364fd2c7b3c5af933c0267dbbccc`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C005-L1__png.json` sha256 `ad99d99f8001d484fb30bc025e50fdaab922ab761003f7c71def8a4fbb57e049`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C005-L1__scan.json` sha256 `c8fab0d5b415dc63ebd8f9d082c1d370cdf7f799717651fec4321b3c5777a00d`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C005-L2__png.json` sha256 `c24045fb3420163356010e4054c37d738b85982200985e8f7f2fa5bbe6aea654`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C005-L2__scan.json` sha256 `48abca4b6a62f4a105366b52eeb091e16644d92782457dd652d3f636b71a84de`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C005-L3__png.json` sha256 `92a032024488c9b274dbb0c6990cafe8d15377e5247390a724b7ae18426bff07`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C005-L3__scan.json` sha256 `508f0a9125723b73e9b8d479557405acde03b9a13b03ed95d52a16fdb7f07966`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C005-L4__png.json` sha256 `9480c600e150110089ce972b5ea2e3a109cae65cedc266d2edcd47c7dd076da9`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C005-L4__scan.json` sha256 `fecdac00a10559c32e92e1b9242e1c11a9ff1b65e4de7d8d2546fa3f2817ab27`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C006-L1__png.json` sha256 `898481cee7a058dbc4dbdf12bf01e4682a176c8481c8f67d2a0ffa843f0679e4`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C006-L1__scan.json` sha256 `58fca402f43cdbf5d98fe9a84b521362ed2f6403b4b2d756ea7bf1f3c3132664`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C006-L2__png.json` sha256 `f5b0cded74de200ba51049f804a8b49ecdb0e0d86a1c0f5bdcfca5a74ccb5f09`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C006-L2__scan.json` sha256 `447f3c64c9fdba8467bfe5a1062a7e6a27be4cbebbc7cbfd7d535beb1ef8006e`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C006-L3__png.json` sha256 `04f17cd39e9b22d5092d336799cfdfe008c90609e8cffccd045f978a2ab986a0`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C006-L3__scan.json` sha256 `c851c1c276721bebac7227dd064220ae3506a3a7ea24fd1be90cd4b7d8209b4c`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C006-L4__png.json` sha256 `a1a05db0f26dd6555d10b8dfc7b1f481f22b770eea747dce14183e1314605eed`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/C006-L4__scan.json` sha256 `1d1014ac969faa59642a3f87dcc40db66dde4b6c811175a22ac7069dea06ba54`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/X001-L1__png.json` sha256 `81a4aedb5e3b599d15d1c021985c3e71b455b1205cf8711e6530faa707aa57ba`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/X001-L1__scan.json` sha256 `d283f3a9f14409959478d8e0ec0e5e206bb03f5a4729d66e6288bd37b09a555b`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/X001-L2__png.json` sha256 `ecf41c7c52907eb0a6e7f423a252c782af0eaf77759e821efd242533acc2af96`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/X001-L2__scan.json` sha256 `c3a7643c21228555770c188595c63ce1e549dff50fcc012af3a2ec360049a62c`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/X001-L3__png.json` sha256 `dcd9c7a798e5d5b1948aab3aa691579894886ef1e9f6d2f9388918d5981ce7d6`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/X001-L3__scan.json` sha256 `58ce0422dab0fb1c3e9e62504b55d7de1bca347af13a6f450b7b2d889ad4aac1`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/X001-L4__png.json` sha256 `35f8de090e20a966e819ff47a6f7d22671da17680778bb3511c11842d4c9372e`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/X001-L4__scan.json` sha256 `54dc8921dce9026ba36d67aa443ae8b2179ead800ba83e631a6965a4955d8a53`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/X002-L1__png.json` sha256 `23d40ec2111c43bc415838a0e6aaec4758218536ce51a82d5cc7cc978d71fc1e`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/X002-L1__scan.json` sha256 `8980b623ce4e6a8c234cc67ae9f2a51644c40b0fde172d0e3be70853697af26b`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/X002-L2__png.json` sha256 `e908a5dce00ee72f686c89e654d740354179115ef3ef02bedbec3825943c311e`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/X002-L2__scan.json` sha256 `8b561afe5397fd366f2d5fc30e115715e3cb293f936eae4ff1b213111ad7a493`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/X002-L3__png.json` sha256 `427627c26b96eb29f243b2affd6fa4892548e3995cd7821c71057dde257bb1a0`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/X002-L3__scan.json` sha256 `4f2837e7f9077913ac67cb20fd72010ee797801ae03619b6ab50727fdd3f7c0c`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/X002-L4__png.json` sha256 `12f0b83b5e8021459c02656e065da65351b1732485318cc3e5ae70cb500c5966`
- `experiments/EXP-001/runs/dev/20261201T170109Z_A-qwen3.5-4b_dev_d130ac/predictions/X002-L4__scan.json` sha256 `8ac841b164a960359fc1104bd6fe90d540dd380c3d68cae899d512380a5ffd4b`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/run.json` sha256 `1566b6f7bc8495bcf1acbf381e24c6111575c088a4ced2a62b2e0d96be0e261c`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/jobs.json` sha256 `a4589b98293069d50469a833ae7e882c2e4d18994408caee00838847130d38dd`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/scores/aggregate.json` sha256 `0aa670145429e8c4adb202e3454f04ebcf37cf040df731546f1d18832456a671`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/scores/documents.jsonl` sha256 `60fe142412d12aae7d63aa314d814de7e42ed0e0d79341ccf4763b64b5d80d56`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/scores/records.jsonl` sha256 `ab3f3a9c0bd6a20ce08abbe6fd41cfb39d44f9c20027b24f5ba2b91d7a2c156f`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/scores/anomalies.jsonl` sha256 `599dc65f6b66f89c2b02cbb466e1358627a0891662f310aa55813d23b793e352`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/scores/manifest.json` sha256 `6b4a595be5cc29663f93be3c72719b5dcfd5d1a8ddcd2fed189fb155c27ea7fa`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/C001-L1__pdf.json` sha256 `a6fcc37a87ca334d5caeb14652ecbc42894fa741cb10d6f93ff639db1cc8edd9`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/C001-L2__pdf.json` sha256 `88880f4c864067d8a651a482fdf70ae972e8eee2de9fc7b986bfaee30a838bc8`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/C001-L3__pdf.json` sha256 `53b1ecfa384ea3ed99fa75965e1d75d11ba77450da31983d3301d121467d9cb7`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/C001-L4__pdf.json` sha256 `17ee5349d52787400ab240ca0b90944cad5b74dbdfb8ac3883d71eafd370ae9d`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/C002-L1__pdf.json` sha256 `d4a78092bbe2eb0d76279f913f50c3ad5ead9482432b5bb13c60cb7f358598d1`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/C002-L2__pdf.json` sha256 `46508ef83579375782c989253d67dfa3a4f4fb6b7e3a855c22f01bdef7a965e5`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/C002-L3__pdf.json` sha256 `bc434fa71b507f4b45cf701ad5d90491ec9e25f6c1a3582db79c42c5034fe141`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/C002-L4__pdf.json` sha256 `488be312318fe11100077493c1dacb69e8a53207a7b0b579bc88410ed29b1463`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/C003-L1__pdf.json` sha256 `76aa2a905da3745b2fc79b4a56d1ecd4b3defb0b5b038c7b67486e35ff72e9bc`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/C003-L2__pdf.json` sha256 `63118d79cd7c90197cd24eead8544141191d0ffe8ee443d67f548dcb3107fa88`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/C003-L3__pdf.json` sha256 `86fd59d9c892c0d8f2c5e10bc24f9cacb0d0c7bd843b551beb571d1060ac9bf6`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/C003-L4__pdf.json` sha256 `2d893568b07a9d76b798323ead2205f55ee85fe66a15f278935cefa494ca545e`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/C004-L1__pdf.json` sha256 `a0e6c538ac3ef34801e0b29662c4ae2c931a833ed9904f14b223393fef790084`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/C004-L2__pdf.json` sha256 `90bfe8f1a3fc34a43f20f6e1ef8fd684ce91b1ae180a02b70176540da0db1364`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/C004-L3__pdf.json` sha256 `5cec8f4806c7c92e444dc9ebaf011bfb89bb27ca9f3969f3999ab95f267e7da0`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/C004-L4__pdf.json` sha256 `4df3797df708518357f8ea0fd9e04d72a6a92acba39b60ba1eac13cd2cce6494`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/C005-L1__pdf.json` sha256 `afc8ec8e180bc739f075102b248509da5363b088fd114f1b161250b82b6902db`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/C005-L2__pdf.json` sha256 `d03d53d19f76cb3145cf316c05a9dec622334512845cf0f8ee5cfa7bfb980632`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/C005-L3__pdf.json` sha256 `741f84800a7bea42c111531de4e8c613591d209ef014d0795ec01d78a8c80e48`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/C005-L4__pdf.json` sha256 `805617cfd8fdbb6247efb7666e78e4863f8cb0c5d121180a2add0f2b9a65cae3`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/C006-L1__pdf.json` sha256 `2d52259f5e10afb043ebebcb6f04a1a12a66587100fb85d11b6f4afaa6d1b26e`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/C006-L2__pdf.json` sha256 `94699c025c464b319087ab54b9064f0065ee5099952e64e65e69b577da1681d2`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/C006-L3__pdf.json` sha256 `6ce7515a59bc0323b3c919e28a2b0b92e1d543d00b33c80266e2db0d1d333d27`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/C006-L4__pdf.json` sha256 `2edcb49b22e58ddca2c957a92c587a32299d3ca549324d57f3972d87b2b45641`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/X001-L1__pdf.json` sha256 `5d55622d04669e3204357ce3681e34f842be769241648d9f8993fecdb2e3702b`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/X001-L2__pdf.json` sha256 `57279fb693649d7011b529a96087c783a1c969ccc0476b1189b071bcf354d2f2`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/X001-L3__pdf.json` sha256 `d7ede7bf470d8a74133311be124e7071c4976bfadb543d0a36f05bbdc8241cad`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/X001-L4__pdf.json` sha256 `3869501dd3de1d52fb2ba20cabc9cb4478ae32fa0a31dd77bbdbd741b00decc5`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/X002-L1__pdf.json` sha256 `9c4dc55f5401ed33606f2fe874ca09e886b30a5fa8ee5aac9df76aa3911da755`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/X002-L2__pdf.json` sha256 `69146df6ff41461f80c7b29ee58610474ecb2ba3cc3b8d0fffef68622ed0e81e`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/X002-L3__pdf.json` sha256 `6e3d0f90d5656d5d63b648c0c3ec228816248220563441bbd57d6beb5dc6e5e8`
- `experiments/EXP-001/runs/dev/20261201T180100Z_B-textlayer-gemma4-e2b_dev_d05385/predictions/X002-L4__pdf.json` sha256 `ceaa5c036cd64c7a4eadcf77953111ea99b496db1679c92a34886dbc83cea81a`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/run.json` sha256 `53cb8347c36e89faa560637c552643ab5a37102596f4b5425509ab457a2c95dc`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/jobs.json` sha256 `a4589b98293069d50469a833ae7e882c2e4d18994408caee00838847130d38dd`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/scores/aggregate.json` sha256 `13ac27626fc1ebb08ea092a322ac8b5ec659ee202b4fa740828e23c45fca0c71`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/scores/documents.jsonl` sha256 `eccbf29b550ee70a2e6df72030ff933d6b39d7fe2b03abadb332c1f687496509`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/scores/records.jsonl` sha256 `3653de734ffbda108982f60eb81c97c3ca564963d6c4533b4245f9bf1e8a84d7`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/scores/anomalies.jsonl` sha256 `53856d9e3eb4cf9e30d776f8205014d8cd838756dcef8b9c7e9f9ecc854f32d7`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/scores/manifest.json` sha256 `972ae1949693ff2a72c041a0a4a297c9a65006b292a12e5a6208f048a1299ec0`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/C001-L1__pdf.json` sha256 `9807f8cc23e7c3ddff4ab39f3e45895dbc97adb966004ecd124d27a3807e79e2`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/C001-L2__pdf.json` sha256 `64cdb779d9c8d9c519b99197c88dc996b367f51e1feab6aef07bf273014208a3`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/C001-L3__pdf.json` sha256 `77db3db7848322d9803c859c3d53c9e974c6676c4a9c9d4a025f100a23e55674`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/C001-L4__pdf.json` sha256 `29710e7a2cd9fbc0e7cc6d50b4dc0dd4f7d896aeb79422e93c45ef7d80284dc3`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/C002-L1__pdf.json` sha256 `ef24d1ac27ef5e1dfd8b03064bce6b25ffae3643c13bc664d9f00279af18886d`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/C002-L2__pdf.json` sha256 `135dac4c532958c60bbdba3d1fd1e37f2451dd8d785f8aac13d30fbad41310a6`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/C002-L3__pdf.json` sha256 `9c62a68ec2c39a209f6f951a8702385b74176cce8e3b71c3331706739dcb217d`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/C002-L4__pdf.json` sha256 `50ea727d501400f20e4a2640240777f451b1bb97b65592624267dd3aa43e0606`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/C003-L1__pdf.json` sha256 `738e608644c0c28d09fd763d1b78edcaec5119e7b8a65a2b9aabd06a69b9e6e1`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/C003-L2__pdf.json` sha256 `3f46a6bca990c03e18c1b18f4492fcb3e0e0a0256cd0872fd186bdfe295c9717`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/C003-L3__pdf.json` sha256 `27877ceff3f119177465d1db465318018c6099ee8a05328c13c3b420a25ba5df`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/C003-L4__pdf.json` sha256 `688dec60a2b17da4df89f91eeaf754229b84a4e0cd04a4ba746e01eee77534c3`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/C004-L1__pdf.json` sha256 `45101c3b8ecd21c5aa485aa47c59d151b9f126ff59ea02b0627e1585ef2eac5e`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/C004-L2__pdf.json` sha256 `a375fe1969a84ed8a01772113ce04e555a3c1432f2588db7c0091ba397aa9d90`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/C004-L3__pdf.json` sha256 `3f6cd2f85454fc0079187fe64d3e3b561e0a6b4d3058df5f2c9c603ed824e41d`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/C004-L4__pdf.json` sha256 `046b45d213a6a866ea11fbf986f04c6f37dc1e508030170d2c80185b1ebce60e`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/C005-L1__pdf.json` sha256 `03c9505681d12d862ee623d5cfaf3e6581af91c57bec392670bf5e9308875b63`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/C005-L2__pdf.json` sha256 `027d32e82202c710910c1744ec3d18349f0ce2292e6e5cfaab9db17de7538d80`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/C005-L3__pdf.json` sha256 `d16be417ded4da3e518539ad869cdbfe8beb5cd0f248fc3ed5487f73ced9de08`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/C005-L4__pdf.json` sha256 `b0858b5940a14d9b94ec2de183fc233750aca735651f68e691ecaed0c5c4b923`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/C006-L1__pdf.json` sha256 `f0bae9dfd60d062b4a67afc6b5224c625f771953e45d8b63ac445584c7f311d2`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/C006-L2__pdf.json` sha256 `34c37e0450bf60fac4f427f92a2a6b9ee5a1ff467e81533aca23ce89d409dc93`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/C006-L3__pdf.json` sha256 `41659ee2bbbcb35c6fd3f5fe202e7c5855701502d95cca7be5077023fbbb73d6`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/C006-L4__pdf.json` sha256 `dce011b5f8dd25dab9c5f871c8bff69e20b3b6fdbdc2b18c975d09e3d486ae52`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/X001-L1__pdf.json` sha256 `49e6ae166eadb5cf00ad7550dfca997578cd0960442b0d398ab47711134b5e0a`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/X001-L2__pdf.json` sha256 `d53b00f0075e8663eee95be5209dfbb4cff8d7a4485cb013b3613d736fe61fd7`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/X001-L3__pdf.json` sha256 `d545c854399c9e589c9943cb54a53d0148007dd43bde99a30bd7b859ed810c05`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/X001-L4__pdf.json` sha256 `9749d16c6d7fa37a0f9975b00b3106c9f3fcb4b60cbdb44581559a333f9e2583`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/X002-L1__pdf.json` sha256 `248cd638eb50cf672306857d0c0e5f526e0bbcd3b7e7d13a2ccc9b39785156fc`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/X002-L2__pdf.json` sha256 `ca12ecd31bad611b73454eec5518ea0c8928ab588075393432a9c3065d260730`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/X002-L3__pdf.json` sha256 `1cf0183a93ce0f72c03a49329393e2dd8ebf5fc8c4a92f824ed7f1e51cba4cd6`
- `experiments/EXP-001/runs/dev/20261201T181747Z_B-textlayer-qwen3.5-4b_dev_3afcf9/predictions/X002-L4__pdf.json` sha256 `0b3fb3582eb0b3ffa1bd9cdeb7853320b203b6af9390fd6d281e87ab843d36b5`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/run.json` sha256 `21f6cff0803a53e9a03f9ee63bd9fb3a24741b60c5f31725083094fc81a98b7a`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/jobs.json` sha256 `c37ece53ed9b299911db1c0a0332309f10d5b8e5b79c6d5fe0094c13c319697c`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/scores/aggregate.json` sha256 `b01eb44610d35ce015febee6bb5c0d1ed26d96712c2f39f932ebc6ba9b60206e`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/scores/documents.jsonl` sha256 `0cbda04992e83f65150e35fb52bd6181340179f743ca3fe9f6eb60981f6fe5ab`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/scores/records.jsonl` sha256 `204bbcb067ed276335364b2e69208b68bda8e833793ced3e9aff10d4fc8fc96a`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/scores/anomalies.jsonl` sha256 `8529105191f8e8586c05f6442a17a0d577ed0923ed7136bf12d45014b019d2b7`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/scores/manifest.json` sha256 `545280af00eeddf6039abce739e2c78ccf9888aaf8f7822328376cf8125fdebe`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C001-L1__png.json` sha256 `e15f48b50d1bc9de11c606abe9618d98a83bcfe0abb7b3ed22e0eaf2e528a18b`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C001-L1__scan.json` sha256 `3d8cc258a7034d48e02d0073e2291c88213c10216b9d90c565c4ef069b1cceb1`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C001-L2__png.json` sha256 `845cfa2ae93b764b842c0d623c455287973bff7fc604f835339cd50a91329852`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C001-L2__scan.json` sha256 `309119b1eb7c7765d2b59148f5a5e8b0e545b8b827a08aa601cba12516566e8e`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C001-L3__png.json` sha256 `183ea2575ee541f555ef6da8d1a3b98d3a6bd42ad6cf928f91ed2a71bd97fd46`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C001-L3__scan.json` sha256 `abee43c6e0e36cc17efbc6a5269d5e2d45ba32127c833b83188573fe4215e990`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C001-L4__png.json` sha256 `fb8078d17e24161c1ca76f81bd20d372dce5daf3feff70ba3995f0266cff6781`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C001-L4__scan.json` sha256 `9ea38647a3ac614f3089724418528a095dfbb1176dfe07154f3859dfdece321e`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C002-L1__png.json` sha256 `12d6d2ed7b4b31f9842c57b1250593a6c645df18e77397667f85b8fde65581d2`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C002-L1__scan.json` sha256 `7ab7db00967cb8945132888076c1e4d7e0304cf9920d8a99167e43a59f6e9a62`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C002-L2__png.json` sha256 `e1033321ad77879f0b15f5bb390e348f97d6790a6e668662a2368667ba0135c0`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C002-L2__scan.json` sha256 `9e1f4bb41bd806b68e3bf08ab292bdc6e80dca3a2b48e94be30952b7ba1a64e5`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C002-L3__png.json` sha256 `a0f8523124730ba466f7950f6a8a8e7a3f78e4fe03a702b666d38d2ae114dc4a`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C002-L3__scan.json` sha256 `abd25bc79dfb9d2158585f46610f495e9ae41b929a55e8ed3803362a5015a461`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C002-L4__png.json` sha256 `47482c28fb57531b44d8fe399a49728369f131c472c3f6df8a3b06965778291f`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C002-L4__scan.json` sha256 `02816ce27d8d083370b4ba8bef9bbc67b6db08a370b52c1e79645050559b2d03`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C003-L1__png.json` sha256 `844b275182211f9f3b339e37c3d2bc38d188f4fcfc616da7048223446f1c80c1`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C003-L1__scan.json` sha256 `2d39508cd01b8e23c0eb0c3f682b88c5548502dbd1ae15bbed1611530b596443`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C003-L2__png.json` sha256 `5249e9d1fe6b26d275bc73643901d031e628fecca2dcafd764bb4d9e59d9a33a`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C003-L2__scan.json` sha256 `a8adb294f9fb060b6a5969f2fdc346a1ba8e2e7785f2fc267e1f89b5d169a529`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C003-L3__png.json` sha256 `d633a0529cd7335233636bdf372207ee987ce7bfa232b1caa544c75d2ccbe0ff`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C003-L3__scan.json` sha256 `8825f32fc8c327a54cec52f574bcc3cccf57a455e51b95ba5c2644a9498fb783`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C003-L4__png.json` sha256 `8e1664cdf2c88f378b2ade37fc52dc0116e8f4ff2c765abd86021335cca8d376`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C003-L4__scan.json` sha256 `3012959a0d985e8cac610fa573c3f144950f39a3262d6f1598dd48ac5c1483d6`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C004-L1__png.json` sha256 `a2499a8ccfd7f6dc6a70bfcc38393116021e586c7f32c560ec0637005be6a13a`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C004-L1__scan.json` sha256 `3373897a3e61767b72b8bf0bc7a10e6530f8179bfe574ae82bdbefe244a607a7`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C004-L2__png.json` sha256 `d89ace32e0f6fb4846faf9259e29064dcf41e0282e99a5cf5a831da26acbaab5`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C004-L2__scan.json` sha256 `df674163b85d8e1138dd3d767afffff68f2e6a5963f46e276251fb6940365b2c`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C004-L3__png.json` sha256 `6798ce091c7d64f2e2dcea1bfa9206bc36777e7881a5d1c7071ccb55e324a492`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C004-L3__scan.json` sha256 `79f392243d7214aa9040dcb691ed805fac999ccb5002d8f98124140e66156592`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C004-L4__png.json` sha256 `e45b10c51eaede7c39a453ac496fb952b410d13ea56b518da37d59fe5666c368`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C004-L4__scan.json` sha256 `4df27e30104e8037fd6fd1a7484e421f0eb28aca9c436d76af3d8ec644645c53`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C005-L1__png.json` sha256 `f686ef5c8d43e9d53fa8e454091157e687af9e00db63555d2741bf720c4eb60b`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C005-L1__scan.json` sha256 `8d27ed40be146ac235161ef9f4489c063f02ccc27dd480afdb86cda1dd4e95fb`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C005-L2__png.json` sha256 `e2846379cfe2ab31522bb88f76fe13ea1418193b16c9be8f9abe234e2feace7b`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C005-L2__scan.json` sha256 `358f91db33b1550f15d3d7c3b9925a77f7d667eeb99ce729677a7053514b7c37`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C005-L3__png.json` sha256 `6114621ae8d12f243801fe3232e0d99d66a078e287c2979fb04255ce3d822109`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C005-L3__scan.json` sha256 `19d7e51179b0c83322c8ac13a8365c26261b9bf0056a1c3a184f410a9622562f`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C005-L4__png.json` sha256 `67a0dcfbe16d4086f99a51200a5526278e06f9026652bd1db52992e96438b530`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C005-L4__scan.json` sha256 `42e400e40c67fdb30f48835f286f3b0a7b873675d1de5fa49a973ccfb7aab219`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C006-L1__png.json` sha256 `8be05381f6b9fc75ad7cc6261caecac572c195ae61683de870c0be98fff0c747`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C006-L1__scan.json` sha256 `640b11104aeeddda463343259da646b7b10764388090a917770ea1e2e7afd139`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C006-L2__png.json` sha256 `4821600ecf3a6a2d07f02f5cf5e3776009023be12c26054d8e27e61442eeebd0`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C006-L2__scan.json` sha256 `b5634bbb57a102b17676b9a4088135d3dc72e764b415a68db72a7b94a1d3eeca`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C006-L3__png.json` sha256 `cd227dc7430f6b5aee4113d7f76b7ecc2dd7b7c04649df3afc129511a157e8fb`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C006-L3__scan.json` sha256 `70b932f6a0298897d97bf4c6fc82ea48324c6d663cb15039b89d9484cfbe8c15`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C006-L4__png.json` sha256 `1cdac852f5c988ef3c1eea1460b10531378de10d35c95a693b5fbf2db37f6f5a`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/C006-L4__scan.json` sha256 `bdd586f14e385df0ed77f405f3745b5a58b297b33e3717fae6bed78691472817`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/X001-L1__png.json` sha256 `867baeb5be8a82694f0634bbec84075f76b7a3dbe6d495394eb00d4206454299`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/X001-L1__scan.json` sha256 `d4f1621373ca0bb2f9cb7f7f25e8e5b319ecb39026bced430b36f6e4aaa6372f`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/X001-L2__png.json` sha256 `f38b5c72b4f3bdd879175374ba3e0379215faf8646db424c9f6212b287bf30fb`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/X001-L2__scan.json` sha256 `3435b37e72f46267a7d7f86ffd575906358e18d0adf6990c96b6e0d9696f3edc`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/X001-L3__png.json` sha256 `bef02626aba3a7122dc039d8903fdeea4b013443a33c4729b422c92aa0f936df`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/X001-L3__scan.json` sha256 `28835daeecc87d57e05ca3080e005e71207b16f9f5f6b6869f89af5c5d3a7822`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/X001-L4__png.json` sha256 `bd7042be4a49381336dbd8e2cba48f055f7708eb83506942dffb4693eea1feba`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/X001-L4__scan.json` sha256 `50095f65363ad4d5121484d3c6ec180ac1cd77c29a19c9202da4510e3a250443`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/X002-L1__png.json` sha256 `627a3b7e4ed76da9a5686382897dee898c8f198f373b01dd377eb7e45f7b46f3`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/X002-L1__scan.json` sha256 `2752b7629a6e6ce546b66c196e634513b4229daee7821e5a9874cea41cd19897`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/X002-L2__png.json` sha256 `84ec4141f7eb9d632aca72da2fcfb08aac7d6ace0b3149fc57a233a8eb021ffd`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/X002-L2__scan.json` sha256 `643ab9991c3a9b8e743a903aa2c59a64b23151c4522d5ba7c934d38545205d81`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/X002-L3__png.json` sha256 `a54a27b5dc423887d7e7880ddafb305f56d8e316d6228cd835da1a9e27c70da9`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/X002-L3__scan.json` sha256 `56c410f83951139aaf25eaec8253fe1ddb5c4f975479ac7636e5aac84d2091de`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/X002-L4__png.json` sha256 `a2bc5dd291960fe118201aa16347cffb372eeb29e23e34af58db69a148509a48`
- `experiments/EXP-001/runs/dev/20261201T143851Z_B-ocr-gemma4-e2b_dev_5b3aac/predictions/X002-L4__scan.json` sha256 `dd9b6975c832473892771031e3eeda561a7ffc2339990b165846c5598626346e`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/run.json` sha256 `f44274381ae6d8ac6116c9dd8cc94e30f684f0b579700d77ec5447596add531b`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/jobs.json` sha256 `c37ece53ed9b299911db1c0a0332309f10d5b8e5b79c6d5fe0094c13c319697c`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/scores/aggregate.json` sha256 `98a13d1a8961c15b4871dcef172f13542820b86053d151ceb502cb66598637e7`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/scores/documents.jsonl` sha256 `1581f978f51837c7aa6f4fe940ee6946236d3d8918a9255d86794d51ba3ecc2e`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/scores/records.jsonl` sha256 `2fb3d79bc75cf83f6429f4e5b3a146f897097374ba0b9b9312e526267f948180`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/scores/anomalies.jsonl` sha256 `0200b779a6bb50c46524286a43bc3b6c637775bc87d22dbebc0880e460aeb211`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/scores/manifest.json` sha256 `9903ec2bc76ed64d7683e800562f1dcdf29bfba05ac37d334c191deaac85375b`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C001-L1__png.json` sha256 `1d3b8b58fc62e7bd45a2b1bf671f022ec009c98024fcd3d349b7ea180cdce8ab`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C001-L1__scan.json` sha256 `50c721f7f95208ea1a32d425708a545ee6c908ea553ea34f7059643a494d0f89`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C001-L2__png.json` sha256 `e59fcdb62897a68a4e01f8aaab61eb831e55e377a130380596a9290c047e5985`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C001-L2__scan.json` sha256 `a9070215ed904cfe61ed6496f29002ab3f4eca8c724f2bae46b9c24dfa0233e9`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C001-L3__png.json` sha256 `a892a132a27a178233fa0c7baf6e757d809b14deba8715094639a8cf850177ad`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C001-L3__scan.json` sha256 `da470e2b57a2b1b32155072b5c380210f2c5a7c9fff34fbc933bd7f2dc625cf9`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C001-L4__png.json` sha256 `794bdbe225d8f549f911e074f8a1002186910a6c5b482634027b52093ec5a201`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C001-L4__scan.json` sha256 `4d4f7a01a675f9588e5c133828e190f6101d1975222bd6c52b348286bfbfa50e`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C002-L1__png.json` sha256 `6e66ad1650a0a4e7138b7f1a4cc802837ee9c754d1b6ccdc9e8d7f60b33f79ff`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C002-L1__scan.json` sha256 `f9d61d79641dfe08317a7eee7a6dc4af86b4bb624b09032da62304fa431f9477`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C002-L2__png.json` sha256 `fcbf12547683f66c3c2d097ee299f5f5be91bb33d0b9057125044e547e3e57b1`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C002-L2__scan.json` sha256 `33732a0e59659d02618ff80ec67c0ac647ca91a42d2ed5175cb9bb192719d961`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C002-L3__png.json` sha256 `071aa0ad8a4d83ef0860d80d0abf519d1cdfa03d49f503dd6a175b2bc22fd865`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C002-L3__scan.json` sha256 `39ed3a7bfc17f2bb7bcaeedf2f487da9ab5b9d6db9e10018e08d6e8448ea04e9`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C002-L4__png.json` sha256 `f27c8717230709e31acf54eb112c8fc9b5f1d00d2d4986392af6ae3731426d99`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C002-L4__scan.json` sha256 `706d8eb16de901e3fb91fa0637335836abd49ffdfb391e039b33590641872fd7`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C003-L1__png.json` sha256 `db3c244754684b3566b0e69a972923a1030219f9fd2360b6f21bc15f75f475a1`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C003-L1__scan.json` sha256 `2431d058b7dbe71d07859bc199812d74fcab8e5a6bde85750a3be93420c2055f`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C003-L2__png.json` sha256 `31ced1067fe9cb171d222223aab1e7448edd968c98a793ba205f772b562cac3d`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C003-L2__scan.json` sha256 `8b2ca80b04c48cdcc927b09123ad6a7b920ee9684c11f5c73903a0a0cf6d4478`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C003-L3__png.json` sha256 `3ed2018f969e3a0d0f3bf32f64ed3ddf41ee317045ffdfd290b7407cea6729e1`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C003-L3__scan.json` sha256 `7e4f662ec705277c4eb212a151f23cbed29d1e06ee98feb2c66119a26c4e278d`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C003-L4__png.json` sha256 `e1b0a89b16b2e1a682b09bf3f0743f353a2d0bb0cfd1e3108f3a219808d15127`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C003-L4__scan.json` sha256 `09bdc5d005e35553788a4c00d19b4eadb3e21b4fddeaae4d88f962b2c0ece633`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C004-L1__png.json` sha256 `82098a4054c78e2f10d69af523d6d96d808644d997d32159c92b8511a87780d7`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C004-L1__scan.json` sha256 `f0758ab083f355e5c2d862a2ee55e3abd8f685f8eb20d1c77ee6c97832b54996`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C004-L2__png.json` sha256 `c9b4653175c8cf67fcc6594c861b53b600fc68935f739a0300219e6488043f8e`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C004-L2__scan.json` sha256 `7acb6dcf2c1da8feb55894428518fb5ce680ac822f300997de7ff59f4dad9cb8`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C004-L3__png.json` sha256 `658f2361773ea8ffc7b7050f11faa1d95102153ae3127d1689ec7d94b3923de9`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C004-L3__scan.json` sha256 `f5e35b5d10ec22c274f182954648e65033bd564c526158fae42f5ea8701d9872`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C004-L4__png.json` sha256 `cd3765ef999508b412fc7394d296f4d624b6dbe58c636653994004b00c510a22`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C004-L4__scan.json` sha256 `fea13abcf8c70aeb4c779ccb43431e880f32327a732e8e7e93521aaf98336f9e`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C005-L1__png.json` sha256 `f5f4a79a4ed7abe5f8c1e42226cdc9f9e73d0c1d6d674296e7b7e544e81966f7`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C005-L1__scan.json` sha256 `5ff3a8efe4634a365623c80b7c4ab99e0585413465356b69f58d3817fb9c8378`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C005-L2__png.json` sha256 `4ab0365c889b70059847d42fb5cac95c0c466093b7d8eb03c0319a0da9ecaaf6`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C005-L2__scan.json` sha256 `2bcd7d029dbbe48f4ab4c9f5c1687f38e44678b2498d482e85fc62ebc6ef631c`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C005-L3__png.json` sha256 `660fe7a5ebb7b152788801a4a983045bb4f05d993e7536f83507a80d9e62787e`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C005-L3__scan.json` sha256 `9fe7b5d849ad9e869539043375da098e3bdb9d495123de9d6d848de565a93f56`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C005-L4__png.json` sha256 `bf911a056527ed68fe737d2214fb175fe1761e61bce2fb9392c96b299c050cad`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C005-L4__scan.json` sha256 `ba1c02d05b8bfab12f9ed49352ba6da184aba2ecf6029d9d47379bec9042ed23`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C006-L1__png.json` sha256 `79200db585ced7995190588d9c546310b0b27096602eee5bd680219f4bcd1119`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C006-L1__scan.json` sha256 `a00aa9e8d6079553c010e84b73ea17bd7e0e6bfb142158f806036abe3d94a07a`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C006-L2__png.json` sha256 `d29bfc2aae21c31ca5f933f0a1da71300f135ca7aa6bba04ec1eff507af85ff9`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C006-L2__scan.json` sha256 `4336d0c81a56a40ae9805644761449a8040bfe6767da3ed024f71b5e79364182`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C006-L3__png.json` sha256 `420ea5e3875620bb58b8ce64b726d95b86930a0d35aa6e0f78e670171a38d6e9`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C006-L3__scan.json` sha256 `b4a7ef8660b94271dcbc07b7ae2e1feac90b1995c19cac1ea6f251d6d1182b3a`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C006-L4__png.json` sha256 `88a2b97a74f9180a5643ff31ea1f451c50e6646270b829b1a85146d0ad76c447`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/C006-L4__scan.json` sha256 `ae07f0a5b105c65d8c08966e57ce018749527e46669e1dbb80f7494399b858bd`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/X001-L1__png.json` sha256 `48373848d402e13a13728c273e44fb63a7e1293f770d531b78299500ad4c5d32`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/X001-L1__scan.json` sha256 `6947020a798cb126e36d627869916dfe4dd25129892275329952c6d4f83ba508`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/X001-L2__png.json` sha256 `b9d044fdb7a2c6f730788b38cb87ec2987b1c367b022802da1f51fa6dafae7a0`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/X001-L2__scan.json` sha256 `1567f657a5316f7aeebbaa0264c65198c24661cef3349e8a47835f471a0b12e0`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/X001-L3__png.json` sha256 `5723da535110121e7c370e79165ca8cf8fb69ad9dbed37e8b440700d1c8c26d0`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/X001-L3__scan.json` sha256 `d89772c9c0795cf2f8202542e2dc17a1fea722739a623b1f97a8d62cb9670859`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/X001-L4__png.json` sha256 `ab71ddadae659a5381ac9943716664156d7ac68934593cf4c5d8a7b512fcb86f`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/X001-L4__scan.json` sha256 `042c897e885660cef5ce2e041c202358cf3dbb744d56959e046c2b5d59c135ef`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/X002-L1__png.json` sha256 `11c9316fc1ffb76d8a41e91c6813956f416c6a5651239878d03a34670d84f4d2`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/X002-L1__scan.json` sha256 `4df83702ec2921dfcbb55d4bed3ed4c9123a8600894f7b3af315e73dcf59a300`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/X002-L2__png.json` sha256 `0bc0ad790d07f82df98f597e249d8492cb01e3a1777cc47780671761b47ee0a1`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/X002-L2__scan.json` sha256 `ab042d12d129366a5ae95a92dcde7bfc89ff4603a713de316150c41b77b31add`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/X002-L3__png.json` sha256 `934113a3ced39033b9635128df95bbeae8ed9d6a680535d3d0aa07c82c7a3eca`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/X002-L3__scan.json` sha256 `def93d3500ca95d8c0adfa751c085bc79f2a89760cd23c7b65b4a3ba41459372`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/X002-L4__png.json` sha256 `b537eeb84be42064b4198b2ff4b196990e29b37b75621ef7155f6b4dd6d03911`
- `experiments/EXP-001/runs/dev/20261201T151730Z_B-ocr-qwen3.5-4b_dev_4d8044/predictions/X002-L4__scan.json` sha256 `9bf9b3bd752eb26e16b55da800c3d0497ed9eefe953d88d57089795856560a99`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/run.json` sha256 `5db1554b6a98fd234660b1745472d86f03a92770993ca4709195b5e7c8dcc89a`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/jobs.json` sha256 `c37ece53ed9b299911db1c0a0332309f10d5b8e5b79c6d5fe0094c13c319697c`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/scores/aggregate.json` sha256 `d98c40ddf14778b68cb60b72f093fcf18c8c455ce773a12d745953ed57324fea`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/scores/documents.jsonl` sha256 `3985644a4c1674012d01c3bc454cdc86738efeb97b3ea5e404a55acfe3a4a44f`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/scores/records.jsonl` sha256 `28d550433830134f44012decf1be06a858eab84a6e3b7ee4c5c6615fcd9ae217`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/scores/anomalies.jsonl` sha256 `8529105191f8e8586c05f6442a17a0d577ed0923ed7136bf12d45014b019d2b7`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/scores/manifest.json` sha256 `7140d448de08da95bceb96cb1f38895abed74637c4263b6c495096a95a602c82`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C001-L1__png.json` sha256 `8f0c8b51a974692c0c2d7a3679ac528681bf39f1e21fc609a512d130a756e1b6`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C001-L1__scan.json` sha256 `cb1e604ea3a75cd4a5fcd851baaae0e600c7ea3360f7d7325dc6242e76282687`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C001-L2__png.json` sha256 `19183b6ea68c686708bed2ae5a86f1fad49f6e9ed6fe29cee4982ae7d6cd37ff`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C001-L2__scan.json` sha256 `0d4f535a1c20e8e0188318869d77d90e445b6d6bc1de8995e4c2ca6759ad5126`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C001-L3__png.json` sha256 `89c53b989a83f25b2d144d074e6bd1a39d016d46295b94f08511b9d3b4ae7022`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C001-L3__scan.json` sha256 `fd2934fe7d92fb0782b0b8c4c9f04318f288fde5ea30f8a464974b8fdd060b5a`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C001-L4__png.json` sha256 `0b6e2cb28edb0493e2796655d1b743c40cd215f87fae946647e86ad9fc8094a4`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C001-L4__scan.json` sha256 `58d21ecaf3ef724e321be0f6f77f24db729df80a29ed807a64153924d91bdfc9`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C002-L1__png.json` sha256 `55198d5711935e9447da47999043d080ce0375fdc2f560630f7066b4976861ad`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C002-L1__scan.json` sha256 `1010544d3d9774692d419fd7c716edf6fce35097f627ed23b92a284fe75562e2`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C002-L2__png.json` sha256 `ca1fb69fd6ef71c44d05332a2aee033abf37aa20aa722bf6af56c695b087931a`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C002-L2__scan.json` sha256 `fc46bb6ef77eeccf9ae45a9ba71adeb8f072fb1bd874ecde41afa9eeceb80533`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C002-L3__png.json` sha256 `c7e29b23d9ab0223c75a927161e5f8562b8fe85e43c64bfb2e64b17c15d4e6ea`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C002-L3__scan.json` sha256 `5627e6d253930718bec15d29ba7e6f653ed41723127ae0e7605929808b9a7435`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C002-L4__png.json` sha256 `f73556a02d54d74dbae1ef97227de95a4c51f58236f360e3eca60adf3d88c54d`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C002-L4__scan.json` sha256 `e490d7d6d9978bb010739b68cbcb286c227a13449c6b27387be4935c03d289a5`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C003-L1__png.json` sha256 `818377328082e092871d6b2cf1d740dca7853d75129d880b23fec791f4c67f5b`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C003-L1__scan.json` sha256 `801f3cc97bae4187fada5f13247c22e2a3a8f0a999502c76a6931db54b91537e`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C003-L2__png.json` sha256 `38b7bc581aa6b5b8cd6e78491320206eec3a82e44472e9e2482d59d6d7447497`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C003-L2__scan.json` sha256 `e76cb211e351147c3ccc6e257efab893abea91d3d8c82ca7936854a814319e26`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C003-L3__png.json` sha256 `0a7f8c50f23ec728dd6811ee39b53304fce8350f824a1ea616f7cf4ff2b7bd8c`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C003-L3__scan.json` sha256 `a7a8fb7343f46e7d67ae4514df16555ba63b6fd70d883fb96337387e3a232bfa`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C003-L4__png.json` sha256 `59e297bcefbe831a1f3cefda19cc289a1fada66dbbfec63f955185d158faa295`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C003-L4__scan.json` sha256 `5eeda07b33413bfe5179f797ad1d0bdce3c4b942f7d034226001999f65f6c898`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C004-L1__png.json` sha256 `f00f295e1b91ace8cf33d74488d1bc21253e2433aa59592a618fefe6669a9047`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C004-L1__scan.json` sha256 `cf8e641a18802675155b00784c32f87d74a9d899b56c9b4678d6047719eae4b9`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C004-L2__png.json` sha256 `626255010c82af3b93063d0e5560a57e06405083c82545f8c883c97c621172d0`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C004-L2__scan.json` sha256 `7c85db57f3facf8a6daf7cfa8ddb0ff7593ed8381386c7b9b2a86e3d00e27760`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C004-L3__png.json` sha256 `31fab6d0e0eaa5ed56d3e49f919705cf2e3b752d38a73ecd57ea434fed58c11c`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C004-L3__scan.json` sha256 `54f65a211c92d339b5fb0a59275ae57b9fd012cbe1be348c4e3e87c646445713`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C004-L4__png.json` sha256 `711620cc3285c596207d8ef0bee42dc786f12e0268bb06d90c7d27316a0c1ce9`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C004-L4__scan.json` sha256 `92ae0947bb993c9589116369dd97cdc0eff7b3d767653ec026758b2d63307f5c`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C005-L1__png.json` sha256 `16850efd5f7576ee1425aa671cd450f960ef691678b8ae07a23d12903982f90e`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C005-L1__scan.json` sha256 `fb6164df5f1e903bc8e05c6f3c6139fe461a08d4dfbdfb19554b62aab0d14a19`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C005-L2__png.json` sha256 `db12fd609a324ad920a730ce9cea8a8cf02d1eb83ad42d92018a13851d72adac`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C005-L2__scan.json` sha256 `859dc832b1ba02be492a7064f4d54e69d3245630560a716da413a7725fce016f`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C005-L3__png.json` sha256 `b6eb287ccec1de74326f55b179f2cfafd28ebe93072ba0b145bea518e417ee6a`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C005-L3__scan.json` sha256 `a46a569714e8e18f7f4a30ca23c665dc00fc5ee9d22c77db3b181af5939e50f8`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C005-L4__png.json` sha256 `11df5def13b49c051456b0b44c78e2921a84bbd5021459fb73c8cf8068c82d03`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C005-L4__scan.json` sha256 `1163f724c923e88a773dda5c977bf7b12fbb1922faf293bd2061e3a12e1cba03`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C006-L1__png.json` sha256 `bacdfd634ed14d191b70bf55a7760753950bdcd47d1140076209f2d2166290d6`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C006-L1__scan.json` sha256 `7a73ea7676974db909e8f9b5e2ea4b128e73ba11de20a21f576b05c512a59754`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C006-L2__png.json` sha256 `e149de2eb33fb7281aa881653969645329f1d351dc6a0e5b937f72cfa4d50b12`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C006-L2__scan.json` sha256 `666079d43a46888271a1b0adf27fe8c404e26505e7c349c7ed1afe9f792e7b39`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C006-L3__png.json` sha256 `c32cedf1b889cff2d8a5d54acde70477194750dabd26dfe8e9c0117a24860e56`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C006-L3__scan.json` sha256 `8fd5137d3982593781eb26c4a1eabdd35d13c13029805ff229decb274da8b609`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C006-L4__png.json` sha256 `3818c566807fabc12d98fd483efd818568dfafb9ba9e01505d05c48be714fe0d`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/C006-L4__scan.json` sha256 `f41b2cda2b208d72289281bfc0481e562c71fc49b8af67e84c8471e970591dda`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/X001-L1__png.json` sha256 `915dae719735e166486226cad29147200e9c2763ab681fa8f36d799ed406f389`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/X001-L1__scan.json` sha256 `d52b173c8be1efc87fcf65b0779052063bc3c3b0f74b7d3bf4690a4e50ed1e34`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/X001-L2__png.json` sha256 `6cda7a60f3442ec228fd438124c74acd88b15c661db2bd112f0f73a9fffc2b2e`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/X001-L2__scan.json` sha256 `3eb6364ee7b6e6b238165b0f93c949da8512e3d2c586debfccae9f34cb4e9246`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/X001-L3__png.json` sha256 `6438753814405b3d0deaa6cecbb2d2ba1fc73997912feb56fff6d60404102069`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/X001-L3__scan.json` sha256 `a8a6b3502d29cc4ebb5c191bce40cc58b25276dbf57f56f3fe0ad9e0f06dcd5b`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/X001-L4__png.json` sha256 `41877fda73096aba0c4b43bab9325734c1d85c827bf7b941387330b11c250057`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/X001-L4__scan.json` sha256 `0932daa8ba51597c88da646371d48a79041c2105845764d08bc5da003090fdc1`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/X002-L1__png.json` sha256 `0572a05b21f984e450f4d2aec83bbbf7a2f3dffab2d4176396af0224fa1688e9`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/X002-L1__scan.json` sha256 `e2a5024c9577541b940691d13e05127eff0e64c05a5506681c159fbac12549d5`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/X002-L2__png.json` sha256 `74ebf355225811f64d5e9d3b582d1f0569ceb7a6f704bed5f42b224b62a7bf7f`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/X002-L2__scan.json` sha256 `ec4813f735bdf9b5e151b96503ccf2b5c8d9ac9f4512ee45d96749613f0b0fce`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/X002-L3__png.json` sha256 `8811ea4e2058f8e5ab260b56e9fd64757b593b93e88b3281f561fee560420e8c`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/X002-L3__scan.json` sha256 `74d3792798ff9844ec6afe235a1dbe50df659da31a15d1c951435602377679fa`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/X002-L4__png.json` sha256 `1a3f00bc8c9dedeef9dc6c865719465cbb363fea4d8354cb871e03e27900fe8f`
- `experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6/predictions/X002-L4__scan.json` sha256 `3def534a989e5ec1105221cf9fa0c481f7800d13f1cbc2be28a42ad070dbf843`
