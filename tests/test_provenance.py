"""Focused provenance tests: dataset binding, input document verification, portable resolution, manifests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from omai.scoring.provenance import (
    DatasetGuard,
    _repo_root,
    _verified_run_artifacts,
    _version_gte,
    resolve_dataset_path,
    schema_sha256,
    scorer_code_sha256,
    sha256_file,
    verify_input_documents,
    verify_scores,
)

# --------------------------------------------------------------------------- helpers

def _dataset(tmp: Path, *, n_gt: int = 2) -> Path:
    """Create a minimal dataset with manifest for testing."""
    ds = tmp / "dataset"
    ds.mkdir()
    files = []
    for i in range(n_gt):
        rel = f"gt/doc{i}.json"
        p = ds / rel
        p.parent.mkdir(exist_ok=True)
        content = json.dumps({"id": f"doc{i}", "results": []})
        p.write_text(content, encoding="utf-8")
        files.append({"path": rel, "sha256": sha256_file(p)})
    # Also add a docs/ file (the kind runners hash in input_documents)
    docs_rel = "docs/png/doc0_p1.png"
    docs_p = ds / docs_rel
    docs_p.parent.mkdir(parents=True, exist_ok=True)
    docs_p.write_bytes(b"fake png content for testing")
    files.append({"path": docs_rel, "sha256": sha256_file(docs_p)})
    manifest = {"dataset": "test", "version": "0.1.0", "documents": [], "files": files}
    mf = ds / "manifest.json"
    mf.write_text(json.dumps(manifest), encoding="utf-8")
    return ds


def _run(tmp: Path, ds: Path, *, input_documents: dict | None = None,
         dataset_manifest_sha256: str | None = None, name: str = "run") -> Path:
    """Create a minimal run directory with run.json."""
    run_dir = tmp / name
    (run_dir / "predictions").mkdir(parents=True)
    (run_dir / "scores").mkdir()
    meta: dict = {"run_id": f"test_{name}", "pipeline": "A", "dataset": ds.as_posix()}
    if dataset_manifest_sha256 is not None:
        meta["dataset_manifest_sha256"] = dataset_manifest_sha256
    if input_documents is not None:
        meta["input_documents"] = input_documents
    (run_dir / "run.json").write_text(json.dumps(meta), encoding="utf-8")
    return run_dir


def _score_manifest(run_dir: Path, dataset: Path, stored_dataset_dir: str) -> None:
    """Minimal intact score manifest for dataset-resolution verification tests."""
    schema_name = "extraction-0.2"
    manifest = {
        "scorer_code_sha256": scorer_code_sha256(),
        "output_schema": schema_name,
        "schema_sha256": schema_sha256(schema_name),
        "dataset": {"dir": stored_dataset_dir, "manifest_sha256": sha256_file(dataset / "manifest.json"),
                    "files_used": {}},
        "run": {"run.json": sha256_file(run_dir / "run.json")},
        "predictions": {},
        "outputs": {},
    }
    (run_dir / "scores" / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")


# --------------------------------------------------------------------------- DatasetGuard

class TestDatasetGuard:
    def test_requires_manifest_file(self, tmp_path):
        ds = tmp_path / "no_manifest"
        ds.mkdir()
        with pytest.raises(SystemExit, match="no manifest.json"):
            DatasetGuard(ds, {})

    def test_requires_dataset_binding_by_default(self, tmp_path):
        """Without allow_legacy, the run must record dataset_manifest_sha256."""
        ds = _dataset(tmp_path)
        with pytest.raises(SystemExit, match="pass --allow-legacy"):
            DatasetGuard(ds, {})  # no dataset_manifest_sha256

    def test_allows_legacy_without_binding(self, tmp_path):
        ds = _dataset(tmp_path)
        guard = DatasetGuard(ds, {}, allow_legacy=True)
        assert guard.expected_by_run is None
        assert guard.allow_legacy

    def test_accepts_matching_manifest(self, tmp_path):
        ds = _dataset(tmp_path)
        sha = sha256_file(ds / "manifest.json")
        guard = DatasetGuard(ds, {"dataset_manifest_sha256": sha})
        assert guard.manifest_sha256 == sha
        assert guard.expected_by_run == sha

    def test_refuses_mismatched_manifest(self, tmp_path):
        ds = _dataset(tmp_path)
        with pytest.raises(SystemExit, match="differs from the one recorded"):
            DatasetGuard(ds, {"dataset_manifest_sha256": "wrong_hash"})

    def test_refuses_modified_gt(self, tmp_path):
        ds = _dataset(tmp_path)
        sha = sha256_file(ds / "manifest.json")
        guard = DatasetGuard(ds, {"dataset_manifest_sha256": sha})
        # Modify a GT file after creating the guard
        gt = ds / "gt" / "doc0.json"
        gt.write_text('{"tampered": true}', encoding="utf-8")
        with pytest.raises(SystemExit, match="modified ground truth"):
            guard.read("gt/doc0.json")

    def test_refuses_unlisted_file(self, tmp_path):
        ds = _dataset(tmp_path)
        sha = sha256_file(ds / "manifest.json")
        guard = DatasetGuard(ds, {"dataset_manifest_sha256": sha})
        with pytest.raises(SystemExit, match="not listed in the dataset manifest"):
            guard.read("gt/nonexistent.json")


# --------------------------------------------------------------------------- verify_input_documents

class TestVerifyInputDocuments:
    def test_not_recorded(self, tmp_path):
        ds = _dataset(tmp_path)
        run_dir = _run(tmp_path, ds, dataset_manifest_sha256=sha256_file(ds / "manifest.json"))
        result = verify_input_documents(run_dir, ds)
        assert result["verified"] is None
        assert "not recorded" in result["problems"][0]

    def test_verified(self, tmp_path):
        ds = _dataset(tmp_path)
        docs_path = "docs/png/doc0_p1.png"
        input_docs = {
            "manifest_sha256": sha256_file(ds / "manifest.json"),
            "files": {docs_path: sha256_file(ds / docs_path)},
        }
        run_dir = _run(tmp_path, ds,
                       dataset_manifest_sha256=sha256_file(ds / "manifest.json"),
                       input_documents=input_docs)
        result = verify_input_documents(run_dir, ds)
        assert result["verified"] is True
        assert result["n_files"] == 1
        assert not result["problems"]

    def test_manifest_sha_mismatch(self, tmp_path):
        ds = _dataset(tmp_path)
        input_docs = {
            "manifest_sha256": "wrong_sha256",
            "files": {"docs/png/doc0_p1.png": sha256_file(ds / "docs/png/doc0_p1.png")},
        }
        run_dir = _run(tmp_path, ds,
                       dataset_manifest_sha256=sha256_file(ds / "manifest.json"),
                       input_documents=input_docs)
        result = verify_input_documents(run_dir, ds)
        assert result["verified"] is False
        assert any("manifest_sha256" in p for p in result["problems"])

    def test_file_modified_on_disk(self, tmp_path):
        ds = _dataset(tmp_path)
        docs_path = "docs/png/doc0_p1.png"
        original_sha = sha256_file(ds / docs_path)
        input_docs = {
            "manifest_sha256": sha256_file(ds / "manifest.json"),
            "files": {docs_path: original_sha},
        }
        run_dir = _run(tmp_path, ds,
                       dataset_manifest_sha256=sha256_file(ds / "manifest.json"),
                       input_documents=input_docs)
        # Modify the file on disk after recording
        (ds / docs_path).write_bytes(b"tampered content")
        result = verify_input_documents(run_dir, ds)
        assert result["verified"] is False
        assert any("disk hash differs" in p for p in result["problems"])

    def test_runner_hash_differs_from_manifest(self, tmp_path):
        ds = _dataset(tmp_path)
        docs_path = "docs/png/doc0_p1.png"
        input_docs = {
            "manifest_sha256": sha256_file(ds / "manifest.json"),
            "files": {docs_path: "deadbeef" * 8},  # wrong hash
        }
        run_dir = _run(tmp_path, ds,
                       dataset_manifest_sha256=sha256_file(ds / "manifest.json"),
                       input_documents=input_docs)
        result = verify_input_documents(run_dir, ds)
        assert result["verified"] is False
        assert any("runner hash differs from dataset manifest" in p for p in result["problems"])

    def test_empty_files(self, tmp_path):
        ds = _dataset(tmp_path)
        input_docs = {
            "manifest_sha256": sha256_file(ds / "manifest.json"),
            "files": {},
        }
        run_dir = _run(tmp_path, ds,
                       dataset_manifest_sha256=sha256_file(ds / "manifest.json"),
                       input_documents=input_docs)
        result = verify_input_documents(run_dir, ds)
        assert result["verified"] is False
        assert any("empty" in p for p in result["problems"])

    def test_missing_manifest_hash_is_rejected(self, tmp_path):
        ds = _dataset(tmp_path)
        run_dir = _run(tmp_path, ds, input_documents={
            "files": {"docs/png/doc0_p1.png": sha256_file(ds / "docs/png/doc0_p1.png")},
        })
        result = verify_input_documents(run_dir, ds)
        assert result["verified"] is False
        assert any("manifest_sha256 is missing" in p for p in result["problems"])

    def test_unlisted_or_outside_document_paths_are_rejected(self, tmp_path):
        ds = _dataset(tmp_path)
        run_dir = _run(tmp_path, ds, input_documents={
            "manifest_sha256": sha256_file(ds / "manifest.json"),
            "files": {"docs/png/not-listed.png": "a" * 64, "../outside.png": "b" * 64,
                      "gt/doc0.json": sha256_file(ds / "gt/doc0.json")},
        })
        result = verify_input_documents(run_dir, ds)
        assert result["verified"] is False
        assert any("not listed" in p for p in result["problems"])
        assert any("traversal" in p for p in result["problems"])
        assert any("outside dataset docs" in p for p in result["problems"])

    @pytest.mark.parametrize("input_documents", [[], {"manifest_sha256": "a" * 64, "files": []}])
    def test_malformed_input_document_structure_is_rejected(self, tmp_path, input_documents):
        ds = _dataset(tmp_path)
        run_dir = _run(tmp_path, ds, input_documents=input_documents)
        result = verify_input_documents(run_dir, ds)
        assert result["verified"] is False
        assert any("malformed" in p for p in result["problems"])

    def test_file_missing_from_disk(self, tmp_path):
        ds = _dataset(tmp_path)
        input_docs = {
            "manifest_sha256": sha256_file(ds / "manifest.json"),
            "files": {"docs/png/deleted.png": "abc123" * 8},
        }
        run_dir = _run(tmp_path, ds,
                       dataset_manifest_sha256=sha256_file(ds / "manifest.json"),
                       input_documents=input_docs)
        result = verify_input_documents(run_dir, ds)
        assert result["verified"] is False
        assert any("not found on disk" in p for p in result["problems"])

    def test_no_run_json(self, tmp_path):
        ds = _dataset(tmp_path)
        run_dir = tmp_path / "empty_run"
        run_dir.mkdir()
        result = verify_input_documents(run_dir, ds)
        assert result["verified"] is None


class TestRunArtifacts:
    def test_declared_ocr_artifact_is_verified_and_hashed(self, tmp_path, monkeypatch):
        run_dir = tmp_path / "run"
        artifact_file = run_dir / "ocr" / "doc.ocr.json"
        artifact_file.parent.mkdir(parents=True)
        artifact_file.write_text('{"stored": true}', encoding="utf-8")
        monkeypatch.setattr("omai.scoring.provenance.load_artifact",
                            lambda path: {"digest": "artifact-digest", "doc_id": "doc", "rendition": "png"})
        meta = {"ocr_artifacts": {"doc__png": {"path": "ocr/doc.ocr.json", "digest": "artifact-digest"}}}
        assert _verified_run_artifacts(run_dir, meta) == {
            "ocr/doc.ocr.json": sha256_file(artifact_file),
        }

    @pytest.mark.parametrize("path", ["../outside.json", "C:/outside.json"])
    def test_declared_ocr_artifact_rejects_unsafe_path(self, tmp_path, path):
        meta = {"ocr_artifacts": {"doc": {"path": path, "digest": "artifact-digest"}}}
        with pytest.raises(SystemExit, match="unsafe"):
            _verified_run_artifacts(tmp_path / "run", meta)

    def test_declared_ocr_artifact_rejects_digest_mismatch(self, tmp_path, monkeypatch):
        run_dir = tmp_path / "run"
        artifact_file = run_dir / "ocr" / "doc.ocr.json"
        artifact_file.parent.mkdir(parents=True)
        artifact_file.write_text("{}", encoding="utf-8")
        monkeypatch.setattr("omai.scoring.provenance.load_artifact", lambda path: {"digest": "actual"})
        meta = {"ocr_artifacts": {"doc": {"path": "ocr/doc.ocr.json", "digest": "expected"}}}
        with pytest.raises(SystemExit, match="digest differs"):
            _verified_run_artifacts(run_dir, meta)


# --------------------------------------------------------------------------- verify_scores

class TestVerifyScores:
    def test_explicit_dataset_override_replaces_unavailable_stored_path(self, tmp_path):
        ds = _dataset(tmp_path)
        run_dir = _run(tmp_path, ds)
        _score_manifest(run_dir, ds, str(tmp_path / "dataset-no-longer-here"))
        assert verify_scores(run_dir, dataset=ds) is True

    def test_explicit_dataset_override_still_requires_recorded_manifest(self, tmp_path):
        ds = _dataset(tmp_path)
        run_dir = _run(tmp_path, ds)
        _score_manifest(run_dir, ds, str(tmp_path / "dataset-no-longer-here"))
        other = tmp_path / "other-dataset"
        other.mkdir()
        (other / "manifest.json").write_text('{"files": []}', encoding="utf-8")
        with pytest.raises(SystemExit, match="dataset manifest changed"):
            verify_scores(run_dir, dataset=other)

    def test_response_hashes_are_informational(self, tmp_path):
        ds = _dataset(tmp_path)
        run_dir = _run(tmp_path, ds)
        _score_manifest(run_dir, ds, ds.as_posix())
        manifest_file = run_dir / "scores" / "manifest.json"
        manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
        manifest["responses"] = {"informational.json": "not-a-verified-hash"}
        manifest_file.write_text(json.dumps(manifest), encoding="utf-8")
        assert verify_scores(run_dir) is True

    def test_deleted_manifest_on_06_always_fails(self, tmp_path):
        """A run scored with 0.6+ but whose manifest was deleted cannot be verified, even with allow_legacy."""
        run_dir = tmp_path / "run"
        (run_dir / "scores").mkdir(parents=True)
        agg = {"scorer_version": "0.6.0", "strict_end_to_end": {"overall": {}}}
        (run_dir / "scores" / "aggregate.json").write_text(json.dumps(agg), encoding="utf-8")
        # No manifest.json -> should fail even with allow_legacy
        with pytest.raises(SystemExit, match="missing.*deleted"):
            verify_scores(run_dir, allow_legacy=True)

    def test_legacy_run_raises_without_allow(self, tmp_path):
        """Pre-0.6 run without manifest raises by default."""
        run_dir = tmp_path / "run"
        (run_dir / "scores").mkdir(parents=True)
        agg = {"scorer_version": "0.4.0"}
        (run_dir / "scores" / "aggregate.json").write_text(json.dumps(agg), encoding="utf-8")
        with pytest.raises(SystemExit, match="pass --allow-legacy"):
            verify_scores(run_dir)

    def test_legacy_run_with_allow(self, tmp_path):
        """Pre-0.6 run without manifest returns None with allow_legacy."""
        run_dir = tmp_path / "run"
        (run_dir / "scores").mkdir(parents=True)
        agg = {"scorer_version": "0.4.0"}
        (run_dir / "scores" / "aggregate.json").write_text(json.dumps(agg), encoding="utf-8")
        assert verify_scores(run_dir, allow_legacy=True) is None

    def test_no_scores_dir_raises_without_allow(self, tmp_path):
        """Run without scores directory raises by default."""
        run_dir = tmp_path / "run"
        (run_dir / "scores").mkdir(parents=True)
        with pytest.raises(SystemExit, match="pass --allow-legacy"):
            verify_scores(run_dir)

    def test_no_scores_dir_with_allow(self, tmp_path):
        """Run without any scores files returns None with allow_legacy."""
        run_dir = tmp_path / "run"
        (run_dir / "scores").mkdir(parents=True)
        assert verify_scores(run_dir, allow_legacy=True) is None


# --------------------------------------------------------------------------- portable resolution

class TestPortableResolution:
    def test_repo_root_finds_git_or_pyproject(self):
        root = _repo_root()
        assert root is not None
        assert (root / ".git").exists() or (root / "pyproject.toml").exists()

    def test_version_gte(self):
        assert _version_gte("0.6.0", "0.6.0")
        assert _version_gte("0.7.0", "0.6.0")
        assert _version_gte("1.0.0", "0.6.0")
        assert not _version_gte("0.5.0", "0.6.0")
        assert not _version_gte("0.4.0", "0.6.0")
        assert _version_gte("0.6.1", "0.6.0")
        assert not _version_gte("bad", "0.6.0")

    def test_resolve_dataset_path_explicit(self, tmp_path):
        ds = tmp_path / "ds"
        ds.mkdir()
        result = resolve_dataset_path(tmp_path / "run", explicit=ds)
        assert result == ds.resolve()

    def test_resolve_dataset_path_from_run_json(self, tmp_path):
        ds = _dataset(tmp_path)
        run_dir = _run(tmp_path, ds, dataset_manifest_sha256="x")
        result = resolve_dataset_path(run_dir)
        assert result is not None

    def test_resolve_dataset_path_returns_none_if_no_info(self, tmp_path):
        run_dir = tmp_path / "run"
        run_dir.mkdir()
        (run_dir / "run.json").write_text("{}", encoding="utf-8")
        assert resolve_dataset_path(run_dir) is None

    def test_resolve_uses_repo_root_for_redacted_paths(self):
        from omai.scoring.provenance import _resolve
        root = _repo_root()
        if root is None:
            pytest.skip("no repo root found")
        resolved = _resolve("<repo>/datasets/labsynth/v0.2")
        assert resolved == root / "datasets" / "labsynth" / "v0.2"


# --------------------------------------------------------------------------- completeness (review 2026-11-30)
class TestCompleteness:
    def test_inputs_must_cover_every_planned_job(self, tmp_path):
        ds = _dataset(tmp_path)
        p2 = ds / "docs/png/doc1_p1.png"
        p2.write_bytes(b"second page")
        m = json.loads((ds / "manifest.json").read_text(encoding="utf-8"))
        m["files"].append({"path": "docs/png/doc1_p1.png", "sha256": sha256_file(p2)})
        (ds / "manifest.json").write_text(json.dumps(m), encoding="utf-8")
        input_docs = {"manifest_sha256": sha256_file(ds / "manifest.json"),
                      "files": {"docs/png/doc0_p1.png": sha256_file(ds / "docs/png/doc0_p1.png")}}
        run_dir = _run(tmp_path, ds, dataset_manifest_sha256=sha256_file(ds / "manifest.json"),
                       input_documents=input_docs)
        (run_dir / "jobs.json").write_text(json.dumps({"jobs": [{"doc_id": "doc0", "rendition": "png"},
                                                                {"doc_id": "doc1", "rendition": "png"}]}))
        result = verify_input_documents(run_dir, ds)
        assert result["verified"] is False
        assert any("not recorded" in p and "doc1" in p for p in result["problems"])

    def test_ocr_run_must_declare_an_artifact_for_every_ok_job_and_the_blank(self, tmp_path, monkeypatch):
        run_dir = tmp_path / "run"
        (run_dir / "predictions").mkdir(parents=True)
        for d in ("doc0", "doc1"):
            (run_dir / "predictions" / f"{d}__png.json").write_text(
                json.dumps({"doc_id": d, "rendition": "png", "status": "ok"}), encoding="utf-8")
        art = run_dir / "ocr" / "doc0__png.ocr.json"
        art.parent.mkdir()
        art.write_text("{}", encoding="utf-8")
        monkeypatch.setattr("omai.scoring.provenance.load_artifact",
                            lambda path: {"digest": "d", "doc_id": "doc0", "rendition": "png"})
        meta = {"pipeline": "C-ocr-rules", "measurements": {"blank_control": {"status": "ok"}},
                "ocr_artifacts": {"doc0__png": {"path": "ocr/doc0__png.ocr.json", "digest": "d"}}}
        with pytest.raises(SystemExit, match="not declared.*__blank__.*doc1__png|not declared.*doc1__png"):
            _verified_run_artifacts(run_dir, meta)
        with pytest.raises(SystemExit, match="declares no OCR artefacts"):
            _verified_run_artifacts(run_dir, {"pipeline": "B-OCR"})


def test_ocr_label_must_match_the_artefact_it_points_to(tmp_path, monkeypatch):
    run_dir = tmp_path / "run"
    art = run_dir / "ocr" / "x.ocr.json"
    art.parent.mkdir(parents=True)
    art.write_text("{}", encoding="utf-8")
    monkeypatch.setattr("omai.scoring.provenance.load_artifact",
                        lambda path: {"digest": "d", "doc_id": "doc0", "rendition": "png"})
    meta = {"ocr_artifacts": {"doc1__png": {"path": "ocr/x.ocr.json", "digest": "d"}}}
    with pytest.raises(SystemExit, match="is the artefact of doc0__png"):
        _verified_run_artifacts(run_dir, meta)
    meta = {"ocr_artifacts": {"doc0__png": {"path": "ocr/x.ocr.json", "digest": "d"},
                              "doc0__png2": {"path": "ocr/x.ocr.json", "digest": "d"}}}
    with pytest.raises(SystemExit):
        _verified_run_artifacts(run_dir, meta)
