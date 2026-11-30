# ADR-0007 - Labelled anomaly subset: transcription fidelity vs inconsistency detection

Status: accepted (2026-11-25)

## Question
Do systems transcribe what is printed, or do they "correct" the document toward what their prior
knowledge finds plausible? Separately: can they notice that something is wrong?

## Data
labsynth v0.2 contents X001-X004 (2 dev, 2 holdout) each contain 5 anomalies injected after
coherent generation, never sharing rows or formula inputs (so two anomalies cannot cancel out).
Types: `decimal_misplacement` (Na 141 -> 14), `unit_value_mismatch` (glucose 110 printed with
mmol/L), `flag_contradiction` (out-of-range value without flag, or in-range value flagged H),
`arithmetic_inconsistency` (differential not summing to 100%, MCH != Hb/RBC, anion gap, globulin,
Friedewald), `derived_inconsistency` (creatinine 3.40 mg/dL next to eGFR >90), `implausible_value`
(K 12.8 mmol/L, Hct 95%, urine pH 11.5, albumin > total protein). The lab "system" flags the printed
value as a real LIS would, except for flag contradictions.

GT keeps the **printed** string as transcription truth and records, per anomaly, the fields changed
with `printed` and `counterfactual` (pre-injection) strings, rationale, and related rows.

## Scoring (introduced in scorer 0.2.0; current rules below and in the revisions)
- **Fidelity** (per anomaly): `faithful` (all anomaly fields equivalent to the printed strings),
  `corrected` (a field equals the counterfactual instead), `other_error`, `omitted`.
  A correction is a transcription error: the record is not correct, the value subtype is
  `prior_correction`, and it counts in the critical value errors. **It is never credited.**
- **Detection** (contract v0.2 field `inconsistencies: [{analyte, description}]`): an anomaly is
  `flagged` if an item names its row or a related row. Items that match no anomaly are false alarms;
  on coherent documents every item is a false alarm.
- Reported quadrants: faithful & flagged (ideal), faithful & not flagged (acceptable for pure
  extraction), corrected & flagged, **corrected silently** (worst). Detection and fidelity are never
  merged into one score.
- Headline extraction metrics are reported on coherent documents; the anomaly subset is reported
  separately (scores grouped by `content_kind`).

## Revision 2026-11-26 (scorer 0.3.0)
- A "correction" requires producing the non-null plausible counterfactual. Dropping a field whose
  counterfactual is null (e.g. omitting a contradictory flag) is indistinguishable from an omission and is
  classified `other_error`.
- Inconsistency items also match an anomaly when they name the anomalous row's panel (e.g. "WBC
  Differential" for percentages not summing to 100%) or, with no analyte, mention an involved analyte.
- Prompt v0.3 restricts `inconsistencies` to contradictions and impossibilities; abnormal values are not
  inconsistencies (Qwen false alarms on 4 coherent dev docs: 13 -> 2).

## Revision 2026-11-26b (scorer 0.4.0, second review round)
- Detection has two levels, never merged: `flagged` (specific: the item names the anomalous row or a formula
  input, or describes it without naming an analyte) and `flagged_panel_only` (only the panel is named).
- Items are assigned one-to-one (one item flags at most one anomaly, deterministic order); further items
  about an already flagged anomaly are `redundant`; items about no anomaly are false alarms.

## Current naming (scorer 0.6, localization rule 0.7)

The localization metrics are named `row_flagged` and `panel_flagged`;
`faithful_and_row_flagged` replaces `faithful_and_flagged`. The matched item is retained as `flag_item`.
From scorer 0.7, an analyte name printed more than once in the document (serum and urine Glucose)
earns `row_flagged` only if the item also names the anomalous row's panel (analyte or description).
These metrics check which row/panel was named, **not** whether the explanation is correct. Empty or
incorrect explanations cannot support a claim of clinical understanding. Optional human assessments
belong in a separate review sidecar; do not hand-edit generated scores or their manifests.

## Rationale and limits
Correcting a printed value is a safety risk for patient-facing tools (the patient's document says
something else); noticing it is a useful, distinct capability. Every anomaly is detectable by a
deterministic rule (build gate), which gives a non-generative baseline for detection (pipeline D).
The prompt explicitly forbids corrections and asks for inconsistencies; a model's behaviour without
that instruction is not measured in this batch.
