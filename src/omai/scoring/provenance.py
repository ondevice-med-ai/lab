"""End-to-end provenance of scores: dataset -> predictions -> scores -> report.

``omai score`` refuses to score against a dataset whose manifest is missing, differs from the one recorded
by the run, or whose ground-truth / annotation files differ from that manifest. It then writes
``scores/manifest.json`` with the sha256 of everything the scores depend on and of every score file it
produced. ``omai report`` recomputes all of them and refuses any mismatch, so a report can only say
"verified" if the whole chain is intact. Code identity is the sha256 of the scoring code itself (not only a
version string).

Scorer 0.6: input document provenance. The runner records ``meta['input_documents']`` with the sha256 of the
dataset manifest and of every document file it read before inference. The scorer verifies these hashes against
the dataset manifest AND the files on disk, and records the result in ``scores/manifest.json``. A report in
``--publication`` mode requires both scoring and input document provenance to verify; legacy runs are accepted
only with ``--allow-legacy``. Missing or deleted score manifests on runs scored by 0.6+ are always errors.
"""

from __future__ import annotations

import hashlib
import json
from importlib import resources
from pathlib import Path, PurePosixPath, PureWindowsPath

from ..envinfo import redact_home
from ..ocr import load_artifact

SCORER_VERSION = "1.0.0"
MANIFEST = "manifest.json"
OUTPUTS = ("records.jsonl", "documents.jsonl", "anomalies.jsonl", "aggregate.json")


# --------------------------------------------------------------------------- hashing

def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def scorer_code_sha256() -> str:
    """sha256 over the source of every module that determines a score."""
    pkg = Path(__file__).resolve().parent
    # ocr.py: the OCR error attribution reads lines through ocr.text_lines.
    files = sorted(pkg.glob("*.py")) + [pkg.parent / "synth" / "catalog.py", pkg.parent / "ocr.py"]
    h = hashlib.sha256()
    for f in files:
        h.update(f.name.encode() + b"\0" + f.read_bytes() + b"\0")
    return h.hexdigest()


def schema_sha256(name: str) -> str:
    return hashlib.sha256(resources.files("omai.schemas").joinpath(f"{name}.schema.json").read_bytes()).hexdigest()


# --------------------------------------------------------------------------- portable resolution

def _version_gte(v: str, minimum: str) -> bool:
    """True if dotted-integer version *v* >= *minimum*."""
    try:
        return tuple(int(x) for x in v.split(".")) >= tuple(int(x) for x in minimum.split("."))
    except (ValueError, AttributeError):
        return False


def _repo_root() -> Path | None:
    """Find the repository root by walking up from this module (stable across working directories)."""
    p = Path(__file__).resolve().parent
    for _ in range(20):
        if (p / ".git").exists() or (p / "pyproject.toml").exists():
            return p
        parent = p.parent
        if parent == p:
            break
        p = parent
    return None


def _resolve(redacted: str) -> Path:
    """Resolve a redacted path (``<repo>/...`` or ``~/...``) to an absolute path.

    Uses the repository root derived from the package location (stable across working directories)
    rather than the current working directory.
    """
    if redacted.startswith("<repo>"):
        root = _repo_root()
        if root is None:
            raise SystemExit("cannot resolve <repo> path: repository root not found "
                             "(no .git or pyproject.toml in ancestors of the scoring package)")
        return root / redacted.removeprefix("<repo>").lstrip("/")
    if redacted.startswith("~"):
        return Path.home() / redacted.removeprefix("~").lstrip("/")
    return Path(redacted)


def resolve_dataset_path(run_dir: Path, explicit: Path | None = None) -> Path | None:
    """Resolve dataset directory: explicit override > score manifest > run.json metadata.

    Returns None if the path cannot be determined (the caller decides severity).
    """
    if explicit is not None:
        return Path(explicit).expanduser().resolve()
    mf = run_dir / "scores" / MANIFEST
    if mf.exists():
        try:
            m = json.loads(mf.read_text(encoding="utf-8"))
            return _resolve(m["dataset"]["dir"])
        except (json.JSONDecodeError, SystemExit, KeyError):
            pass
    rf = run_dir / "run.json"
    if rf.exists():
        try:
            meta = json.loads(rf.read_text(encoding="utf-8"))
            ds = meta.get("dataset")
            if ds:
                return _resolve(ds)
        except (json.JSONDecodeError, SystemExit):
            pass
    return None


# --------------------------------------------------------------------------- dataset guard

class DatasetGuard:
    """Verifies the dataset before any file is used for scoring and records what was read."""

    def __init__(self, dataset_dir: Path, run_meta: dict, *, allow_legacy: bool = False):
        mf = dataset_dir / MANIFEST
        if not mf.exists():
            raise SystemExit(f"{dataset_dir} has no {MANIFEST}: refusing to score against an unversioned dataset")
        self.dir = dataset_dir
        self.manifest_sha256 = sha256_file(mf)
        expected = run_meta.get("dataset_manifest_sha256")
        if expected and expected != self.manifest_sha256:
            raise SystemExit(f"dataset manifest {self.manifest_sha256[:12]} differs from the one recorded by the run "
                             f"({expected[:12]}): wrong or modified dataset")
        if not expected and not allow_legacy:
            raise SystemExit("run does not record dataset_manifest_sha256; "
                             "pass --allow-legacy to score legacy runs without dataset binding")
        self.expected_by_run = expected
        self.allow_legacy = allow_legacy
        listed = json.loads(mf.read_text(encoding="utf-8")).get("files", [])
        self.files = {f["path"]: f["sha256"] for f in listed}
        self.used: dict[str, str] = {}

    def read(self, rel: str) -> Path:
        """Path of a dataset file after checking it against the dataset manifest."""
        p = self.dir / rel
        if rel not in self.files:
            raise SystemExit(f"{rel} is not listed in the dataset manifest")
        digest = sha256_file(p)
        if digest != self.files[rel]:
            raise SystemExit(f"{rel} differs from the dataset manifest: modified ground truth or annotations")
        self.used[rel] = digest
        return p


# --------------------------------------------------------------------------- input document provenance

def _input_document_path(rel_path: object) -> tuple[str | None, str | None]:
    """Validate and canonicalise one runner-recorded dataset document path."""
    if not isinstance(rel_path, str) or not rel_path:
        return None, "path is not a non-empty string"
    posix = PurePosixPath(rel_path.replace("\\", "/"))
    windows = PureWindowsPath(rel_path)
    if posix.is_absolute() or windows.is_absolute() or windows.drive:
        return None, "path is absolute"
    if any(part in (".", "..") for part in posix.parts):
        return None, "path traversal"
    if len(posix.parts) < 2 or posix.parts[0] != "docs":
        return None, "path is outside dataset docs"
    return posix.as_posix(), None


def verify_input_documents(run_dir: Path, dataset_dir: Path) -> dict:
    """Verify ``input_documents`` recorded by the runner against the dataset manifest and disk.

    Returns ``{"verified": bool | None, "problems": list[str], "n_files": int | None}``.
    *verified* is None when the runner did not record ``input_documents`` (pre-0.6 runs).
    """
    run_file = run_dir / "run.json"
    if not run_file.exists():
        return {"verified": None, "problems": ["no run.json"], "n_files": None}
    meta = json.loads(run_file.read_text(encoding="utf-8"))
    input_docs = meta.get("input_documents")
    if input_docs is None:
        return {"verified": None, "problems": ["input_documents not recorded by runner"], "n_files": None}
    if not isinstance(input_docs, dict):
        return {"verified": False, "problems": ["input_documents is malformed"], "n_files": None}

    problems: list[str] = []
    files = input_docs.get("files")
    if not isinstance(files, dict):
        return {"verified": False, "problems": ["input_documents.files is malformed"], "n_files": None}
    if not files:
        problems.append("input_documents.files is empty")

    # Check manifest_sha256 matches the actual dataset manifest
    manifest_files: dict[str, str] = {}
    mf = dataset_dir / MANIFEST
    if not mf.exists():
        problems.append(f"dataset manifest not found at {dataset_dir}")
    else:
        actual_sha = sha256_file(mf)
        recorded_sha = input_docs.get("manifest_sha256")
        if not isinstance(recorded_sha, str) or not recorded_sha:
            problems.append("input_documents.manifest_sha256 is missing or malformed")
        elif recorded_sha != actual_sha:
            problems.append("input_documents.manifest_sha256 does not match current dataset manifest")
        try:
            manifest = json.loads(mf.read_text(encoding="utf-8"))
            listed = manifest.get("files") if isinstance(manifest, dict) else None
            if not isinstance(listed, list):
                raise ValueError
            for entry in listed:
                if not isinstance(entry, dict) or not isinstance(entry.get("path"), str) \
                        or not isinstance(entry.get("sha256"), str):
                    raise ValueError
                manifest_files[entry["path"]] = entry["sha256"]
        except (json.JSONDecodeError, OSError, ValueError):
            problems.append("dataset manifest files are malformed")

    docs_dir = (dataset_dir / "docs").resolve()
    # Cross-check every recorded file against the manifest and disk.
    for rel_path, recorded in files.items():
        canonical, path_problem = _input_document_path(rel_path)
        label = rel_path if isinstance(rel_path, str) else repr(rel_path)
        if path_problem:
            problems.append(f"input {label}: {path_problem}")
            continue
        if not isinstance(recorded, str) or not recorded:
            problems.append(f"input {label}: recorded hash is malformed")
            continue
        if canonical not in manifest_files:
            problems.append(f"input {canonical}: not listed in dataset manifest")
        elif manifest_files[canonical] != recorded:
            problems.append(f"input {canonical}: runner hash differs from dataset manifest")
        disk_path = dataset_dir / canonical
        try:
            disk_path.resolve().relative_to(docs_dir)
        except ValueError:
            problems.append(f"input {canonical}: path is outside dataset docs")
            continue
        if not disk_path.exists():
            problems.append(f"input {canonical}: file not found on disk")
        elif sha256_file(disk_path) != recorded:
            problems.append(f"input {canonical}: disk hash differs from runner record")

    # Completeness: the recorded inputs must be exactly the documents of the planned jobs (a valid subset
    # would otherwise "verify" while other jobs' inputs are unbound).
    ledger = run_dir / "jobs.json"
    if ledger.exists() and manifest_files:
        expected: set[str] = set()
        for job in json.loads(ledger.read_text(encoding="utf-8")).get("jobs", []):
            doc_id, rendition = job["doc_id"], job["rendition"]
            if rendition == "pdf":
                expected.add(f"docs/pdf/{doc_id}.pdf")
            else:
                expected |= {f for f in manifest_files if f.startswith(f"docs/{rendition}/{doc_id}_p")}
        recorded = {_input_document_path(k)[0] for k in files}
        if missing := sorted(expected - recorded):
            problems.append(f"inputs of planned jobs not recorded: {', '.join(missing[:3])}")
        if extra := sorted(r for r in recorded - expected if r):
            problems.append(f"recorded inputs not in the plan: {', '.join(extra[:3])}")

    return {"verified": len(problems) == 0, "problems": problems, "n_files": len(files)}


def _verified_run_artifacts(run_dir: Path, run_meta: dict) -> dict[str, str]:
    """Validate and hash declared immutable intermediates, currently OCR artefacts."""
    declared = run_meta.get("ocr_artifacts")
    if declared is None:
        if run_meta.get("pipeline") in ("B-OCR", "C-ocr-rules"):
            raise SystemExit("OCR pipeline run declares no OCR artefacts")
        return {}
    if not isinstance(declared, dict):
        raise SystemExit("run.json ocr_artifacts is malformed")
    root = run_dir.resolve()
    verified: dict[str, str] = {}
    for label, info in declared.items():
        if not isinstance(label, str) or not isinstance(info, dict):
            raise SystemExit("run.json ocr_artifacts entry is malformed")
        rel = info.get("path")
        expected_digest = info.get("digest")
        if not isinstance(rel, str) or not rel or not isinstance(expected_digest, str):
            raise SystemExit(f"OCR artifact {label} provenance is malformed")
        posix, windows = PurePosixPath(rel.replace("\\", "/")), PureWindowsPath(rel)
        if posix.is_absolute() or windows.is_absolute() or windows.drive or ".." in posix.parts:
            raise SystemExit(f"OCR artifact {label} path is unsafe")
        path = run_dir / posix.as_posix()
        try:
            path.resolve().relative_to(root)
            artifact = load_artifact(path)
        except (ValueError, OSError) as exc:
            raise SystemExit(f"OCR artifact {label} cannot be verified: {exc}") from exc
        if artifact["digest"] != expected_digest:
            raise SystemExit(f"OCR artifact {label} digest differs from run.json")
        identity = "__blank__" if artifact.get("doc_id") == "__blank__" else \
            f"{artifact.get('doc_id')}__{artifact.get('rendition')}"
        if identity != label:
            raise SystemExit(f"OCR artifact declared as {label} is the artefact of {identity}")
        if posix.as_posix() in verified:
            raise SystemExit(f"OCR artifact {posix.as_posix()} is declared for more than one job")
        verified[posix.as_posix()] = sha256_file(path)
    # Completeness: every job that produced an output from OCR, and the blank control, must declare its artefact.
    if run_meta.get("pipeline") in ("B-OCR", "C-ocr-rules"):
        needed = set()
        for f in sorted((run_dir / "predictions").glob("*.json")):
            pred = json.loads(f.read_text(encoding="utf-8"))
            if pred.get("status") == "ok":
                needed.add(f"{pred['doc_id']}__{pred['rendition']}")
        if ((run_meta.get("measurements") or {}).get("blank_control") or {}).get("status") == "ok":
            needed.add("__blank__")
        if missing := sorted(needed - set(declared)):
            raise SystemExit(f"OCR artefacts not declared for: {', '.join(missing[:3])}")
    return dict(sorted(verified.items()))


# --------------------------------------------------------------------------- score manifest

def write_manifest(run_dir: Path, guard: DatasetGuard, schema_name: str) -> dict:
    sd = run_dir / "scores"
    run_file = run_dir / "run.json"
    run_meta = json.loads(run_file.read_text(encoding="utf-8")) if run_file.exists() else {}

    m = {
        "scorer_version": SCORER_VERSION, "scorer_code_sha256": scorer_code_sha256(),
        "output_schema": schema_name, "schema_sha256": schema_sha256(schema_name),
        "dataset": {"dir": redact_home(guard.dir.resolve().as_posix()), "manifest_sha256": guard.manifest_sha256,
                    "expected_by_run": guard.expected_by_run, "files_used": dict(sorted(guard.used.items()))},
        "run": {name: sha256_file(run_dir / name) for name in ("run.json", "jobs.json") if (run_dir / name).exists()},
        "predictions": {f.name: sha256_file(f) for f in sorted((run_dir / "predictions").glob("*.json"))},
        "artifacts": _verified_run_artifacts(run_dir, run_meta),
        "outputs": {name: sha256_file(sd / name) for name in OUTPUTS},
    }

    # Input document provenance (scorer >= 0.6)
    input_docs = run_meta.get("input_documents")
    if input_docs is not None:
        result = verify_input_documents(run_dir, guard.dir)
        m["input_documents"] = {
            "verified_at_score_time": result["verified"],
            "n_files": result["n_files"],
            "manifest_sha256": input_docs.get("manifest_sha256"),
        }
    else:
        m["input_documents"] = None

    # Raw responses are informational only. The scored raw output is predictions/*.json,
    # whose hashes are verified below; response hashes therefore never gate verification.
    responses_dir = run_dir / "responses"
    if responses_dir.is_dir():
        m["responses"] = {f.name: sha256_file(f) for f in sorted(responses_dir.glob("*.json"))}

    (sd / MANIFEST).write_text(json.dumps(m, indent=1) + "\n", encoding="utf-8", newline="\n")
    return m


# --------------------------------------------------------------------------- verification

def verify_scores(run_dir: Path, *, allow_legacy: bool = False, dataset: Path | None = None) -> bool | None:
    """True if the whole scoring chain verifies; None for legacy runs scored before score manifests existed.

    Raises SystemExit on any mismatch (stale or modified scores, predictions, run metadata, code or dataset).
    ``dataset`` overrides the stored dataset path, but must match the manifest hash recorded at score time.
    A run scored by 0.6+ with a deleted manifest is always an error regardless of *allow_legacy*.
    Without *allow_legacy*, a missing manifest on any run is an error.
    """
    mf = run_dir / "scores" / MANIFEST
    if not mf.exists():
        # A run scored by 0.6+ MUST have a manifest; deletion cannot be papered over
        agg_file = run_dir / "scores" / "aggregate.json"
        if agg_file.exists():
            try:
                agg = json.loads(agg_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                agg = {}
            sv = agg.get("scorer_version", "0.0.0")
            if _version_gte(sv, "0.6.0"):
                raise SystemExit(
                    f"scores in {run_dir} were produced by scorer {sv} but scores/{MANIFEST} "
                    f"is missing (deleted?); cannot verify provenance. "
                    f"Re-score: uv run omai score {run_dir} --dataset <dataset>")
        if not allow_legacy:
            raise SystemExit(
                f"no score manifest in {run_dir}; pass --allow-legacy to accept legacy scores "
                f"without provenance verification")
        return None
    m = json.loads(mf.read_text(encoding="utf-8"))
    problems = []
    if m["scorer_code_sha256"] != scorer_code_sha256():
        problems.append("scoring code changed since scoring")
    if m["schema_sha256"] != schema_sha256(m["output_schema"]):
        problems.append("output schema changed")
    for group, base in (("run", run_dir), ("outputs", run_dir / "scores")):
        for name, digest in m[group].items():
            if not (base / name).exists() or sha256_file(base / name) != digest:
                problems.append(f"{group}/{name} modified")
    current = {f.name: sha256_file(f) for f in sorted((run_dir / "predictions").glob("*.json"))}
    if current != m["predictions"]:
        problems.append("predictions changed")
    for rel, digest in m.get("artifacts", {}).items():
        path = run_dir / rel
        if not path.exists() or sha256_file(path) != digest:
            problems.append(f"artifact {rel} modified")
    ds = Path(dataset).expanduser().resolve() if dataset is not None else _resolve(m["dataset"]["dir"])
    if not (ds / MANIFEST).exists():
        problems.append(f"dataset {m['dataset']['dir']} not found for verification")
    else:
        if sha256_file(ds / MANIFEST) != m["dataset"]["manifest_sha256"]:
            problems.append("dataset manifest changed")
        for rel, digest in m["dataset"]["files_used"].items():
            if not (ds / rel).exists() or sha256_file(ds / rel) != digest:
                problems.append(f"dataset file {rel} modified")
    # ``responses`` hashes in a score manifest are informational only: predictions
    # are the raw outputs consumed by the scorer and are verified above.
    if problems:
        raise SystemExit(f"unverifiable scores in {run_dir}: {'; '.join(problems[:5])}. "
                         f"Re-run: uv run omai score {run_dir} --dataset <dataset>")
    return True
