"""``omai synth-build`` and ``omai synth-verify``."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from .build import build_dataset, sha256

# Byte-reproducibility is required for these; rasters may differ across platforms/libs.
STRICT_PREFIXES = ("content/", "gt/", "annotations/", "docs/pdf/")


def _build(args) -> int:
    m = build_dataset(Path(args.config), Path(args.out) if args.out else None)
    print(f"built {m['n_documents']} documents, {m['n_results']} result rows, "
          f"{len(m['files'])} files")
    return 0


def _verify(args) -> int:
    cfg = Path(args.config)
    committed = json.loads((cfg.parent / "manifest.json").read_text(encoding="utf-8"))
    # 1) the files on disk must match the committed manifest (no edits after generation)
    on_disk_errors = []
    for f in committed["files"]:
        path = cfg.parent / f["path"]
        if not path.exists() or sha256(path) != f["sha256"]:
            on_disk_errors.append(f["path"])
    for e in on_disk_errors:
        print(f"ERROR current file differs from manifest: {e}")
    # 2) a fresh rebuild must reproduce the manifest
    with tempfile.TemporaryDirectory() as tmp:
        fresh = build_dataset(cfg, Path(tmp))
    old = {f["path"]: f["sha256"] for f in committed["files"]}
    new = {f["path"]: f["sha256"] for f in fresh["files"]}
    errors, warnings = [], []
    for path in sorted(set(old) | set(new)):
        if old.get(path) == new.get(path):
            continue
        (errors if path.startswith(STRICT_PREFIXES) else warnings).append(path)
    for w in warnings:
        print(f"WARNING raster/derived differs: {w}")
    for e in errors:
        print(f"ERROR differs: {e}")
    print(f"verify: {len(on_disk_errors)} files on disk differ from the manifest; rebuild: {len(errors)} strict "
          f"mismatches, {len(warnings)} raster warnings, {len(new)} files compared")
    return 1 if (errors or on_disk_errors) else 0


def register(sub) -> None:
    p = sub.add_parser("synth-build", help="generate a labsynth dataset version")
    p.add_argument("--config", required=True)
    p.add_argument("--out", default=None)
    p.set_defaults(func=_build)
    v = sub.add_parser("synth-verify", help="rebuild in a temp dir and compare with manifest")
    v.add_argument("--config", required=True)
    v.set_defaults(func=_verify)
