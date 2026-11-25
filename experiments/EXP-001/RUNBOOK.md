# EXP-001 runbook - run everything locally, step by step

All commands run from the repository root, in PowerShell or bash (`uv` commands are identical).
Nothing here calls a remote inference service. Close other GPU applications before steps 4-7.
Approximate times are for the reference laptop (RTX 4050 6 GB).

## 0. Prerequisites
- NVIDIA driver with CUDA 12.x support (`nvidia-smi` works), ~15 GB free disk.
- [uv](https://docs.astral.sh/uv/) installed. Git.
- The pinned runtime is the Windows x64 CUDA 12.4 build. On Linux, use the matching
  `llama-<release>-bin-ubuntu-*.zip` asset: copy `configs/runtime-llamacpp-b12686.json`, change the
  asset names and hashes, and point the run configs at it.

## 1. Environment and self-checks (~3 min)
```
uv sync
uv run pytest
uv run omai synth-verify --config datasets/labsynth/v0.2/config.json
uv run omai env
```
Expected: all tests pass; `verify: 0 strict mismatches`.

## 2. Runtime and models (~10-30 min, download ~8.5 GB)
```
uv run omai fetch-runtime
uv run omai fetch-model --config experiments/EXP-001/configs/models/gemma4-e2b-it-ud-q4_k_xl.json
uv run omai fetch-model --config experiments/EXP-001/configs/models/qwen3.5-4b-ud-q4_k_xl.json
uv run omai external-gritworks
```
Every file is checked against the sha256 in its config; a mismatch aborts.

## 3. Quick tooling check (~3 min)
```
uv run omai run --config experiments/EXP-001/configs/runs/A-gemma4-e2b.json --split dev --limit 2 --out .tmp/check
```

## 4. Development runs - DEV split only (prompt/rule development is allowed here)
| Run | Command | Jobs | Time |
|---|---|---|---|
| A, Gemma 4 E2B | `uv run omai run --config experiments/EXP-001/configs/runs/A-gemma4-e2b.json --split dev` | 32 docs x (png, scan) | ~40 min |
| A, Qwen3.5-4B | `uv run omai run --config experiments/EXP-001/configs/runs/A-qwen3.5-4b.json --split dev` | 64 | ~60 min |
| B-textlayer, Gemma | `uv run omai run --config experiments/EXP-001/configs/runs/B-textlayer-gemma4-e2b.json --split dev` | 32 (pdf) | ~20 min |
| B-textlayer, Qwen | `uv run omai run --config experiments/EXP-001/configs/runs/B-textlayer-qwen3.5-4b.json --split dev` | 32 | ~30 min |

Each run writes `experiments/EXP-001/runs/dev/<run_id>/` (run.json, predictions, server log) and
scores itself (`scores/`). Useful options: `--docs C001-L1,X001-L2`, `--renditions png`, `--limit N`.

## 5. External smoke (GritWorks, reported separately)
```
uv run omai run --config experiments/EXP-001/configs/runs/A-gemma4-e2b.json --dataset ~/.cache/ondevice-med-ai/external/gritworks/omai --split external --renditions png,lowlight
uv run omai run --config experiments/EXP-001/configs/runs/A-qwen3.5-4b.json --dataset ~/.cache/ondevice-med-ai/external/gritworks/omai --split external --renditions png,lowlight
```

## 6. Freeze, then official holdout runs (run each configuration once)
Only after reviewing dev results and committing every change:
```
git status                      # must be clean
git tag -a exp001-freeze-1 -m "EXP-001 frozen configuration"
uv run omai run --config experiments/EXP-001/configs/runs/A-gemma4-e2b.json --split holdout --allow-holdout
uv run omai run --config experiments/EXP-001/configs/runs/A-qwen3.5-4b.json --split holdout --allow-holdout
uv run omai run --config experiments/EXP-001/configs/runs/B-textlayer-gemma4-e2b.json --split holdout --allow-holdout
uv run omai run --config experiments/EXP-001/configs/runs/B-textlayer-qwen3.5-4b.json --split holdout --allow-holdout
```
The runner refuses the holdout split without `--allow-holdout`, with a dirty tree, or without an
`exp001-freeze-*` tag on HEAD. Outputs go to `experiments/EXP-001/runs/official/`. Do not re-run a
holdout configuration to "improve" it; any change requires a new freeze tag and is reported.

## 7. Reports (md + png + html + csv + json, one source)
```
uv run omai report experiments/EXP-001/runs/official/<run_a> experiments/EXP-001/runs/official/<run_b> --out experiments/EXP-001/reports/<YYYY-MM-DD>_<name> --title "EXP-001 ..." --caveat "..."
```
`--out` must be a new directory. Re-scoring a run after a scorer change:
`uv run omai score <run_dir> --dataset datasets/labsynth/v0.2`.

## Where to look in a run
- `run.json`: configs (+ sha256), server args, prompt hash, dataset manifest hash, environment, git
  commit, measurements (load time, idle/peak device VRAM, peak server RSS).
- `predictions/<doc>__<rendition>.json`: raw output per page, parsed output, status, timings.
- `scores/aggregate.json` (overall, by rendition / layout / split / content_kind),
  `records.jsonl` (one row per GT row or unmatched prediction), `anomalies.jsonl`
  (fidelity and detection per injected anomaly), `documents.jsonl`.

## Not yet runnable
B with OCR (Docling / PaddleOCR / RapidOCR), C (rules) and D (hybrid) are specified in the protocol but
not implemented. Pipeline-A latency repetitions (3 warm repeats on 4 docs) are not automated yet:
use `--docs` with a 4-document list and run the command three times.
