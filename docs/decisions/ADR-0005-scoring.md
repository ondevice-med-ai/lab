# ADR-0005 - Scoring: alignment, normalisation, error taxonomy

Status: accepted (2026-11-25), revised on 2026-11-26. Current scorer version 0.6.0.
History: 0.1.0 (initial), 0.2.0 (+ anomaly subset, ADR-0007), 0.3.0 (identity-only alignment, extended
critical taxonomy, full-fidelity metrics, job ledger, conservative dates, see
`docs/review/2026-11-26_response-to-reviews.md`), 0.4.0 (inclusive/exclusive bounds distinguished,
core vs row exact, two-level anomaly detection, recorded score inputs; see
`docs/review/2026-11-26_response-to-reviews-round-2.md`).

## Alignment (identification) - never uses the fields being evaluated
Per document, predicted rows are aligned one-to-one to GT rows using identity and context only:
1. name tier: exact normalised name (NFKC, casefold, alphanumerics and `%`) > catalogue alias > fuzzy
   name (difflib ratio >= 0.85);
2. matching panel within the same tier (disambiguates serum vs urine "Glucose");
3. name similarity, then relative row-position distance within the same tier/context.
This ordering is lexicographic: context can never promote a fuzzy match above an exact name or alias.
Greedy assignment, ties by GT order. Values, units and ranges play no role, so a result placed under the
wrong context is detected as an error instead of being silently re-aligned. Unmatched predictions are
**duplicates** (name of a matched row) or **hallucinated**.

## Field status
`exact` (identical after whitespace collapsing) - `equivalent` (equal after declared normalisation) -
`missing` - `fabricated` (not printed, extracted anyway) - `wrong` - `absent_ok`.

Declared normalisation, identical for GT and prediction (`scoring/normalize.py`):
- values: comparator + Decimal (`5.0` == `5`, `1,250` == `1250`); qualitative casefold, `neg` = `negative`;
- units: notation only (`x10³/µL` == `10^3/uL` == `K/uL` == `10*3/uL`; `µ`/`u`/`mc`; `sec`/`s`); no conversions;
- ranges: parsed bounds (`(4.0-11.0)` == `4 to 11`; `<200` == upper bound 200); explicit trailing units
  are preserved. An appended unit can match an omitted range unit only when both row-unit fields
  independently agree with it. Arbitrary trailing text is never discarded;
  inclusive and exclusive bounds are different (`>60` != `>=60`, `<200` != `<=200`); two-sided intervals
  are inclusive;
- flags: presence and exact text first, then semantic code H/L/HH/LL/A (`High` == `H`, `L*` == `LL`).
  An invented `Normal` on an unflagged row is fabricated; an explicitly printed `Normal` copied verbatim
  is exact. Unknown strings do not become known semantic flags;
- dates: equivalent only if the prediction parses **unambiguously** to the GT date.

## Record levels
- `record_correct` (clinical core, headline): value, unit, range and flag exact/equivalent/absent_ok, and
  panel context correct when the analyte name occurs more than once in the document.
- `record_full_fidelity`: core + analyte name, panel and row comment.
- `record_core_exact`: identical strings for name, value, unit, range, flag.
- `record_row_exact`: identical strings for every printed field of the row (core + panel + comment).
Document level: `all_rows_correct` (every GT row correct, no extra rows) and `document_full_fidelity`
(schema-valid, status ok, all rows full-fidelity, annotated metadata correct, notes exactly reproduced).

## Critical errors (always reported as counts)
`value_wrong` (subtypes `decimal_shift`, `comparator`, `numeric_other`, `type_mismatch`, `qualitative_other`,
`prior_correction`), `value_missing`, `misattribution` (value of the previous result, or a distinctive
value appearing in exactly one other row), `unit_wrong/missing/fabricated`, `range_wrong/missing/fabricated`,
`context_wrong` (ambiguous analyte attributed to the wrong panel).

## Denominators, views, uncertainty
- The scorer scores every job of the run ledger (`jobs.json`); a job without a prediction is `missing`.
- **Strict end-to-end** (headline): failed, missing or schema-invalid jobs count as all rows missed.
  **Lenient**: scores whatever parses (diagnostic).
- 95% interval: cluster bootstrap over contents (layouts and renditions of one content are not
  independent), 2,000 resamples, fixed seed; reported overall and per rendition.
- Traceability: for per-page pipelines the source page of each predicted row is compared with the render
  annotations (`page_traceability`).

## Validation
`tests/test_scoring.py` injects known errors and asserts the classification, including the reviewers'
adversarial cases: context swap between panels, alignment independent of values, missing/fabricated
fields, metadata/notes/schema in full fidelity, ambiguous dates, ranges with units, trivial coincidences,
panel-level inconsistency items, omission vs correction. `tests/test_runner.py` checks the ledger.

## Known limitations
- Greedy (not optimal) assignment; adequate for <= 40 rows with exact-name priority.
- A model that renames an analyte beyond alias/fuzzy tiers scores as omission + hallucination.
- Bootstrap intervals with 6 holdout contents are wide; only large differences are interpretable.
