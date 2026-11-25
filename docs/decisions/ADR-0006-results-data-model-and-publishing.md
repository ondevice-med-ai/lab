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

## Deferred
Static site; cross-run statistical summaries (bootstrap CIs by content); dark-mode figures.
