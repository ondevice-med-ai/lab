# ADR-0003 - One transcription-level output contract for all pipelines

Status: accepted (2026-11-25). Current contract: `extraction-1` (first public release).

## Decision
All pipelines (A/B/C/D) emit the same JSON (`src/omai/schemas/extraction-1.schema.json`):
`document{lab_name, collection_date, report_date}`, `results[{panel, analyte, value, unit,
reference_range, flag, comment}]`, `notes[]`. **Every field is a string exactly as printed**
(or null when not printed).

- Transcription, normalisation and interpretation are separate layers. EXP-001 measures
  transcription; the scorer applies declared, symmetric normalisation (ADR-0005) to report a
  second, "equivalent" level. Normalisation proper (UCUM/LOINC mapping, unit conversion) is EXP-005.
- Generative pipelines use **JSON-schema constrained decoding** (llama.cpp `response_format`)
  as the primary condition: it is how an on-device product would deploy, and it separates
  extraction ability from formatting failures (e.g. JSON wrapped in Markdown code fences).
  An unconstrained condition can be added as a secondary arm.
- Runners store `raw_output` verbatim and `output = json.loads(raw_output)` or null. No repair.
- Provenance (page/bbox/source text) is **not** in the contract, to keep generative output
  short; deterministic pipelines may write a provenance sidecar. Traceability metrics are deferred
  to a later contract version (open question Q4 in the protocol).

## Inconsistencies
The contract has a required `inconsistencies` array (`analyte`, `description`; empty when nothing looks
wrong). It supports the anomaly subset (ADR-0007): reporting an inconsistency never authorises changing a
printed value. Each run records `output_schema` in `run.json`; the scorer validates against that version
and refuses runs that do not record it.

## Observed cost (feasibility smoke)
The verbose JSON (keys + nulls) is 900-2,100 output tokens per page; decoding dominates latency
(~70% of wall time). A compact output format is a cheap, testable efficiency lever for later.
