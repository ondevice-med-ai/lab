# Rendering architecture (proposal)

## Principles

1. **Graphics are derived products.** Chain: `runner -> scores/ -> omai report (results.json) -> graphics`. Graphics read, never
   write, runs and scores; no scoring or aggregation logic lives in them (counting a stored field is allowed, e.g. warm medians of recorded timings until `results.json` carries them).
2. **Separate package, separate dependencies.** Rendering lives outside the runner and scorer so that changing a chart cannot change a result and a plotting dependency cannot touch the inference environment.
3. **One stack, minimal:** Matplotlib (pixel-space canvas) for scientific and social PNGs; Pillow for phone checks and future frame
   work; ffmpeg for encoding. HTML/CSS rendered with a headless browser was evaluated: better typography and easier text layout for cards,
   but it adds a second layout engine, a browser dependency and non-deterministic font fallback; not needed now. Revisit for the static results site (ADR-0006 "deferred"), where the same `results.json` feeds HTML anyway.
4. **Pre-registered specifications.** Each figure is a spec (metric, filters, order, highlight rule, denominators, CI, notes) in FIGURE_PLAN.md and in code; stamp and split come from the input, not from the author.
5. **Deterministic output:** same `results.json` + same font + same code = same PNG (no randomness, no timestamps inside images).

## Proposed location in the repository (later)

```
graphics/                          # new top-level package, own pyproject extra: [graphics]
  README.md
  assets/fonts/                    # vendored Inter 4.1 (OFL) + OFL-Inter.txt + SOURCE.txt
  src/omai_graphics/
    theme.py                       # palette, fonts (loads assets/fonts/Inter*.ttf), Canvas, header/footer/stamp (reusable)
    data.py                        # readers: results.json, run dirs (read-only), holdout guard
    components.py                  # strip, dumbbell, label_block, matrix, bars (from figs.py)
    specs/exp001.py                # figure specs and labels for EXP-001 (CONFIGS, titles, footers)
    figures.py                     # fig functions: (results, spec, variant) -> PNG (incl. workflow, reliability)
    video.py                       # selection rule, timelines, frames, ffmpeg call
    checks.py                      # 390-px check, overlap check, contrast check
  tests/                           # golden-number tests: figure inputs equal results.json values
experiments/EXP-001/reports/<publication>/   # outputs: figures/*.png, social/*.png, video/*.mp4, manifest
```

Alternatively `src/omai/graphics/` with an optional extra; a top-level package is preferred because it can be versioned and re-run
on archived `results.json` files without the runner installed.

## Inputs and outputs

| Input | Output |
|---|---|
| `results.json` + `manifest.json` from `omai report` (validated, provenance hashes) | `figures/figN_*_sci.png`, `social/figN_*_social.png`, `checks/*_390px.png` |
| run directories (read-only), only for fields not yet in `results.json` | `video/frames/*.png`, `video/exp001_replay.mp4` |
| spec module (labels, order, titles) | `graphics_manifest.json`: sha256 of inputs, code, fonts, images |

## Commands (proposal)

```
omai report ... --publication            # existing; produces results.json
omai-graphics figures --results <report>/results.json --spec exp001 --variant sci,social --out <report>/figures
omai-graphics check --dir <report>/figures                 # phone check + overlap + stamp present
omai-graphics video --results <report>/results.json --spec exp001 --speed 4 --fps 30 --out <report>/video
```

For this prototype the equivalent is `python -I scripts/figs.py fig1,fig3 sci,social` and `python -I scripts/video_frames.py`
with the repository interpreter (`-I` isolates `sys.path`, hence the explicit path insertion in each script).

## Separation from runner and scorer

- No import from `omai.runner`, `omai.scoring`, `omai.pipelines`; at most a read of `omai report` outputs.
- No GPU, no model, no network. CPU use is single-image; video frames are rendered after official runs.
- Guards: refuse any path containing `runs/official` unless `--split holdout --publication` is given, and refuse holdout ids while the freeze is not published (implemented as `omai_data._guard`).
- The renderer refuses `results.json` whose `publication_mode` is false when producing public figures, and prints the `caveat` of dev results into the stamp.
- A graphics-only change never triggers a re-score; a results change regenerates all figures from one command.
- Publication integrity: `graphics_manifest.json` records the `results.json` sha256, so a social image can be traced to one report.

## What to reuse from `src/omai/report.py`

`SERIES`/`INK` constants are superseded by `theme.py` (model colours, same blue and orange); the existing `figure()` (two-panel
matplotlib summary) stays as the quick report thumbnail until the figure set replaces it. Table rendering (`_md_table`, `_html_table`) and notes stay in `report.py`.

## Open technical items

- Inter is vendored (`assets/fonts`, OFL 1.1; source and sha256 in `SOURCE.txt`); keep the license file with it.
- Add `cost_by_rendition`, numeric CIs and per-rendition anomaly table to `results.json` (DATA_INVENTORY.md) so renderers do not read predictions.
- Alt text and a table twin for each figure generated from the same data.
- Tests: golden values (e.g. each plotted number equals the corresponding `results.json` entry), plus overlap checks.

## Revision 2026-12-02

- Modules now: `theme.py` (palette, Inter loading from `assets/fonts`, Canvas), `icons.py` (pictograms, status icons), `omai_data.py` (readers and reference implementations of the quantities to be moved into `omai report`), `figs.py` (Figures 1-8, 10, 11; `draw_accuracy` is shared by Figure 1 and the video aggregate card), `fig_workflow.py` (Figure 0), `video_frames.py` (selection rule, reconstructed row timing, key frames, low-res replay).
- Commands (repository interpreter, isolated mode): `python -I scripts/figs.py all` (or `fig1,fig3 sci,social`), `python -I scripts/video_frames.py keyframes`, `... replay 10`.
- Values the renderer computes from raw files today (to be added to `results.json`, see DATA_INVENTORY.md): seconds per report and per GT row by rendition, latency fit, numeric CI bounds, per-rendition anomalies including false alarms, documents below threshold, strict layout table, blank-control and external tables. Until then these functions are the reference implementation and golden-value tests should compare them with the future report fields.
- QA gate: a `check` step implements the publication QA checklist in FIGURE_PLAN.md (390-px render, text size minimums, source hash in `graphics_manifest.json`).
