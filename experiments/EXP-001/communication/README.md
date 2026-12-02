# EXP-001 communication plan

How EXP-001 results are turned into figures, social images and a short replay video.

| File | Content |
|---|---|
| `FIGURE_PLAN.md` | Figure specifications mapped to protocol questions Q1-Q4: metric, filters, aggregation, comparisons, sort and highlight rules, written on dev data before the holdout was opened |
| `IDENTITY.md` | Reusable visual identity for all experiments: palette (blue = Gemma, orange = Qwen, teal = deterministic rules), Inter typography, 4:5 and 16:9 layouts, phone-width check |
| `VIDEO_STORYBOARD.md` | Replay video: fixed document-selection rule, recorded times, uniform declared speed-up |
| `DATA_INVENTORY.md`, `RENDERING_ARCHITECTURE.md` | Which result fields each figure needs; how rendering stays separate from runner and scorer |
| `PLAN_FREEZE.txt` | sha256 of the plan documents and rendering scripts, recorded on 2026-12-02 13:37 UTC, **before** the holdout results were read |
| `DEVIATIONS.md` | Every change made after the freeze, with its reason (owner decisions on wording, legend, video pacing, axis range) |

Status: the plan documents are kept exactly as frozen (their hashes in `PLAN_FREEZE.txt` verify); the status line
"draft for owner approval" in `FIGURE_PLAN.md` is the text at freeze time. The choice of which results to post on
social media was made after the results were read; posts link to the full report and follow the wording rules
(no "best/wins/beats", overlapping intervals are not described as differences, failed jobs are disclosed).

Published assets are in [`docs/assets/exp-001/`](../../../docs/assets/exp-001/). They were rendered from the
official report (`experiments/EXP-001/reports/2026-12-02_exp001-holdout/results.json`) and the official run
directories. The rendering scripts are not yet part of the package; they will be added as a separate `graphics`
module following `RENDERING_ARCHITECTURE.md`. Paths such as `scripts/`, `assets/fonts/`, `prototypes/`,
`checks/` and `final/` in these documents refer to that external rendering workspace, not to this repository.

The repository address in the frozen documents (`github.com/MatteoLai/ondevice-med-ai`) was the planned one;
the repository was published as `github.com/ondevice-med-ai/lab` (see `DEVIATIONS.md`). The `$id` of the output
schema `extraction-1` keeps its original identifier, which is not a link: changing it would change the frozen
schema digest.
