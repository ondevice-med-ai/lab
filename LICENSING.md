# Licensing

| Material | License |
|---|---|
| Original source code (`src/`, `tests/`, `experiments/**/*.py`, scripts) | Apache-2.0 (`LICENSE`) |
| Original synthetic datasets, ground truth, annotations (`datasets/`) | CC BY 4.0 (`LICENSES/CC-BY-4.0.txt`) |
| Experiment outputs, scores, reports, figures (`experiments/**/runs`, `experiments/**/reports`) | CC BY 4.0 |
| Documentation (`*.md`, `docs/`) | CC BY 4.0 |
| Third-party models, runtimes, libraries, datasets | their original licenses (below) |

Suggested attribution for CC BY material: "ondevice-med-ai contributors, <title>, <URL>, CC BY 4.0".

## Third-party components (not redistributed in this repository)

| Component | Use | License | Source |
|---|---|---|---|
| Gemma 4 E2B-it (GGUF by Unsloth) | pipeline A/B model | Apache-2.0 | huggingface.co/google/gemma-4-E2B-it, huggingface.co/unsloth/gemma-4-E2B-it-GGUF |
| Qwen3.5-4B (GGUF by Unsloth) | pipeline A/B model | Apache-2.0 | huggingface.co/Qwen/Qwen3.5-4B, huggingface.co/unsloth/Qwen3.5-4B-GGUF |
| llama.cpp | inference runtime | MIT | github.com/ggml-org/llama.cpp |
| reportlab, pypdfium2, Pillow, numpy, jsonschema, psutil, matplotlib | core Python deps | BSD / Apache-2.0 / MIT-CMU / BSD / MIT / BSD / PSF-compatible | PyPI |
| Docling (planned) | pipeline B/C | MIT | github.com/docling-project/docling |
| PaddleOCR (planned) | pipeline B/C | Apache-2.0 | github.com/PaddlePaddle/PaddleOCR |
| GritWorks synthetic lab report sample (planned external smoke test) | evaluation only | CC BY 4.0, attribution "GritWorks (gritworks.ai)"; logos excluded | huggingface.co/datasets/Gritworks/synthetic-lab-report-ocr-sample |

Model outputs stored under `experiments/**/runs` are generated text; check the model
license terms before reusing them outside this project.

## Generated documents

The labsynth PDFs use only the 14 standard PDF fonts (no embedded font files). All
names, laboratories, addresses and identifiers are fictional; every page carries a
"SYNTHETIC TEST DOCUMENT - NOT A REAL PATIENT" footer.
