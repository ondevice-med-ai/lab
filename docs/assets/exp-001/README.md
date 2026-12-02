# EXP-001 communication assets

| File | Content |
|---|---|
| `exp001-workflow.png` | Design overview of batch 1 (inputs, four pipeline families, shared OCR artefact, independent scoring). No results. |
| `social/post1-need-an-llm.png` | Social card (4:5): accuracy and seconds per report for every configuration and input, holdout split. |
| `social/replay-one-report.mp4` | 25 s replay (4:5): one holdout report read by three pipelines, recorded times, playback x4, then the holdout aggregate. |

The social card and the video are rendered from the official holdout report
(`experiments/EXP-001/reports/2026-12-02_exp001-holdout/`) and the official run directories; their design rules and
post-freeze changes are in [`experiments/EXP-001/communication/`](../../../experiments/EXP-001/communication/).
The replay shows the first six rows of one report selected by a fixed rule (`VIDEO_STORYBOARD.md`), paced over each
pipeline's recorded time for the whole report; it is an illustration, not a result.

Fonts: Inter 4.1 (SIL Open Font License 1.1). All assets are project documentation under CC BY 4.0
(`LICENSING.md`).
