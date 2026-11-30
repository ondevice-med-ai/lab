"""Small end-to-end integration check, dev only; not an official accuracy benchmark.

From the repository root:
    uv run python experiments/EXP-001/check_dev.py --out <new-directory>
    uv run --extra ocr python experiments/EXP-001/check_dev.py --out <new-directory> --include-ocr

Uses existing pinned weights/runtimes; never downloads them implicitly. Executes
sequentially on the GPU, then generates JSON/CSV/Markdown/HTML/PNG from the scores.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from omai.report import build_report
from omai.runner import run


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="new output root, preferably outside git")
    parser.add_argument("--models", nargs="+", choices=["qwen3.5-4b", "gemma4-e2b"], default=["qwen3.5-4b"])
    parser.add_argument("--include-ocr", action="store_true",
                        help="also run B-OCR and C on png and scan input (requires: uv run --extra ocr ...)")
    parser.add_argument("--runtime-config", default=None)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("--out must not exist; previous runs are never overwritten")
    if not Path("experiments/EXP-001/PROTOCOL.md").is_file():
        parser.error("run this command from the repository root")
    paths = []
    ocr_source = None
    pipelines = [("A", "png"), ("B-textlayer", "pdf")]
    for model in dict.fromkeys(args.models):
        for pipeline, rendition in pipelines:
            paths.append(run(
                Path(f"experiments/EXP-001/configs/runs/{pipeline}-{model}.json"),
                Path("datasets/labsynth/v0.2"), "dev", args.out / "runs",
                ["C001-L1", "C003-L1"], [rendition], False, 2, runtime_config=args.runtime_config))
        if args.include_ocr:
            ocr_run = run(
                Path(f"experiments/EXP-001/configs/runs/B-ocr-{model}.json"),
                Path("datasets/labsynth/v0.2"), "dev", args.out / "runs",
                ["C001-L1", "C003-L1"], ["png", "scan"], False, 4,
                runtime_config=args.runtime_config, ocr_artifacts=ocr_source)
            paths.append(ocr_run)
            ocr_source = ocr_source or ocr_run
    if args.include_ocr:
        paths.append(run(
            Path("experiments/EXP-001/configs/runs/C-ocr-rules.json"),
            Path("datasets/labsynth/v0.2"), "dev", args.out / "runs",
            ["C001-L1", "C003-L1"], ["png", "scan"], False, 4, ocr_artifacts=ocr_source))
    dataset = Path("datasets/labsynth/v0.2")
    try:
        build_report(paths, args.out / "report", "EXP-001 development integration check",
                     "Two dev documents only. Integration check, not an official benchmark or clinical validation.",
                     publication=True, dataset=dataset)
    except SystemExit as exc:
        raise SystemExit(
            "publication integrity gate failed after inference/scoring; no unverified fallback was generated: "
            f"{exc}\nInspect the run directories under {args.out / 'runs'} and rerun into a new --out directory."
        ) from exc
    print(f"Inspect {args.out / 'report' / 'figure.png'} and report.md; human review required before publication.")


if __name__ == "__main__":
    main()
