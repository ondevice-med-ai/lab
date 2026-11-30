"""Deterministic normalisation rules used by the scorer.

Rules are applied IDENTICALLY to ground truth and predictions and are declared
before any system is evaluated (see docs/decisions/ADR-0005-scoring.md). They
never "repair" a prediction: they only define when two printed strings are
equivalent at the *normalised* level. The *strict* level compares strings after
whitespace collapsing only. Both levels are always reported.
"""

from __future__ import annotations

import datetime as dt
import re
import unicodedata
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

_DASHES = dict.fromkeys(map(ord, "‐‑‒–—―−"), "-")
_WS = re.compile(r"\s+")


def ws(s: str | None) -> str | None:
    """Strict level: trim and collapse internal whitespace. Nothing else."""
    if s is None:
        return None
    s = _WS.sub(" ", s).strip()
    return s or None


def text_key(s: str | None) -> str | None:
    """Unicode NFKC, casefold, unified dashes/quotes, collapsed spaces, no trailing punctuation."""
    s = ws(s)
    if s is None:
        return None
    s = unicodedata.normalize("NFKC", s).translate(_DASHES)
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.casefold().strip().rstrip(".:;,").strip()
    return s or None


def name_key(s: str | None) -> str | None:
    """Analyte/panel names: text_key, then keep only letters, digits and '%'."""
    t = text_key(s)
    if t is None:
        return None
    t = re.sub(r"[^0-9a-z%]+", "", t.replace("μ", "u"))
    return t or None


# --------------------------------------------------------------------------- values
_NUM = r"[+-]?(?:\d{1,3}(?:,\d{3})+|\d+)?(?:\.\d+)?"
_VALUE_RE = re.compile(rf"^(?P<cmp><=|>=|<|>|≤|≥)?\s*(?P<num>{_NUM})$")
_QUAL_SYNONYMS = {"neg": "negative", "pos": "positive", "nil": "negative", "tr": "trace"}


@dataclass(frozen=True)
class Value:
    comparator: str | None
    number: Decimal | None
    text: str | None          # normalised qualitative text when not numeric

    @property
    def is_numeric(self) -> bool:
        return self.number is not None


def to_decimal(s: str) -> Decimal | None:
    s = s.replace(",", "")
    if not re.search(r"\d", s):
        return None
    try:
        return Decimal(s)
    except InvalidOperation:
        return None


def parse_value(s: str | None) -> Value | None:
    t = text_key(s)
    if t is None:
        return None
    m = _VALUE_RE.match(t.replace(" ", ""))
    if m and m.group("num") and re.search(r"\d", m.group("num")):
        cmp_ = {"≤": "<=", "≥": ">="}.get(m.group("cmp"), m.group("cmp"))
        num = to_decimal(m.group("num"))
        if num is not None:
            return Value(cmp_, num, None)
    return Value(None, None, _QUAL_SYNONYMS.get(t, t))


def values_equivalent(a: Value | None, b: Value | None) -> bool:
    if a is None or b is None:
        return a is b
    if a.is_numeric and b.is_numeric:
        return a.comparator == b.comparator and a.number == b.number
    return a.text is not None and a.text == b.text


def decimal_shift(a: Value, b: Value) -> bool:
    """True if both numeric, non-zero, and differ by an exact power of ten (e.g. 5.4 vs 54)."""
    if not (a.is_numeric and b.is_numeric) or a.number == 0 or b.number == 0:
        return False
    ratio = (a.number / b.number).normalize()
    for k in range(1, 7):
        if ratio == Decimal(10) ** k or ratio == Decimal(10) ** -k:
            return True
    return False


# --------------------------------------------------------------------------- units
_UNIT_ALIASES = {
    "k/ul": "10^3/ul", "thou/ul": "10^3/ul", "x10^3/ul": "10^3/ul",
    "m/ul": "10^6/ul", "mil/ul": "10^6/ul",
    "iu/l": "u/l",
    "sec": "s", "secs": "s", "seconds": "s",
    "mm/hr": "mm/h",
    "mcg/dl": "ug/dl", "mcg/l": "ug/l", "mcg/ml": "ug/ml",
    "ml/min/1.73m^2": "ml/min/1.73m2", "ml/min/1.73": "ml/min/1.73m2",
}
_POW10 = re.compile(r"^(?:x)?10(?:\^|\*|e)?(\d{1,2})/(ul|l|mm3)$")


def unit_key(s: str | None) -> str | None:
    """Canonical spelling. Equivalent notations of the SAME unit collapse; conversions do not."""
    t = text_key(s)
    if t is None:
        return None
    t = t.replace("μ", "u").replace("×", "x").replace(" ", "")
    t = t.replace("mcg", "ug") if t.startswith("mcg") else t
    m = _POW10.match(t)
    if m:
        t = f"10^{m.group(1)}/{'ul' if m.group(2) == 'mm3' else m.group(2)}"
    return _UNIT_ALIASES.get(t, t)


# --------------------------------------------------------------------------- ranges
@dataclass(frozen=True)
class Range:
    low: Decimal | None
    high: Decimal | None
    text: str | None          # qualitative reference ("negative") when not numeric
    unit: str | None = None   # explicit unit printed with the range, if any
    # Inclusive/exclusive bounds are part of the printed meaning: ">60" != ">=60", "<200" != "<=200".
    # Two-sided intervals ("4.0 - 11.0", "4 to 11") are inclusive on both ends.
    low_inclusive: bool = True
    high_inclusive: bool = True


_RANGE_TWO = re.compile(rf"^(?P<lo>{_NUM})\s*(?:-|to)\s*(?P<hi>{_NUM})$")
_RANGE_ONE = re.compile(rf"^(?P<op><=|>=|<|>|upto|lessthan|greaterthan)\s*(?P<v>{_NUM})$")
_RANGE_UNIT = re.compile(
    r"^(?:(?:[a-zµμ]+|%)(?:[*/][a-zµμ0-9.^]+)*|(?:x)?10(?:\^|\*|e)?\d{1,2}/(?:ul|l|mm3))$"
)


def parse_range(s: str | None) -> Range | None:
    """Parse bounds and an optional, syntactically valid trailing unit.

    Free-form suffixes are retained as qualitative text rather than silently removed:
    ``4 - 11 not applicable`` is not an interval.  Unit-less and explicitly-unit
    intervals are compared only by :func:`ranges_equivalent`, where row-unit context
    is available.
    """
    t = text_key(s)
    if t is None:
        return None
    t = t.strip("()[] ").removeprefix("ref:").removeprefix("reference:").strip()
    t = t.replace("≤", "<=").replace("≥", ">=")
    body, unit = _split_range_unit(t)
    r = _parse_bounds(body)
    if r is not None:
        return Range(r.low, r.high, r.text, unit, r.low_inclusive, r.high_inclusive)
    return Range(None, None, _QUAL_SYNONYMS.get(t, t))


def _split_range_unit(t: str) -> tuple[str, str | None]:
    """Return a range body and one validated trailing unit, never an arbitrary suffix.

    The unit may span up to three tokens ("x 10^3/uL"); the longest suffix whose space-free form is a
    valid unit AND whose remaining prefix is a complete bounds expression wins."""
    tokens = t.split(" ")
    for k in (3, 2, 1):
        if len(tokens) <= k:
            continue
        body, suffix = " ".join(tokens[:-k]).strip("()[] "), "".join(tokens[-k:])
        if _RANGE_UNIT.fullmatch(suffix) and _parse_bounds(body) is not None:
            return body, unit_key(suffix)
    return t, None


def _parse_bounds(t: str) -> Range | None:
    compact = t.replace(" ", "")
    m = _RANGE_TWO.match(compact) or _RANGE_TWO.match(t)
    if m and re.search(r"\d", m.group("lo")) and re.search(r"\d", m.group("hi")):
        return Range(to_decimal(m.group("lo")), to_decimal(m.group("hi")), None)
    m = _RANGE_ONE.match(compact)
    if m and re.search(r"\d", m.group("v")):
        v = to_decimal(m.group("v"))
        op = m.group("op")
        if op in ("<", "<=", "upto", "lessthan"):
            return Range(None, v, None, high_inclusive=op in ("<=", "upto"))
        return Range(v, None, None, low_inclusive=op == ">=")
    return None


def ranges_equivalent(a: Range | None, b: Range | None, gt_row_unit: str | None = None,
                      pred_row_unit: str | None = None) -> bool:
    """Compare ranges without losing their units.

    Equal explicit units are required when both ranges carry a unit.  A unit-less
    range can equal a range with a unit only when that unit is independently
    verified by matching unit fields on the aligned row.
    """
    if a is None or b is None:
        return a is b
    if (a.low, a.high, a.text, a.low_inclusive, a.high_inclusive) != (
            b.low, b.high, b.text, b.low_inclusive, b.high_inclusive):
        return False
    if a.unit == b.unit:
        return True
    if a.unit is None or b.unit is None:
        explicit_unit = a.unit or b.unit
        gt_unit, pred_unit = unit_key(gt_row_unit), unit_key(pred_row_unit)
        return explicit_unit is not None and gt_unit == pred_unit == explicit_unit
    return False


# --------------------------------------------------------------------------- flags
_FLAG_MAP = {
    "h": "H", "high": "H", "hi": "H", "↑": "H", "+": "H",
    "l": "L", "low": "L", "lo": "L", "↓": "L", "-": "L",
    "hh": "HH", "h*": "HH", "h!": "HH", "critical high": "HH", "critically high": "HH",
    "ch": "HH", "panic high": "HH", "high critical": "HH",
    "ll": "LL", "l*": "LL", "l!": "LL", "critical low": "LL", "critically low": "LL",
    "cl": "LL", "panic low": "LL", "low critical": "LL",
    "a": "A", "abnormal": "A", "abn": "A", "*": "A",
    "n": None, "normal": None, "": None,
}


def flag_code(s: str | None) -> str | None:
    """Semantic flag code; unknown strings map to '?<text>' so they never match silently."""
    t = text_key(s)
    if t is None:
        return None
    t = t.strip("[]() ")
    if t in _FLAG_MAP:
        return _FLAG_MAP[t]
    return f"?{t}"


# --------------------------------------------------------------------------- dates
_DATE_FORMATS = ("%Y-%m-%d", "%d %b %Y", "%d %B %Y", "%m/%d/%Y", "%d/%m/%Y", "%d-%b-%Y",
                 "%b %d, %Y", "%B %d, %Y", "%d.%m.%Y", "%Y/%m/%d")
_DATE_TOKEN = re.compile(
    r"\d{4}-\d{2}-\d{2}|\d{4}/\d{2}/\d{2}|\d{1,2}[/.]\d{1,2}[/.]\d{4}|\d{1,2}[ -][A-Za-z]{3,9}[ -]\d{4}"
    r"|[A-Za-z]{3,9} \d{1,2}, \d{4}")


def parse_dates(s: str | None) -> set[str]:
    """All ISO dates a printed date string can denote (ambiguous d/m vs m/d gives two)."""
    t = ws(s)
    if t is None:
        return set()
    # Every date token counts: a string with two different dates denotes more than one date and can
    # therefore never be an unambiguous match (e.g. "2026-01-02 / 2026-03-04").
    out = set()
    for m in _DATE_TOKEN.finditer(t):
        token = m.group(0)
        for fmt in _DATE_FORMATS:
            try:
                out.add(dt.datetime.strptime(token.title() if "%b" in fmt or "%B" in fmt else token,
                                             fmt).date().isoformat())
            except ValueError:
                pass
    return out
