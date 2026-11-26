"""``omai run``: execute one pipeline configuration on a dataset split, then score it.

Implemented pipelines (llama.cpp, local only):
* ``A``           page image(s) -> VLM -> JSON. Multi-page documents: one request per page; results,
                  notes and inconsistencies are concatenated in page order; document fields take the
                  first non-null value. Each page's raw output is stored.
* ``B-textlayer`` native-PDF text layer (pypdfium2) -> LLM (no vision projector) -> JSON. ``text_mode``
                  "layout" (default) keeps columns aligned with spaces; "plain" is pdfium's reading order.
                  Only applicable to the ``pdf`` rendition (digital-born documents).
Families B (OCR), C and D are not implemented yet (see experiments/EXP-001/PROTOCOL.md).

Validity safeguards enforced here:
* systems only receive files from ``<dataset>/docs``; ground truth is read by the scorer afterwards;
* raw outputs are stored before parsing; parsing is ``json.loads`` only - no repair;
* the holdout split requires ``--allow-holdout``, a clean git tree and a ``exp001-freeze-*`` tag on HEAD;
* one request at a time, one server slot, declared flags; failures are recorded, never dropped.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path

import pypdfium2 as pdfium

from .envinfo import redact_home, snapshot
from .fetch import model_path, runtime_dir, server_executable, sha256, verify_runtime
from .runtime.llamacpp import GpuSampler, LlamaServer, ServerConfig, TreeRssSampler, image_part
from .scoring.cli import load_schema, score_run

OUT_BY_SPLIT = {"dev": "dev", "holdout": "official", "external": "external"}
TEXT_PROMPT_SWAP = ("Extract the test results printed on the attached laboratory report.",
                    "Extract the test results printed on the laboratory report whose text is given below.")


def _git(*args: str) -> str | None:
    try:
        return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def _freeze_check() -> dict:
    dirty = _git("status", "--porcelain")
    tags = [t for t in (_git("tag", "--points-at", "HEAD") or "").split() if t.startswith("exp001-freeze-")]
    if dirty or not tags:
        raise SystemExit("holdout runs require a clean git tree and an 'exp001-freeze-*' tag on HEAD "
                         f"(dirty={bool(dirty)}, freeze tags={tags})")
    return {"freeze_tags": tags, "commit": _git("rev-parse", "HEAD")}


def _write(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(redact_home(json.dumps(obj, indent=2, ensure_ascii=False)) + "\n", encoding="utf-8",
                    newline="\n")


def _pages(dataset: Path, doc_id: str, rendition: str) -> list[Path]:
    pages = sorted((dataset / "docs" / rendition).glob(f"{doc_id}_p*.*"),
                   key=lambda p: int(p.stem.rsplit("_p", 1)[1]))
    if not pages:
        raise FileNotFoundError(f"no pages for {doc_id} in {rendition}")
    return pages


def _layout_text(textpage, char_width_pt: float = 4.0) -> str:
    """Column-preserving text (like ``pdftotext -layout``): characters are grouped into lines by
    baseline and placed at a column proportional to their x position, so table columns stay aligned
    and empty cells remain visible as gaps. Deterministic; no OCR, no model."""
    segs = []
    for i in range(textpage.count_rects()):
        left, bottom, right, top = textpage.get_rect(i)
        text = " ".join(textpage.get_text_bounded(left, bottom, right, top).split())
        if text:
            segs.append(((bottom + top) / 2, left, text))
    lines: list[list[tuple[float, float, str]]] = []
    for y, x, text in sorted(segs, key=lambda c: (-c[0], c[1])):
        if lines and abs(lines[-1][0][0] - y) <= 3:
            lines[-1].append((y, x, text))
        else:
            lines.append([(y, x, text)])
    out = []
    for line in lines:
        buf = ""
        for _, x, ch in sorted(line, key=lambda c: c[1]):
            col = int(x / char_width_pt)
            if len(buf) < col:
                buf += " " * (col - len(buf))
            buf += ch
        out.append(buf.rstrip())
    return "\n".join(out)


def _pdf_text(pdf: Path, mode: str = "layout") -> str:
    doc = pdfium.PdfDocument(str(pdf))
    try:
        parts = []
        for i in range(len(doc)):
            tp = doc[i].get_textpage()
            body = _layout_text(tp) if mode == "layout" else tp.get_text_range()
            parts.append(f"--- page {i + 1} ---\n" + body)
    finally:
        doc.close()
    return "\n".join(parts)


def _parse(raw: str | None) -> tuple[object | None, str | None]:
    if raw is None:
        return None, "no_output"
    try:
        return json.loads(raw), None
    except json.JSONDecodeError:
        return None, "invalid_json"


def _merge(parts: list[object | None]) -> object | None:
    """Concatenate per-page outputs. Returns None if any page failed to parse (counted as failure)."""
    if any(not isinstance(p, dict) for p in parts):
        return None
    if len(parts) == 1:
        return parts[0]
    out = {"document": {}, "results": [], "notes": [], "inconsistencies": []}
    for p in parts:
        for k, v in (p.get("document") or {}).items():
            if out["document"].get(k) is None:
                out["document"][k] = v
        for key in ("results", "notes", "inconsistencies"):
            if isinstance(p.get(key), list):
                out[key].extend(p[key])
    return out


def _dir_bytes(path: Path) -> int:
    return sum(f.stat().st_size for f in path.rglob("*") if f.is_file())


def _build_inputs(cfg: dict, prompt: str, dataset: Path, doc_id: str, rendition: str) -> tuple[list, list, float]:
    """Return (request contents, page number per request, preprocessing seconds). Preprocessing (file read,
    base64 encoding or text-layer extraction) is timed separately from inference."""
    t0 = time.perf_counter()
    if cfg["pipeline"] == "A":
        pages = _pages(dataset, doc_id, rendition)
        contents = [[image_part(p), {"type": "text", "text": prompt}] for p in pages]
        page_numbers = [int(p.stem.rsplit("_p", 1)[1]) for p in pages]
    else:
        if rendition != "pdf":
            raise SystemExit("B-textlayer only applies to the pdf rendition")
        text = _pdf_text(dataset / "docs" / "pdf" / f"{doc_id}.pdf", cfg.get("text_mode", "layout"))
        contents = [[{"type": "text", "text": f"{prompt}\n\nREPORT TEXT:\n{text}"}]]
        page_numbers = [None]
    return contents, page_numbers, time.perf_counter() - t0


def _blank_inputs(cfg: dict, prompt: str, run_dir: Path) -> list:
    """Negative control: a blank page (A) or an empty text layer (B). Expected output: zero results."""
    if cfg["pipeline"] == "A":
        from PIL import Image
        blank = run_dir / "controls" / "blank_p1.png"
        blank.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", (1654, 2339), "white").save(blank)
        return [[image_part(blank), {"type": "text", "text": prompt}]]
    return [[{"type": "text", "text": f"{prompt}\n\nREPORT TEXT:\n--- page 1 ---\n"}]]


def run(config_path: Path, dataset: Path, split: str, out_root: Path, docs: list[str] | None,
        renditions: list[str] | None, allow_holdout: bool, limit: int | None, repeats: int = 1,
        runtime_config: str | None = None) -> Path:
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    mcfg = json.loads(Path(cfg["model_config"]).read_text(encoding="utf-8"))
    rcfg = json.loads(Path(runtime_config or cfg["runtime_config"]).read_text(encoding="utf-8"))
    manifest = json.loads((dataset / "manifest.json").read_text(encoding="utf-8"))
    freeze = None
    if split == "holdout":
        if not allow_holdout:
            raise SystemExit("refusing to run on holdout without --allow-holdout (see PROTOCOL section 5)")
        if docs or limit or renditions or repeats != 1:
            raise SystemExit("holdout runs are complete runs only: --docs, --limit, --renditions and --repeats "
                             "are not allowed (see PROTOCOL section 5)")
        freeze = _freeze_check()
    selected = [d for d in manifest["documents"] if d["split"] == split and (not docs or d["doc_id"] in docs)]
    if docs and len(selected) != len(set(docs)):
        raise SystemExit(f"some requested documents are not in split {split}")
    rends = renditions or cfg["renditions"]
    jobs = [(d["doc_id"], r) for d in selected for r in rends]
    if limit:
        jobs = jobs[:limit]
    if not jobs:
        raise SystemExit("nothing to run")

    weights = model_path(mcfg, "weights")
    mmproj = model_path(mcfg, "mmproj") if cfg["pipeline"] == "A" else None
    used_model_files = [p for p in (weights, mmproj) if p is not None]
    for p, key in ((weights, "weights"), (mmproj, "mmproj")):
        if p is not None:
            if not p.exists():
                raise SystemExit(f"missing {p}; run: uv run omai fetch-model --config {cfg['model_config']}")
            if sha256(p) != mcfg[key]["sha256"]:
                raise SystemExit(f"sha256 mismatch for {p}")
    rdir = runtime_dir(rcfg)
    runtime_check = verify_runtime(rdir)          # raises if any runtime file differs from its manifest
    exe = server_executable(rdir)

    schema = load_schema(cfg["output_schema"])
    prompt = Path(cfg["prompt"]).read_text(encoding="utf-8")
    if cfg["pipeline"] == "B-textlayer":
        assert TEXT_PROMPT_SWAP[0] in prompt
        prompt = prompt.replace(*TEXT_PROMPT_SWAP)
    run_id = f"{datetime.now(UTC):%Y%m%dT%H%M%SZ}_{cfg['id']}_{split}_{uuid.uuid4().hex[:6]}"
    run_dir = out_root / run_id
    (run_dir / "predictions").mkdir(parents=True)
    _write(run_dir / "jobs.json", {"jobs": [{"doc_id": d, "rendition": r} for d, r in jobs], "repeats": repeats})
    scfg = ServerConfig(executable=exe, model=weights, mmproj=mmproj, ctx_size=mcfg["server"]["ctx_size"],
                        gpu_layers=mcfg["server"]["gpu_layers"], extra_args=list(mcfg["server"]["extra_args"]))
    dec = cfg["decoding"]
    try:
        version = subprocess.run([str(exe), "--version"], capture_output=True, text=True, timeout=60,
                                 cwd=str(exe.parent)).stderr.strip().splitlines()
    except (OSError, subprocess.TimeoutExpired) as e:
        version = [repr(e)]
    meta = {
        "run_id": run_id, "kind": "official" if split == "holdout" else "development",
        "official": split == "holdout", "pipeline": cfg["pipeline"], "run_config": cfg,
        "run_config_sha256": sha256(config_path), "model_config": mcfg, "runtime_config": rcfg,
        "runtime_check": runtime_check, "runtime_version_output": version,
        "server_args": scfg.args(0)[1:], "prompt_file": cfg["prompt"], "prompt_sha256": sha256(Path(cfg["prompt"])),
        "output_schema": cfg["output_schema"], "dataset": dataset.as_posix(),
        "dataset_manifest_sha256": sha256(dataset / "manifest.json"), "split": split,
        "renditions": rends, "n_jobs": len(jobs), "repeats": repeats, "freeze": freeze,
        "decoding": {"temperature": 0, "top_k": 1, **dec, "json_schema_constrained": True},
        "started_utc": datetime.now(UTC).isoformat(timespec="seconds"), "environment": snapshot(),
    }
    _write(run_dir / "run.json", meta)

    gpu = GpuSampler().start()
    deadline = time.perf_counter() + 10
    while len(gpu.samples) < 3 and time.perf_counter() < deadline:
        time.sleep(0.2)
    idle = max((v for _, v in gpu.samples), default=None)
    t_start = time.perf_counter()
    measurements: dict = {
        "idle_vram_mib_before_load": idle,
        "disk": {"model_files_bytes": sum(p.stat().st_size for p in used_model_files),
                 "runtime_dir_bytes": _dir_bytes(rdir)},
    }
    measurements["disk"]["deployment_bytes"] = sum(measurements["disk"].values())
    # Reported separately: the harness's Python environment (needed by in-process OCR pipelines) and the
    # total download of the pinned artefacts used by this run.
    measurements["disk"]["python_env_bytes"] = _dir_bytes(Path(sys.prefix))
    measurements["download_bytes"] = measurements["disk"]["model_files_bytes"] + sum(
        a.get("bytes") or 0 for a in rcfg.get("assets", []))
    n_req = 0
    done: set[tuple[str, str]] = set()

    def request(srv, content):
        nonlocal n_req
        res = srv.chat([{"role": "user", "content": content}], json_schema=schema,
                       max_tokens=dec["max_tokens"], seed=dec["seed"], timeout_s=dec.get("timeout_s", 900))
        res["vram_peak_mib"] = gpu.peak_between(res["t0"], res["t1"])
        res["rss_peak_bytes"] = srv.rss.peak_between(res["t0"], res["t1"]) if srv.rss else None
        res["phase"] = "first_request_after_load" if n_req == 0 else "subsequent"
        n_req += 1
        return res

    try:
        with LlamaServer(scfg, run_dir / "llama-server.log", gpu) as srv:
            pipeline_rss = TreeRssSampler([os.getpid(), srv.proc.pid]).start()
            measurements |= {"load_time_s": srv.load_time_s,
                             "vram_peak_mib_during_load": gpu.peak_between(t_start, time.perf_counter())}
            for i, (doc_id, rendition) in enumerate(jobs, start=1):
                if srv.proc.poll() is not None:
                    raise RuntimeError(f"llama-server exited with code {srv.proc.returncode}")
                try:
                    contents, page_numbers, prep_s = _build_inputs(cfg, prompt, dataset, doc_id, rendition)
                    attempts = []
                    for _ in range(repeats):          # repeats run in the SAME server session (warm)
                        t0 = time.perf_counter()
                        pages = [request(srv, c) for c in contents]
                        attempts.append({"pages": pages, "inference_s": time.perf_counter() - t0})
                    pages = attempts[0]["pages"]       # the first attempt is the one that is scored
                    parsed = [_parse(p["raw_output"]) for p in pages]
                    statuses = [p["status"] if p["status"] != "ok" else (err or "ok")
                                for p, (_, err) in zip(pages, parsed, strict=True)]
                    status = next((s for s in statuses if s != "ok"), "ok")
                    output = _merge([o for o, _ in parsed]) if status == "ok" else None
                    row_pages = None
                    if output is not None and cfg["pipeline"] == "A":
                        row_pages = [n for (o, _), n in zip(parsed, page_numbers, strict=True)
                                     for _ in (o.get("results") or [])]
                    n_pages = len(pages)
                    e2e = prep_s + attempts[0]["inference_s"]
                    pred = {"doc_id": doc_id, "rendition": rendition, "status": status,
                            "raw_output": pages[0]["raw_output"] if n_pages == 1 else None,
                            "output": output, "row_pages": row_pages, "pages": pages, "n_pages": n_pages,
                            "timing": {"preprocess_s": prep_s, "inference_s": attempts[0]["inference_s"],
                                       "end_to_end_s": e2e, "end_to_end_s_per_page": e2e / n_pages,
                                       "first_request_after_load": pages[0]["phase"] == "first_request_after_load",
                                       "warm_repeats_inference_s": [a["inference_s"] for a in attempts[1:]]},
                            "repeats_outputs_identical": all(
                                [p["raw_output"] for p in a["pages"]] == [p["raw_output"] for p in pages]
                                for a in attempts[1:]) if repeats > 1 else None,
                            "wall_s": e2e}
                except SystemExit:
                    raise
                except Exception as e:  # a failing job is a result, never dropped
                    pred = {"doc_id": doc_id, "rendition": rendition, "status": "error", "error": repr(e),
                            "raw_output": None, "output": None}
                _write(run_dir / "predictions" / f"{doc_id}__{rendition}.json", pred)
                done.add((doc_id, rendition))
                n = len(pred["output"]["results"]) if isinstance(pred.get("output"), dict) else None
                print(f"[{i}/{len(jobs)}] {doc_id} {rendition}: {pred['status']}, "
                      f"{pred.get('wall_s', 0):.1f}s, results={n}", flush=True)
            # Negative control, inside the same session and after all jobs.
            ctrl = request(srv, _blank_inputs(cfg, prompt, run_dir)[0])
            ctrl_out, ctrl_err = _parse(ctrl["raw_output"])
            measurements["blank_control"] = {
                "status": ctrl["status"] if ctrl["status"] != "ok" else (ctrl_err or "ok"),
                "n_results": len(ctrl_out.get("results") or []) if isinstance(ctrl_out, dict) else None,
                "n_document_fields_fabricated": sum(v is not None for v in (ctrl_out.get("document") or {}).values())
                if isinstance(ctrl_out, dict) else None,
                "raw_output": ctrl["raw_output"]}
            measurements["server_rss_peak_bytes"] = max((v for _, v in srv.rss.samples), default=None)
            pipeline_rss.stop()
            measurements["pipeline_rss_peak_bytes"] = max((v for _, v in pipeline_rss.samples), default=None)
    except Exception as e:  # server crash: remaining jobs are written as not_run, then re-raised
        measurements["failure"] = repr(e)
        for doc_id, rendition in jobs:
            if (doc_id, rendition) not in done:
                _write(run_dir / "predictions" / f"{doc_id}__{rendition}.json",
                       {"doc_id": doc_id, "rendition": rendition, "status": "not_run", "error": repr(e),
                        "raw_output": None, "output": None})
        raise
    finally:
        gpu.stop()
        measurements["vram_peak_mib_overall"] = max((v for _, v in gpu.samples), default=None)
        if measurements["vram_peak_mib_overall"] is not None and idle is not None:
            measurements["vram_delta_mib_overall"] = measurements["vram_peak_mib_overall"] - idle
        meta |= {"measurements": measurements, "finished_utc": datetime.now(UTC).isoformat(timespec="seconds")}
        _write(run_dir / "run.json", meta)
        log = run_dir / "llama-server.log"
        if log.exists():
            log.write_text(redact_home(log.read_text(encoding="utf-8", errors="replace")), encoding="utf-8",
                           newline="\n")
        score_run(run_dir, dataset)
    agg = json.loads((run_dir / "scores" / "aggregate.json").read_text(encoding="utf-8"))["strict_end_to_end"]
    o = agg["overall"]
    print(json.dumps({k: o[k] for k in ("n_documents", "n_status_ok", "n_schema_valid", "n_gt_records",
                                        "n_record_correct", "critical", "anomalies")}, indent=1))
    print(f"blank control: {measurements.get('blank_control')}")
    print(f"run dir: {run_dir}")
    return run_dir


def register(sub) -> None:
    p = sub.add_parser("run", help="run a pipeline configuration on a dataset split (then score it)")
    p.add_argument("--config", required=True, help="experiments/EXP-001/configs/runs/<id>.json")
    p.add_argument("--dataset", default="datasets/labsynth/v0.2")
    p.add_argument("--split", default="dev", choices=["dev", "holdout", "external"])
    p.add_argument("--out", default=None,
                   help="parent directory (default experiments/EXP-001/runs/{dev,official,external})")
    p.add_argument("--docs", default=None, help="comma-separated doc ids (default: whole split)")
    p.add_argument("--renditions", default=None, help="comma-separated, default from the run config")
    p.add_argument("--limit", type=int, default=None, help="run only the first N (doc, rendition) jobs")
    p.add_argument("--repeats", type=int, default=1,
                   help="executions of each job in the same server session (latency study); first is scored")
    p.add_argument("--runtime-config", default=None,
                   help="override the run config's runtime (e.g. the Linux CUDA config)")
    p.add_argument("--allow-holdout", action="store_true")
    p.set_defaults(func=lambda a: run(Path(a.config), Path(a.dataset).expanduser(), a.split,
                                      Path(a.out or f"experiments/EXP-001/runs/{OUT_BY_SPLIT[a.split]}"),
                                      a.docs.split(",") if a.docs else None,
                                      a.renditions.split(",") if a.renditions else None,
                                      a.allow_holdout, a.limit, a.repeats, a.runtime_config) and 0)
