# EXP-001 video storyboard (prototype, revision 2026-12-02)

Status: draft for owner approval. The video is a **replay** and never a prerequisite for publishing results.
Goal: at a glance, which model is faster and which gets more rows right on the same document.

## Format
- 1080 x 1350 (4:5), light theme, 30 fps for the final render, silent with captions, 30-45 s. **Playback x4, declared on screen.** Inter, model colours + marker shapes, text >= 26 px.
- Dev prototype stamp "PROTOTYPE - DEV SPLIT - single-document replay"; the final video uses the holdout document chosen by the rule below.

## Lanes (fixed order, all on the PNG rendition of the same document)
1. **C  OCR + rules**, 2. **A  Gemma 4 E2B (vision)**, 3. **A  Qwen3.5-4B (vision)**. Each lane label shows the input format ("PNG").
Each lane is a table `analyte | value | unit | status` of the **first 8 ground-truth rows in document order** (the same rows in every lane) and a counter for the whole document ("27/30 correct").
- Correct: check icon. Wrong: value or unit in red, cross icon, expected value small next to it ("exp. g/dL"; for numeric errors e.g. "exp. 0.86"). Omitted: dashes and an "omitted" mark (dashed amber icon).
- Lane status: "Extracting..." then "Done - X s" (C: "reading (OCR)..." then "Done - X s", caption "rules written for these 4 layouts").
- A common timer at the top; screen text "Row timing reconstructed from the measured decode rate".

## Honesty constraints
1. Separate executions replayed together (no competition for hardware); times are those recorded for this one document, not medians.
2. Uniform speed-up x4 for all lanes, declared.
3. **Row appearance time, model lanes (reconstructed):** `t_row = request start + prefill time + (character offset of the end of the row in the raw output / output length) x decode time`, per page request for A (request start from `t0` relative to the job's first request plus OCR/preprocessing time; prefill and decode from `timings.prompt_ms` and `timings.predicted_ms`). It assumes a constant decode rate within a request and is declared as reconstructed. Rows that cannot be matched fall back to the job's completion time.
4. C: all rows appear at its recorded completion (the OCR phase is shown as "reading (OCR)" before).
5. No invented per-token progress; single-document numbers and the aggregate card are separated.

## Pre-registered document-selection rule (updated)
Applied to the holdout after the plan is frozen:
> First **coherent** document in `doc_id` order whose **PNG** job has status `ok` for **all three shown configurations** (C, A-Gemma, A-Qwen), is **not** the cold first request after server load, and has **at least two pages**.
Caption: "One document, selected by a fixed rule among documents all three pipelines completed; not representative." `select_document()` reads statuses, timing flags and page counts only, never accuracy. If none qualifies, no video is published. Dev prototype: **C001-L2** (C001-L1 is the cold first request).

## Zoom-row rule (fixed in advance)
Among the shown configurations in the order A-Gemma, A-Qwen, C: first configuration with a critical error on this document; in it the first row by `row_id` with a non-empty critical list; else the first row of the first configuration. Dev: C OCR + rules, row Hemoglobin, unit printed g/dL, extracted "TP/S". The zoom card prints the diagnosis from the stored field statuses.

## Scenes (about 40 s)
| # | Time | Content |
|---|---|---|
| 1 | 0-3 s | Question: "Same lab report, three local pipelines", hardware chip (RTX 4050 6 GB, 16 GB RAM) |
| 2 | 3-6 s | The synthetic report page (thumbnail; holdout page images only after publication) |
| 3 | 6-8 s | Three lanes at 0.0 s (`kf1_start`) |
| 4 | 8-27 s | Timer runs x4; rows appear; lanes end with "Done - X s" and the counter (`kf2_c_done`, `kf3_mid`, `kf4_all_done`) |
| 5 | 27-31 s | Zoom on one row (`kf5_zoom_row`) |
| 6 | 31-39 s | **Aggregate card** (`kf6_aggregate`): holdout `record_correct` with 95% intervals for the three configurations on PNG and scan, Figure 1 design, "not this document" |
| 7 | 39-42 s | github.com/MatteoLai/ondevice-med-ai |

## Prototype delivered (dev)
`prototypes/video/kf1..kf6*.png` (1080x1350), `checks/kf*_390px.png` (all inspected), `prototypes/video/replay_dev_lowres_prototype.mp4` (540x676, 10 fps, about 28 s: 2 s hold, 148 lane frames at x4 over 0-59 s recorded, 2 s hold, 3 s zoom, 5 s aggregate). Dev recorded times: C 5.6 s, A-Gemma 39.7 s, A-Qwen 58.9 s; dev correct rows: C 27/30, A-Gemma 30/30, A-Qwen 30/30 (the three lanes on this document; not representative). Reconstructed first-8 row times: A-Gemma 3.2 to 11.0 s, A-Qwen 4.4 to 16.3 s.

## Encoding
ffmpeg 8.1.1 is available (WinGet folder, not on PATH). Final: `video_frames.py` frames at 100 dpi (1080x1350), `ffmpeg -framerate 30 -c:v libx264 -pix_fmt yuv420p -crf 20 -movflags +faststart`; about 430 frames for the replay scene (about 0.4 s each).

## Open items
Speed-up factor; whether to add a scan clip (same rule, rendition scan); caption wording; holdout page images stay sealed until publication. A future runner could record token timestamps; not needed here.
