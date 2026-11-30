"""``omai env``: machine-readable snapshot of the execution environment.

Every run stores this snapshot in its run.json. Values that cannot be measured are
recorded as null together with the reason, never guessed.
"""

from __future__ import annotations

import hashlib
import json
import platform
import shutil
import subprocess
import sys
from datetime import UTC, datetime
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import psutil

PACKAGES = ("omai", "reportlab", "pypdfium2", "pillow", "numpy", "jsonschema", "psutil",
            "matplotlib", "docling", "paddleocr", "paddlepaddle", "rapidocr", "torch", "onnxruntime",
            "pyclipper", "shapely", "pyyaml")


def _run(cmd: list[str]) -> tuple[str | None, str | None]:
    exe = shutil.which(cmd[0])
    if exe is None:
        return None, f"{cmd[0]} not found on PATH"
    try:
        p = subprocess.run([exe, *cmd[1:]], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, repr(e)
    return (p.stdout.strip(), None) if p.returncode == 0 else (None, p.stderr.strip()[:500])


def _cpu_name() -> str | None:
    if sys.platform == "win32":
        out, _ = _run(["powershell", "-NoProfile", "-Command",
                       "(Get-CimInstance Win32_Processor).Name"])
        return out
    return platform.processor() or None


def snapshot(repo_dir: Path | None = None) -> dict:
    repo = repo_dir or Path(__file__).resolve().parents[2]
    vm = psutil.virtual_memory()
    gpu_out, gpu_err = _run(["nvidia-smi", "--query-gpu=name,driver_version,memory.total,"
                             "pstate,power.limit", "--format=csv,noheader,nounits"])
    gpus = []
    if gpu_out:
        for line in gpu_out.splitlines():
            name, drv, mem, pstate, plim = [x.strip() for x in line.split(",")]
            gpus.append({"name": name, "driver": drv, "memory_total_mib": int(float(mem)),
                         "pstate": pstate, "power_limit_w": plim})
    pkgs = {}
    for p in PACKAGES:
        try:
            pkgs[p] = version(p)
        except PackageNotFoundError:
            pkgs[p] = None
    try:
        pkgs["opencv-python"] = version("opencv-python")
    except PackageNotFoundError:
        try:
            pkgs["opencv-python-headless"] = version("opencv-python-headless")
        except PackageNotFoundError:
            pkgs["opencv-python"] = None
    lock = repo / "uv.lock"
    uv_lock_sha256 = hashlib.sha256(lock.read_bytes()).hexdigest() if lock.is_file() else None
    try:
        battery = psutil.sensors_battery()
    except (AttributeError, NotImplementedError, OSError):
        battery = None
    power_plugged = None if battery is None else getattr(battery, "power_plugged", None)
    commit, cerr = _run(["git", "-C", str(repo), "rev-parse", "HEAD"])
    dirty, _ = _run(["git", "-C", str(repo), "status", "--porcelain", "--untracked-files=no"])
    return {
        "captured_at_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "os": {"system": platform.system(), "release": platform.release(),
               "version": platform.version(), "machine": platform.machine()},
        "cpu": {"name": _cpu_name(), "physical_cores": psutil.cpu_count(logical=False),
                "logical_cores": psutil.cpu_count(logical=True)},
        "ram": {"total_bytes": vm.total, "available_bytes_at_capture": vm.available},
        "gpus": gpus, "gpu_error": gpu_err,
        "python": {"version": platform.python_version(), "implementation":
                   platform.python_implementation(), "executable": sys.executable},
        "packages": pkgs,
        "uv_lock_sha256": uv_lock_sha256,
        "power_plugged": power_plugged,
        "git": {"commit": commit, "dirty": bool(dirty) if commit else None, "error": cerr},
    }


def redact_home(text: str) -> str:
    """Remove personal path prefixes from run artefacts (run.json, server logs).

    The repository root (current working directory) becomes '<repo>' and the user's home
    directory becomes '~'; both may contain the account or person name."""
    for root, token in ((Path.cwd(), "<repo>"), (Path.home(), "~")):
        r = str(root)
        variants = {r, r.replace("\\", "/"), r.replace("\\", "\\\\")}
        for v in sorted(variants, key=len, reverse=True):
            text = text.replace(v, token)
    return text


def _cmd(args) -> int:
    snap = snapshot()
    text = redact_home(json.dumps(snap, indent=2))
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)
    return 0


def register(sub) -> None:
    p = sub.add_parser("env", help="print an environment snapshot as JSON")
    p.add_argument("--out", default=None)
    p.set_defaults(func=_cmd)
