# EXP-001 figure plan

Date: 2026-12-01, revised 2026-12-02 (revision 3, consolidated after two independent reviews and owner decisions). Status: **draft for owner approval**.
Written before any holdout result is opened; prototypes use dev results only and carry the stamp "PROTOTYPE - DEV SPLIT - not the headline results".

## 0. Rules for every figure

- **One scientific question per image**, mapped to protocol questions Q1-Q4. Titles are questions or neutral descriptions.
- **Single source**: `results.json` / `scores/` from `omai report` (ADR-0006). Values the renderer still computes from raw files are listed in DATA_INVENTORY.md as additions to be made to `results.json`; `scripts/omai_data.py` is their reference implementation.
- **Headline metric**: `record_correct`, strict end-to-end, coherent documents, per rendition; 95% cluster bootstrap over contents (6), shown only with >= 5 contents.
- **Latency units (fixed)**. Primary: **seconds per report** = `timing.end_to_end_s` of one document (1-2 pages), median over successful warm jobs (first request after load excluded), coherent documents, per configuration x rendition. Secondary, pre-registered: median over documents of **seconds per printed ground-truth row** (denominator = GT rows of the document, never predicted rows). Report only: per configuration x rendition, an ordinary least-squares fit `time = fixed cost + cost per row x GT rows`, reported as intercept (s; fixed cost: image encoding, prefill, OCR) and slope (s/row; marginal cost per row), descriptive, no interval. The unit is printed on every latency image. The omai report's seconds per page remains in the cost table and is not used in figures.
- **Denominators visible**: ground-truth rows (632 per cell on dev), documents, failed jobs (kept in the strict denominator; `*` on social, listed in the footer by configuration and input).
- **Colour = model** (blue Gemma, orange Qwen, teal deterministic). Second channel: marker shape (A circle, B-text diamond, B-OCR square, C triangle; hollow = scan) and direct labels ("A · Qwen3.5"). Error types and status icons use separate palettes (IDENTITY.md).
- **Sort rules fixed in advance, never by accuracy**: configuration order A-Gemma, A-Qwen, B-text-Gemma, B-text-Qwen, B-OCR-Gemma, B-OCR-Qwen, C; renditions PDF, PNG, scan; accuracy figures grouped by input format. Only Figure 2 is sorted by the value it shows (time), and says "sorted by time, not by accuracy".
- **Highlight rule: none.** No cell tints, winner marks or rank numbers. Structural emphasis only (group bands, threshold zone).
- **No superiority claims beyond the intervals**; overlapping intervals are never a ranking; the cluster count (6) is stated near every primary interval; intervals are not used as formal tests.
- **Scientific variant** 1600 x 900 (or 1000 for dense figures); **social variant** 1080 x 1350: body/footnote/footer text >= 26 px, key values >= 40 px, secondary detail (interval numbers, row counts, fits) in the scientific variant only. Each social PNG is checked at 390 px width, every image inspected.
- **Typography** Inter 4.1 (vendored); repository github.com/MatteoLai/ondevice-med-ai.
- **Holdout switch**: the same specification re-runs on the holdout after the plan is frozen; only data and stamp change.

## Publication QA checklist (applied before every export)

1. Source and split are stated on the image and match the file used (`results.json` sha256 in the graphics manifest); dev images are stamped.
2. Exact denominators: rows, documents, jobs, n per interval; the numbers on the image equal the table twin.
3. Failed-job treatment stated: failed jobs counted in strict accuracy (0 correct), listed per configuration; unscored rows disclosed next to the critical-error bars.
4. Uncertainty wording: interval method and cluster count present; "overlapping intervals: not a ranking"; frontiers and fits labelled descriptive.
5. No superiority claim beyond the displayed uncertainty (no "best", "wins", "faster is better" language; titles are questions).
6. Scope caveats present where relevant: mild simulated scan (not real scanners), targeted anomaly prompt (not a general safety evaluation), single machine, benchmark documents (not clinical cases), shared layouts (no unseen-layout test).
7. Table twin and alt text exist (one sentence + the numbers); text sizes and 390-px check passed; colour is never the only carrier of identity or status.
8. Repository link present; no private paths, no tool or author names.

## Figures

### Figure 0 - Workflow (README 1600x1000, social 1080x1350)
Batch-1 design, no results. Numbered stages 1 Inputs (PDF text layer, PNG page image, scan) -> 2 Pipeline families (A, B-text, B-OCR, C; D as a small dashed "deferred" note, not a lane) -> 3 Evaluation (independent scoring vs ground truth). Pictograms for PDF text layer, page image, scan, OCR, model chip, rules `{ }`, scoring. Family bands are neutral (slate, stone, lavender-grey, grey-teal); blue/orange appear only on model chips, teal only on the deterministic rules node. Explicit input routing (PDF to B-text; PNG and scan to A, B-OCR, C). **One shared OCR-artefact node** in the B-OCR lane with a visible fork to the model and, dashed, to the rules node of C ("same OCR text"). Output bus excludes D.

### Figure 1 - Accuracy by input format (Q3)
Grouped dot + 95% interval strips, groups PDF / PNG / scan, shared 65-100% scale declared in the footer, 12 rows, no empty cells, no tints. Columns: percentage (40 px social), "critical errors" spelled out in the column header, `*` for failed jobs with the list in the footer. Scientific adds interval numbers and correct/GT rows. The video aggregate card uses the same drawing function.

### Figure 2 - Time per report (cost)
Horizontal bars sorted by median seconds per report ("sorted by time, not by accuracy"), thin separators between families, OCR phase tinted inside B-OCR and C bars, IQR whiskers on social as well, failed configurations named in the footer. Scientific adds n, seconds per GT row, and the fixed + per-row fit.

### Figure 3 - Time vs accuracy (Q4)
Scientific: scatter of seconds per report vs `record_correct` for the same configuration x rendition, 95% vertical intervals, Pareto staircases computed **separately per rendition** (PDF-only B-text never dominates PNG or scan arms), local callouts without crossing leaders, `*` for failed jobs; frontiers descriptive only. Social: no scatter; two aligned columns (seconds per report | record_correct) per configuration x rendition, grouped by rendition, no frontier.

### Figure 4 - Where do errors come from? (Q1)
Contrast 1: "Native PDF text vs OCR on the page image (same model)", note "not an OCR-only effect: text reconstruction also differs". Contrast 2 (clean): LLM vs rules on the identical OCR text. Scientific shows both without repeating B-OCR rows (numbered brackets 1 and 2), PNG and scan. Social shows only contrast 2 (PNG and scan blocks).

### Figure 5 - Sensitivity to a mild simulated scan (Q3)
Dumbbell PNG (filled) -> scan (hollow) per configuration with the numeric change in percentage points; title and subtitle state the transformation (slight rotation and noise only). Scientific adds both intervals (pale bars) and the values; no paired interval.

### Figure 6 - Critical error events (Q2)
Error events among scored rows (several can occur in one row), stacked by type ordered by clinical severity (value/name/context, unit, row omitted/invented, reference range), palette >= 4.8:1 on the surface. Flag errors shown on social too. Rows of failed jobs disclosed next to the affected bars ("+32 rows unscored"). Scientific footer explains exclusion.

### Figure 7A / 7B - Anomaly subset (ADR-0007)
7A: faithful copy and row-level detection as tracks with k/n; scientific per input (PDF, PNG, scan); social pooled PNG + scan (labelled, B-text PDF n=40); a dark segment shows silently corrected values (none on dev). 7B: false alarms per coherent document, pooled and labelled with the coherent-document denominators (48 PNG+scan, 24 PDF) and items/documents. Subtitle: "targeted anomaly prompt; not a general safety evaluation". C: not attempted.

### Figure 8 - Documents below 50% (Q2/Q3)
"How often does a document fall below 50% correct?" One deterministic beeswarm dot per coherent document (share of its GT rows correct; failed job = x scored 0%), zone and dashed line labelled "strictly below 50%"; a document at exactly 50% is not counted (stated; two such documents exist on dev). Column header "below 50% k / N". Note: documents have 9 to 32 rows. Threshold fixed in advance. Report table: k below threshold, N, failed, quartiles, ids.

### Figure 10 (scientific/report only) - Layout (Q3)
Strict `record_correct` per layout L1-L4 per configuration x rendition (6 documents per dot, no interval), next to the GritWorks external result (png | low-light, k/24; separate, never pooled), with the note that C's rules were written for these four templates (upper bound for unseen layouts) and that dev and holdout share layouts.

### Figure 11 (scientific/report only) - Blank-page control (Q2)
Result rows and document fields returned for a blank page, per configuration, counts.

### Figure 9 (not prototyped) - Cost table
Load time, first request, OCR time, preprocessing, decode speed, VRAM, RSS, deployment size, failed jobs, truncated requests; seconds per page as in omai report plus the new seconds per report and per row.

## Planned social sequence
Figure 0, 1, 8, 4 (structuring card), 5, 6, 2, 3, 7A, 7B, video. Fixed by the protocol questions, not by how the results look.

## CHANGELOG

### Revision 2026-12-02 (consolidated reviews, owner decisions applied; before any holdout result)
- Figure 0 rebuilt from the review mock-up: numbered stages, pictograms, card depth, family bands, explicit input routing, bus excluding D. Changes to the mock-up: a single shared OCR-artefact node with a visible fork to B-OCR and C (no second "same artefact" box); family band colours neutral and distinct from model colours (blue/orange only on model chips, teal only on the rules node); D as a small dashed note. README and social versions.
- Figure 1 replaced: 7x3 matrix -> grouped dot + interval strips by input format, shared 65-100% scale, "critical errors" in the header, `*` list in the footer, no tints; scientific adds interval numbers and correct/GT rows. Video aggregate card aligned to it.
- Latency: primary unit seconds per report; secondary seconds per GT row (denominator GT rows); report-only fixed + per-row fit. Fig 2: sorted bars labelled "sorted by time, not by accuracy", family separators, OCR phase tinted in B-OCR and C bars, IQR whiskers on social, failed configurations named. Plan, inventory and all latency figures updated (supersedes the earlier seconds-per-page decision; omai report keeps seconds per page in its cost table).
- Figure 3: scientific frontiers computed separately per rendition; local callouts, no crossing leaders; `*` for failed jobs. Social scatter replaced by two aligned columns, no frontier.
- Figure 4: first contrast renamed "Native PDF text vs OCR on the page image (same model)" with the not-OCR-only note; social shows only the identical-OCR-text contrast; scientific shows both contrasts without repeating B-OCR rows.
- Figure 5: dumbbell PNG -> scan with numeric change; "mild simulated scan" and the transformations in the title block.
- Figure 6: new error palette (>= 4.8:1; contrast_check.py and IDENTITY.md updated), ordered by clinical severity; flag errors on social; "error events among scored rows; several can occur in one row"; failed-job rows disclosed next to bars.
- Figure 7 split into 7A (faithful copy and detection as tracks with a silent-correction segment; per input in scientific, pooled and labelled in social) and 7B (false alarms, pooled, with coherent-document denominators); new subtitle wording.
- Figure 8: new title, "strictly below 50%" zone, exactly-50% explanation, k/N column header, deterministic beeswarm, row-count note (9 to 32).
- New scientific/report figures: strict layout table L1-L4 with the GritWorks external result (Figure 10) and blank-page control (Figure 11).
- Publication QA checklist added (section above).
- DATA_INVENTORY.md and RENDERING_ARCHITECTURE.md: list of values currently computed by the renderer that should be added to `omai report` results.json.
- Video redesigned (VIDEO_STORYBOARD.md): light theme, three lanes (C, A Gemma, A Qwen) on PNG, first 8 rows as readable tables with status icons and expected values for errors, whole-document counter, row timing reconstructed from measured request timings and declared on screen, updated selection rule over the three configurations, final aggregate card in the Figure 1 design.
- Earlier entries of this plan (revisions 2026-12-01 and first 2026-12-02 polish) are superseded by the sections above: Figure 7 scientific split by rendition, Figure 8 threshold, Inter and repository URL decisions remain in force.
