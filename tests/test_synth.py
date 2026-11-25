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
