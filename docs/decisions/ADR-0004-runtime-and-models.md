# ADR-0004 - Inference runtime and first model batch

Status: accepted (2026-11-25)

## Decision
- **Runtime: official llama.cpp release builds**, pinned (`b12686`, Windows CUDA 12.4 x64,
  sha256 of both zips recorded in `experiments/EXP-001/configs/runtime-llamacpp-b12686.json`).
  The harness **starts and stops `llama-server` itself** (loopback only, `-np 1`, declared flags),
  so load time is measured and no GUI (Unsloth Desktop) state leaks into results. Speculative
  decoding off, reasoning off, flash attention on, all layers on GPU, `--fit off` (an OOM is a
  recorded failure, not silently degraded).
- **Models (first batch):** Gemma 4 E2B-it and Qwen3.5-4B, both **Unsloth UD-Q4_K_XL** weights +
  **F16 mmproj** - same quantisation family for comparability. Image token cap 1,120 for both
  (highest budget the Gemma card recommends for OCR/documents).
- **Decoding:** temperature 0, top-k 1, seed 42, `cache_prompt=false`, max_tokens 6144 (4096 in the first
  feasibility smoke).
- **Runtime integrity:** `omai fetch-runtime` verifies the archives (sha256), checks every extracted file
  against them and writes a manifest; every run re-hashes all runtime files and records `--version`.
- **Linux:** `configs/runtime-llamacpp-b12686-linux-cuda-12.8-x64.json` (GitHub-published digests,
  `.tar.gz` extracted with tarfile `filter="data"`). WSL2 Ubuntu 22.04 verified tests, rebuild
  and runtime integrity, but inference needs glibc >= 2.38 (Ubuntu 24.04+); Linux inference
  remains unverified. See the runbook for the recorded limitation.

## Verified facts (2026-11-25)
| | Gemma 4 E2B-it | Qwen3.5-4B |
|---|---|---|
| License | Apache-2.0 | Apache-2.0 |
| Params | 2.3B effective, 5.1B with embeddings | 4B |
| Modalities (card) | text, image, audio | text, image, video |
| GGUF UD-Q4_K_XL | 3,184,496,736 B | 2,912,109,728 B |
| mmproj F16 | 985,654,080 B | 672,423,616 B |
| Loads on RTX 4050 6 GB with ctx 16k | yes, peak device VRAM 3,273 MiB | yes, 4,355 MiB |
| llama.cpp vision support | listed in multimodal.md | not listed by name, works in practice (smoke) |

Soma (https://somalab.app/, a third-party app) states it ships Gemma 4 E2B as a ~2.6 GB download; no Unsloth GGUF has that size (Q3_K_M is
2.54 GB). Their format/runtime is unknown; this says nothing about extraction quality.

## Alternatives
- Attaching to a llama-server launched by a desktop GUI app: rejected - flags and lifecycle are not
  under the harness's control, other UIs can send requests, and cold start cannot be measured.
- Ollama / LM Studio: extra abstraction over llama.cpp with less control over flags.
- Google LiteRT-LM (mobile-native Gemma format): relevant to EXP-006 (mobile), not to the desktop
  pilot.
- Gemma 4 E4B: candidate for EXP-002.

## Consequences
Disk: runtime 1.4 GB unpacked (0.75 GB download); Gemma files 4.17 GB; Qwen files 3.58 GB.
Per-process VRAM is not available under Windows WDDM; device-level usage and idle baseline
are recorded instead.
