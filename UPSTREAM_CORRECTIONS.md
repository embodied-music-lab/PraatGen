# EML library corrections found from PraatGen

Maintainer-only. Not shipped to users.

The PKB carries flattened copies of the EML Praat Tools sources. Verified
defects are fixed in the PKB copy and logged here, for reconciliation against
the live plugin.

Each entry gives the procedure, the defect, the verified fix, and the evidence.
Each entry states whether it has been applied to the PKB copies.

The PKB copies were replaced on 28 November 2026 (PraatGen 3.0.0) with the
current `plugin_EML_StatsGraphs/` sources: 20 files, each copied verbatim apart
from a 5-line PKB block after the header comment. Every fix still needed was
re-applied to the new bodies and marked `# Provenance: PraatGen-only edit`.
"Current source" lines below are lines in the plugin source files
(`graphs/eml-graph-procedures.praat`, `graphs/eml-draw-procedures.praat`,
`scripts/eml-batch-process.praat`, `stats/eml-output.praat`,
`stats/eml-extract.praat`); "PKB" lines are lines in the PKB copy after the
sync. The edits are scripted in `release3/pkb_sync_probes/apply_pkb_fixes.py`
and probed in a real Praat 6.6.30 (`release3/pkb_sync_probes/`).

---

## 1. Reversed-axis tick placement draws no scale

**Procedures:** `@emlDrawAlignedMarksBottom`, `@emlDrawAlignedMarksLeft`,
`@emlDrawAlignedMarksRight`
**Current source:** `eml-graph-procedures.praat` 3.32. Bottom: procedure 3200,
step computed at 3219, loop start 3231. Left: 2983, 3010, 3027. Right: 3084,
3109, 3124. No bound normalization at entry. `@emlComputeNiceStep` (2051) keeps
its `if .range <= 0` guard (2060).
**Status: APPLIED to the PKB copies, 23 September 2026. Re-applied in the
28 November 2026 sync** (PKB `eml-graph-procedures.txt` 3019, 3129, 3254).
**Found:** 23 September 2026, PraatGen 1.1.1 work

A caller that passes a descending range gets no tick marks and no axis value
numbers, on either axis, with no error. `@emlComputeNiceStep` receives
`.xMax - .xMin`, which is negative, trips its own `if .range <= 0` guard and
returns a step of 1. The placement loop then starts above its end condition:

    .xPos = ceiling (.xMin / .xStep) * .xStep     ; 3000
    while .xPos <= .xMax + .xTol                  ; 3000 <= 200 — false

**Fix:** normalize the bounds at procedure entry.

    procedure emlDrawAlignedMarksBottom: .xMin, .xMax, .targetTicks, .useMinor
        if .xMax < .xMin
            .swap = .xMin
            .xMin = .xMax
            .xMax = .swap
        endif

Same shape in `@emlDrawAlignedMarksLeft` and `@emlDrawAlignedMarksRight` for
`.yMin` / `.yMax`. All three siblings need it; the Right variant is used by
dual-axis panels.

**`@emlComputeNiceStep` needs no change.** With the bounds normalized the range
it receives is already positive. Its `range <= 0` guard stays as the defensive
branch it was written to be.

**Applying `abs()` in the step computation instead does not work.** Verified:
the rendered panel is byte-identical to the unfixed one. The loop is the blocker.
`abs()` is not the fix for item 2 either — see there.

**Evidence.** Praat 6.6.30 full, 300 dpi, `Select inner viewport: 1, 5, 1, 4`,
`Font size: 10`, `Axes: 3000, 200, 1000, 200`, ticks via the two procedures,
counting pixels below mid-grey:

    6.6.30  ascending   17286 -> 17286   patch is a no-op on ascending input
            descending  10197 -> 17286   fixed, matches ascending exactly
    7.0.02  ascending   19890 -> 19890   unchanged
            descending  10467 -> 19890   fixed, matches ascending exactly

    Right variant, 6.6.30:  ascending 11400, descending 11400 after the patch

The 17286 / 19890 split is the default typeface, not the build: with the font
unset, 6.6.30 fell back to a serif face and 7.0.02 to a sans face. Naming the
font makes the two builds pixel-identical — `Times` gives 17286 on both,
`Helvetica` gives 19890 on both. Each build's descending panel matches its own
ascending control either way.

`One mark bottom:` and `One mark left:` place correctly on a descending axis
under bare Praat, so the placement primitive is sound and only the loop bounds
need normalizing.

---

## 2. Scatter marker radius goes negative on a descending x range

**Procedure:** `@emlDrawScatterPlot`
**Current source:** `eml-draw-procedures.praat` 1.26, `@emlDrawScatterPlot` at
4655: `.markerRadius`, `.xRange`, `.radiusWorld` at 4822-4824 and `.markerHalfIn`
at 4829-4831. `eml-graph-procedures.praat`: `@emlDrawMarker` at 4397 (skips
`.halfIn <= 0` at 4427; its `Paint circle (mm):` fallback passes
`.halfIn * 25.4` at 4455); `@emlSetAlphaDotGeometry` at 6830;
`@emlDrawAlphaDot` at 6899 with `Paint circle:` fallbacks at 6914 and 6932.
**Found:** 23 September 2026, PraatGen 1.1.1 work
**Status: APPLIED to the PKB copies, 28 September 2026. Re-applied in the
28 November 2026 sync, adapted to the current structure:**
- `@emlDrawScatterPlot` computes `.markerHalfIn = abs (.radiusWorld /
  emlPatWorldPerInchX)` when `emlPatWorldPerInchX <> 0` (PKB
  `eml-draw-procedures.txt` 4858-4862), which is `.markerRadius` times the inner
  viewport width on either axis direction.
- `@emlDrawMarker`'s mm fallback passes `2 * .halfIn * 25.4`, a diameter (PKB
  `eml-graph-procedures.txt` 4529-4530).
- `@emlSetAlphaDotGeometry` publishes `.dotDiamMM = 2 * abs (.dotHalf /
  .wuPerInchX) * 25.4` (PKB 6926, 6964), and both fallbacks in
  `@emlDrawAlphaDot` draw with `Paint circle (mm):` at that diameter (PKB 7003,
  7023).

Probe, Praat 6.6.30 Linux, `@emlDrawScatterPlot` on a 12-point table (EPS
output). Ungrouped, every reversal gives 12 markers of one size (radius
38.88 EPS units, as ascending). Upstream source: 0 markers for x reversed and
both reversed, 12 markers at half the radius (19.44) for y reversed. Direct
`@emlDrawMarker` with y reversed: radius 30.0 fixed, 15.0 upstream. Direct
`@emlDrawAlphaDot` fallback with x reversed: draws at 38.88 fixed; upstream
stops with `Argument "Radius" must be greater than 0.0.` Ascending output is
byte-identical to upstream. Sprites cannot be probed on Linux.

    .markerRadius = emlSetAdaptiveTheme.markerSize * .sizeScale
    .xRange = .axisXMax - .axisXMin
    .radiusWorld = .markerRadius * .xRange

The bounds come from the caller at lines 1915–1916; `@emlComputeAxisRange` runs
only when both are zero. A descending range makes `.radiusWorld` negative, and
the outcome then depends on the marker branch at line 2000:

- **Alpha sprites present** — `@emlDrawAlphaDot` draws through
  `Insert picture from file:`, which accepts inverted bounds. On macOS the
  sprites draw at the correct position and size on every axis direction
  (probe result below), so this branch is correct.
- **Sprites absent** — `Paint circle:` receives the negative value and the
  script stops with `Argument "Radius" must be greater than 0.0.`

`@emlDrawAlphaDot` inherits the same value through `.stampHalfX` in both of its
fallback branches.

**Fix: move the marker to `Paint circle (mm):`.** `abs()` does NOT work and
must not be used here — see below.

The library already has this convention. `@emlDrawSpaghettiPlot` sets
`.dotSize = emlSetAdaptiveTheme.markerSize * 1.5` with a floor of 1.0 and
passes it to `Paint circle (mm):`. `@emlDrawJitteredPoints` documents its
`markerSize` argument as "point diameter in mm." The theme computes
`.markerSize = max (0.4, min (1.2, .baseUnit * 0.25))`, already a
millimetre-scale quantity. The scatter path is the outlier: it multiplies that
value by the world x-range.

**Why `abs()` is wrong.** It makes `.radiusWorld` positive, so the script stops
aborting — and the value is still a world radius, which `Paint circle:`
suppresses on a descending x-axis. The result is a chart with a box and no
markers, silently. That converts a loud failure into the exact silent failure
this work exists to prevent.

**Evidence.** Praat 6.6.30 full, 300 dpi, `Select inner viewport: 1, 5, 1, 4`,
`Font size: 10`, two dots, counting pixels below mid-grey:

    ascending, world radius 42          10423   dots drawn
    descending, abs() giving +42         8400   box only, no dots, no error
    descending, Paint circle (mm): 3    10366   dots drawn
    ascending,  Paint circle (mm): 3    10367   dots drawn

**Decision and applied fix.** Marker size does not track the axis range now.
The world radius divided by world units per inch is `.markerRadius` times the
inner viewport width in inches, whatever the axis range. So the millimeter
form can reproduce today's physical size exactly, and `.sizeScale` keeps its
meaning. The PKB copy now does this:

- `@emlSetAlphaDotGeometry` publishes `.dotDiamMM = 2 * abs (.dotHalf /
  .wuPerInchX) * 25.4`, the one source for the native dot size.
- The two native branches of the scatter loop and both fallbacks in
  `@emlDrawAlphaDot` draw with `Paint circle (mm):` at that diameter.
- The sprite geometry is unchanged. It draws correctly on reversed axes
  on macOS (see the probe result below).

Rendered through the full `@emlDrawScatterPlot` on 6.6.30 and 7.0.02: the
ascending chart is pixel-identical before and after the patch (27489 dark
pixels both). Reversed x, reversed y and both reversed all draw every marker
at the same size, grouped and ungrouped.

**For the plugin.** The live plugin reaches the same markers through
`@emlDrawMarker`. The same reasoning gives the fix there: compute `.markerHalfIn`
as `.markerRadius` times the inner width (never negative), and have the
circle fallback pass `2 * .halfIn * 25.4` as the diameter.

**Reachability.** `@emlGraphsWorkflow` swaps `scatterXMin` and `scatterXMax`
when they descend (`eml-graphs-form.txt` 5159-5166), along with five sibling
ranges, before dispatching at 5407. The menu path is therefore safe. A direct
call to `@emlDrawScatterPlot` is not, which is what a generated script makes.

**Two scatter procedures now exist.** The PKB copy of `@emlDrawScatterPlot`
and the live plugin's version differ in how they handle a descending range and
in how they draw markers. Any patch to the PKB copy creates a third version.
The reconcile has to pick one behavior for both trees.

**Upstream state, EMLPraatTools b4f2db98 (26 September 2026).** The live plugin
has moved on from the PKB copy, and the defect has changed shape there:

- The menu now **refuses** a descending range (`@emlGraphsAxisPairRefusal`,
  `eml-graphs-form.praat` 1913) instead of swapping it. Direct calls still
  reach `@emlDrawScatterPlot` unguarded; the radius arithmetic is unchanged
  (`eml-draw-procedures.praat` 4822-4824).
- On Linux, markers now go through `@emlDrawMarker`. The scatter divides by
  `emlPatWorldPerInchX` only when it is positive, so on a descending x the
  negative world radius is passed through as `.halfIn`, and `@emlDrawMarker`
  skips any `.halfIn <= 0` without counting it. On a descending y only,
  `.sy < 0` sends the marker to its `Paint circle (mm):` fallback, which passes
  `.halfIn * 25.4` — a radius — as the diameter.
- Rendered, 6.6.30 full, Helvetica 10, three dots, dot pixels above a box-only
  baseline: ascending 5399; x descending 0; y descending 1339 (area 0.248 of
  ascending, i.e. half the diameter); both descending 0.
- The sprite path cannot be tested on Linux. The plugin's own platform gate
  (`@emlInitAlphaSprites`, 6589-6653) records that `Insert picture from file:`
  draws nothing on Linux builds, and disables sprites there. The PKB copy
  predates that gate.
- Sprite path on macOS: correct on all four axis directions. Each sprite sat
  on its data point at the size of a `Paint circle (mm):` reference, with
  `.stampHalfX` and `.stampHalfY` negative on the reversed axes. Provenance:
  `eml_sprite_probe.praat`, Ian Howell's Mac, 8 Oct 2026.
- The tick procedures (entry 1) are unpatched upstream.

---

## 2b. Gridlines draw nothing on a descending range

**Procedures:** `@emlDrawGridlines`, `@emlDrawHorizontalGridlines`,
`@emlDrawVerticalGridlines`
**Current source:** `eml-graph-procedures.praat` 2416, 2501 and 2550; no swap at
entry; loop starts at 2444, 2514, 2453 and 2559.
**Status: APPLIED to the PKB copies, 28 September 2026. Re-applied in the
28 November 2026 sync** (PKB `eml-graph-procedures.txt` 2424, 2521, 2577).

Same loop shape as entry 1, same fix: normalize the bounds at entry. Before the
patch a y-descending scatter lost its horizontal gridlines with no error. After
it, gridlines draw on every axis direction. Unpatched upstream.

## 2c. Sprites on Linux

**Procedure:** `@emlInitAlphaSprites`
**Current source:** `eml-graph-procedures.praat` 6645-6648: `if not (macintosh or
windows)` / `emlAlphaSpritesInitialized = 1` / `goto SPRITES_INIT_DONE`.
**Status: PARTLY fixed upstream; PKB edit re-applied 28 November 2026.**
Upstream `@eml_csvQuote` (2130-2139) folds each cell to ASCII, then quotes and
doubles it only when it holds a comma, a double quote or a newline, so most
text cells are written bare:

    procedure eml_csvQuote: .s$
        @emlAsciiFold: .s$
        .folded$ = emlAsciiFold.result$
        if index (.folded$, ",") > 0 or index (.folded$, """") > 0
        ... or index (.folded$, newline$) > 0
            .result$ = """" + replace$ (.folded$, """", """""", 0) + """"
        else
            .result$ = .folded$
        endif
    endproc

**PKB edit (`pkb/eml-output.txt`, `@eml_csvQuote`):** every cell that isn't
a number is quoted, with inner quotes doubled; a cell that is a number stays
bare. Evidence for the quoting: Praat 6.6.30 barren, 28 Nov 2026,
`@emlCSVInit`, `@emlCSVAdd`, `@emlCSVAddStr` and `@emlExportStatsCSV` wrote
`"voice data","descriptives","Soprano","","mean",523.25` and
`"voice data","t-test","A vs B","","method","Welch, two-sided"`; Praat's
`Read Table from comma-separated file` read 3 rows back with the values intact.

The PKB edit of 27 November 2026 applied to a procedure that no longer exists.

The original defect: the row writer joined its eight text fields (table, data column, group
column, both group names, test, effect type, effect label) with bare commas.
A column or group name holding a comma shifted every later column, and a
name holding a double quote broke the quoting of the row. This breaks the
PraatGen rule for CSV text fields (Rule 27).

**Fix:** each text field is written in double quotes, with every quote
inside it doubled: `.q$ + replace$ (.text$, .q$, .qq$, 0) + .q$`, where
`.q$` is `""""` and `.qq$` is `""""""`. The numeric fields are unchanged.

**Evidence:** Praat 6.6.30 barren, 27 Nov 2026. Two rows through
`@emlCSVInit`, `@emlCSVAddRow` and `@emlExportStatsCSV`, with the names
`F0, Hz`, `Smith, Jo`, `say "hi"`, `chantée`, `a—b` and `歌`. Fixed: Python's
csv module reads 20 columns in every row and every name exactly; Praat's
`Read Table from comma-separated file` reads 2 rows of 20 columns, with the
commas kept and the double quotes deleted, as Praat's CSV reader does with
any quote. Unfixed: Python reads 22 columns in the first row, and Praat
stops with "Row 2 incomplete."

**PKB edit, 4 December 2026 (`@eml_csvQuote` and `@eml_csvAppend`):**

- `@eml_csvQuote` no longer folds the cell to ASCII. PraatGen scripts call it
  for their own CSV rows (Rule 27) and set `Text writing preferences: "UTF-8"`,
  so file names and labels are written intact.
- Its number test reads the whole cell:
  `index_regex (.s$, "^[-+]?([0-9]+\.?[0-9]*|\.[0-9]+)([eE][-+]?[0-9]+)?$")`.
  Praat's `number ()` reads a leading number, so `number ("3rd take, final.wav")`
  is 3 and `number ("95% CI")` is 0.95 (6.4.39). With `number ()` as the test,
  such a cell stayed bare, and one holding a comma split its row. This applies
  upstream too wherever a label can start with a digit.
- `@eml_csvAppend` folds each of its six cells with `@emlAsciiFold` and then
  quotes it, so the statistics export still writes ASCII, as upstream does
  (`eml-output.praat` has no `Text writing preferences` line).

Evidence: Praat 6.4.39, 4 Dec 2026, in the run folder
`run68_csv_quoter_3.1.4/sandbox`.

---

## 6. `eml_isMissingToken` copied into the PKB

**Procedure:** `@eml_isMissingToken`
**Current source:** `eml-extract.praat` 2.0, defined at 4148:

    procedure eml_isMissingToken: .s$
        .isMissing = 0
        .low$ = replace_regex$ (.s$, "([A-Z])", "\l\1", 0)
        if .low$ = "na" or .low$ = "n/a" or .low$ = "n.a." or .low$ = "nan"
        ... or .low$ = "null" or .low$ = "nil" or .low$ = "-" or .low$ = "--"
        ... or .low$ = "." or .low$ = "?" or .low$ = "missing"
        ... or .low$ = "--undefined--" or .low$ = "undefined"
            .isMissing = 1
        endif
    endproc

**Status: FIXED upstream. No PKB edit after the 28 November 2026 sync.** The
22 October 2026 PKB addition copied this procedure from the plugin into a
v1.4 copy of `eml-extract.txt` that lacked it. The synced copy carries the
plugin's own definition and the addition is gone.

---

## 7. `emlDrawLMMForest` removed from the PKB copy

**Procedure:** `@emlDrawLMMForest`
**Current source:** `eml-draw-procedures.praat` 1.26, 7655 to the end of the file.
**Status: PraatGen-only removal, 28 November 2026.** The procedure reads
`emlLMM.*`, `emlWaldCI.*` and `emlModelMatrix.*` globals from `eml-lmm`,
`eml-linalg` and `eml-optimizer`, which the author excluded from the PKB. The
PKB copy of `eml-draw-procedures.txt` carries a `# Provenance: PraatGen-only
edit` line at the spot (7669). The file's header comment (lines 42-45, 62-63)
and the comment at 433 still name the procedure, as in the source.

---

## 8. `emlCheckPlausibility` restored to the PKB copy

**Procedure:** `@emlCheckPlausibility: .value, .lowerBound, .upperBound, .measureName$, .unit$`
**Current source:** none. `graphs/eml-graph-procedures.praat` 3.32 has no
procedure of that name and no mention of it; its v2.3 history line no longer
lists it.
**Origin:** the PraatGen 2.2.7 copy's header records it as one of the "New
procedures from KB" (PraatGen's knowledge base) merged in the v2.3
reconciliation of the plugin and KB branches. PraatGen Rule 30 pointed to it
through 2.2.7.
**Status: PraatGen-only addition, 28 November 2026.** Restored verbatim from
the 2.2.7 copy, after `@emlCheckChannels` (PKB line 4851), with a
`# Provenance: PraatGen-only edit` block. Rule 30's pointer is restored. The
edit is scripted in `apply_pkb_fixes.py`.
**For the plugin:** add it back, or tell PraatGen which procedure replaces it.

---

## 9. Six UX helper procedures added to `eml-core-utilities.txt`

Added to the PKB copy on 1 December 2026, in a block headed "PRAATGEN
ADDITIONS: UX HELPERS (APPENDIX_F)" before the file's closing banner. The
plugin source doesn't have them.

- `@emlProposeName: .scriptID$, .inputPath$, .extension$` returns `.result$`,
  an output file name of the form scriptID_identifier_YYYY-MM-DD.extension.
- `@emlInfoRule`, `@emlInfoSection: .title$`, `@emlInfoLine: .label$, .value$`
  and `@emlInfoBar: .done, .total, .width` print the Info window house style
  of APPENDIX_F S8D.
- `@emlSetSpeakerDefaults: .category` sets the calling script's
  `formantCeiling` from the speaker category of APPENDIX_F S2B.

`@emlInfoLine` puts two spaces after a label of 22 characters or more
(4 December 2026). Before that a label that filled the pad ran into its
value: "Lowest expected F0 (Hz)100". Evidence: Praat 6.4.39, in the run
folder `run70_run_found_hardening_3.1.6/sandbox`.

APPENDIX_F printed these under names without the `eml` prefix. It now names
the library procedures and prints no procedure bodies.

**For the plugin:** take the six procedures into `eml-core-utilities.praat`,
or tell PraatGen where they belong.

---

## 10. `noprogress` removed from two commands in `eml-batch-process.txt`

Changed in the PKB copy on 1 December 2026. `To Intensity` and
`To PowerCepstrogram` open no progress window (windowed Praat 6.6.30, a
240-second Sound), so the prefix does nothing in front of them. The house
rule puts `noprogress` only on commands that open the window.

- `intId = noprogress To Intensity: 100, 0.0, "yes"` is now
  `intId = To Intensity: 100, 0.0, "yes"`.
- `cepId = noprogress To PowerCepstrogram: 60, 0.002, 5000, 50` is now
  `cepId = To PowerCepstrogram: 60, 0.002, 5000, 50`.

The results don't change.

**For the plugin:** make the same two edits in `eml-batch-process.praat`.

Six lines in three other library files called a command that opens the
window without the prefix. The PKB copies gained it on 1 December 2026:
`To Pitch (filtered autocorrelation)` twice in `eml-graph-procedures.txt`
(`emlConvertForGraph`) and twice in `eml-graphs-form.txt`, and
`To Pitch (filtered autocorrelation)` and `To PointProcess (periodic, peaks)`
in `eml-vibrato-procedures.txt` (`emlVibratoPitchSetup`). The results don't
change. **For the plugin:** make the same six edits.

---

## 11. Batch robustness in `eml-batch-process.txt`, and `.fired` on `@emlCheckPlausibility`

Changed in the PKB copies on 1 December 2026. Each edit in the batch file is
marked `Provenance: PraatGen-only edit, 1 December 2026`.

**Five procedures added** after `@emlEnsureOutputFolder`:

- `@emlStripTrailingSeparators: .path$` returns `.result$`.
- `@emlLastPathComponent: .path$, .fallback$` returns `.result$`.
- `@emlCheckInputFolder: .folder$` returns `.result$` and `.exists`. It
  creates nothing.
- `@emlReadChecked: .path$, .type$` returns `.ok` and `.id`. It is the guarded
  Sound read the main body carried inline, for any object type.
- `@emlAddFlag: .flags$, .code$` returns `.result$`.

**The main body, same results:** the two inline separator loops and the
folder-name step call the procedures, and the Sound read calls
`@emlReadChecked`.

**The main body, new behavior:**

- The sound folder, and the TextGrid folder when TextGrids are used, must
  exist. A missing one stops the run before the file list with "The sound
  folder does not exist:" (or "The TextGrid folder does not exist:"), the
  path, and "Check the spelling of the path. No audio has been read and
  nothing has been written."
- The TextGrid read is guarded. A TextGrid that can't be read gives a row
  with status "FAILED: TextGrid unreadable", and the batch goes on. Before, a
  corrupt TextGrid stopped the batch and no CSV was written.
- A sound file with no TextGrid gives a row with status "SKIPPED: no
  TextGrid". Before, it left no row.
- The CSV has a `flags` column after `status`. Each warning printed for a
  row adds one code, joined by ";": `mean_F0_out_of_range`,
  `mean_F0_undefined`, `jitter_high`, `jitter_undefined`, `shimmer_high`,
  `shimmer_undefined`, `HNR_out_of_range`, `HNR_undefined`,
  `CPPS_out_of_range`, `CPPS_undefined`, `mean_intensity_out_of_range`,
  `mean_intensity_undefined`, `near_fac_range_end`, `near_rcc_range_end`,
  `near_cpps_window_end`, `above_highest_expected_F0`. A reader that counts
  columns by position has to move one to the right.
- The unreachable "Unknown channel handling" exit removes the Sound, the
  results Table and the file list before it stops.

**Comments:** `@emlEnsureOutputFolder` says it is for output folders only.
Two comments said a failing `nocheck` can corrupt the next assignment; that
does not reproduce on Praat 6.6.30 or 6.4.39, and both sentences are gone.

**`@emlCheckPlausibility` (entry 8), in `eml-graph-procedures.txt`:** returns
`.fired`, 1 whenever it printed a warning line. Its header said it does
nothing on an undefined value; it prints "returned undefined" and leaves
`.inRange` at 1. The header now says so. `.inRange` is unchanged.

**`@emlProposeName` (entry 9)** calls `@emlLastPathComponent`. Its results
are the same on the thirteen paths tested.

Evidence: `gptport_eval/runs/run09_library/`, on Praat 6.6.30 and 6.4.39: the
procedures on a path table and on good, corrupt, empty and mistyped files,
and the whole script before and after on one test folder.

**For the plugin:** take the edits into `eml-batch-process.praat`, or tell
PraatGen which to drop.

---

## 12. `eml-batch-process.txt`: a segment of digital silence is not given to `Get CPPS`

Changed in the PKB copy on 1 December 2026.

**Defect:** with CPPS ticked, a file or labeled interval whose samples are
all exactly zero ends Praat 6.6.30 at `Get CPPS` (fit "Robust") with
"Assertion failed ... median_common.h at line 369". `nocheck` doesn't catch
it. The batch dies and no CSV is written. Praat 6.4.39 returns 0, which the
0-25 dB check accepts.

**Fix:** before `To PowerCepstrogram`, `Get absolute extremum: 0, 0, "None"`
on the segment. At 0 the CPPS is left undefined, the PowerCepstrogram is not
made, and the existing check prints "CPPS returned undefined." and sets the
`CPPS_undefined` flag.

Evidence: `gptport_eval/runs/run10_cpps_silence/`. A Sound that is silent
only in part does not crash. `Get peak prominence` with the same fit crashes
the same way.

**For the plugin:** take the guard, and report the crash to the Praat
authors.

---

## 13. `eml-batch-process.txt`: pitch limits and their guards

Changed in the PKB copy on 1 December 2026.

**Dialog:** a "Lowest expected F0 (Hz)" field, default 85. At the default
every floor is canonical and every measure value is what it was.

**Limits, each named once:** the pitch top is twice Highest expected F0 when
that is above 400 Hz; the cross-correlation ceiling is Highest expected F0
plus 10% for vibrato when that is above 600 Hz. Each pitch floor (50 and
75 Hz) comes down to Lowest expected F0 divided by 1.07 when that is below
it, so the stated value clears the floor by 7%; the header says so. The
jitter and shimmer longest period (0.02 s) follows the cross-correlation
floor, and the lower end of the mean-F0 plausibility range (50 Hz) follows
the filtered autocorrelation floor. The Harmonicity pitch floor, the CPPS
settings and the Intensity floor never move. The shortest analyzable segment
follows the pitch floors: 3 / floor for filtered autocorrelation, 2 / floor
for raw cross-correlation (measured, Praat 6.6.30 and 6.4.39).

**Guards:** `@emlWarnNearRangeEnd` (within 10% of either end of every range)
is replaced by `@emlWarnAboveHalfTop`, `@emlWarnNearFloor`,
`@emlWarnNearCeiling` and `@emlWarnNearSearchRange`. The filtered
autocorrelation track is guarded at half its pitch top and within 7% of its
floor. The cross-correlation track is guarded within 10% of its ceiling and
7% of its floor, on its own extremes; the old call passed it the filtered
autocorrelation extremes whenever Mean F0 was ticked. Each warning names the
limit, prints the measured value and gives the remedy. The separate
stated-range warning is gone: whenever it would have mattered, the
half-pitch-top guard fires with the same remedy.

**Flags:** `near_fac_range_end`, `near_rcc_range_end` and
`above_highest_expected_F0` become `above_half_pitch_top`,
`near_pitch_floor`, `near_jitter_shimmer_ceiling`,
`above_jitter_shimmer_ceiling` and `near_jitter_shimmer_floor`.
`near_cpps_window_end` stays, and `near_hnr_floor` is new: the same guard
on the 75 Hz Harmonicity floor.

Evidence: `gptport_eval/runs/run11_limits/`.

**For the plugin:** take the edits, or tell PraatGen which to drop. The R
validators that pin the literal floors in the pitch commands will need the
named settings.

## 14. `eml-batch-process.txt`: pitch track lines in a PITCH TRACKS section

Added to the PKB copy in a PITCH TRACKS section after the header, in its
present place since 3 December 2026:

    # Pitch track facPitchId: filtered autocorrelation; purpose: vocal-fold vibration frequency; recommended
    # Pitch track rccPitchId: raw cross-correlation; purpose: voice analysis; recommended

Each line declares one Pitch object the script creates: its method, its
purpose, and whether that pairing is the one the Praat manual recommends or
the user's choice (`RULES_PLANNING.md` Rule 22B, "Pitch track declaration").
Comment lines only; no code changes.

**For the plugin:** take the two lines, or tell PraatGen to drop them.

## 15. Three procedures added to `eml-core-utilities.txt`

Added to the PKB copy on 1 December 2026, in the block "PRAATGEN ADDITIONS:
DEMO WINDOW AND TEXT HELPERS". Each body was printed in a knowledge file
under a name with no `eml` prefix. The knowledge files now call the copies
and point to the library.

- `@emlIsVowelPhoneme: .phon$` (from BEST_PRACTICES_AUTO_TEXTGRID_ANNOTATION
  5.5).
- `@emlDrawDemoButton: .x1, .x2, .y1, .y2, .bgCol$, .borderCol$, .textCol$,
  .label$` (from BEST_PRACTICES_DEMO_WINDOW section 9).
- `@emlDrawWaveformInDemo: .soundId, .x1, .y1, .x2, .y2, .tStart, .tEnd,
  .colour$` (from BEST_PRACTICES_DEMO_WINDOW section 4).

Evidence: `gptport_eval/runs/run18_library_examples_groups_1_2_4/tests/`.

**For the plugin:** add the three procedures, or tell PraatGen which to drop.

## 16. Six behavior changes in `eml-batch-process.txt`, `eml-result-writer.txt` and `eml-graphs-form.txt`

Made in the PKB copies on 2 December 2026. Ian approved each change and its
wording on 30 November 2026.

In `eml-batch-process.txt`:

- Three TextGrid skips now leave a row, like the missing-TextGrid skip: status
  "SKIPPED: tier not found", "SKIPPED: point tier" and "SKIPPED: no target
  label". Before, the file was missing from the CSV.
- An interval that starts before the sound or ends after it gets a failed row
  (status "FAILED: interval outside the sound", with its interval columns) and
  the Info line "  FAILED: segment N lies outside the recording — not
  analysed." Before, `Extract part:` padded it with silence and the measures
  were taken partly from that silence.
- The STOP line reports the number of files in the Start/End range
  (`nFilesInRange`). Before, it reported the number of files in the folder.
- The "Clear Info window" box reads `clear_Info_window`, so it keeps its tick
  when the dialog comes back after Standard. Before, it came back unticked.

In `eml-result-writer.txt`:

- The `@eml_vocabCheck` error no longer points to
  `validate/v17_broom_parity.R`, which the plugin doesn't ship.

In `eml-graphs-form.txt`:

- `@emlGraphsPitchRangeRefusal` refuses a pitch floor of 0 or less ("Pitch
  floor (x) must be above 0." / "Enter a pitch floor above 0."). Before,
  `To Pitch (filtered autocorrelation)` stopped the script.
- New `@emlGraphsPitchWindowCheck: .sourceId, .floor` refuses a floor that
  needs a longer sound ("Pitch floor (x Hz) needs a sound of at least … s,
  and this one is … s." / "Enter a higher pitch floor."). It is called from
  `@emlGraphsCheckPitchRange` and before the re-conversion on the pitch page.
  Before, the conversion stopped the script.

Evidence: `gptport_eval/runs/run31_library_six_changes/tests/`.

**For the plugin:** take the changes, or tell PraatGen which to drop.

## 17. `emlVibratoScanTextGrid` and `emlVibratoSelectIntervals` removed from the PKB copy

Removed from `eml-vibrato-procedures.txt` on 3 December 2026 at Ian's
direction. `@emlVibratoSelectIntervals` is a pause dialog with one tick box and
one comment line for each labeled interval, and `@emlVibratoScanTextGrid`
exists only to feed it. Ian: the dialog "is never going to be a part of the
eventual plugin and should never be a part of PG". No other procedure, rule or
knowledge file called either one. The dialog also stopped the script with 25 or
more labeled intervals, because Praat allows 50 fields in a pause dialog
(windowed Praat 6.6.30 and 7.0.02, 3 December 2026).

**For the plugin:** nothing to do if the source no longer has them.

## 18. `eml-batch-process.txt`: boxes for the other jitter and shimmer measures

Added to the PKB copy on 3 December 2026 at Ian's direction. The dialog keeps
"Jitter (local)" and "Shimmer (local)" and gains "Other jitter" and
"Other shimmer". The first writes `jitter_local_absolute`,
`jitter_rap`, `jitter_ppq5` and `jitter_ddp`; the second writes
`shimmer_local_dB`, `shimmer_apq3`, `shimmer_apq5`, `shimmer_apq11` and
`shimmer_dda`. Each uses the settings of the local measure. With both new
boxes off, the CSV is the same as before.

The labels can't end in "(all other measures)" after the word Jitter or
Shimmer: Praat names a field's variable from the text before the parenthesis,
so the new box and the local box would share one variable.

Evidence: `gptport_eval/runs/run35_batch_other_measures/tests/`.

**For the plugin:** take the boxes, or tell PraatGen to drop them.

## 19. All graphing removed from the PKB copy of `eml-vibrato-procedures.txt`

Removed on 3 December 2026 at Ian's direction: `@emlVibratoAxisRange`,
`@emlVibratoDrawDualScatter`, `@emlVibratoDrawCoV`,
`@emlVibratoDrawPitchIntensity`, `@emlVibratoDrawSummaryTable` and
`@emlVibratoDrawFigure`, with the drawing section's banner, and the
`.lowerPitchST` and `.higherPitchST` outputs of `@emlVibratoPitchSetup`, which
only the figure read. The five drawing procedures changed `Font size:` in the
middle of a panel (20 typed-in sizes), which PraatGen's font-state rule
forbids. PraatGen draws vibrato figures with the general graphing procedures.
The seven analysis procedures and `@emlVibratoAutoFilename` are unchanged,
apart from the two outputs named above.

Evidence: `gptport_eval/runs/run39_vibrato_no_graphing/tests/`.

**For the plugin:** nothing to do unless the vibrato tool is rebuilt on these
procedures.

## 20. Two corrections: the vibrato pitch setting and a misplaced header

Made in the PKB copies on 3 December 2026 at Ian's direction.

- `eml-vibrato-procedures.txt`, `@emlVibratoPitchSetup`: `To Pitch (filtered
  autocorrelation)` ran with "very accurate" set to "yes". It is now "no", the
  canonical setting (APPENDIX_D section 1A, and `@emlPitchArgsFAC`). The other
  arguments are unchanged.
- `eml-graph-procedures.txt`: `@emlPitchArgsFAC` and its header were inserted
  between the header comment of `@emlSetPanelViewport` and that procedure, so
  the procedure had no header and `@emlPitchArgsFAC` carried two. The
  `@emlSetPanelViewport` header moves down to its procedure. No code line
  changes.

Evidence: `gptport_eval/runs/run40_two_library_corrections/tests/`.

**For the plugin:** take both, or tell PraatGen which to drop.

## 22. `eml-batch-process.txt`: two table procedures added

Added in the PKB copy on 4 December 2026, after `@emlAddFlag`. Each is marked
`Provenance: PraatGen-only edit, 4 December 2026`.

- `@emlNumberCell: .value, .decimals, .missing$` returns `.result$`:
  `.missing$` for an undefined value, otherwise the `@eml_fixed` result.
- `@emlInfoRow: .cells$#, .widths#` prints one row of an Info window table,
  each cell through `@emlPadCell`, and leaves the line in `.result$`. A cell
  past the end of `.widths#` takes the last width.

Each PraatGen script had been writing both for itself. Evidence: Praat 6.4.39,
4 Dec 2026, in the run folder `run69_row_procedures_3.1.5/sandbox`. The batch
script's main body doesn't call them.

## 21. `eml-batch-process.txt`: one sentence removed from the progress comment

3 December 2026. The comment above the progress line (S7A) said when the
script used to print that line. The sentence is removed; the comment states
where the line prints and why. Comment lines only; no code changes.

**For the plugin:** take the edit, or tell PraatGen to drop it.

## 22. `eml-batch-process.txt`: intensity floor and averaging method

16 December 2026. Applied to the PKB copy. The intensity analysis used a fixed
100 Hz pitch floor, and the mean intensity used "dB" averaging. Now
`intensityFloor = min (lowest_expected_F0, canonicalIntensityFloor)`, with
`canonicalIntensityFloor = 100`; `To Intensity` takes it, the minimum-duration
guard uses `6.4 / intensityFloor`, and `Get mean` uses "energy". The comment
that listed the intensity floor among settings that never move no longer
lists it. Evidence: Praat manual, "Sound: To Intensity...", in Praat 6.6.30 (a
floor above the voice's F0 gives pitch-synchronous intensity modulation);
APPENDIX_D S6 names "energy" for any reported level. A 90 Hz pulsed signal,
Praat 6.6.30 and 7.0.02: the energy mean is 73.29 dB with a 100 Hz floor and
73.25 dB with a 50 Hz floor, and the lowest contour value in the voiced
stretch is 67.46 and 69.12 dB.

**For the plugin:** take the edit, or tell PraatGen to drop it.

---

## Praat-level behavior, not a library defect

`Paint circle:` and `Draw circle:` take a radius measured along x and render
nothing on a descending x-axis, with no error, given a positive radius. A
non-positive radius is a separate and loud failure on either axis direction.
Verified with bare Praat commands and no library code. This belongs in the
PraatGen drawing reference rather than in this ledger, and it is recorded here
only to keep the two kinds of finding apart.
