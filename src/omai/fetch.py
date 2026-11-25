"""``omai fetch-runtime`` / ``omai fetch-model``: download pinned artefacts and verify sha256.

Nothing is installed system-wide. Defaults:
* runtimes -> ``~/.cache/ondevice-med-ai/runtimes/<runtime id>`` (override: OMAI_LLAMACPP_DIR)
* models   -> the Hugging Face hub cache layout (``~/.cache/huggingface/hub``, override: HF_HUB_CACHE),
  so files already downloaded with ``hf download`` are reused.
Downloaded archives are extracted into a NEW directory only after their hash is verified.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import urllib.request
import zipfile
from pathlib import Path

CACHE = Path.home() / ".cache" / "ondevice-med-ai"


def hf_cache() -> Path:
    return Path(os.environ.get("HF_HUB_CACHE", Path.home() / ".cache" / "huggingface" / "hub"))


def runtime_dir(runtime_cfg: dict) -> Path:
    return Path(os.environ.get("OMAI_LLAMACPP_DIR", CACHE / "runtimes" / runtime_cfg["id"]))


def model_path(model_cfg: dict, key: str) -> Path:
    repo = "models--" + model_cfg["source"]["repo"].replace("/", "--")
    return hf_cache() / repo / "snapshots" / model_cfg["source"]["revision"] / model_cfg[key]["file"]


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 24), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url: str, dst: Path, expected_sha: str | None) -> None:
    if dst.exists() and expected_sha and sha256(dst) == expected_sha:
        print(f"ok (cached) {dst}")
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix(dst.suffix + ".part")
    print(f"downloading {url}")
    with urllib.request.urlopen(url, timeout=120) as r, tmp.open("wb") as fh:
        total, done = int(r.headers.get("Content-Length") or 0), 0
        while chunk := r.read(1 << 22):
            fh.write(chunk)
            done += len(chunk)
            if total:
                print(f"\r  {done / 2**20:,.0f} / {total / 2**20:,.0f} MiB", end="", flush=True)
    print()
    got = sha256(tmp)
    if expected_sha and got != expected_sha:
        tmp.unlink()
        raise SystemExit(f"sha256 mismatch for {url}: got {got}, expected {expected_sha}")
    tmp.replace(dst)
    print(f"ok {dst} sha256={got}")


def fetch_runtime(cfg_path: Path) -> Path:
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    dl = CACHE / "downloads" / cfg["id"]
    for a in cfg["assets"]:
        url = f"https://github.com/ggml-org/llama.cpp/releases/download/{cfg['release']}/{a['name']}"
        download(url, dl / a["name"], a["sha256"])
    target = runtime_dir(cfg)
    if (target / "llama-server.exe").exists() or (target / "llama-server").exists():
        print(f"runtime already extracted in {target}")
        return target
    staging = target.with_name(target.name + ".staging")
    shutil.rmtree(staging, ignore_errors=True)
    staging.mkdir(parents=True)
    for a in cfg["assets"]:
        with zipfile.ZipFile(dl / a["name"]) as z:
            for m in z.namelist():                     # refuse path traversal
                if m.startswith(("/", "\\")) or ".." in Path(m).parts:
                    raise SystemExit(f"unsafe path in archive: {m}")
            z.extractall(staging)
    staging.replace(target)
    print(f"runtime ready: {target}")
    return target


def fetch_model(cfg_path: Path) -> None:
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    for key in ("weights", "mmproj"):
        if not cfg.get(key):
            continue
        rel = cfg[key]["file"]
        url = f"https://huggingface.co/{cfg['source']['repo']}/resolve/{cfg['source']['revision']}/{rel}"
        download(url, model_path(cfg, key), cfg[key]["sha256"])


def register(sub) -> None:
    p = sub.add_parser("fetch-runtime", help="download + verify + extract the pinned llama.cpp build")
    p.add_argument("--config", default="experiments/EXP-001/configs/runtime-llamacpp-b12686.json")
    p.set_defaults(func=lambda a: fetch_runtime(Path(a.config)) and 0)
    m = sub.add_parser("fetch-model", help="download + verify the GGUF files of a model config")
    m.add_argument("--config", required=True)
    m.set_defaults(func=lambda a: fetch_model(Path(a.config)) or 0)
