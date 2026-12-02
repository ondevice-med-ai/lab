# EXP-001 external check: GritWorks synthetic lab report (unseen layout)

> One third-party synthetic report (24 rows) in two variants (clean, low light); layout not seen in development. Reported separately, never pooled with labsynth.

Split: external.

![figure](figure.png)

## Headline (strict end-to-end, coherent documents)

| configuration | split | rendition | jobs | jobs_scored | jobs_failed_or_invalid | gt_rows | correct | incorrect | omitted | rows_in_failed_jobs | correct_pct | correct_pct_ci | full_fidelity_pct | core_exact_pct | row_exact_pct | critical_analyte_wrong | critical_context_wrong | critical_misattribution | critical_range_fabricated | critical_range_missing | critical_range_wrong | critical_row_fabricated | critical_row_omitted | critical_unit_fabricated | critical_unit_missing | critical_unit_wrong | critical_value_missing | critical_value_wrong | flag_missing | flag_wrong | flag_fabricated | hallucinated | duplicates | blank_control_results | blank_control_doc_fields_fabricated |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A-gemma4-e2b | external | lowlight | 1 | 1 | 0 | 24 | 24 | 0 | 0 | 0 | 100.0 | 100.0 | 0.0 | 100.0 | 0.0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| A-gemma4-e2b | external | png | 1 | 1 | 0 | 24 | 24 | 0 | 0 | 0 | 100.0 | 100.0 | 0.0 | 100.0 | 0.0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| A-qwen3.5-4b | external | lowlight | 1 | 1 | 0 | 24 | 24 | 0 | 0 | 0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| A-qwen3.5-4b | external | png | 1 | 1 | 0 | 24 | 24 | 0 | 0 | 0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| B-ocr-gemma4-e2b | external | lowlight | 1 | 1 | 0 | 24 | 23 | 1 | 0 | 0 | 95.8 | 95.8 | 95.8 | 95.8 | 95.8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 3 |
| B-ocr-gemma4-e2b | external | png | 1 | 1 | 0 | 24 | 24 | 0 | 0 | 0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 3 |
| B-ocr-qwen3.5-4b | external | lowlight | 1 | 1 | 0 | 24 | 23 | 1 | 0 | 0 | 95.8 | 95.8 | 95.8 | 95.8 | 95.8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| B-ocr-qwen3.5-4b | external | png | 1 | 1 | 0 | 24 | 24 | 0 | 0 | 0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C-ocr-rules | external | lowlight | 1 | 1 | 0 | 24 | 23 | 1 | 0 | 0 | 95.8 | 95.8 | n/a | 95.8 | n/a | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C-ocr-rules | external | png | 1 | 1 | 0 | 24 | 24 | 0 | 0 | 0 | 100.0 | 100.0 | n/a | 100.0 | n/a | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Anomaly subset: transcription fidelity vs detection

(none)

## Reliability details (strict, all documents)

| configuration | detection_p | detection_r | detection_f1 | correct_p | correct_r | correct_f1 | duplicates | flags_missing | flags_fabricated | panel_ok_pct | comment_ok_pct | documents | docs_all_rows_correct | docs_full_fidelity | page_traceability_pct | scores_verified | input_docs_verified |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A-gemma4-e2b | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 0 | n/a | n/a | 0.0 | 100.0 | 2 | 2 | 0 | n/a | yes (end-to-end) | yes |
| A-qwen3.5-4b | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 0 | n/a | n/a | 100.0 | 100.0 | 2 | 2 | 2 | n/a | yes (end-to-end) | yes |
| B-ocr-gemma4-e2b | 1.0 | 1.0 | 1.0 | 0.979 | 0.979 | 0.979 | 0 | n/a | n/a | 100.0 | 100.0 | 2 | 1 | 1 | n/a | yes (end-to-end) | yes |
| B-ocr-qwen3.5-4b | 1.0 | 1.0 | 1.0 | 0.979 | 0.979 | 0.979 | 0 | n/a | n/a | 100.0 | 100.0 | 2 | 1 | 1 | n/a | yes (end-to-end) | yes |
| C-ocr-rules | 1.0 | 1.0 | 1.0 | 0.979 | 0.979 | 0.979 | 0 | n/a | n/a | 0.0 | n/a | 2 | 1 | n/a | n/a | yes (end-to-end) | yes |

## Record-correct rate by layout (lenient)

| configuration | layout | correct_pct_lenient |
|---|---|---|
| A-gemma4-e2b | GW | 100.0 |
| A-qwen3.5-4b | GW | 100.0 |
| B-ocr-gemma4-e2b | GW | 97.9 |
| B-ocr-qwen3.5-4b | GW | 97.9 |
| C-ocr-rules | GW | 97.9 |

## Cost

| configuration | load_time_s | ocr_load_time_s | first_request_s | first_document_s | median_s_per_document | median_s_per_page | median_preprocess_s | median_warm_repeat_s | median_decode_tok_s | median_output_tokens_per_page | median_prompt_tokens_per_request | jobs_not_ok | requests_truncated | vram_peak_mib | vram_delta_mib | server_rss_peak_gib | pipeline_rss_peak_gib | ocr_process_peak_gib | deployment_gb | model_runtime_gb | model_files_gb | python_env_gb | download_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A-gemma4-e2b | 10.66 | n/a | 30.96 | 30.99 | 30.29 | 30.29 | 0.04 | n/a | 68.01 | 1948.0 | 1442.0 | 0 | 0 | 3267 | 3267 | 2.61 | 2.7 | n/a | 5.58 | 5.58 | 4.17 | 0.39 | 4.92 |
| A-qwen3.5-4b | 4.87 | n/a | 78.98 | 79.0 | 51.03 | 51.03 | 0.04 | n/a | 44.18 | 2797.5 | 1564.0 | 0 | 0 | 4353 | 4353 | 4.06 | 4.15 | n/a | 4.99 | 4.99 | 3.58 | 0.39 | 4.33 |
| B-ocr-gemma4-e2b | 2.82 | 4.1 | 31.46 | 85.73 | 65.21 | 65.21 | 43.79 | n/a | 69.15 | 2137.0 | 1415.5 | 0 | 0 | 1799 | 1799 | 2.41 | 2.89 | 0.53 | 4.62 | 4.59 | 3.18 | 0.39 | 3.93 |
| B-ocr-qwen3.5-4b | 3.89 | 4.1 | 50.51 | 103.56 | 89.76 | 89.76 | 42.99 | n/a | 45.59 | 2408.5 | 1456.5 | 0 | 0 | 3535 | 3535 | 4.06 | 4.13 | 0.53 | 4.35 | 4.32 | 2.91 | 0.39 | 3.66 |
| C-ocr-rules | 0.0 | 4.1 | 0.02 | 53.08 | 33.03 | 33.03 | 43.03 | n/a | n/a | n/a | n/a | 0 | 0 | n/a | n/a | n/a | 0.07 | 0.53 | 0.03 | n/a | n/a | 0.39 | n/a |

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

## Provenance

- `experiments/EXP-001/runs/external/20261201T194631Z_A-gemma4-e2b_external_dde25c/run.json` sha256 `fe19315373e1cb0c7e5c130d68bcb9209a7f68a21b6a464bade9454ee69c2845`
- `experiments/EXP-001/runs/external/20261201T194631Z_A-gemma4-e2b_external_dde25c/jobs.json` sha256 `2793b50f6b11944423eeec0e7c83809288ab139a928aededbbd14918cb8f036d`
- `experiments/EXP-001/runs/external/20261201T194631Z_A-gemma4-e2b_external_dde25c/scores/aggregate.json` sha256 `8f6a39cdfcf2db9d979de1027b114e71f65888b2e341adbfec6268c72fe2b930`
- `experiments/EXP-001/runs/external/20261201T194631Z_A-gemma4-e2b_external_dde25c/scores/documents.jsonl` sha256 `b3ec616317fc0ab5c15d4937a5b080275fa0d4588c70cc13514d27e4a09aa565`
- `experiments/EXP-001/runs/external/20261201T194631Z_A-gemma4-e2b_external_dde25c/scores/records.jsonl` sha256 `808db4cf733b1722cbbfc3da1be830679bea4eaef01a8c8ad36a9ab64256a705`
- `experiments/EXP-001/runs/external/20261201T194631Z_A-gemma4-e2b_external_dde25c/scores/anomalies.jsonl` sha256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
- `experiments/EXP-001/runs/external/20261201T194631Z_A-gemma4-e2b_external_dde25c/scores/manifest.json` sha256 `aaa9d4a4e5b55918b4f42c0f3dc88029278602b858b54eecbf8e157ede401e42`
- `experiments/EXP-001/runs/external/20261201T194631Z_A-gemma4-e2b_external_dde25c/predictions/GW-LAB__lowlight.json` sha256 `8b211690ac278feb5a46a5e83f29ac0a0bc1314489d86e8c6664be571ae283c0`
- `experiments/EXP-001/runs/external/20261201T194631Z_A-gemma4-e2b_external_dde25c/predictions/GW-LAB__png.json` sha256 `28a6211289b087da232891105ceec3c72c4b604f2e8fb3afbc1faa35bc5afa2e`
- `experiments/EXP-001/runs/external/20261201T194811Z_A-qwen3.5-4b_external_bcffa8/run.json` sha256 `c6a348a8bd7cd7873e121aa32725238332d1ba04953820f03d0ac4f261881408`
- `experiments/EXP-001/runs/external/20261201T194811Z_A-qwen3.5-4b_external_bcffa8/jobs.json` sha256 `2793b50f6b11944423eeec0e7c83809288ab139a928aededbbd14918cb8f036d`
- `experiments/EXP-001/runs/external/20261201T194811Z_A-qwen3.5-4b_external_bcffa8/scores/aggregate.json` sha256 `f985e8707352415f79497e98dfbdcaa50e8a3f2dd1bf930b4518c877628127f9`
- `experiments/EXP-001/runs/external/20261201T194811Z_A-qwen3.5-4b_external_bcffa8/scores/documents.jsonl` sha256 `7de79fa25668d907f6d2b286d613ab4ca9727fad0df9a32f5eabd2446de3a719`
- `experiments/EXP-001/runs/external/20261201T194811Z_A-qwen3.5-4b_external_bcffa8/scores/records.jsonl` sha256 `b442a2ac7bb022e53b1b4da9a526bc4971af10d7a3e72b95104accb7c09e7a3f`
- `experiments/EXP-001/runs/external/20261201T194811Z_A-qwen3.5-4b_external_bcffa8/scores/anomalies.jsonl` sha256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
- `experiments/EXP-001/runs/external/20261201T194811Z_A-qwen3.5-4b_external_bcffa8/scores/manifest.json` sha256 `b78fbf49812096fb4fb04c2d7a84c65e32c591c82a603b8f203b2964322fccc9`
- `experiments/EXP-001/runs/external/20261201T194811Z_A-qwen3.5-4b_external_bcffa8/predictions/GW-LAB__lowlight.json` sha256 `becb3789ea0aa25ba077fa0cccfb098ae2d88bd09df2473ef31c58ae4adf3dfa`
- `experiments/EXP-001/runs/external/20261201T194811Z_A-qwen3.5-4b_external_bcffa8/predictions/GW-LAB__png.json` sha256 `088a4421d809687ac992c3d1e9aba1f701a9845e059a4b7f27d85c25a6c8b43d`
- `experiments/EXP-001/runs/external/20261201T195057Z_B-ocr-gemma4-e2b_external_c47553/run.json` sha256 `c0de58334c2939e619dfc5d93fe638436920ad07b5e9438112f10e21400f5f44`
- `experiments/EXP-001/runs/external/20261201T195057Z_B-ocr-gemma4-e2b_external_c47553/jobs.json` sha256 `2793b50f6b11944423eeec0e7c83809288ab139a928aededbbd14918cb8f036d`
- `experiments/EXP-001/runs/external/20261201T195057Z_B-ocr-gemma4-e2b_external_c47553/scores/aggregate.json` sha256 `1df3994a3f7dad8a732b0af6b6dc49010be423c20d8f1525cd3f40a061a4fdf1`
- `experiments/EXP-001/runs/external/20261201T195057Z_B-ocr-gemma4-e2b_external_c47553/scores/documents.jsonl` sha256 `30bfd473654d0b218f1e1443a467768123aa2946cb8de77cf9c2bca7fdbbe890`
- `experiments/EXP-001/runs/external/20261201T195057Z_B-ocr-gemma4-e2b_external_c47553/scores/records.jsonl` sha256 `bca53b6e1c3f154a6993d3a2b08c49aca9f48a34efa7714e13923e08e9e8065b`
- `experiments/EXP-001/runs/external/20261201T195057Z_B-ocr-gemma4-e2b_external_c47553/scores/anomalies.jsonl` sha256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
- `experiments/EXP-001/runs/external/20261201T195057Z_B-ocr-gemma4-e2b_external_c47553/scores/manifest.json` sha256 `d28fe7bcf1d969945873d4ea08e183cf6425823477025303f7a5ccd5516bd6af`
- `experiments/EXP-001/runs/external/20261201T195057Z_B-ocr-gemma4-e2b_external_c47553/predictions/GW-LAB__lowlight.json` sha256 `3ae2e3942787d79d5a21c430609da0ca15e9bdcb5a35611e74564a645420203d`
- `experiments/EXP-001/runs/external/20261201T195057Z_B-ocr-gemma4-e2b_external_c47553/predictions/GW-LAB__png.json` sha256 `d110aaf16fad05c42772354d43785baaa22481e0a63efe44d1cd0b69ca3c8612`
- `experiments/EXP-001/runs/external/20261201T195422Z_B-ocr-qwen3.5-4b_external_af1ccb/run.json` sha256 `048906a3a7222a4da3216377cf832e1cbe19fab8bcf3992adabbb7981b57b039`
- `experiments/EXP-001/runs/external/20261201T195422Z_B-ocr-qwen3.5-4b_external_af1ccb/jobs.json` sha256 `2793b50f6b11944423eeec0e7c83809288ab139a928aededbbd14918cb8f036d`
- `experiments/EXP-001/runs/external/20261201T195422Z_B-ocr-qwen3.5-4b_external_af1ccb/scores/aggregate.json` sha256 `df7e00e147649659aece0df05323e74864f0604f22cb61e3e2b1d11e16a67f0a`
- `experiments/EXP-001/runs/external/20261201T195422Z_B-ocr-qwen3.5-4b_external_af1ccb/scores/documents.jsonl` sha256 `6fe20dcd4e8a38b024c157634027bb1ff5c1a0c17d3f9baf67c4cc4e68e5af4a`
- `experiments/EXP-001/runs/external/20261201T195422Z_B-ocr-qwen3.5-4b_external_af1ccb/scores/records.jsonl` sha256 `bca53b6e1c3f154a6993d3a2b08c49aca9f48a34efa7714e13923e08e9e8065b`
- `experiments/EXP-001/runs/external/20261201T195422Z_B-ocr-qwen3.5-4b_external_af1ccb/scores/anomalies.jsonl` sha256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
- `experiments/EXP-001/runs/external/20261201T195422Z_B-ocr-qwen3.5-4b_external_af1ccb/scores/manifest.json` sha256 `cc607266e814e926c5299e74072296cf52a90e08f2d990d3f35956c348d90eca`
- `experiments/EXP-001/runs/external/20261201T195422Z_B-ocr-qwen3.5-4b_external_af1ccb/predictions/GW-LAB__lowlight.json` sha256 `8bc9375f8b557edfd350de14c76519966abbb3d381ebbf827e244abed77eb0b1`
- `experiments/EXP-001/runs/external/20261201T195422Z_B-ocr-qwen3.5-4b_external_af1ccb/predictions/GW-LAB__png.json` sha256 `c86002d00c5e02cd1a19fea74093b6271b3ba765de14fd4bc7122233eac4bacb`
- `experiments/EXP-001/runs/external/20261201T195626Z_C-ocr-rules_external_1ec70d/run.json` sha256 `de15a7ac5beda9826e4ea833a4014feed134c01ac327bd4410ba8099d3390aef`
- `experiments/EXP-001/runs/external/20261201T195626Z_C-ocr-rules_external_1ec70d/jobs.json` sha256 `2793b50f6b11944423eeec0e7c83809288ab139a928aededbbd14918cb8f036d`
- `experiments/EXP-001/runs/external/20261201T195626Z_C-ocr-rules_external_1ec70d/scores/aggregate.json` sha256 `71519867ff8c682aec945f46ecbacf3f21d183b7482a4f6e768b9f69ae34b347`
- `experiments/EXP-001/runs/external/20261201T195626Z_C-ocr-rules_external_1ec70d/scores/documents.jsonl` sha256 `e86aaeef4615271d78c47447943b3ea19f147732f4dae25ef87645da8109c493`
- `experiments/EXP-001/runs/external/20261201T195626Z_C-ocr-rules_external_1ec70d/scores/records.jsonl` sha256 `2b75d6167d0681b86e2fa1e2f699414d189ecf01f39c07836bf7f487570c9b86`
- `experiments/EXP-001/runs/external/20261201T195626Z_C-ocr-rules_external_1ec70d/scores/anomalies.jsonl` sha256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
- `experiments/EXP-001/runs/external/20261201T195626Z_C-ocr-rules_external_1ec70d/scores/manifest.json` sha256 `3dff9b398223917ada057d04800d53b43ae586c5ed09632abaed5f43878e5641`
- `experiments/EXP-001/runs/external/20261201T195626Z_C-ocr-rules_external_1ec70d/predictions/GW-LAB__lowlight.json` sha256 `c9bee076d655b5f359d31ac3a7abd53119445bf4b56b191686013421a515df19`
- `experiments/EXP-001/runs/external/20261201T195626Z_C-ocr-rules_external_1ec70d/predictions/GW-LAB__png.json` sha256 `52a319adecc20f9e75d0b08b893a95f180f3f5ef6630dd370f3c3bf246be591d`
