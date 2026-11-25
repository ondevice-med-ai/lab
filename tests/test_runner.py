"""Runner helpers and safeguards that do not need a GPU."""

from __future__ import annotations

from pathlib import Path

import pytest

from omai.runner import _merge, _pages, _parse, _pdf_text, run

DATASET = Path("datasets/labsynth/v0.2")
RUN_CFG = Path("experiments/EXP-001/configs/runs/A-gemma4-e2b.json")


def test_parse_never_repairs():
    assert _parse('{"a": 1}') == ({"a": 1}, None)
    assert _parse('```json\n{"a": 1}\n```') == (None, "invalid_json")
    assert _parse(None) == (None, "no_output")


def test_merge_pages_in_order_and_failure_propagates():
    p1 = {"document": {"lab_name": "X", "collection_date": None}, "results": [{"analyte": "A"}],
          "notes": ["n1"], "inconsistencies": []}
    p2 = {"document": {"lab_name": None, "collection_date": "2026-01-01"}, "results": [{"analyte": "B"}],
          "notes": [], "inconsistencies": [{"analyte": "B", "description": "?"}]}
    m = _merge([p1, p2])
    assert [r["analyte"] for r in m["results"]] == ["A", "B"]
    assert m["document"] == {"lab_name": "X", "collection_date": "2026-01-01"}
    assert len(m["inconsistencies"]) == 1
    assert _merge([p1, None]) is None


def test_pages_sorted_numerically_and_pdf_text_layer():
    two_page = next(d for d in __import__("json").loads((DATASET / "manifest.json").read_text())["documents"]
                    if d["n_pages"] == 2 and d["split"] == "dev")
    pages = _pages(DATASET, two_page["doc_id"], "png")
    assert [p.stem.rsplit("_p", 1)[1] for p in pages] == ["1", "2"]
    text = _pdf_text(DATASET / "docs" / "pdf" / f"{two_page['doc_id']}.pdf")
    assert "--- page 1 ---" in text and "--- page 2 ---" in text


def test_holdout_requires_explicit_flag(tmp_path):
    with pytest.raises(SystemExit, match="allow-holdout"):
        run(RUN_CFG, DATASET, "holdout", tmp_path, None, None, allow_holdout=False, limit=None)


def test_holdout_requires_freeze_tag_and_clean_tree(tmp_path, monkeypatch):
    import omai.runner as r
    monkeypatch.setattr(r, "_git", lambda *a: " M file" if a[0] == "status" else "")
    with pytest.raises(SystemExit, match="freeze"):
        run(RUN_CFG, DATASET, "holdout", tmp_path, None, None, allow_holdout=True, limit=None)


def test_layout_text_keeps_columns_and_empty_cells():
    """Flag column empty vs filled must stay distinguishable (plain text merged 'L' into the unit)."""
    text = _pdf_text(DATASET / "docs" / "pdf" / "C004-L1.pdf", "layout")
    lines = {ln.strip().split("  ")[0]: ln for ln in text.splitlines() if "Mean Cell" in ln}
    mcv, mch = lines["Mean Cell Volume"], lines["Mean Cell Haemoglobin"]
    assert "76.5" in mcv and " L " in mcv and "fL" in mcv
    assert mcv.index("fL") == mch.index("pg")          # units aligned in the same column
    assert _pdf_text(DATASET / "docs" / "pdf" / "C004-L1.pdf", "plain") != text
