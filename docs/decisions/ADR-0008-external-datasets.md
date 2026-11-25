# ADR-0008 - External datasets: use, licences, ground-truth coverage

Status: accepted (2026-11-25). Results on external data are always reported separately and never
pooled with labsynth.

| Dataset | Licence (verified) | Content | Ground truth coverage | Use |
|---|---|---|---|---|
| GritWorks `synthetic-lab-report-ocr-sample` | CC BY 4.0, attribution "GritWorks (gritworks.ai)"; third-party logos excluded | 1 English lab report (24 rows, CD4/CD8 + CBC) x 2 variants (clean, low light) + 1 registration form | test, value, unit, reference ("Not established" on some rows), flag only on 2 rows (normal implicit), header fields, boxes in PDF points | **EXP-001 external smoke**: adapter to the omai GT format; files downloaded by script at a pinned revision and not redistributed (logo exclusion). |
| MedExtract synthetic lab reports starter | annotations/layouts CC BY 4.0, scorer MIT, LOINC/UCUM own terms (custom licence tag) | 1,000 Spanish-language reports, 1,015 pages, 18,329 results, 32 LOINC codes | test name, value (decimal comma), unit, LOINC; reference intervals empty and flags null by design; row/cell boxes | EXP-003 (multilingual robustness), after checking LOINC redistribution terms. |
| ClinOCR-Bench | MIT (data repository); paper CC BY-NC-SA | 384 English synthetic clinical scans in 6 subsets | full-text transcription only; laboratory reports not listed as a document type | EXP-003 (OCR robustness), not EXP-001. |
| OpenMed fixtures | Apache-2.0 code; generated data licence not stated | NER/PHI fixtures | span-level | not used as data |

Rule: before using any external dataset, record its revision, sha256 of files, licence text and a
coverage note in `datasets/external/<name>/README.md`.
