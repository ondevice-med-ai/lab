"""Small, reproducible OCR artifact boundary shared by OCR-based pipelines.

The module deliberately has no OCR-engine import at import time.  Engines are
optional pipeline dependencies; this layer records their raw geometric output
and makes only deterministic, coordinate-based layout text from it.
"""

from __future__ import annotations

import hashlib
import importlib
import importlib.metadata
import json
import math
import numbers
import os
import platform
import tempfile
import time
from collections.abc import Callable
from pathlib import Path, PurePosixPath, PureWindowsPath

SCHEMA_VERSION = "ocr-artifact-0.1"
_ENGINE_PACKAGES: dict[int, object] = {}


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_bytes(value: dict) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _is_sha256(value: object) -> bool:
    return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def _is_safe_relative(value: object) -> bool:
    if not isinstance(value, str) or not value:
        return False
    posix, windows = PurePosixPath(value.replace("\\", "/")), PureWindowsPath(value)
    return not posix.is_absolute() and not windows.is_absolute() and not windows.drive \
        and ".." not in posix.parts


def artifact_digest(artifact: dict) -> str:
    """SHA-256 of the artifact excluding its self-referential ``digest`` field."""
    if not isinstance(artifact, dict):
        raise ValueError("OCR artifact must be an object")
    return hashlib.sha256(_canonical_bytes({k: v for k, v in artifact.items() if k != "digest"})).hexdigest()


def _relative_source_path(path: Path) -> str:
    """A cwd-independent source label rooted at the dataset's ``docs`` directory."""
    parts = path.parts
    for index, part in enumerate(parts):
        if part.casefold() == "docs":
            return Path(*parts[index:]).as_posix()
    return path.name


def _plain(value: object) -> object:
    """Convert optional array-library values to Python containers/scalars."""
    tolist = getattr(value, "tolist", None)
    return tolist() if callable(tolist) else value


def _number(value: object, field: str) -> float:
    value = _plain(value)
    if isinstance(value, bool) or not isinstance(value, numbers.Real) or not math.isfinite(value):
        raise ValueError(f"{field} must be a finite number")
    return float(value)


def _polygon(item: object, width: int, height: int) -> list[list[float]]:
    item = _plain(item)
    if isinstance(item, (str, bytes)):
        raise ValueError("OCR polygon must contain at least three points")
    try:
        raw_points = list(item)  # RapidOCR returns NumPy arrays here.
    except TypeError as exc:
        raise ValueError("OCR polygon must contain at least three points") from exc
    if len(raw_points) < 3:
        raise ValueError("OCR polygon must contain at least three points")
    points = []
    for point in raw_points:
        point = _plain(point)
        if isinstance(point, (str, bytes)):
            raise ValueError("OCR polygon point must be an [x, y] pair")
        try:
            x_raw, y_raw = point
        except (TypeError, ValueError) as exc:
            raise ValueError("OCR polygon point must be an [x, y] pair") from exc
        x, y = _number(x_raw, "polygon x"), _number(y_raw, "polygon y")
        # Detection boxes are expanded around the text and may cross the border slightly: clamp up to 2% of
        # the page size (geometry only, the text is unchanged); anything further out is a malformed result.
        if not -0.02 * width <= x <= 1.02 * width or not -0.02 * height <= y <= 1.02 * height:
            raise ValueError("OCR polygon lies outside the source image")
        x, y = min(max(x, 0.0), float(width)), min(max(y, 0.0), float(height))
        points.append([round(x / width, 8), round(y / height, 8)])
    return points


def _token(raw: object, width: int, height: int) -> dict:
    if isinstance(raw, dict):
        polygon, text, confidence = raw.get("polygon") or raw.get("box"), raw.get("text"), raw.get("confidence")
    elif isinstance(raw, (list, tuple)) and len(raw) >= 3:
        polygon, text, confidence = raw[0], raw[1], raw[2]
    else:
        raise ValueError("OCR result item is malformed")
    if not isinstance(text, str) or not text:
        raise ValueError("OCR token text must be a non-empty string")
    confidence = _number(confidence, "OCR confidence")
    if not 0 <= confidence <= 1:
        raise ValueError("OCR confidence must be in [0, 1]")
    points = _polygon(polygon, width, height)
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    return {"text": text, "confidence": round(confidence, 8), "polygon": points,
            "bbox": [min(xs), min(ys), max(xs), max(ys)]}


def _result_rows(result: object) -> list[object]:
    """Accept the current RapidOCROutput API and legacy list return forms."""
    if result is None:
        return []
    if all(hasattr(result, field) for field in ("boxes", "txts", "scores")):
        values = (result.boxes, result.txts, result.scores)
        # RapidOCR 3.10 represents a valid empty detection as three None fields.
        if all(value is None for value in values):
            return []
        if any(value is None for value in values):
            raise ValueError("RapidOCROutput has mismatched boxes, txts, or scores")
        try:
            return [[box, text, score] for box, text, score in zip(
                *values, strict=True)]
        except (TypeError, ValueError) as exc:
            raise ValueError("RapidOCROutput has mismatched boxes, txts, or scores") from exc
    if isinstance(result, tuple) and result:
        result = result[0]
    if not isinstance(result, list):
        raise ValueError("OCR engine returned an unsupported result structure")
    return result


def _default_engine() -> tuple[Callable[[str], object], object]:
    """Create RapidOCR only when OCR execution is explicitly requested."""
    try:
        # RapidOCR 3.10 exposes RapidOCR from ``rapidocr`` and returns
        # RapidOCROutput(boxes, txts, scores).  Keep the legacy module only as
        # an optional compatibility fallback for older local installations.
        module = importlib.import_module("rapidocr")
    except ModuleNotFoundError as exc:
        try:
            module = importlib.import_module("rapidocr_onnxruntime")
        except ModuleNotFoundError:
            raise RuntimeError("RapidOCR is not installed; install the OCR pipeline dependency") from exc
    engine_type = getattr(module, "RapidOCR", None)
    if engine_type is None:
        raise RuntimeError(f"{module.__name__} does not expose RapidOCR")
    return engine_type(), module


def create_engine() -> Callable[[str], object]:
    """Lazily initialise RapidOCR once for a caller that will process several documents."""
    engine, package = _default_engine()
    _ENGINE_PACKAGES[id(engine)] = package
    return engine


def _package_for_engine(engine: object) -> object | None:
    """Recover package metadata for an engine returned by ``create_engine`` or injected by a caller."""
    if package := _ENGINE_PACKAGES.get(id(engine)):
        return package
    module_name = type(engine).__module__.split(".", 1)[0]
    try:
        return importlib.import_module(module_name)
    except ModuleNotFoundError:
        return None


def _onnx_models(engine: object, package: object | None) -> list[dict]:
    """Hash ONNX files exposed by the engine or bundled with its imported package."""
    candidates: set[Path] = set()
    package_root: Path | None = None
    module_file = getattr(package, "__file__", None)
    if isinstance(module_file, str):
        package_root = Path(module_file).resolve().parent
        candidates.update(package_root.rglob("*.onnx"))

    def visit(value: object, depth: int = 0) -> None:
        if depth > 3:
            return
        if isinstance(value, (str, Path)):
            path = Path(value)
            if path.suffix.casefold() == ".onnx" and path.is_file():
                candidates.add(path.resolve())
        elif isinstance(value, dict):
            for child in value.values():
                visit(child, depth + 1)
        elif isinstance(value, (list, tuple, set)):
            for child in value:
                visit(child, depth + 1)
        elif hasattr(value, "__dict__"):
            for child in vars(value).values():
                visit(child, depth + 1)

    visit(engine)
    models = []
    for path in sorted(candidates):
        try:
            label = path.relative_to(package_root).as_posix() if package_root else path.name
        except ValueError:
            label = path.name
        models.append({"path": label, "sha256": _sha256_file(path)})
    return models


def _engine_metadata(engine: object, package: object | None) -> dict:
    package_name = getattr(package, "__name__", None)
    version = None
    for distribution in ("rapidocr", package_name.replace("_", "-") if package_name else None):
        if distribution is None:
            continue
        try:
            version = importlib.metadata.version(distribution)
            break
        except importlib.metadata.PackageNotFoundError:
            pass
    try:
        onnxruntime_version = importlib.metadata.version("onnxruntime")
    except importlib.metadata.PackageNotFoundError:
        onnxruntime_version = None
    return {"name": f"{type(engine).__module__}.{type(engine).__qualname__}", "package": package_name,
            "package_version": version, "runtime": {"python": platform.python_version(),
            "platform": platform.platform(), "onnxruntime": onnxruntime_version},
            "models": _onnx_models(engine, package)}


def build_artifact(doc_id: str, rendition: str, page_paths: list[Path | str],
                   engine_factory: Callable[[], object] | None = None) -> dict:
    """OCR pages into a JSON-serialisable artifact.

    ``engine_factory`` makes engine selection injectable for tests and future
    pipelines. Without it, RapidOCR is imported lazily inside this function.
    """
    if not isinstance(doc_id, str) or not doc_id or not isinstance(rendition, str) or not rendition:
        raise ValueError("doc_id and rendition must be non-empty strings")
    if not isinstance(page_paths, list) or not page_paths:
        raise ValueError("page_paths must be a non-empty list")
    engine = create_engine() if engine_factory is None else engine_factory()
    package = _package_for_engine(engine)
    if not callable(engine):
        raise ValueError("OCR engine must be callable")

    from PIL import Image

    pages, timings = [], []
    started = time.perf_counter()
    for number, raw_path in enumerate(page_paths, start=1):
        path = Path(raw_path)
        if not path.is_file():
            raise ValueError(f"OCR source page does not exist: {path}")
        with Image.open(path) as image:
            width, height = image.size
        if width <= 0 or height <= 0:
            raise ValueError(f"OCR source page has invalid dimensions: {path}")
        page_started = time.perf_counter()
        tokens = [_token(row, width, height) for row in _result_rows(engine(str(path)))]
        elapsed = time.perf_counter() - page_started
        pages.append({"number": number, "source_path": _relative_source_path(path), "sha256": _sha256_file(path),
                      "width": width, "height": height, "tokens": tokens})
        timings.append({"number": number, "seconds": elapsed})
    artifact = {"schema_version": SCHEMA_VERSION, "doc_id": doc_id, "rendition": rendition, "pages": pages,
                "timing": {"total_seconds": time.perf_counter() - started, "pages": timings},
                "engine": _engine_metadata(engine, package)}
    artifact["digest"] = artifact_digest(artifact)
    validate_artifact(artifact)
    return artifact


def _require_keys(value: dict, keys: set[str], label: str) -> None:
    if set(value) != keys:
        raise ValueError(f"{label} has unexpected or missing fields")


def validate_artifact(artifact: object) -> None:
    """Fail closed if an artifact is malformed, non-canonical, or has been modified."""
    if not isinstance(artifact, dict):
        raise ValueError("OCR artifact must be an object")
    _require_keys(artifact, {"schema_version", "doc_id", "rendition", "pages", "timing", "engine", "digest"},
                  "OCR artifact")
    if artifact["schema_version"] != SCHEMA_VERSION:
        raise ValueError("unsupported OCR artifact schema")
    if not isinstance(artifact["doc_id"], str) or not artifact["doc_id"] \
            or not isinstance(artifact["rendition"], str) or not artifact["rendition"]:
        raise ValueError("OCR artifact doc_id and rendition must be non-empty strings")
    if not isinstance(artifact["pages"], list) or not artifact["pages"]:
        raise ValueError("OCR artifact pages must be a non-empty list")
    for number, page in enumerate(artifact["pages"], start=1):
        if not isinstance(page, dict):
            raise ValueError("OCR artifact page must be an object")
        _require_keys(page, {"number", "source_path", "sha256", "width", "height", "tokens"}, "OCR page")
        if page["number"] != number or not _is_safe_relative(page["source_path"]) \
                or not _is_sha256(page["sha256"]):
            raise ValueError("OCR artifact page provenance is malformed")
        if not isinstance(page["width"], int) or not isinstance(page["height"], int) \
                or page["width"] <= 0 or page["height"] <= 0 or not isinstance(page["tokens"], list):
            raise ValueError("OCR artifact page dimensions or tokens are malformed")
        for token in page["tokens"]:
            if not isinstance(token, dict):
                raise ValueError("OCR token must be an object")
            _require_keys(token, {"text", "confidence", "polygon", "bbox"}, "OCR token")
            if not isinstance(token["text"], str) or not token["text"]:
                raise ValueError("OCR token text is malformed")
            confidence = _number(token["confidence"], "OCR confidence")
            if not 0 <= confidence <= 1:
                raise ValueError("OCR confidence must be in [0, 1]")
            polygon = token["polygon"]
            if not isinstance(polygon, list) or len(polygon) < 3:
                raise ValueError("OCR token polygon is malformed")
            for point in polygon:
                if not isinstance(point, list) or len(point) != 2 \
                        or any(not 0 <= _number(v, "polygon") <= 1 for v in point):
                    raise ValueError("OCR token polygon is not normalised")
            bbox = token["bbox"]
            if not isinstance(bbox, list) or len(bbox) != 4 \
                    or any(not 0 <= _number(v, "bbox") <= 1 for v in bbox):
                raise ValueError("OCR token bbox is not normalised")
            if bbox[0] > bbox[2] or bbox[1] > bbox[3]:
                raise ValueError("OCR token bbox is inverted")
    timing, engine = artifact["timing"], artifact["engine"]
    if not isinstance(timing, dict) or not isinstance(engine, dict):
        raise ValueError("OCR artifact timing or engine is malformed")
    _require_keys(timing, {"total_seconds", "pages"}, "OCR timing")
    if _number(timing["total_seconds"], "total_seconds") < 0 or not isinstance(timing["pages"], list):
        raise ValueError("OCR timing is malformed")
    if len(timing["pages"]) != len(artifact["pages"]):
        raise ValueError("OCR timing does not cover every page")
    for number, page_timing in enumerate(timing["pages"], start=1):
        if not isinstance(page_timing, dict):
            raise ValueError("OCR page timing is malformed")
        _require_keys(page_timing, {"number", "seconds"}, "OCR page timing")
        if page_timing["number"] != number or _number(page_timing["seconds"], "page seconds") < 0:
            raise ValueError("OCR page timing is malformed")
    _require_keys(engine, {"name", "package", "package_version", "runtime", "models"}, "OCR engine")
    if not isinstance(engine["name"], str) or not isinstance(engine["package"], (str, type(None))) \
            or not isinstance(engine["package_version"], (str, type(None))) or not isinstance(engine["runtime"], dict) \
            or not isinstance(engine["models"], list):
        raise ValueError("OCR engine metadata is malformed")
    _require_keys(engine["runtime"], {"python", "platform", "onnxruntime"}, "OCR runtime")
    if not isinstance(engine["runtime"]["onnxruntime"], (str, type(None))) \
            or not all(isinstance(engine["runtime"][key], str) and engine["runtime"][key]
                       for key in ("python", "platform")):
        raise ValueError("OCR runtime metadata is malformed")
    for model in engine["models"]:
        if not isinstance(model, dict):
            raise ValueError("OCR model metadata is malformed")
        _require_keys(model, {"path", "sha256"}, "OCR model")
        if not _is_safe_relative(model.get("path")) or not _is_sha256(model.get("sha256")):
            raise ValueError("OCR model metadata is malformed")
    if not _is_sha256(artifact["digest"]) or artifact["digest"] != artifact_digest(artifact):
        raise ValueError("OCR artifact digest does not match contents")


LINES_VERSION = "ocr-lines-0.2"   # 0.2: skew-corrected grouping (0.1 merged adjacent rows on rotated scans)


def _token_frame(token: dict, width: int, height: int) -> tuple[float, float, float, float]:
    """Pixel-space centre, text-line height and top-edge angle (degrees) of one OCR polygon."""
    pts = [(x * width, y * height) for x, y in token["polygon"]]
    cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    if len(pts) == 4:
        (x0, y0), (x1, y1), _, (x3, y3) = pts
        return cx, cy, math.hypot(x3 - x0, y3 - y0), math.degrees(math.atan2(y1 - y0, x1 - x0))
    ys = [p[1] for p in pts]
    return cx, cy, max(ys) - min(ys), 0.0


def page_skew_deg(page: dict) -> float:
    """Median top-edge angle of wide text boxes (robust page-skew estimate; 0 when undeterminable)."""
    angles = []
    for token in page["tokens"]:
        x0, x1 = token["polygon"][0][0] * page["width"], token["polygon"][1][0] * page["width"]
        _, _, h, angle = _token_frame(token, page["width"], page["height"])
        if len(token["polygon"]) == 4 and h > 0 and (x1 - x0) > 3 * h:
            angles.append(angle)
    angles.sort()
    if not angles:
        return 0.0
    mid = len(angles) // 2
    return angles[mid] if len(angles) % 2 else (angles[mid - 1] + angles[mid]) / 2


def text_lines(page: dict) -> list[list[dict]]:
    """Group OCR tokens into text lines in skew-corrected page coordinates.

    Token centres are rotated by the estimated page skew; a token joins the current line when its corrected
    vertical centre is within half the median line height of the line's mean. Each item is
    ``{"token", "x0", "x1", "xc"}`` with corrected, width-normalised horizontal positions; lines are ordered
    top-down and items left-to-right. Shared by B-OCR (layout text) and C (rules) so both read the same lines.
    """
    width, height = page["width"], page["height"]
    theta = math.radians(page_skew_deg(page))
    cos, sin = math.cos(theta), math.sin(theta)
    items = []
    for token in page["tokens"]:
        cx, cy, h, _ = _token_frame(token, width, height)
        xc, yc = cx * cos + cy * sin, -cx * sin + cy * cos
        half_w = (token["bbox"][2] - token["bbox"][0]) * width / 2
        items.append((yc, xc, h, {"token": token, "x0": (xc - half_w) / width, "x1": (xc + half_w) / width,
                                  "xc": xc / width}))
    if not items:
        return []
    heights = sorted(i[2] for i in items)
    tolerance = 0.5 * heights[len(heights) // 2]
    items.sort(key=lambda i: (i[0], i[1], i[3]["token"]["text"]))
    lines: list[list[tuple[float, dict]]] = []
    means: list[float] = []
    for yc, xc, _, item in items:
        if lines and abs(yc - means[-1]) <= tolerance:
            lines[-1].append((xc, item))
            means[-1] += (yc - means[-1]) / len(lines[-1])
        else:
            lines.append([(xc, item)])
            means.append(yc)
    return [[item for _, item in sorted(line, key=lambda z: (z[0], z[1]["token"]["text"]))] for line in lines]


def layout_text(artifact: dict) -> str:
    """Render deterministic page/row/column text from normalised OCR geometry (see ``text_lines``)."""
    validate_artifact(artifact)
    output = []
    for page in artifact["pages"]:
        output.append(f"--- page {page['number']} ---")
        for line in text_lines(page):
            cursor, parts = 0, []
            for item in line:
                text = item["token"]["text"]
                column = max(cursor + (1 if cursor else 0), round(max(0.0, item["x0"]) * 120))
                parts.append(" " * max(0, column - cursor) + text)
                cursor = column + len(text)
            output.append("".join(parts).rstrip())
    return "\n".join(output)


def save_artifact(path: Path | str, artifact: dict) -> None:
    """Atomically persist a validated artifact at ``path``."""
    validate_artifact(artifact)
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{target.name}.", suffix=".tmp", dir=target.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(_canonical_bytes(artifact) + b"\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, target)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise


def load_artifact(path: Path | str) -> dict:
    """Load and fail closed on a malformed or tampered artifact."""
    try:
        artifact = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot load OCR artifact: {path}") from exc
    validate_artifact(artifact)
    return artifact


__all__ = ["LINES_VERSION", "SCHEMA_VERSION", "artifact_digest", "build_artifact", "create_engine", "layout_text",
           "load_artifact", "page_skew_deg", "save_artifact", "text_lines", "validate_artifact"]
