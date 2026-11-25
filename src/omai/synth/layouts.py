"""Layout *formatting* conventions (what strings are printed), independent of drawing.

The ground truth stores, for every document instance, the exact strings that the
renderer will print. These strings are produced here, BEFORE rendering, so the
ground truth never depends on the renderer or on any system under test.

All printable characters must be in the WinAnsi (cp1252) character set because
the renderer uses the 14 standard PDF fonts (no font files, fully reproducible).
"""

from __future__ import annotations

from dataclasses import dataclass

# unit_key -> printed spelling per unit style (0..3). Missing styles fall back to style 0.
UNIT_DISPLAY: dict[str, tuple[str, ...]] = {
    "10^3/uL": ("10^3/uL", "x10³/µL", "K/uL", "10*3/uL"),
    "10^6/uL": ("10^6/uL", "x10^6/µL", "M/uL", "10*6/uL"),
    "10^9/L": ("10^9/L", "x10^9/L", "x10E9/L", "10*9/L"),
    "10^12/L": ("10^12/L", "x10^12/L", "x10E12/L", "10*12/L"),
    "umol/L": ("umol/L", "µmol/L", "umol/L", "UMOL/L"),
    "uIU/mL": ("uIU/mL", "µIU/mL", "uIU/mL", "UIU/ML"),
    "ug/dL": ("ug/dL", "µg/dL", "mcg/dL", "UG/DL"),
    "ug/L": ("ug/L", "µg/L", "mcg/L", "UG/L"),
    "mL/min/1.73m2": ("mL/min/1.73m2", "mL/min/1.73m²", "mL/min/1.73m2", "ML/MIN/1.73M2"),
    "g/dL": ("g/dL", "g/dL", "g/dL", "G/DL"),
    "mg/dL": ("mg/dL", "mg/dL", "mg/dL", "MG/DL"),
    "mmol/L": ("mmol/L", "mmol/L", "mmol/L", "MMOL/L"),
    "g/L": ("g/L", "g/L", "g/L", "G/L"),
    "mg/L": ("mg/L", "mg/L", "mg/L", "MG/L"),
    "ng/mL": ("ng/mL", "ng/mL", "ng/mL", "NG/ML"),
    "ng/dL": ("ng/dL", "ng/dL", "ng/dL", "NG/DL"),
    "pg/mL": ("pg/mL", "pg/mL", "pg/mL", "PG/ML"),
    "pmol/L": ("pmol/L", "pmol/L", "pmol/L", "PMOL/L"),
    "nmol/L": ("nmol/L", "nmol/L", "nmol/L", "NMOL/L"),
    "mIU/L": ("mIU/L", "mIU/L", "mIU/L", "MIU/L"),
    "mmol/mol": ("mmol/mol", "mmol/mol", "mmol/mol", "MMOL/MOL"),
    "U/L": ("U/L", "U/L", "U/L", "U/L"),
    "L/L": ("L/L", "L/L", "L/L", "L/L"),
    "%": ("%", "%", "%", "%"),
    "fL": ("fL", "fL", "fL", "FL"),
    "pg": ("pg", "pg", "pg", "PG"),
    "s": ("s", "sec", "sec", "SEC"),
    "mm/h": ("mm/h", "mm/hr", "mm/hr", "MM/HR"),
    "/HPF": ("/HPF", "/hpf", "/HPF", "/HPF"),
}


@dataclass(frozen=True)
class LayoutStyle:
    layout_id: str
    name: str
    date_fmt: str            # strftime pattern
    upper_dates: bool
    range_two: str           # e.g. "{lo}-{hi}"
    range_upper: str         # one-sided, only upper bound printed: "<{hi}"
    range_lower: str         # one-sided, only lower bound printed: ">{lo}"
    range_qual: str          # qualitative reference wrapper: "{ref}"
    flags: dict[str, str]    # semantic flag -> printed flag
    unit_style: int
    upper_names: bool
    shows_previous: bool
    description: str


LAYOUTS: dict[str, LayoutStyle] = {
    "L1": LayoutStyle(
        "L1", "hospital_grid", "%Y-%m-%d", False, "{lo} - {hi}", "< {hi}", "> {lo}", "{ref}",
        {"H": "H", "L": "L", "HH": "HH", "LL": "LL", "A": "A"}, 0, False, False,
        "Hospital report, ruled grid table, columns Test|Result|Flag|Units|Reference Interval, "
        "row comments on a separate line under the row.",
    ),
    "L2": LayoutStyle(
        "L2", "private_compact", "%d %b %Y", False, "({lo}-{hi})", "(<{hi})", "(>{lo})", "({ref})",
        {"H": "High", "L": "Low", "HH": "Critical High", "LL": "Critical Low", "A": "Abnormal"},
        1, False, False,
        "Private lab, no grid, compact rows, columns Test|Result|Units|Reference|Flag, "
        "bold panel headings, comments as footnotes.",
    ),
    "L3": LayoutStyle(
        "L3", "cumulative_us", "%m/%d/%Y", False, "{lo}-{hi}", "<{hi}", ">{lo}", "{ref}",
        {"H": "H", "L": "L", "HH": "H*", "LL": "L*", "A": "A"}, 2, False, True,
        "US-style cumulative report with a 'Previous' result column (distractor), "
        "columns Test|Result|Flag|Previous|Units|Reference Range.",
    ),
    "L4": LayoutStyle(
        "L4", "lis_monospace", "%d-%b-%Y", True, "{lo}-{hi}", "<{hi}", ">{lo}", "{ref}",
        {"H": "H", "L": "L", "HH": "HH", "LL": "LL", "A": "A"}, 3, True, False,
        "Legacy LIS printout in Courier, upper-case names with dot leaders, "
        "comments indented below the row.",
    ),
}


def unit_display(unit_key: str | None, style: int) -> str | None:
    if unit_key is None:
        return None
    variants = UNIT_DISPLAY[unit_key]
    return variants[style] if style < len(variants) else variants[0]
