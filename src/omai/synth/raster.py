"""Rasterisation of native PDFs and simulated scanning.

The "png" rendition is a clean raster of the native PDF (what a screenshot or a
perfect digital export would look like). The "scan" rendition degrades that raster
with mild, seeded office-scanner artefacts. Parameters are drawn per document from
``numpy.random.default_rng(seed)`` and recorded next to the output.
"""

from __future__ import annotations

import io

import numpy as np
import pypdfium2 as pdfium
from PIL import Image, ImageEnhance, ImageFilter


def rasterize_pdf(pdf_path, dpi: int) -> list[Image.Image]:
    pdf = pdfium.PdfDocument(str(pdf_path))
    try:
        pages = []
        for i in range(len(pdf)):
            bitmap = pdf[i].render(scale=dpi / 72, fill_color=(255, 255, 255, 255))
            pages.append(bitmap.to_pil().convert("RGB"))
        return pages
    finally:
        pdf.close()


def degrade_scan(img: Image.Image, rng: np.random.Generator,
                 params: dict) -> tuple[Image.Image, dict, bytes]:
    """Return (decoded image, parameters used, JPEG bytes). The JPEG bytes ARE the scan:
    storing them avoids re-encoding a noisy image as a (much larger) PNG."""
    def u(key: str) -> float:
        lo, hi = params[key]
        return float(rng.uniform(lo, hi))

    used = {
        "rotation_deg": round(u("rotation_deg"), 3),
        "blur_radius": round(u("blur_radius"), 3),
        "noise_sigma": round(u("noise_sigma"), 3),
        "contrast": round(u("contrast"), 3),
        "brightness": round(u("brightness"), 3),
        "jpeg_quality": int(rng.integers(params["jpeg_quality"][0], params["jpeg_quality"][1] + 1)),
    }
    g = img.convert("L")
    g = g.rotate(used["rotation_deg"], resample=Image.Resampling.BICUBIC, expand=False, fillcolor=255)
    g = g.filter(ImageFilter.GaussianBlur(used["blur_radius"]))
    g = ImageEnhance.Contrast(g).enhance(used["contrast"])
    arr = np.asarray(g, dtype=np.float32) + used["brightness"]
    arr = arr + rng.normal(0.0, used["noise_sigma"], size=arr.shape).astype(np.float32)
    g = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="L")
    buf = io.BytesIO()
    g.save(buf, format="JPEG", quality=used["jpeg_quality"])
    buf.seek(0)
    out = Image.open(buf)
    out.load()
    return out.convert("L"), used, buf.getvalue()
