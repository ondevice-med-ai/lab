# Roadmap (indicative - revised after each experiment)

| Phase | Goal | Candidates | Entry condition |
|---|---|---|---|
| **EXP-001** | Compare A/B/C/D pipelines for lab-report extraction | Gemma 4 E2B, Qwen3.5-4B, Docling, PaddleOCR/RapidOCR | in progress |
| EXP-002 | Model comparison within the best family | Gemma 4 E4B, MedGemma 1.5 4B, PaddleOCR-VL, newer Qwen | EXP-001 shows which family matters |
| EXP-003 | Robustness: photos, harder scans, multilingual | ClinOCR-Bench, next labsynth version (photo/handwriting/languages), GritWorks full pack? | EXP-001 error analysis |
| EXP-004 | Quantisation trade-offs | GGUF Q3-Q8, Unsloth UD, LookAtMyQuant | a model worth deploying exists |
| EXP-005 | Normalisation: LOINC, UCUM, unit conversion | OpenMed, MedCAT, medspaCy, Google Medical Data Toolkit | stable transcription |
| EXP-006 | Mobile deployment | llama.cpp Android/iOS, LiteRT-LM, ONNX, Core ML | chosen pipeline < ~3 GB |
| EXP-007 | Longitudinal reconstruction | OpenMed lab time series, Mirobody, PyHealth | EXP-005 |
| EXP-008 | Reliability of explanations/interpretation | MedHELM, Medmarks | separate safety protocol |

Rules: each experiment gets a protocol before official runs; findings may reorder or cancel
phases; fine-tuning only if error analysis shows a learnable, systematic error.

Early signal (feasibility smoke, n=4 pages, not official): both 2-4B VLMs already transcribe clean
synthetic pages well; decoding of verbose JSON dominates latency. If confirmed, EXP-001's most
informative comparisons are cost (A vs C/D) and robustness on scans/photos rather than raw accuracy.
