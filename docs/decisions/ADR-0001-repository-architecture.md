# ADR-0001 - Repository architecture and tooling

Status: accepted (2026-11-25)

## Context
One person, limited time and compute. The repository must serve as the
technical source of truth for code, data, protocols, raw results and reports, be easy to
reproduce by strangers on Windows/Linux/macOS, and grow experiment by experiment without
up-front implementation of the whole roadmap.

## Decision
- **Single Python package `omai`** (Python 3.12, managed with `uv`, lockfile committed),
  one CLI (`uv run omai ...`). Python because every candidate engine (llama.cpp server,
  Docling, PaddleOCR, OpenMed, MedCAT, medspaCy) is Python-accessible.
- **Core vs extras.** Core deps are only what is needed to regenerate data, score and report
  (reportlab, pypdfium2, Pillow, numpy, jsonschema, psutil, matplotlib). Heavy engines
  (Docling, PaddleOCR) become optional extras when their pipeline is implemented, so
  reviewers can reproduce scoring without CUDA/torch stacks.
- **Layout:** `src/omai` (reusable code), `datasets/<name>/<version>/` (versioned data),
  `experiments/EXP-NNN/` (protocol, configs, prompts, runs, reports), `docs/` (ADRs, notebook,
  roadmap). Experiment-specific scripts live with the experiment until reused, then move to `src`.
- **Runtimes and weights stay outside git**, in the user cache (`~/.cache/huggingface`,
  `~/.cache/ondevice-med-ai/runtimes`), pinned by release/revision and verified by sha256.
- **Python 3.12** (not 3.13): broadest wheel availability for PaddlePaddle/Docling/torch on Windows.
- **Hatchling + uv**; ruff for lint; pytest for tests. No CI yet (repository is local/private);
  add GitHub Actions running `pytest` + `synth-verify` when the repository is published.

## Alternatives considered
- Separate repositories per experiment: rejected (duplication of scorer/data contracts).
- Conda: rejected; uv is faster, lockfile-based, and already installed.

## Consequences
Small surface area; adding a pipeline = adding a module + config + optional extra.
Large raw artefacts (model files) are never committed; dataset renders (~39 MB) are committed
to guarantee exact reproducibility of inputs (see ADR-0002).
