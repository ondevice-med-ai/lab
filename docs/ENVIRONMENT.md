# Reference environment (verified 2026-11-25)

Machine-readable snapshots are stored in every `run.json` (`omai env`). Summary:

| Item | Value | How verified |
|---|---|---|
| Laptop | MSI Cyborg 15 A13VE (owner-declared) | - |
| OS | Windows 11 Home 10.0.26200 | `platform` |
| RAM | 16 GB DDR5 (15.7 GiB visible) | psutil |
| dGPU | NVIDIA GeForce RTX 4050 Laptop, 6,141 MiB, driver 610.78 | nvidia-smi |
| iGPU | Intel UHD Graphics (owner-declared, not used) | - |
| Python | 3.12 via uv 0.13.5 (system also has 3.13) | `uv` |
| llama.cpp | b12686 (commit 82dd97047), win-cuda-12.4-x64 official build | `llama-server --version` |
| Free disk | ~200 GB on C: | df |

Notes
- Under WDDM, nvidia-smi does not report per-process VRAM; device-level `memory.used` is sampled.
- No `nvcc`; CUDA comes from the cudart DLLs shipped with the llama.cpp release.
- Keep other GPU workloads (games, other local-LLM apps, browsers with GPU video) closed during runs.

## Installing the runtime (reproduction)
1. Download `llama-b12686-bin-win-cuda-12.4-x64.zip` and `cudart-llama-bin-win-cuda-12.4-x64.zip`
   from the llama.cpp GitHub release `b12686`; check sha256 against
   `experiments/EXP-001/configs/runtime-llamacpp-b12686.json`.
2. Unzip both into one new directory, e.g. `~/.cache/ondevice-med-ai/runtimes/llama.cpp-b12686-win-cuda-12.4-x64`
   (or set `OMAI_LLAMACPP_DIR`).
3. Download model files with `hf download <repo> <file> --revision <revision>` (repo, file and
   revision in `experiments/EXP-001/configs/models/*.json`); scripts verify sha256 before use.
