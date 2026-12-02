# ondevice-med-ai visual identity (reusable across experiments)

Minimal, scientific, contemporary. Implemented in `scripts/theme.py`; every value below is a constant there.

## Palette

| Role | Hex | Contrast on surface #FBFBFA |
|---|---|---|
| Surface (background) | `#FBFBFA` | - |
| Card / track tint | `#F2F2EE`, grid `#E6E6E2`, rule `#D4D4CE` | decorative |
| Ink (titles, values) | `#15181C` | 17.2 : 1 |
| Ink 2 (body, secondary) | `#4A5057` | 7.9 : 1 |
| Muted (footers, units) | `#6B7178` | 4.8 : 1 (>= 4.5, fine for 20 px text) |
| **Gemma** (blue) | `#2A78D6` | 4.3 : 1 |
| **Qwen** (orange) | `#EB6834` | 3.1 : 1 |
| **Deterministic / rules** (teal) | `#0E9384` | 3.7 : 1 |
| Tints behind dark text | `#E3EEFB` blue, `#FDEBE3` orange, `#DCF1EE` teal | ink on tints 15 : 1 / 7 : 1 |
| Error types (ordered by clinical severity) | value/name/context `#9B1C31` (7.8:1), unit `#5B4FCF` (5.9:1), row omitted/invented `#3B4350` (9.6:1), reference range `#A15F00` (4.9:1) | passes validator contrast and separation (below) |
| Status icons | correct `#1F7A4D`, wrong `#B3261E`, omitted `#8A5A00` (always with check, cross, dash symbols) | >= 4.9:1 |
| Workflow family bands (neutral) | A `#5B6878`, B-text `#8A7F6D`, B-OCR `#7C7893`, C `#6F7F80` (tints behind) | never model colours |

- **Colour = model.** Blue Gemma, orange Qwen, teal for any deterministic pipeline; future models take the next hue in the
  shared order of the report palette (`#1BAF7A` is not used because it is close to teal). Text never takes a series colour:
  values and labels stay in ink; the coloured marker beside them carries identity.
- Model colours meet >= 3 : 1 against the surface (graphics threshold). They are never the only carrier of identity: every
  point has a marker shape and every row a direct text label.
- The categorical trio was checked with the dataviz validator (`validate_palette.js "#2a78d6,#eb6834,#0e9384"`): all five checks pass
  (worst colour-blind adjacent pair Delta E 10.1, normal vision 27.5). That is the floor band for protan, so the secondary channel
  (marker shape + label) is mandatory, as stated above.
- The error-type palette (all >= 4.8:1 on the surface) was checked with the validator: contrast and normal-vision separation pass; the dark slate row colour is a neutral by design, so the lightness-band note applies and direct labels and the legend provide the relief. Do not reuse it for models.
  Status icon colours (check, cross, dash) are used only in tables of the video and status keys.
- Dark mode is deferred (ADR-0006); when added, choose steps against a dark surface and re-run the validator.

## Typography

- **Inter 4.1**, static TTF (Regular 400, Medium 500, SemiBold 600, Bold 700, Italic), SIL Open Font License 1.1, from
  https://github.com/rsms/inter/releases/tag/v4.1 (`extras/ttf`; archive Inter-4.1.zip sha256 `9883fdd4a49d4fb66bd8177ba6625ef9a64aa45899767dde3d36aa425756b11e`).
  Vendored in `assets/fonts/` (with `OFL-Inter.txt` and `SOURCE.txt`); `theme.py` loads them from that path (relative to the scripts folder) with
  `matplotlib.font_manager.addfont`, no system install. If the files are missing it falls back to Segoe UI, then Arial; the family in use is `theme.FAMILY`.
  All prototypes and video frames of this revision are rendered with Inter. In the repository the same layout would be `graphics/assets/fonts/`.
- Sizes in px on the 1080-px social canvas: title 58 bold (2 lines max), subtitle 30, **body, footnotes and footer >= 26**, row labels 26-30, **key values >= 40**. On the 1600-px
  scientific canvas: title 40, subtitle 22, labels 18-26, footer 15-18. Secondary detail lives in the scientific variants. Check at 390 px after every change.
- Sentence case, English, units spelled once and consistent (`s`, `%`, `GB`).

## Layout grid

| | Social 4:5 | Scientific 16:9 |
|---|---|---|
| Canvas | 1080 x 1350 | 1600 x 900 (1600 x 1000 for dense tables) |
| Side margins | 72 px | 64 px |
| Stamp band | top, 54 px | top, 40 px |
| Header | kicker (question id + topic) and brand/experiment right-aligned; title; subtitle | same |
| Content | between header and footer rule, rows distributed to fit | same |
| Footer | rule, then 3-4 lines: split + metric, interval method + source, report link | same, smaller |
| Video | 1080 x 1350 (4:5), safe area 72 px | 1920 x 1080 only if functionally better |

- Components (all in `theme.Canvas`): `stamp()`, `header(kicker, title, subtitle)`, `footer(lines)`, primitives for text,
  rounded rectangles, lines, markers, arrows; figure-level helpers (`strip`, `dumbbell`, `label_block`) live in `figs.py`.
- Brand: "ondevice-med-ai | EXP-001" right of the kicker, in ink 2, small. No logo for now.
- Stamps: prototype band "PROTOTYPE - DEV SPLIT - not the headline results" (ink band, light text). Holdout images carry no prototype
  band but state "Holdout split, official run" in the footer; dev images in appendix state "Development split".
- Footer must contain: split (and what it contains), metric and unit, interval method, source (`omai report results.json`),
  repository reference. repository: `github.com/MatteoLai/ondevice-med-ai`.

## Marks and labelling rules

- Direct labels on every row/point; legends only where a colour/shape key is unavoidable, in one line (shape key under scatter plots).
- Marker shapes: A circle, B-text diamond, B-OCR square, C triangle. Hollow marker = scan. Reserve one more shape per new family.
- Thin marks, 2 px rounded gaps between stacked segments, no dual axes, no 3D, no gradients, recessive grid (`#E6E6E2`).
- Bars start at zero; dot/strip plots may start above zero but then say so ("strip scale 65-100%").
- Every figure states: split, metric, unit, denominators, interval method, failed jobs, critical errors (for accuracy).
- Never show a rank number, a medal, "best", or bold the maximum. Titles ask a question or describe the content.

## Accessibility

- Contrast: text >= 4.5 : 1 (ink 17.2, ink 2 7.9, muted 4.8); graphic marks >= 3 : 1.
- Identity never by colour alone (shape + label). Colour-blind check: validator above.
- Alt text for each published image: one sentence for the question + the numbers in a table in the report (every figure has a table twin).

## Phone-width check (method)

1. Render the social PNG at 1080 px width. 2. `theme.phone_check(path, dir)` downsamples it to **390 px** width with Lanczos
(`checks/*_390px.png`). 3. Open the 390-px file at 100%: titles, row labels and the main values must be readable; footers may be
barely legible but must not collide. 4. Fail the figure if any label overlaps, any main value is cut, or a stamp/footer is missing.
Known limitation on the prototypes: the interval strips in Figure 1 are visible but small on a phone; the numbers carry the message.

## Reuse in future experiments

`theme.py` (identity), `figs.py` (figure functions) and `omai_data.py` (readers) contain no EXP-001-specific text except the
`CONFIGS` table, the footers and the figure titles; new experiments add a `configs` module and figure specs. See RENDERING_ARCHITECTURE.md.
