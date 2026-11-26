"""EXP-001 feasibility smoke for pipeline family A (image -> VLM -> JSON) on llama.cpp.

HISTORICAL SCRIPT: kept only to reproduce the feasibility smokes of 2026-11-25 stored in
experiments/EXP-001/runs/feasibility/. All new runs use `uv run omai run` (job ledger, timing, controls).

NOT an official EXP-001 run. Purpose: verify on the reference laptop that a model
configuration loads within 6 GB VRAM, accepts page images, honours the JSON schema,
and that the run -> predictions -> scorer chain works end to end.

Documents: single-page DEV documents only (never holdout) + a blank-page control (a blank
page must yield zero results; anything else is hallucination from priors). Defaults target
labsynth v0.2 with prompt/contract v0.2, including two documents of the labelled anomaly subset.
The 2026-11-25 smoke on v0.1 used --dataset v0.1 --prompt extract-v0.1 --schema extraction-0.1
--docs C001-L1:png,C002-L3:png,C003-L4:png,C005-L2:scan.

Usage:
    uv run python experiments/EXP-001/feasibility/smoke_vlm.py \
        --model experiments/EXP-001/configs/models/gemma4-e2b-it-ud-q4_k_xl.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path

from PIL import Image

from omai.envinfo import redact_home, snapshot
from omai.runtime.llamacpp import GpuSampler, LlamaServer, ServerConfig, image_part
from omai.scoring.cli import load_schema, score_run

REPO = Path(__file__).resolve().parents[3]
EXP = REPO / "experiments" / "EXP-001"
DATASET = REPO / "datasets" / "labsynth" / "v0.2"
HF_CACHE = Path(os.environ.get("HF_HUB_CACHE", Path.home() / ".cache" / "huggingface" / "hub"))
RUNTIME_DIR = Path(
    os.environ.get(
        "OMAI_LLAMACPP_DIR",
        Path.home() / ".cache" / "ondevice-med-ai" / "runtimes" / "llama.cpp-b12686-win-cuda-12.4-x64",
    )
)
DEFAULT_DOCS = "C003-L1:png,C004-L3:png,C006-L2:scan,C001-L4:png,X001-L1:png,X002-L3:scan"
PROMPT = EXP / "prompts" / "extract-v0.2.md"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 24), b""):
            h.update(chunk)
    return h.hexdigest()


def model_file(cfg: dict, key: str) -> Path:
    repo = "models--" + cfg["source"]["repo"].replace("/", "--")
    p = HF_CACHE / repo / "snapshots" / cfg["source"]["revision"] / cfg[key]["file"]
    if not p.exists():
        raise FileNotFoundError(p)
    return p


def page_image(doc_id: str, rendition: str) -> Path:
    found = sorted((DATASET / "docs" / rendition).glob(f"{doc_id}_p1.*"))
    if len(found) != 1:
        raise FileNotFoundError(f"{doc_id} {rendition}")
    return found[0]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--max-tokens", type=int, default=6144)
    ap.add_argument("--dataset", default="v0.2", help="labsynth version directory name")
    ap.add_argument("--prompt", default="extract-v0.2", help="prompt file stem in prompts/")
    ap.add_argument("--schema", default="extraction-0.2", help="output contract (src/omai/schemas)")
    ap.add_argument("--docs", default=DEFAULT_DOCS, help="comma-separated doc_id:rendition (dev only)")
    args = ap.parse_args()
    global DATASET, PROMPT
    DATASET = Path(args.dataset).expanduser() if "/" in args.dataset or "\\" in args.dataset \
        else REPO / "datasets" / "labsynth" / args.dataset
    PROMPT = EXP / "prompts" / f"{args.prompt}.md"
    DOCS = [tuple(x.split(":")) for x in args.docs.split(",")]
    split_of = {d["doc_id"]: d["split"] for d in json.loads((DATASET / "manifest.json").read_text())["documents"]}
    if any(split_of[d] not in ("dev", "external") for d, _ in DOCS):
        raise SystemExit("feasibility smokes may only use DEV (or external) documents")
    mcfg = json.loads(Path(args.model).read_text(encoding="utf-8"))
    weights, mmproj = model_file(mcfg, "weights"), model_file(mcfg, "mmproj")
    for p, key in ((weights, "weights"), (mmproj, "mmproj")):
        got = sha256(p)
        if got != mcfg[key]["sha256"]:
            raise SystemExit(f"hash mismatch for {p}: {got}")

    run_id = f"{datetime.now(UTC):%Y%m%dT%H%M%SZ}_smoke-A_{mcfg['id']}_{uuid.uuid4().hex[:6]}"
    run_dir = EXP / "runs" / "feasibility" / run_id
    (run_dir / "predictions").mkdir(parents=True)
    blank = run_dir / "blank_control.png"
    Image.new("RGB", (1654, 2339), "white").save(blank)

    schema = load_schema(args.schema)
    prompt = PROMPT.read_text(encoding="utf-8")
    scfg = ServerConfig(
        executable=RUNTIME_DIR / "llama-server.exe",
        model=weights,
        mmproj=mmproj,
        ctx_size=mcfg["server"]["ctx_size"],
        gpu_layers=mcfg["server"]["gpu_layers"],
        extra_args=mcfg["server"]["extra_args"],
    )
    gpu = GpuSampler().start()
    # Wait for real samples: nvidia-smi can take seconds to emit its first line
    # (a fixed 1.5 s sleep produced idle_vram=null in the first Qwen smoke run).
    deadline = time.perf_counter() + 10
    while len(gpu.samples) < 3 and time.perf_counter() < deadline:
        time.sleep(0.2)
    idle_vram = max((v for _, v in gpu.samples), default=None)
    t_start = time.perf_counter()
    attempts = []
    load_info: dict = {}
    try:
        with LlamaServer(scfg, run_dir / "llama-server.log", gpu) as srv:
            load_info = {
                "load_time_s": srv.load_time_s,
                "vram_peak_mib_during_load": gpu.peak_between(t_start, time.perf_counter()),
            }
            items = [(d, r, page_image(d, r)) for d, r in DOCS] + [("BLANK", "control", blank)]
            items.insert(1, (DOCS[0][0], DOCS[0][1] + "#warm", page_image(*DOCS[0])))  # warm repeat
            for i, (doc_id, rendition, img) in enumerate(items):
                msgs = [{"role": "user", "content": [image_part(img), {"type": "text", "text": prompt}]}]
                res = srv.chat(msgs, json_schema=schema, max_tokens=args.max_tokens)
                output = None
                if res["raw_output"] is not None:
                    try:
                        output = json.loads(res["raw_output"])
                    except json.JSONDecodeError:
                        res["status"] = "invalid_json" if res["status"] == "ok" else res["status"]
                res.update(
                    {
                        "doc_id": doc_id,
                        "rendition": rendition,
                        "input_file": img.relative_to(REPO).as_posix() if img.is_relative_to(REPO) else img.name,
                        "phase": "first_request_after_load" if i == 0 else "subsequent",
                        "output": output,
                        "vram_peak_mib": gpu.peak_between(res["t0"], res["t1"]),
                        "rss_peak_bytes": (srv.rss.peak_between(res["t0"], res["t1"]) if srv.rss else None),
                    }
                )
                attempts.append(res)
                name = f"{doc_id}__{rendition.replace('#', '_')}.json"
                if doc_id != "BLANK" and "#" not in rendition:
                    (run_dir / "predictions" / name).write_text(
                        json.dumps(res, indent=2) + "\n", encoding="utf-8", newline="\n"
                    )
                else:
                    (run_dir / name).write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8", newline="\n")
                print(
                    f"{doc_id:8s} {rendition:10s} {res['status']:12s} wall={res['wall_s']:.1f}s "
                    f"vram_peak={res['vram_peak_mib']}MiB results="
                    f"{len(output['results']) if isinstance(output, dict) else None}"
                )
            props = srv.props()
            rss_peak = max((v for _, v in srv.rss.samples), default=None) if srv.rss else None
    except Exception as e:  # recorded, not hidden
        load_info["failure"] = repr(e)
        props, rss_peak = None, None
        print("FAILURE:", e)
    finally:
        gpu.stop()

    run = {
        "run_id": run_id,
        "kind": "feasibility_smoke",
        "output_schema": args.schema,
        "dataset": f"labsynth/{args.dataset}",
        "official": False,
        "pipeline": "A",
        "model_config": mcfg,
        "runtime_dir": RUNTIME_DIR.name,
        "server_args": scfg.args(0)[1:],
        "prompt_file": PROMPT.relative_to(REPO).as_posix(),
        "prompt_sha256": sha256(PROMPT),
        "dataset_manifest_sha256": sha256(DATASET / "manifest.json"),
        "decoding": {
            "temperature": 0,
            "top_k": 1,
            "seed": 42,
            "max_tokens": args.max_tokens,
            "json_schema_constrained": True,
        },
        "measurements": {
            "idle_vram_mib_before_load": idle_vram,
            **load_info,
            "vram_peak_mib_overall": max((v for _, v in gpu.samples), default=None),
            "server_rss_peak_bytes": rss_peak,
        },
        "server_props_excerpt": {k: (props or {}).get(k) for k in ("build_info", "model_path", "modalities")},
        "environment": snapshot(REPO),
    }
    # Absolute paths contain the account name: redact the home directory in run artefacts.
    (run_dir / "run.json").write_text(redact_home(json.dumps(run, indent=2)) + "\n", encoding="utf-8", newline="\n")
    log = run_dir / "llama-server.log"
    if log.exists():
        log.write_text(redact_home(log.read_text(encoding="utf-8", errors="replace")), encoding="utf-8", newline="\n")
    if any(a["doc_id"] != "BLANK" for a in attempts):
        agg = score_run(run_dir, DATASET)["lenient"]["overall"]
        print(
            json.dumps(
                {
                    k: agg[k]
                    for k in (
                        "n_gt_records",
                        "n_matched",
                        "n_record_correct",
                        "n_record_exact",
                        "n_hallucinated",
                        "critical",
                    )
                },
                indent=1,
            )
        )
    print("run dir:", run_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
