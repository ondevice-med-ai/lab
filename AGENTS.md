# Agent guide for ondevice-med-ai/lab

## Purpose

This is the public open-science research lab for evaluating openly available AI models and local medical-document processing on modest consumer hardware. Optimise for accurate, auditable extraction and efficient local execution, not for model size or a particular vendor. Model-free baselines, specialised document readers and hybrid pipelines are equally legitimate candidates.

## Read before making changes

1. [README.md](README.md) — mission, current focus and navigation.
2. [docs/INDEX.md](docs/INDEX.md) — evidence register and source map.
3. [experiments/EXP-001/README.md](experiments/EXP-001/README.md) — current experiment and intended modular selection.
4. [experiments/EXP-001/PROTOCOL.md](experiments/EXP-001/PROTOCOL.md) and [RESULTS.md](experiments/EXP-001/RESULTS.md) — frozen design, results and limitations.
5. [RUNBOOK.md](experiments/EXP-001/RUNBOOK.md), [docs/REVIEW_GUIDE.md](docs/REVIEW_GUIDE.md), relevant [ADRs](docs/decisions/) — implementation and verification.

## Evidence discipline

- Distinguish official frozen evaluation, dev/smoke tests, external checks, reported follow-ups and planned work. Do not invent benchmark results or claim unimplemented interfaces exist.
- Cite repository paths, commit/tag, dataset/config/scorer versions and denominators for empirical claims. Read limitations and compare like input profiles; do not rank heterogeneous modalities as if identical.
- The holdout was frozen for the original experiment. After results are observed it is a retrospective reference set, not a fresh blind holdout. Never tune on a declared blind test set.
- Only the independent scorer reads ground truth. Never expose it to inference, routing, merge, or candidate selection on test data.
- Preserve frozen datasets, configurations, prompts and raw results. New runs and artefacts require new identifiers and explicit versioning. Do not silently repair predictions, overwrite raw artefacts or conceal failures.
- Report critical errors, omissions, hallucinations, abstentions, failure counts, resource costs and accuracy. Separate extraction, normalisation and clinical interpretation.

## Development boundaries

- Synthetic data only in the current benchmark. No patient documents, credentials, personal metadata or sensitive content in repository files, logs or external services.
- Local inference only; distinguish provisioning downloads from inference. No mandatory external model API or remote evaluation service.
- Do not infer clinical validity, diagnosis, medical advice or device compatibility from synthetic results.
- Respect [LICENSING.md](LICENSING.md). Open weights are not necessarily open-source software; verify exact model, dataset and dependency terms.
- Keep changes scoped to the requested task. Do not start expensive downloads, benchmark sweeps, training or external publication without maintainer approval. Prefer incremental, testable changes and preserve public reproducibility.

## Working with the code

Follow the runbook for model execution and locked dependencies. For ordinary local code changes, use the relevant regression tests and `uv run pytest` where available; use `uv run omai synth-verify --config datasets/labsynth/v1/config.json` for dataset changes. Report commands actually run and any unavailable checks. Do not claim tests passed without execution.

Use the current modular-selection programme as a design direction, not a claim about implemented APIs. Review actual code and configurations before changes. Add documentation links to the research index when new public artefacts are introduced. Human review precedes publication of new experimental claims.
