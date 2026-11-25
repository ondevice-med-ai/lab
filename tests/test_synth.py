from __future__ import annotations

import hashlib
import json

import numpy as np
import pytest

from omai.synth.content import format_ground_truth, generate_content
from omai.synth.qa import check_pdf_against_annotation
from omai.synth.raster import degrade_scan, rasterize_pdf
from omai.synth.render import render_pdf

SCAN = {"rotation_deg": [-1.5, 1.5], "blur_radius": [0.4, 1.0], "noise_sigma": [4.0, 10.0],
        "contrast": [0.85, 1.0], "brightness": [-12, 6], "jpeg_quality": [55, 75]}


def test_ground_truth_is_deterministic():
    a = format_ground_truth(generate_content("C005", 5, 123), "L2", "dev", "t")
    b = format_ground_truth(generate_content("C005", 5, 123), "L2", "dev", "t")
    assert json.dumps(a) == json.dumps(b)


def test_flags_consistent_with_printed_values():
    for idx in range(1, 30):
        c = generate_content(f"C{idx:03d}", idx, 99 + idx)
        for r in c.rows:
            if r.kind != "numeric" or r.comparator:
                continue
            v = float(r.value_num)
            if r.ref_high is not None and v > float(r.ref_high):
                assert r.flag_code in ("H", "HH")
            elif r.ref_low is not None and v < float(r.ref_low):
                assert r.flag_code in ("L", "LL")
            else:
                assert r.flag_code is None


def test_printed_strings_are_cp1252():
    for idx in range(1, 13):
        c = generate_content(f"C{idx:03d}", idx, idx)
        for lid in ("L1", "L2", "L3", "L4"):
            json.dumps(format_ground_truth(c, lid, "dev", "t"), ensure_ascii=False).encode("cp1252")


@pytest.mark.parametrize("layout", ["L1", "L2", "L3", "L4"])
def test_render_and_qa_each_layout(tmp_path, layout):
    gt = format_ground_truth(generate_content("C009", 9, 4242), layout, "dev", "t")
    pdf = tmp_path / "d.pdf"
    ann = render_pdf(gt, pdf)
    qa = check_pdf_against_annotation(pdf, ann, gt)
    assert qa["ok"], qa
    # byte-reproducible
    pdf2 = tmp_path / "d2.pdf"
    render_pdf(gt, pdf2)
    assert pdf.read_bytes() == pdf2.read_bytes()


def test_layouts_differ(tmp_path):
    c = generate_content("C002", 2, 77)
    hashes = set()
    for lid in ("L1", "L2", "L3", "L4"):
        p = tmp_path / f"{lid}.pdf"
        render_pdf(format_ground_truth(c, lid, "dev", "t"), p)
        hashes.add(hashlib.sha256(p.read_bytes()).hexdigest())
    assert len(hashes) == 4


def test_multipage_pagination(tmp_path):
    gts = [format_ground_truth(generate_content(f"C{i:03d}", i, 500 + i), "L1", "dev", "t")
           for i in (1, 2, 3)]
    gt = gts[0]
    rows = [r for g in gts for r in g["results"]]
    for n, r in enumerate(rows, start=1):
        r["row_id"] = f"r{n:02d}"
    gt["results"] = rows
    pdf = tmp_path / "long.pdf"
    ann = render_pdf(gt, pdf)
    assert ann["n_pages"] >= 2
    qa = check_pdf_against_annotation(pdf, ann, gt)
    assert qa["ok"], qa
    assert {f["page"] for f in ann["fields"]} == set(range(1, ann["n_pages"] + 1))


def test_scan_deterministic(tmp_path):
    gt = format_ground_truth(generate_content("C001", 1, 1), "L1", "dev", "t")
    pdf = tmp_path / "d.pdf"
    render_pdf(gt, pdf)
    img = rasterize_pdf(pdf, 100)[0]
    a = degrade_scan(img, np.random.default_rng(5), SCAN)
    b = degrade_scan(img, np.random.default_rng(5), SCAN)
    assert a[1] == b[1] and a[2] == b[2]


# --------------------------------------------------------------------------- v0.2: formulas, coherence, anomalies
def test_formulas_reference_values():
    from omai.synth import formulas as fx
    # CKD-EPI 2021 (Inker 2021): female 50 y, Scr 0.8 mg/dL -> ~90; male 60 y, Scr 1.0 -> ~86
    assert fx.ckd_epi_2021(0.8, 50, "F") == pytest.approx(89.7, abs=0.5)
    assert fx.ckd_epi_2021(1.0, 60, "M") == pytest.approx(86.2, abs=0.5)
    assert fx.friedewald(200, 50, 150, "conventional") == pytest.approx(120)
    assert fx.ngsp_to_ifcc(6.5) == pytest.approx(47.5, abs=0.1)        # 6.5 % = 48 mmol/mol
    assert fx.adag_eag(7.0, "conventional") == pytest.approx(154.2, abs=0.1)
    p = fx.percentages_summing_to_100({"a": 33.333, "b": 33.333, "c": 33.334}, 1)
    assert sum(float(v) for v in p.values()) == pytest.approx(100.0)


def test_coherent_contents_satisfy_all_rules():
    from omai.synth.coherence import check
    for idx in range(1, 80):
        c = generate_content(f"C{idx:03d}", idx, 3000 + idx)
        assert check(c) == [], (c.content_id, check(c))


def test_anomalies_are_labelled_detectable_and_confined():
    from omai.synth.coherence import check
    for idx in range(1, 40):
        c = generate_content(f"X{idx:03d}", idx, 4000 + idx, "anomalous")
        assert len(c.anomalies) == 5
        v = check(c)
        involved = {k for a in c.anomalies for k in (a.row_key, *a.related_keys)}
        assert all(set(keys) & involved for _, keys, _ in v)
        assert all(any(a.row_key in keys for _, keys, _ in v) for a in c.anomalies)
        gt = format_ground_truth(c, "L2", "dev", "t")
        assert all(a["fields"] for a in gt["anomalies"])
        for a in gt["anomalies"]:                     # GT holds the PRINTED (implausible) string
            row = next(r for r in gt["results"] if r["row_id"] == a["row_id"])
            for f, val in a["fields"].items():
                assert row[f] == val["printed"] != val["counterfactual"]


def test_build_refuses_other_generator_version(tmp_path):
    import json as _json

    from omai.synth.build import build_dataset
    cfg = tmp_path / "config.json"
    cfg.write_text(_json.dumps({"dataset": "labsynth", "version": "0.1.0"}), encoding="utf-8")
    with pytest.raises(SystemExit):
        build_dataset(cfg)
