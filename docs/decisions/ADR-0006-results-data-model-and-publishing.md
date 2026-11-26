# ADR-0006 - Results data model and publication artefacts

Status: accepted (2026-11-25)

## Decision
One chain, no manual copies:

```
run.json + predictions/*.json   (runner; raw, immutable)
        -> scores/records.jsonl, documents.jsonl, aggregate.json   (`omai score`; derived)
        -> results.json/csv, figure.png, report.md, report.html    (`omai report`; derived)
```

- `run.json`: run id, official/feasibility flag, pipeline, full model+runtime config with hashes,
  server args, prompt file + sha256, dataset manifest sha256, decoding params, measurements,
  environment snapshot (`omai env`: OS, CPU, RAM, GPU/driver, Python, packages, git commit/dirty).
- `predictions/<doc_id>__<rendition>.json`: status, raw output, parsed output, timings (wall, server
  prefill/decode), per-request peak device VRAM and server RSS.
- `records.jsonl` is the atomic table (one row per GT row or unmatched prediction) for any later
  analysis; aggregates are recomputable from it.
- `omai report` refuses to write into an existing directory and embeds sha256 provenance of every
  input file. The same output serves GitHub (md), X (png) and the future static site (html).
- Runs (raw outputs, small JSON) are committed. Server logs are committed for transparency.

## Revision 2026-11-26
- Every run has a job ledger (`jobs.json`); scores cover every planned job (missing = failure).
- The scorer records sha256 of the ledger, predictions, output schema and its version
  (`aggregate.json` > `inputs`); `omai report` refuses stale scores and marks legacy ones.
- Cluster-bootstrap 95% intervals by content are computed by the scorer and shown in the headline.
- Report provenance paths are redacted (no personal paths).
- One experiment may feed several circumscribed publications (one finding / figure each), all generated
  by `omai report` from the same run directories; headline rows are never merged across splits.

## Deferred
Static site; dark-mode figures.
