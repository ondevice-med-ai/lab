# ADR-0005 - Scoring: alignment, normalisation, error taxonomy

Status: accepted (2026-11-25), scorer version 0.2.0 (0.1.0 + anomaly subset, ADR-0007)

## Alignment
Per document, predicted rows are aligned one-to-one to GT rows by analyte name, in tiers:
1. exact normalised name (NFKC, casefold, alphanumerics and `%` only);
2. catalogue alias of the GT analyte (e.g. "Haemoglobin" for "Hemoglobin");
3. fuzzy name (difflib ratio >= 0.85).
Small bonuses for panel, value and unit agreement disambiguate duplicate names (serum vs urine
"Glucose"). Greedy assignment on a deterministic score; ties broken by GT order. Unmatched
predictions are **duplicates** (same name as a matched one) or **hallucinated** records.

## Field status (per matched row and field)
`exact` (identical after whitespace collapsing) - `equivalent` (equal after declared normalisation)
- `missing` (printed, not extracted) - `fabricated` (not printed, but extracted) - `wrong` -
`absent_ok` (correctly null).

Declared normalisation, applied identically to GT and prediction (`scoring/normalize.py`):
- values: comparator + Decimal value (`5.0` == `5`, `1,250` == `1250`); qualitative casefold, `neg`=`negative`;
- units: notation only (`x10³/µL` == `10^3/uL` == `K/uL` == `10*3/uL`, `µ`/`u`/`mc`, `sec`/`s`);
  **no conversions** (`mIU/L` != `uIU/mL`);
- ranges: parsed bounds (`(4.0-11.0)` == `4 to 11`; `<200` == upper bound 200); qualitative text;
- flags: semantic code H/L/HH/LL/A (`High` == `H`, `L*` == `LL`); unknown strings never match;
- dates: any unambiguous or ambiguous (d/m vs m/d) parse equal to the GT ISO date.

## Error taxonomy
Critical (always reported as counts and per 100 GT rows):
- `value_wrong` - subtypes: `decimal_shift`, `comparator`, `numeric_other`, `type_mismatch`, `qualitative_other`;
- `misattribution` - the value equals the *previous* result or another row's value;
- `unit_wrong` - different unit after notation normalisation;
- `range_wrong` - different bounds.
Also reported: omissions, hallucinated and duplicate rows, missed and fabricated flags, fabricated
units/ranges, schema validity, document-level fields, notes recall, documents with zero errors.

Metrics: detection P/R/F1 (row found) and correct-record P/R/F1 (value, unit, range and flag
all exact/equivalent/absent_ok). Two views: **lenient** (score whatever parses) and
**strict end-to-end** (schema-invalid or failed documents count as empty).

## Validation
`tests/test_scoring.py` injects known errors (decimal shift, swapped values, previous-column value,
wrong unit scale vs notation change, altered range, dropped comparator, fabricated unit, omitted /
invented / duplicated rows, reordered duplicate names, flag notation vs missed flag, alias names,
dates, unparseable output, anomaly corrections and detection) and asserts the exact classification.

## Anomaly subset (scorer 0.2.0)
For GT rows carrying an anomaly, a prediction equal to the plausible counterfactual instead of the
printed string is classified `prior_correction` (critical value error when the value field is
affected) - never credited. Fidelity and detection (`inconsistencies`) are scored separately; see
ADR-0007. Outputs: `scores/anomalies.jsonl`; aggregates grouped also by `content_kind`.

## Known limitations
- A wrong value that coincidentally equals another row's value is labelled misattribution.
- Greedy (not optimal) assignment; adequate for <= 40 rows with exact-name priority.
- A model that renames an analyte beyond alias/fuzzy tiers scores as omission + hallucination.
