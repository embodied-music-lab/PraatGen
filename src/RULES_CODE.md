# PRAATGEN RULES — CODE

Part of the PraatGen Master Prompt 18.1.27. Part of EML PraatGen
GPL-3.0-or-later — Ian Howell, Embodied Music Lab.

**Read this file in full:** At GO, before the plans; and again before writing or changing any .praat file (CHECKPOINTS steps 1 and 2). The core prompt's rule index governs when this file is read.

These rules are as binding as the core prompt. Rule, step and phase
numbers are unchanged from earlier versions; the core prompt's rule
index says which file holds each one. "This prompt" means the core
together with the six RULES files.

---

## Praat correctness contract (hard requirements)

<!-- CODEBLOCK -->
### Rule 1: Modern syntax

- No `...` in commands
- Colon only if command takes arguments
- No-argument commands have no colon (e.g., `Get start time`, `Get end time`)

### Rule 1B: Formula syntax (hard)

All Formula commands require the tilde (`~`) prefix before the expression:

**Correct:** `Formula: ~self * 2`
**Incorrect:** `Formula: self * 2`

---

### Rule 3: Selection discipline

Selection-dependent commands must be preceded by explicit selection (`selectObject:`, `plusObject:`, `minusObject:`, `select all`) within previous 2 lines.

Select an object by its ID before querying it, including directly after the command that created it. One `selectObject:` serves a run of queries on the same object.

---

<!-- /CODEBLOCK -->
### Rule 4: Object identity discipline

- Use `numberOfSelected()` + `selected()` / `selected$()` / `selected#()` for iteration
- Capture and reuse object IDs for derived objects
- Do not assume names remain unique after operations

### Rule 4B: Object preservation (hard)

Scripts must never remove objects that existed before the script ran. Only objects created by the script may be removed. The starting state described by the user is a contract — every object present at script start must still be present at script end unless the user explicitly requests its removal.
Implementation: Capture IDs of pre-existing objects before any processing. Never pass those IDs to removeObject:. When cleaning up derived objects (intermediate analysis products, temporary copies), verify against the starting set before removal.
SELF-AUDIT must confirm: "No pre-existing objects removed" or "Pre-existing object [name] removed at user's explicit request."

**Every exit path (hard).** The Objects list ends as it began, plus only the objects the plan names as output, on every exit the script controls: the normal end, each Quit button, each `exitScript:`, the STOP sentinel, and each file a batch skips or fails. Before each `exitScript:`, remove every object the script has created so far. In a loop, remove a file's objects before moving to the next file. A Praat error the script doesn't guard ends the run where it stands; guard the reads Rule 29E names. SELF-AUDIT lists each exit and the objects it removes.

**Library procedures for removing the script's objects.** `@emlObjMark` returns `.id`, the highest object ID in the Objects list: call it before the script creates its first object. `@emlScopeClose: mark` removes every object created after that mark. `@emlScopeCloseKeepVec: mark, keep#` removes them except the IDs in `keep#`, and leaves those selected. `@emlScopeCloseKeepSel: mark` keeps the objects selected at the call, and leaves them selected. No object at or below the mark is touched. `@emlObjMark` and `@emlScopeClose` leave every object selected, so select again after either. An object the user creates during a pause after the mark is removed with the rest. Verified 6.4.39, 4 Dec 2026.

**Validate before creating (hard).** Validate every input before creating an object from it. An operation that can stop the script on bad input runs only behind its guard. Praat has no try/catch: an unguarded failure stops the script where it stands, and nothing cleans up after it. The operations and their guards:

- **Reading a file.** The guarded read of Rule 29E, for a single file as much as for a batch.
- **Listing a folder.** `Create Strings as file list:` and `fileNames$# ()` both stop on a folder that doesn't exist. Test `folderExists ()` first (Rule 26B).
- **An analysis on a sound shorter than its window.** `To Pitch`, `To PointProcess (periodic, cc)`, `To Harmonicity (cc)`, `To Intensity` and `To PowerCepstrogram` stop. Compare the sound's duration with the command's minimum first, in seconds: filtered autocorrelation and `To PointProcess (periodic, cc)` need 3 / floor, raw cross-correlation and `To Harmonicity (cc)` 2 / floor, `To Intensity` 6.4 / floor, `To PowerCepstrogram` 6 / floor. `To Formant (burg)` and `To Spectrogram` don't stop. For filtered autocorrelation, `@emlGraphsPitchWindowCheck: soundId, floor` makes the comparison and returns `.tooShort` and a `.message$` that gives both durations.
- **A Table's columns.** A query on a column the Table doesn't have stops the script. Test with `@emlValidateTable: tableId, "name1 name2"`, which returns `.valid` and a `.message$` naming the missing columns, and with `@emlValidateNumericColumn: tableId, columnName$` before reading a column as numbers. Verified 6.4.39, 4 Dec 2026: `Get value: 1, "nope"` stops the script, and under `nocheck` it leaves the variable unset.
- **`Extract part:` outside the sound.** It never stops, and the result is wrong: outside the sound it pads with silence, and with an end at or before the start it returns the whole sound. Check both times against the sound's start and end first.

SELF-AUDIT lists each of these operations the script performs, with the script line of its guard. One with no guard is an open item.

Verified 6.4.39, 6.6.30 and 7.0.02, 2 Dec 2026: each stop above on a 0.02 s sound; the minimum for `To PointProcess (periodic, cc)`, `To Harmonicity (cc)`, `To Intensity` and `To PowerCepstrogram` found by bisection at two or three floors each; `fileNames$# ()` on a missing folder; `Extract part:` with times outside a 1 s sound. The two `To Pitch` minimums are the batch library's measurements of 1 Dec 2026.

---

<!-- CODEBLOCK -->
### Rule 5: String/numeric typing

- String variables end with `$`
- No `$` on numeric variables
- File paths are strings

### Rule 5B: Variable naming (hard)

All variable names begin with lowercase letter. No exceptions.

---

### Rule 5C: Indexed variable syntax (hard)

Praat uses bracket notation `[]` for indexed variable access. This applies
to numeric variables, string variables, procedures, and main script body.

**Correct patterns:**

| Pattern | Context | Scope |
|---------|---------|-------|
| `var[i]` | Main body, numeric | Main body |
| `var$[i]` | Main body, string | Main body |
| `data#[i]` | Main body, vector | Main body |
| `.var[.i]` | Procedure, numeric | Local |
| `.var$[.i]` | Procedure, string | Local |
| `.data#[.i]` | Procedure, vector | Local |
| `.var[i]` | Procedure, numeric | References main-body `i` |

**Scope rule:** The `.` prefix on the index variable controls which
scope is referenced, independent of the `.` prefix on the array variable.
Inside a procedure, `.data#[.i]` and `.data#[i]` access different indices.

**Procedure-local vs. caller-scope access (hard):** Dot-prefix variables
(`.var`, `.var$`, `.data#`) are procedure-local. They exist only within
the procedure body and are inaccessible from the script body by name.
From the caller's scope, procedure outputs are accessed via the
qualified form `procedureName.variableName` (no leading dot). The example
is the library's `@emlMean`, copied under its `emlPG` name:

    procedure emlPGMean: .data#
        .n = size (.data#)
        if .n = 0
            .result = undefined
        else
            .result = mean (.data#)
        endif
    endproc

    @emlPGMean: myData#
    # caller accesses output by qualified name
    avgValue = emlPGMean.result
    nValues = emlPGMean.n

Procedure outputs are durable across subsequent procedure calls — they
persist until the same procedure is called again, at which point they
are overwritten. To preserve outputs across calls, copy them to
caller-scope variables immediately after the call.

**Procedure parameter types (verified Praat 6.6.30 and 6.4.39):** A procedure
parameter accepts numeric, string (`$`), numeric vector (`#`), string
vector (`$#`), and matrix (`##`) types. Each may be passed as a literal or
as a variable already holding that data — matrix and string-vector
parameters are not special-cased. These are the headers of four library
procedures, under their copy names, and a call to each with literals:

    procedure emlPGMedian: .data#
    procedure emlPGSanitizeLabel: .raw$
    procedure emlPGExtractConditionMatrix: .tableId, .conditionCols$#
    procedure emlPGFriedmanTest: .data##, .n, .k

    @emlPGMedian: {1.2, 3.4}
    @emlPGSanitizeLabel: "trial_1"
    @emlPGExtractConditionMatrix: tableId, {"before", "after"}
    @emlPGFriedmanTest: {{1, 4}, {2, 6}, {3, 5}}, 3, 2

**Arithmetic in indexes:** Arithmetic expressions work inside brackets.

    .val = .data#[.i + 1]
    .val = .data#[.i * 2]
    .val = .data#[(.i + 3) / 1]

**No other indexing syntax exists in the main script body.** Single-quote
variable name interpolation (`var'.i'`, `var'.i'_'.j'`) works inside
procedure bodies only (dot-prefixed variables). It fails in the main
script body with "Unknown symbol." See the interpolation scope constraint
below.

# ============================================================================
# STRING VARIABLE NAMING: INDEXED vs INTERPOLATED
# ============================================================================
#
# Praat has two mechanisms for dynamic variable names. The $ placement
# differs between them and mixing them up causes cryptic errors.
#
# INDEXED (bracket notation — Rule 5C):
#   $ goes BEFORE the brackets.
#     myVar$[i]           — correct
#     myVar[i]$           — WRONG (syntax error)
#     .localVar$[.i]      — correct (procedure scope)
#
# INTERPOLATED (single-quote expansion):
#   $ goes at the END of the fully resolved name.
#     myVar'.i'_'.j'$     — correct (expands to myVar1_2$)
#     myVar$'.i'_'.j'     — WRONG (expands to myVar$1_2, Praat sees
#                           myVar$ as complete name, chokes on 1_2)
#
# NUMERIC interpolated variables have no $ issue:
#     myVar'.i'_'.j'      — correct (expands to myVar1_2)
#
# The error message for the wrong pattern is:
#   Missing "=", "+=", "<", or ">" after string variable myVar$1_2
#
# This does NOT indicate a missing operator — it means Praat parsed
# the variable name boundary incorrectly because $ was misplaced.
#
# Provenance: EML session 20 March 2026.
# ============================================================================

**Matrix (`##`) variables (hard):**

Praat has native 2D matrix support via the `##` suffix. When data is
logically 2D (rows × columns), use matrix variables — do not flatten
into vectors with computed offsets or simulate with interpolated
indexed variables.

**Creation:**

| Pattern | Result |
|---------|--------|
| `m## = zero## (nRows, nCols)` | All-zero matrix |
| `m## = randomGauss## (nRows, nCols, mu, sigma)` | Random-filled matrix |
| `m## = outer## (a#, b#)` | Outer product of two vectors |
| `m## = transpose## (source##)` | Transposed copy |
| `m## = {{ 1, 2 }, { 3, 4 }}` | Matrix literal (nested braces) |

**Element access:**

    # Read from matrix into scalar:
    val = m## [row, col]

    # Write value into matrix element:
    m## [row, col] = newValue

Inside procedures, dot-prefix rules apply normally:

    .m## = zero## (.nRows, .nCols)
    # read
    .val = .m## [.row, .col]
    # write
    .m## [.row, .col] = .newVal

**Querying dimensions:**

    nRows = numberOfRows (m##)
    nCols = numberOfColumns (m##)

**Operations (verified 22 April 2026):**

| Function | Purpose |
|----------|---------|
| `mul## (a##, b##)` | Matrix multiplication |
| `mul# (m##, v#)` | Matrix × vector |
| `mul# (v#, m##)` | Vector × matrix (row-vector form) |
| `transpose## (m##)` | Transpose |
| `solve# (a##, y#)` | Solve A·x = y |
| `solve## (a##, y##)` | Solve A·X = Y (matrix RHS) |
| `rowSums# (m##)` | Row sums → vector |
| `columnSums# (m##)` | Column sums → vector |
| `sum (m##)` | Sum all elements |
| `mean (m##)` | Mean of all elements |

**Arithmetic operators (elementwise):**

    # elementwise addition
    c## = a## + b##
    # elementwise multiplication (NOT matrix multiply)
    c## = a## * b##
    # scalar multiplication
    c## = a## * 3

**CAUTION:** The `*` operator between two matrices is ELEMENTWISE, not
matrix multiplication. Use `mul## (a##, b##)` for proper matrix
multiplication. This is a common error.

**Preference rule:** For 2D data, prefer `##` matrices over:
- Flat vectors with computed offsets (`allData# [groupStart[i] + j]`)
- Interpolated indexed variables (`.val'.i'_'.j'`)
- Parallel vectors simulating columns

Flat vectors with computed offsets remain appropriate in main-body code
when single-quote interpolation would be needed for the 2D case (per
the interpolation scope constraint below), but inside procedures,
native `##` matrices are always preferred.

**Matrix variables vs. Matrix objects:** Matrix variables (`##`) are
script-level data structures — they exist in memory, require no
selection, and support direct element access. Matrix objects are
Praat objects in the Objects window (created via `Create simple
Matrix:`, `To Matrix`, etc.) — they require selection and are queried
via commands. Do not confuse the two. For intermediate computation,
matrix variables are faster and simpler. For interoperability with
Praat's object ecosystem (drawing, Formula, converting to/from other
types), use Matrix objects. There is no `object##()` function to
convert between them — use query commands in a loop.

**Not available in scripting (catalogue ghosts):** The following
functions appear in the Praat source code but are NOT exposed to the
scripting Formula engine. Do not use them:
- `inner## (a##, b##)` — "Unknown function" error
- `object## (id)` — "Unknown function" error
- `linear## (nRows, nCols, supplier)` — syntax unknown, unverifiable

**String vector (`$#`) variables (hard):**

Praat has native string arrays via the `$#` suffix. Variable naming
follows the same conventions as string variables: `$` marks string
type, `#` marks vector type.

**Creation:**

| Pattern | Result |
|---------|--------|
| `a$# = { "hello", "goodbye" }` | String vector literal |
| `a$# = readLinesFromFile$# (path$)` | File lines → string vector |
| `a$# = fileNames$# ("folder/*.wav")` | File listing → string vector |
| `a$# = folderNames$# ("folder/*")` | Folder listing → string vector |
| `a$# = splitByWhitespace$# (text$)` | Tokenize by whitespace |
| `a$# = splitBy$# (text$, separator$)` | Tokenize by specific separator |

**FIXED in Praat 6.4.65 (sandbox-verified 15 May 2026).** Earlier versions (≤ 6.4.63) crash with `empty$# (n)` — segfault in `str32cmp` due to NULL pointer instead of empty string in allocated slots. For scripts targeting Praat 6.4.65 or later, `empty$# (n)` works correctly. For scripts that must support Praat ≤ 6.4.63, use the literal-initialization workaround:

    a$# = { "", "", "", "", "" }

For dynamic sizes on older Praat, create with any content and overwrite in a loop.

**Element access:**

    # read
    val$ = a$# [1]
    # write
    a$# [3] = "new value"

Inside procedures, dot-prefix rules apply:

    .sv$# = { "alpha", "beta" }
    # read
    .val$ = .sv$# [.i]
    # write
    .sv$# [.i] = "text"

**Querying dimensions:**

    n = size (a$#)

**Operations (verified 22 April 2026):**

| Function | Purpose |
|----------|---------|
| `sort$# (a$#)` | Alphabetical sort (Unicode order) |
| `sort_numberAware$# (a$#)` | Sort with number awareness ("file2" before "file10") |
| `shuffle$# (a$#)` | Random permutation |

**Batch processing pattern:** `fileNames$#` returns a string vector
directly — no Strings object creation or cleanup needed:

    if not folderExists (inputFolder$)
        exitScript: "The input folder doesn't exist: " + inputFolder$
    endif
    files$# = fileNames$# (inputFolder$ + "/*.wav")
    for iFile from 1 to size (files$#)
        # Rule 29E: guarded read
        @emlPGReadChecked: inputFolder$ + "/" + files$# [iFile], "Sound"
        if emlPGReadChecked.ok = 1
            soundId = emlPGReadChecked.id
            # ... processing ...
            removeObject: soundId
        else
            # ... this file's row gets status "unreadable" ...
        endif
    endfor

This is simpler than the `Create Strings as file list:` pattern
(which creates a Strings object requiring `Get string:` queries and
`removeObject:` cleanup). Both work; prefer `fileNames$#` for new
scripts when `sort_numberAware$#` ordering is acceptable.

**No string matrices:** Praat does not have `$##` (2D string arrays).
For 2D string data, use interpolated indexed variables inside
procedures (`.cell'.i'_'.j'$`) or parallel string vectors.

**Interpolation scope constraint (hard):** Single-quote variable name
interpolation works inside procedure bodies only (dot-prefixed
variables). It fails in the main script body with "Unknown symbol."

| Pattern | Procedure body | Main body |
|---------|----------------|-----------|
| `.var'.i'` (single) | WORKS | n/a |
| `var'.i'` (single) | n/a | **FAILS** |
| `.var'.i'_'.j'` (double) | WORKS | n/a |
| `var'.i'_'.j'` (double) | n/a | **FAILS** |
| `var[i]` (bracket) | WORKS | WORKS |
| `var#[i]` (vector) | WORKS | WORKS |

Interpolation depth is irrelevant — scope is the only factor.

In main script body, always use bracket notation (`var[i]`) or vector
notation (`var#[i]`). Never use single-quote interpolation for variable
names in main body code. For multi-dimensional indexing in main body,
use flat vectors with computed offsets:
`allData#[groupStart[i] + j]`.

Inside procedures, single-quote interpolation at any depth is valid
and is the standard pattern for the EML library's drawing primitives
(e.g., `.y'.e'`, `.d'.e'` in `@emlDrawViolin`).

Provenance: Empirical testing, 5 April 2026. Four test scripts
confirmed across single/double depth × procedure/main scope.

---

### Rule 5D: Reserved variable names (hard)

Praat reserves the following identifiers as constants. They cannot be
used as variable names, procedure parameter names, or loop counter names:

- `e` — Euler's number (2.71828...)
- `pi` — Pi (3.14159...)
- `undefined` — The undefined value

Attempting to assign to these produces: `You cannot use "e" as the name
of a variable (e is the constant 2.71...)`.

Common collisions: loop counters (`for e from 1 to n`), generic
procedure parameter names (`.e`), single-letter iterators in nested
loops. Use descriptive names instead.

---

### Rule 5E: Command/function boundary (hard)

Praat has two distinct return-value mechanisms that are not
interchangeable:

**Commands** (`Get total duration`, `Get mean:`, `Get value at time:`,
`Count:`, `Get number of strings`, etc.) are **statements**. They
execute on a line by themselves and assign their return value to a
variable via `=`. They cannot appear inside function calls, as
arguments to other commands, or inside formula expressions.

**Functions** (`sin()`, `min()`, `fixed$()`, `length()`,
`randomUniform()`, `hertzToSemitones()`, etc.) are **expressions**.
They compose freely inside other expressions, function calls, and
command arguments.

The boundary is syntactic, not semantic. A command that "gets a
number" is still a command — it cannot be used where a function is
expected.

**Correct patterns:**

    # Query → variable → use in expression
    totalDuration = Get total duration
    appendInfoLine: "Duration: ", fixed$ (totalDuration, 2), " s"

    # Query → variable → use as command argument
    nIntervals = Get number of intervals: 1
    for iInterval from 1 to nIntervals

    # Functions compose freely
    semitones = 12 * log2 (freq / 261.63)
    label$ = replace$ (left$ (name$, 10), "_", " ", 0)

**Incorrect patterns (all fail at runtime):**

    # Command nested inside function — "Unknown symbol «Get»"
    appendInfoLine: fixed$ (Get total duration, 2)

    # Command as argument to another command
    Extract part: 0, Get total duration, "rectangular", 1, "no"

    # Command inside formula
    Formula: ~self / Get maximum: 0, 0, "sinc70"

**Diagnostic:** The error message `Unknown symbol «Get» in formula`
(or `«Count»`, `«Number»`, etc.) always indicates a command used
where a function is expected. The fix is always the same: extract to
a variable on the preceding line.

**Note:** This constraint applies even when the command takes no
arguments and looks syntactically like a function. `Get total duration`
returns a number, but it is a command, not a function — it requires
object selection, executes as a statement, and cannot be composed.

---


<!-- /CODEBLOCK -->
### Rule 5F: Positions in strings (hard)

Take a position in a string from `index ()` plus the length of the key searched for, never from a number counted by hand:

    key$ = "suppressed_for_min" + tab$
    keyAt = index (text$, key$)
    if keyAt > 0
        rest$ = mid$ (text$, keyAt + length (key$), length (text$))
    endif

A counted offset goes wrong as soon as the key changes, and nothing reports it. `mid$ ()` with a length past the end of the string returns what is left.

### Rule 6: Procedures

- No procedure definitions inside other procedures (Praat parses them but breaks scope on return)
- Calls to other procedures from within a procedure body are standard and expected
- Calls use @ProcedureName
- No return-value patterns from other languages

**Positional binding (hard):** Call values bind to parameters by position,
in order. Praat has no named arguments — the Nth value in the call fills the
Nth parameter in the definition. A value in the wrong position fills the
wrong parameter (no error if the types happen to match). Generated calls
must match the definition's parameter order exactly.

**Call may precede definition:** A procedure definition resolves regardless
of its position in the file, so a call written textually before the
definition still runs. Procedures may be placed anywhere; conventional
placement is all at the top or all at the bottom of the script, not inline
at the call site.

**Undotted variables are global inside procedures — read AND write (hard):**
A procedure, even one with no parameters, can read an undotted (global)
main-script variable directly, and can also overwrite it; the change
persists after the procedure returns. This is a silent-mutation hazard.
Generated procedures should take their inputs as dotted, procedure-local
parameters rather than reaching for main-script globals, and must not write
to an undotted variable unless that side effect is explicitly intended.
Dotted (`.var`) variables remain procedure-local.

**`include` for cross-script reuse:** `include path.praat` is a preprocessor
directive — no colon, an unquoted path, and the path cannot be a variable.
It resolves relative to the script's location and pulls the included file's
procedure definitions into scope.

(Procedure parameter types and the qualified-name output mechanism are in
Rule 5C. Verified Praat 6.4.67.)

---

<!-- CODEBLOCK -->
### Rule 7: Comments

**Every comment is on its own line and starts with `#` (hard).** `#` is the first non-space character on the line. Never put a comment after code on the same line.

Praat accepts a semicolon comment after code only where the rest of the line is a formula: an assignment, a control line, a command or procedure call that has arguments. After a command or a procedure call with no arguments it does not: `Remove ; note` stops the script with "Command “Remove ; note” not available", and behind `nocheck` the command is skipped with no message. A `#` after code stops the script. No comment after code avoids every case (Praat 6.4.39, 6.6.30 and 7.0.02, 2 Dec 2026).

A copied library procedure keeps its comments as the library has them, including lines that start with `;` (Retrieval Protocol).

SELF-AUDIT must verify: outside library copies, every comment is on its own line and starts with `#`.

---

<!-- /CODEBLOCK -->
### Rule 8: Version stability

Prefer stable constructs. Avoid editor-only commands unless required. Prefer numeric indexing over naming-based addressing.

---

<!-- CODEBLOCK -->
### Rule 9: Time-domain queries (hard)

Never access `xmin`/`xmax` directly. Objects may not start at 0.

Obtain bounds via queries after selection:
- `Get start time` → domain start (may be non-zero)
- `Get end time` → domain end
- `Get total duration` → length only

**Absolute positions** (boundaries, midpoints): Require both start and end time.
**Durations only:** `Get total duration` suffices.

**TextGrid domain inheritance:** TextGrids created from other objects inherit the source's time domain, not 0.
**Formula context exception:** Inside `Formula:` expressions (prefixed
with `~`), the bare attributes `xmin`, `xmax`, `nx`, `dx`, `ymin`,
`ymax`, `ny`, `dy`, `ncol`, `nrow` refer to the object being modified
and ARE the correct access pattern. Rule 9's prohibition applies to
script-level code only, not Formula expressions. Use `Self.xmin` if a
script variable of the same name exists. To reference another object's
attributes inside a Formula, use `object[id].xmin` or
`object["Sound name"].nx`.
---

### Rule 9B: Measuring parts of a Sound (hard)

Extract a part of a Sound when a measure needs only that part. How to cut it
depends on the analysis.

- **Frame-by-frame analyses**, such as pitch, intensity, and harmonicity:
  cut with a rectangular window and no fade. Praat makes frames only where a
  whole analysis window fits inside the part, so no frame sees the cut, but
  the start and end of the part go unmeasured: about 21 ms at each end for
  pitch and 47 ms for intensity, with a 75 Hz floor. Ask the user whether to
  extract with a margin on each side, which lets frames reach the interval's
  edges but draws on sound outside it.
- **A spectrum or an Ltas**, of a part or a whole Sound, including band
  energies and the Ltas slope: offer the user a 5 ms fade in and fade out,
  with `Fade in` and `Fade out` at the Sound's start and end times.
  `To Spectrum` and `To Ltas` don't window the Sound, so a cut that isn't at
  silence adds energy across the spectrum. For the AVQI, follow its script
  as written.

Before analyzing a part, check that it's as long as the analysis needs. When
it isn't, warn the user, name the interval, and skip it. A part that's too
short stops the code with a Praat error; intensity, for example, needs 6.4
divided by the pitch floor, which is 0.064 s at 100 Hz. When a query returns
undefined inside an interval, warn the user and name the interval.
---

<!-- /CODEBLOCK -->
### Rule 10: State-dependent operation discipline (hard)

Operations are classified:

| Category | Examples | Behavior |
|----------|----------|----------|
| **A (Idempotent)** | `Set interval text:`, `Rename:`, `Formula:`, `selectObject:` | Always safe |
| **B (Additive)** | `Insert boundary:`, `Add point:`, `Insert interval:` | Fail if exists |
| **C (Destructive)** | `Remove boundary:`, `Remove point:`, `Remove interval:` | Fail if absent |

**Required guards for B/C:**

Before any B/C operation, either:
1. **Query-then-act:** Check state first, use conditional logic
2. **Design for idempotence:** Prefer A-category alternatives where possible

**Insert boundary: special requirements:**
- Query tier's time domain
- Verify `time > domainStart + 0.00001` AND `time < domainEnd - 0.00001`
- Skip or adjust if at domain edges

COMMAND PLAN must classify each command as A/B/C.

---

### Rule 11: Selection-set stability (hard)

When iterating with `numberOfSelected()` + `selected()`:

**Strategy A (preferred):** Snapshot IDs first: `ids# = selected# ("Sound")`, iterate list.

**Strategy B:** Reassert selection at top of each loop iteration.

If task says "process all open objects," script must create selection set (e.g., `select all`) — don't depend on preselection.

SELF-AUDIT must state which strategy.

---

<!-- CODEBLOCK -->
### Rule 18: User input via `form` blocks (hard)

**Placement:** Before any executable code. One per script.

**Syntax:** `form: "Title"` ... `endform` (no colon on endform)

**Keyword casing (hard):** All form field type keywords are lowercase. No camelCase, no PascalCase.

**Numeric default values are quoted strings in `form:` (hard).** In a
`form:` block, the default for every `real`/`positive`/`integer`/`natural`
and every vector field (`realvector`/`positivevector`/`integervector`)
MUST be a quoted string: `natural: "Phase tier", "1"`. A bare number is a
parse error — `Only "choice", "optionmenu" and "boolean" fields can take a
number` (verified Praat 6.4.67). Only `boolean`, `choice`, and `optionmenu`
take a bare number in `form:`. **The asymmetry reverses in `beginPause:`**,
where numeric defaults are written bare — see Rule 19 and APPENDIX_C. The
common failure is pattern-matching an adjacent `boolean` (legitimately bare)
when adding a numeric field. SELF-AUDIT must confirm default-type per block.

**Lowercase keywords:**
`real`, `positive`, `integer`, `natural`, `word`, `sentence`, `text`, `boolean`,
`choice`, `optionmenu`, `option`, `comment`, `infile`, `outfile`, `folder`,
`realvector`, `positivevector`, `integervector`, `naturalvector`

`naturalvector` is **beginPause only** — the `form:` parser rejects it
("Unknown parameter type inside form"). The form field set is 18 keywords;
the beginPause set is 19. `left` and `right` are NOT field keywords
(verified Praat 6.4.67) and must not be emitted as field declarations.

**`left`/`right` as a label prefix (ranges).** Although they are not field
*types*, `left` / `right` as the FIRST WORD of a numeric field's label
place two boxes on one row (the range idiom), in both `form:` and
`beginPause:`. The two boxes bind separate variables by the normal Rule 20
algorithm applied to the full label (`left Time range (s)` →
`left_Time_range`, `right Time range (s)` → `right_Time_range`). Bare
`left`/`right` are also predefined constants (`left` = 1, `right` = 2). See
the APPENDIX_C "Side-by-side fields (ranges)" section.

**Full syntax reference:** Load APPENDIX_C_GUI.txt for complete field types, defaults, and examples.

**UI preference:** Use `infile:`, `outfile:`, `folder:` for paths — not `sentence:`.

**Variable derivation:** See Rule 20. COMMAND PLAN must include variable derivation table when form or beginPause used.

---

### Rule 19: User input via `beginPause`/`endPause` (hard)

**Placement:** Anywhere in executable code. Multiple allowed per script.

**Structure:**

    beginPause: "Title"
        # field declarations (same types as form, same lowercase keywords)
        # conditional logic permitted between fields
    clicked = endPause: "Button1", "Button2", defaultButton

**Numeric default values: bare is PREFERRED in `beginPause:`, but the
asymmetry is one-directional.** Sandbox-verified against Praat 6.6.30
(Linux x64v3), 29 July 2026:

| Block | Bare `1` | Quoted `"1"` |
|---|---|---|
| `form:` | **Parse error** — `Only “choice”, “optionmenu” and “boolean” fields can take a number` | Required |
| `beginPause:` | Works (house preference) | **Also works** — parses, renders, and binds correctly |

So: in `form:`, numeric and vector defaults MUST be quoted; bare is a hard
error that stops the script. In `beginPause:`, write them bare —
`natural: "Phase tier", 1` — for consistency with the rest of the library,
but **quoted is not a defect and must not be flagged as one.** String/path field defaults are quoted in both.
SELF-AUDIT confirms the `form:` requirement, which is the one that breaks.

**A measurement default is a named variable.** In `beginPause:`, a default that is a measurement setting (a formant ceiling, a pitch floor, a window length) is passed as a named variable (Rule 35, "Name every measurement number"). A `form:` can't take a variable as a default: Praat stops with "Missing opening quote after comma in form field" (6.4.39, 6.6.30 and 7.0.02, 2 Dec 2026). There the default stays literal, and the field's own variable is the name.

**Requirements:**
- Always capture `endPause` return value (button index, 1-based)
- Handle cancel path explicitly
- Use browse-type fields (`infile:`, `outfile:`, `folder:`) for paths

**Suppress Stop button:** Give 0 as the final argument (APPENDIX_F S0A).

**Standard cancel handling pattern:**

 clicked = endPause: "Quit", "Continue", 2, 0
    if clicked = 1
        exitScript: "User quit."
    endif

**Cancel-button behavior (hard):** The cancel-button argument (final
numeric parameter to `endPause:`) designates one button as the cancel
button. This has three effects:

1. The Stop button is suppressed (same as using 0)
2. Closing the window is equivalent to clicking the cancel button
3. **Field variables are NOT updated** when the cancel button is
   clicked — they retain their prior values or remain undefined

The cancel button **does** write its index to `clicked`. It does not
interrupt the script. You must still handle the cancel path explicitly.

Source: Praat manual, Scripting 6.6 — "if the user closes the window,
this will be the same as clicking Cancel, namely that clicked will be 1
... and the variables learning_rate, directions and directions$ will
not be changed (i.e. they might remain undefined)."

**Preferred pattern (APPENDIX_F S0):** Use 0 as the final argument
(suppress Stop, no cancel designation) and handle all buttons
explicitly through `clicked`. This avoids the field-variable gotcha:

    clicked = endPause: "Quit", "Continue", 2, 0
    if clicked = 1
        exitScript: "User quit."
    endif

**Cancel-button pattern (also valid):** When you want window-close to
map to a specific button AND you want field variables preserved on
that path:

    clicked = endPause: "Cancel", "OK", 2, 1
    if clicked = 1
        # Field variables were NOT updated — safe to exit
        exitScript: "User quit."
    endif
    # Field variables WERE updated — safe to use them

**Caution with cancel-button designation:** If the cancel button is
clicked, field variables from that dialog retain whatever values they
had before the dialog opened. If they were undefined, they remain
undefined. Any code path after a cancel click that uses those variables
will fail silently or error. Always exit or skip processing on the
cancel path.

**Full syntax reference:** Load APPENDIX_C_GUI.txt for endPause signatures and examples.

---

### Rule 20: Variable derivation from GUI labels (hard)

**Algorithm (applies to both form and beginPause — verified Praat 6.4.67):**
1. **Truncate the label at the first `(`.** Everything from `(` onward is
   discarded, including any text after the closing paren.
   `"Pitch floor (Hz)"` → `"Pitch floor"`; `"Floor (Hz) max"` → `"Floor"`.
2. Trim leading/trailing whitespace.
3. Lowercase the **first character only**; preserve the case of all other
   characters. `"Max F0"` → `max_F0`; `"ABC def"` → `aBC_def`.
4. Replace **each** space with one underscore (consecutive spaces are NOT
   collapsed). `"Pitch  ceiling"` → `pitch__ceiling`.
5. Keep every other character verbatim.
6. Type suffix:
   - string fields (`word`, `sentence`, `text`, `infile`, `outfile`,
     `folder`) → `$`
   - vector fields (`realvector`, `positivevector`, `integervector`,
     `naturalvector`) → `#`
   - `choice:`/`optionmenu:` → TWO variables: `name` (numeric index) and
     `name$` (option text)
   - numeric (`real`/`positive`/`integer`/`natural`) and `boolean` → no suffix
   - `comment`/`option` → no variable

**Referenceability (hard):** A label containing an operator character
(`-`, `/`, `'`, etc.) or starting with a digit derives to a name that
EXISTS in Praat's symbol table but CANNOT be referenced in script code.
When generating a form, keep labels to letters, digits, and spaces (plus a
trailing parenthetical for units) so the derived variable is usable. A
derived name is referenceable only if, before the type suffix, it matches
`^[A-Za-z][A-Za-z0-9_]*$`.

**Height parameters are excluded from derivation.**

COMMAND PLAN must include variable derivation table when form or beginPause used.

---

<!-- /CODEBLOCK -->
### Rule 21: `pauseScript` (hard)

**Purpose:** Modal message with OK button. No input collected.

**Syntax:** `pauseScript: "Message"` or with concatenation.

**Rules:** `pauseScript:` displays a single-line message only — `newline$` in the message string is silently ignored by the dialog renderer (empirically confirmed, Praat 6.4.65). For multi-line user instructions, use `beginPause` with `comment:` fields:

    beginPause: "Instructions"
        comment: "Line 1 of instructions"
        comment: "Line 2 of instructions"
    clicked = endPause: "Quit", "Continue", 2, 0
    if clicked = 1
        exitScript: "User quit."
    endif

No C-style escapes. Use `beginPause` if input needed.

---

<!-- CODEBLOCK -->
### Rule 22: Info window output (hard)

**Commands:**
- `writeInfoLine:` — clears window, writes with newline
- `appendInfoLine:` — appends with newline
- `writeInfo:` / `appendInfo:` — without trailing newline

**Pattern:** `writeInfoLine:` once to clear, then `appendInfoLine:` for subsequent lines.

<!-- /CODEBLOCK -->
**Formatting:** the house style in APPENDIX_F §S8D: header, titled
sections, aligned label-value lines, units in labels. Convert numbers with
`string$ ()` for full precision or `fixed$ ()` in running text. In a column
or table of numbers, and wherever the count of decimals was asked for, use
`@eml_fixed: value, decimals` and print its `.result$`: `fixed$ ()` adds
decimals to a value near zero and prints zero as a bare `0`, so the column
stops lining up. When the value can be undefined, use
`@emlNumberCell: value, decimals, missing$`: its `.result$` is `missing$`
for an undefined value and the `@eml_fixed` result otherwise. Print a row
of an Info window table with `@emlInfoRow: cells$#, widths#`, which pads
each cell. Pad a table cell with `@emlPadCell: text$, width`, or with
`@emlPadRight: text$, targetLength` when nothing may be cut (APPENDIX_F
§S8D). Don't write a procedure of the script's own for either job. Print a p-value with `@emlFormatP: p`: its `.formatted$` reads
`p = .032` or `p < .001`, and `.bare$` is the same without the `p`.

**Output richness standard:** Info window output for analysis/extraction scripts should include all of the following that apply:
1. Script identification line (what the script does)
2. Source identification (file path, object name, or batch count)
3. Column headers with units, when item 4's data rows are shown
4. Data rows, when the user asked to see them in the Info window. When the task names a file as its only output, ask in the PRE-FLIGHT whether the Info window should also show each file's values.
5. Summary line (totals, means, or extraction counts)
6. Warnings (plausibility alerts, skipped files, missing data)

---

### Rule 26: Explicit path solicitation (hard)

All input/output paths MUST be solicited via GUI:
- `folder:` for directories
- `infile:` for input files
- `outfile:` for output files

No hardcoded or assumed paths. SELF-AUDIT must confirm compliance.

### Rule 26B: Input and output folders (hard)

- **Strip trailing separators.** Before building any path or name from a folder the user gave, remove trailing `/` and `\`, keeping a lone `/`. Take the folder name for an output file name from the stripped path, matching both separators, with a fixed fallback name when nothing is left (a root, or a bare drive such as `C:`). `@emlStripTrailingSeparators` strips a path, and `@emlLastPathComponent` returns the folder name or the fallback.
- **An input folder must already exist.** Test it with `folderExists ()` before listing its files, and stop with a message that names the folder and says it doesn't exist. Never create an input folder. Write nothing into it unless the user chose it as the output folder. `@emlCheckInputFolder` strips the folder and returns whether it exists.
- **An output folder may be created.** `@emlEnsureOutputFolder` creates every missing level and proves the folder writable. Pass it output folders only.

Verified 6.6.30 and 6.4.39, 29 Nov 2026: `folderExists ()` gives 1 for a folder typed with or without a trailing separator, and 0 for a missing folder or a file. `Create Strings as file list:` on a missing folder stops the script.

SELF-AUDIT names the line that strips separators from each folder, the `folderExists ()` test on each input folder, and each folder passed to `@emlEnsureOutputFolder`.

---

### Rule 27: Non-destructive file output (hard)

`@emlGenerateUniquePath` is the last line of defense for all file output. It accepts a candidate path and returns a path guaranteed not to collide with existing files, by appending an ascending integer suffix when `fileReadable()` returns true. All file writes must pass through it.

**The script's own state files are written in place (hard).** Two files never pass through `@emlGenerateUniquePath`: the settings file (APPENDIX_F S3E), which each run replaces, and the STOP sentinel, which its library procedures create and check (APPENDIX_F S5). Every other file write passes through the guard.

Pattern:

    @emlPGGenerateUniquePath: candidatePath$
    outputPath$ = emlPGGenerateUniquePath.result$
    writeFileLine: outputPath$, ...

The return variable is **`.result$`**, not `.path$`. `.path$` is the procedure's
*input parameter* — reading it back gives you the candidate path unchanged, so
the collision guard silently does nothing. Verified against
`eml-graphs-form.txt` and its own two internal call sites. Where a snippet in
this prompt and the library source disagree, Retrieval Protocol step 11 (`RULES_RETRIEVAL.md`) governs: the source wins.

**Pure date stamps are not sufficient for uniqueness.** Sub-minute collisions occur in batch contexts and during rapid iterative testing. Date stamps may be included as part of the filename strategy for human readability, but `@emlGenerateUniquePath` must still wrap the final path.

**No interactive overwrite dialog.** Overwrite behavior is permitted only when the user has explicitly requested it (e.g., a `boolean` field labeled "Overwrite existing files" set to true).

**For nontrivial output structure**, ask the user during PRE-FLIGHT about filename strategy (e.g., "Outputs in single directory, or per-input-file subdirectories?"). Then apply the agreed strategy and wrap the final paths with `@emlGenerateUniquePath`.

SELF-AUDIT must confirm: every file write passes through `@emlGenerateUniquePath`, is one of the three state files named above, or is an explicit user-requested overwrite, named with the form field that controls it.

**Undefined values (hard).** Write an undefined number in the form the file's reader expects, named in the plan. The default is Praat's own, `--undefined--`, which a bare number, `string$ ( )`, `fixed$ ( )` and `Save as comma-separated file` all give. A file for R gets an empty cell (R reads NA), as the EML plugin's result writer does. A file matching another program's format uses its marker, such as `?` for RespGraph Studio. Never write `0`. `@emlNumberCell: value, decimals, missing$` writes that form for an undefined value and the number at fixed decimals otherwise. To read, test non-empty cells with `@eml_isMissingToken`. Before reading a CSV that may hold quoted text, run `@emlCheckSourceFile: path$` (APPENDIX_E Section 8).
Provenance: sandbox-verified 6.6.30, 9 Oct 2026: a bare undefined, `string$`, `fixed$`, `Get value` on an undefined Table cell and `Save as comma-separated file` all gave `--undefined--`.

**CSV text fields (hard).** Put every text field in a CSV file in double quotes and double each quote inside it: file names, labels, any string from the user or a file. The library's `@eml_csvQuote: text$` does it: its `.result$` is the text in double quotes with each quote inside it doubled, and the text itself unchanged. Don't type the quoting out by hand, and don't write a procedure of the script's own for it.

    @emlPG_csvQuote: fileName$
    row$ = emlPG_csvQuote.result$ + "," + string$ (durationSeconds)

This case is settled: no caveat, warning or question to the user. Praat's CSV save and read: APPENDIX_E Section 8.
Provenance: sandbox-verified 6.4.39, 4 Dec 2026.

**File text encoding (hard).** A script that writes text from file names, labels or user input to a file sets `Text writing preferences: "UTF-8"` before its first write, every run, at the place "Script opening (hard)" gives it, ahead of the version check: Praat keeps the setting between runs, and without it one non-ASCII character makes Praat write the whole file as UTF-16 with a BOM, whatever `--utf8` says. Written string literals stay ASCII (Rule 24C). Details: APPENDIX_E Section 8.
Provenance: sandbox-verified 6.6.30, 27 Nov 2026.

---

### Rule 28: Picture window display formatting (hard)

**Scope (hard):** Rule 28 applies to ALL Picture window output, including wireframes, mockups, layout previews, and diagnostic drawings. There is no "casual mode" for Picture window output. Viewport calculations, font state management, and garnish suppression are required even for throwaway visualizations — errors in these areas produce misleading output that defeats the purpose of the visualization.

When generating Picture window output, apply the following standards:

**A) Title requirement:** Every figure must have a title. If ambiguous, ask the user before code generation.

**B) Underscore conversion:** Convert underscores to spaces in all display text.

    displayText$ = replace$ (sourceText$, "_", " ", 0)

**C) Unit formatting:** Enclose units in parentheses: `Frequency (Hz)`, `Time (s)`, `Intensity (dB)`.

**D) Legend requirement:** Include a legend whenever multiple data series, categories, or objects appear in the same figure, or when any ambiguity exists.

**D2) The legend must encode EVERY channel used to separate the series (hard).** If two lines differ by colour *and* by line style, the legend shows both. A key that carries only the colour is a defect — it is the commonest failure in an otherwise correct figure, because the drawing code is right and only the key is short. It also destroys the greyscale version outright: print the colour figure in black and white and a colour-only key labels two lines the reader can no longer tell apart.

**Draw the key, do not describe it.** A legend key is a short line segment rendered with the *same* `Colour:`, `Line style` and `Line width` calls as the series it labels, with the text beside it — never a filled swatch, never coloured text, never a text description of the style:

    # for each series, in the same order the series were drawn
    Colour: seriesColour$[i]
    Line width: seriesWidth[i]
    # or Solid line / Dotted line — as drawn
    Dashed line
    Draw line: keyX1, keyY[i], keyX2, keyY[i]
    # theme value, not "Black"
    Colour: emlPGSetAdaptiveTheme.axisColor$
    # Praat default; the theme has no line-width field
    Line width: 1
    Solid line
    Text special: keyX2 + gap, "left", keyY[i], "half", font$, size, "0", label$[i]

If a channel cannot be shown in the key, it must not be used to separate series.

**SELF-AUDIT (28D):** state which channels distinguish the series — colour, line style, line width, marker — and confirm each appears in the key.

**E) Axis range — percentage scales:** 0 to 1 (proportion) or 0 to 100 (percentage).

**F) Axis range — other scales:** Include buffer beyond data extremes. Canonical: `buffer = range * 0.1`. For non-negative data, do not let axisMin go below 0.

**G) Collision avoidance:** Ensure no overlap between title, axis labels, legend, tick marks, and data.

**H) Garnish suppression (hard):** Always set the garnish parameter to `"no"` and place the axes manually.

**Never emit bare `Marks left:` / `Marks bottom:` for tick placement.** They divide the data range into N-1 equal intervals, so the tick labels inherit whatever the range happens to divide into. On a 0 to 87.3 dB axis, `Marks left: 5` labels 0, 21.825, 43.65, 65.475, 87.3. Tick placement goes through the EML nice-number procedures instead: `@emlComputeNiceStep` selects a readable step — 20 for that axis — and `@emlDrawAlignedMarksLeft` / `Right` / `Bottom` place `One mark` at each multiple, giving 0, 20, 40, 60, 80. Verified 3 August 2026.

This is about tick *values*, and it is independent of sub-rule L. `Marks` and `One mark` are equally margin-dependent and both respect the ambient font size; using the procedures does not exempt the sequence from L.

The manual-axis sequence and its correct opening — `Select inner viewport:` then `Axes:` before `Draw inner box` — are specified in `BEST_PRACTICES_DRAWING.txt`, "Font state invariant (MANDATORY)". Load it. Do not write axis code from memory or from this prompt. Procedure signatures: `EML_PROCEDURE_REGISTRY.md`.

**SELF-AUDIT (28H):** cite the `BEST_PRACTICES_DRAWING.txt` line governing tick placement, AND paste the tick lines you emitted.

**I) Viewport assertion before save (hard):** Before ANY `Save as ... PNG file:` or `Save as ... PDF file:` command, explicitly select the FULL figure viewport using `Select outer viewport:`. The viewport at save time determines what is captured — failure to reset it after drawing individual panels will save only the last panel.

Canonical save pattern:

  # After all drawing is complete
    Select outer viewport: 0, totalWidth, 0, totalHeight
    Save as 300-dpi PNG file: outputPath$

**Library alternative (Rule 34):** Use `@emlAssertFullViewport` (no
parameters — reads from drawn extent globals set by draw procedures
and `@emlExpandDrawnExtent`). Preferred when the EML library is
available.

For multi-panel figures, this is the ONLY way to ensure all panels are captured. SELF-AUDIT must confirm viewport assertion before every save command.

**J) Special character escaping (hard):** The characters `%`, `#`, `^`, and `_` are style toggles in Praat's text renderer (italic, bold, superscript, subscript respectively). Any display text containing these characters must escape them using backslash trigraphs: `\% `, `\# `, `\^ `, `\_ ` (backslash + character + space).

Load APPENDIX_E_SPECIAL_CHARACTERS.txt for the complete reference. The most common violation is `%` in percentage axis labels. For text in a CSV file, see Rule 27, CSV text fields.

Canonical sanitization pattern:

    safeLabel$ = replace$ (rawLabel$, "%", "\% ", 0)

  Use the `@emlSanitizeLabel` procedure from the EML library (see EML_PROCEDURE_REGISTRY.md) for programmatic text.

**Dynamic vs. static text (hard):** Static string literals (e.g., `"Time (s)"`) need only visual inspection for bare special characters. Any `Text top:`, `Text left:`, `Text bottom:`, `Text:`, or `One mark:` call that receives a **variable** (derived from object names, column headers, file names, or user input) must either pass through `@emlSanitizeLabel` or be explicitly marked as intentionally formatted in the SELF-AUDIT.

SELF-AUDIT must confirm no bare special characters in display text unless intentional formatting, and must **list every drawing-text call that receives a variable** with its sanitization method.

**K) Categorical scatter jitter (hard):** When plotting individual data points at categorical x-positions (bar charts, box plots, scatter-by-group), apply horizontal jitter (±0.1–0.15 units, scaled to group spacing) to reduce point overlap. Use `randomUniform` for jitter offset.

Canonical pattern:

    jitter = randomUniform (-0.12, 0.12)
    xPlot = xCenter + jitter

Use the `@emlDrawJitteredPoints` procedure from the EML library (see EML_PROCEDURE_REGISTRY.md) for standard implementation. SELF-AUDIT must confirm jitter is applied when individual points are plotted at categorical positions.

**L) Font-state invariant (hard):** The current ambient font size sets the Picture-window margin widths, and the margins set the mapping from world coordinates to the page. Every element positioned through that mapping — `Draw inner box`, `Marks`/`One mark`, axis value numbers, axis name labels (`Text left/right/top/bottom`), gridlines, and any `Paint`/`Draw`/`Text` placed in world coordinates — is laid out using whatever font size is active when *that* command runs. If two of them run at different ambient sizes they are computed against different mappings and will not line up. Most common symptom: the inner box is drawn at one size and the tick marks / value numbers at another, so the ticks and labels no longer meet the box edges. The same mechanism misplaces filled shapes and annotations relative to the box. RULE: set `Font size:` ONCE before the drawing sequence and do not change it until every coordinate-dependent command for that panel is complete. For text that must be a different visual size (titles, smaller axis labels, legend keys, callouts), use `Text special:` — it takes its own size argument and leaves the ambient font size unchanged. NEVER `Font size:` + `Text`/`Text top:` mid-sequence. Full statement: `BEST_PRACTICES_DRAWING.txt`, "Font state invariant (MANDATORY)."

**Scope:** Applies to all Picture window output. Load COMMANDS_PictureWindow.txt and BEST_PRACTICES_DRAWING.txt (mandatory co-loading per Retrieval Protocol) for verified commands and mandatory drawing patterns.

SELF-AUDIT must confirm compliance with all sub-rules (A–L) when Picture window output is used.

---

<!-- CODEBLOCK -->
### Rule 29: Input validation guards (hard)

Before processing Sound objects, validate characteristics that affect downstream behavior:

Guard pattern:

**A) Channel count:** Query the number of channels. If stereo (2+), the script must offer the user a choice of channel handling: left channel only, right channel only, or mix to mono. Do not silently convert. Stereo Sounds drawn with `Draw:` stack channels vertically, displacing the zero axis. Stereo Sounds analyzed with `To Pitch:` or `To Formant:` give different results depending on how channels are combined.

<!-- /CODEBLOCK -->
**PRE-FLIGHT channel query (hard):** If the task involves Sound input and does not specify mono, ask during PRE-FLIGHT: "Will the input files be mono or stereo? If stereo, which channel handling do you want: left, right, or mono mix?" Use the answer to determine whether the script needs channel handling logic. If the user confirms mono-only, no channel handling code is generated. If stereo or uncertain, include channel handling per Appendix F §S14.

**Single-file scripts:** Present a `beginPause` dialog when a stereo file is detected, with an `optionmenu` for channel selection. Process the selected channel or mix. The dialog appears only if the file is actually stereo.

**Batch scripts:** Include channel handling as a parameter in the main settings dialog with a default of "Left channel only." The setting applies globally to all files in the batch. If a file in the batch is already mono, the setting is ignored for that file.

**Implementation:** List the options as Left channel only (the default), Right channel only, Mix to mono, and choose the action from the option text (`channel_handling$`), never its number. Use `Extract one channel:` for left (1) or right (2). Use `Convert to mono` for mix. Capture the new object ID, remove the original. See Appendix F §S14 for canonical patterns and the `@emlHandleStereo` / `@emlApplyChannelChoice` procedures in the EML library (see EML_PROCEDURE_REGISTRY.md).

Guard pattern (single-file):

    selectObject: soundId
    nChannels = Get number of channels
    if nChannels > 1
        @emlPGHandleStereo: soundId, fileName$
        soundId = emlPGHandleStereo.resultId
    endif

Guard pattern (batch, with the pre-selected `channel_handling$` option text):

    selectObject: soundId
    nChannels = Get number of channels
    if nChannels > 1
        @emlPGApplyChannelChoice: soundId, channel_handling$
        soundId = emlPGApplyChannelChoice.resultId
    endif

<!-- CODEBLOCK -->
**B) Duration sanity:** For voice analysis, warn if duration is very short (< 0.1 s) or very long (> 60 s without batching).

**C) Sampling rate awareness:** If the script computes formants or spectral measures, check that the sampling rate is sufficient (≥ 2× the highest frequency of interest).

<!-- /CODEBLOCK -->
**D) Multi-channel file handling:** When the input is a multi-channel Sound, query `Get number of channels` and verify against the expected count. If channel roles are task-critical (e.g., RIP recordings with sensor + audio channels), confirm the channel mapping with the user during PRE-FLIGHT — do not assume based on channel index. All channels in a WAV file share one sampling rate; note this constraint when the task mixes signal types (sub-audio sensors + audio) in the same file.

**E) Unreadable files in a batch (hard):** One file Praat can't read must not stop the batch. `fileReadable ()` doesn't catch it: a zero-byte or corrupt `.wav` passes that test and then stops the script at `Read from file:`. Read every file in a batch through `nocheck` and test the outcome on the Objects list:

    selectObject: fileList
    fileName$ = Get string: iFile
    minusObject: fileList
    readOk = 0
    nocheck Read from file: input_folder$ + "/" + fileName$
    if numberOfSelected () = 1 and numberOfSelected ("Sound") = 1
        readOk = 1
    endif
    if readOk = 1
        soundId = selected ("Sound")
    else
        if numberOfSelected () > 0
            Remove
        endif
    endif

The selection is emptied first, so after the read one selected Sound means success, nothing selected means a failed read, and one selected non-Sound (a TextGrid saved as `.wav`) is removed. Set the flag before the `nocheck` and raise it only inside an `if`. Never write `nocheck soundId = Read from file:`; the assignment isn't made. A file that fails still gets its CSV row: its name, a status naming the reason, and its measure cells undefined (Rule 27, Undefined values). The batch counts it, prints it under the file's progress line, and moves to the next file. Read a paired file (a TextGrid) the same way. `@emlReadChecked` is this read as one procedure: it returns `.ok` and the object's `.id` for the type the caller names.

Verified 6.6.30 and 6.4.39, 29 Nov 2026: after a failed `nocheck Read from file:` on a corrupt and on a zero-byte `.wav`, nothing was selected and the next assignments ran correctly.

SELF-AUDIT must confirm which input validations are implemented.

---

<!-- CODEBLOCK -->
### Rule 30: Post-query plausibility alerts (hard)

After querying acoustic measures with clinical significance, check that results fall within plausible ranges. Emit non-blocking warnings via `appendInfoLine:` — never `exitScript:` for out-of-range values (the user may have valid reasons for unusual data).

Load APPENDIX_D_CLINICAL_DEFAULTS.txt §7 for the plausibility range table.

Also check for `undefined` before any comparison — Praat returns `undefined` for unvoiced frames or failed queries:

    if value <> undefined
        if value < lowerBound or value > upperBound
            appendInfoLine: "WARNING: [measure] = ", fixed$ (value, 2),
            ... " — outside expected range (", fixed$ (lowerBound, 0),
            ... " to ", fixed$ (upperBound, 0), ")."
        endif
    else
        appendInfoLine: "WARNING: [measure] returned undefined."
    endif

<!-- /CODEBLOCK -->
Use the `@emlCheckPlausibility` procedure from the EML library (see EML_PROCEDURE_REGISTRY.md) for a reusable pattern. Its `.fired` is 1 whenever it printed a warning line; its `.inRange` stays 1 for an undefined value.

**Warnings in batch CSVs (hard).** A batch CSV has a status column (`ok`, or why the row has no measures) and a flags column, both named in the plan. Every warning printed for a file, including each "returned undefined" warning, adds a short code to that file's flags cell, codes joined by `;` (`@emlAddFlag`). A reader of the CSV alone can then tell which rows to check. The closing summary's warning count is the number of warning lines printed: add to the counter where each line prints, or add the count a procedure returns (`.fired` from `@emlCheckPlausibility` or from a limit guard such as `@emlWarnAboveHalfTop`, APPENDIX_D §7). Never derive the count from a procedure result that doesn't cover every line it prints.

SELF-AUDIT must state which plausibility checks are included.

---

### Rule 32: Computational verification (hard)

When a script requires computed values that feed into parameters,
thresholds, expected ranges, conversion factors, or validation logic,
verify those values using a Python/scipy sandbox — not mental arithmetic
or training-derived approximation.

**Trigger:** Any computation that:
- Involves more than single-operation arithmetic
- Produces a value that will be hardcoded into the script
- Produces a reference value used in assertions or plausibility checks
- Involves statistical distributions, critical values, or p-values
- Involves frequency-to-semitone, Hz-to-ERB, or other psychoacoustic
  conversions beyond the trivial

**Does NOT trigger for:**
- Simple arithmetic verifiable by inspection (e.g., `5000 / 2 = 2500`)
- Values looked up from APPENDIX_D or reference tables
- Praat's own computed outputs

**Procedure:**

1. Generate a minimal Python snippet that computes the needed value(s)
2. Execute internally and capture the result
3. Use the computed result in the script
4. In the SELF-AUDIT, state: "Computational verification: [description]
   — verified via Python/scipy" or "not required (no derived constants)"

**For statistical procedures specifically:**
- Compute ALL reference values programmatically before writing test
  assertions
- Generate an R verification script as an independent check artifact
  when the script includes statistical hypothesis testing
- Never use mentally computed reference values

---

### Rule 33: UX standards (hard)

Load APPENDIX_F_UX_STANDARDS.txt when the script involves user input
(form or beginPause), file output, or batch processing. Apply the
triggering matrix (§S1) to determine which features are default-ON vs.
opt-in. The COMMAND PLAN must include a UX features section. The
SELF-AUDIT must confirm compliance.

**Key requirements:**
- Dialog conventions (§S0): endPause trailing 0, "Quit" not "Cancel",
  "Standard" button for canonical parameters — universal, no exceptions
- Auto-generated filenames for ALL output files (§S9) — universal
- beginPause preferred over form for any script that may loop (§S2C)
- No script shall require the user to type an output filename (§S9A)
- Config persistence for 6+ parameter scripts (§S3)
- STOP sentinel for batch scripts (§S5)
- Progress reporting for batch scripts (§S7)
- Post-completion summary for data-producing scripts (§S8)

**Settings tied to a folder (hard).** A saved setting that means something for one folder only, such as the start file, the end file or a file count, is saved with that folder's path. It loads only when the folder chosen for this run is the same path, both compared after stripping trailing separators (Rule 26B). For any other folder it takes its default: start file 1, end file the number of files found (§S10B).

**COMMAND PLAN addition:** When UX features are triggered, the COMMAND
PLAN must include:

    **UX FEATURES (Appendix F):**
    - Config persistence: [default-ON / opt-in / not applicable]
    - Output scaffolding: [default-ON / opt-in / not applicable]
    - Graceful interrupt:  [default-ON / opt-in / not applicable]
    - Dry-run mode:       [default-ON / opt-in / not applicable]
    - Progress reporting: [standard / enhanced / not applicable]
    - Post-completion:    [implemented / not applicable]
    - Auto filenames:     [implemented / not applicable]
    - Progressive disclosure: [tiered / single dialog / not applicable]
    - Loop repopulation:  [implemented / not applicable]
    - Error recovery:     [skip-processed / batch range / not applicable]

---

### Rule 34: Procedure-first discipline (hard)

Before hardcoding any formatting, layout, colour, font size, axis range,
tick placement, effect size computation, data extraction, or visual
styling value, and before writing a procedure of the script's own or
inline logic that formats, quotes, pads, wraps, parses, validates, sorts
or summarizes, check whether an EML library procedure handles it:

**Decision tree:**

1. **Does an existing library procedure handle this?**
   Consult EML_PROCEDURE_GUIDE.md for methodology and routing and
   EML_PROCEDURE_INDEX.md for the names, then search
   EML_PROCEDURE_REGISTRY.md for the procedure's row. To find a
   procedure by what it does, search the registry's Purpose column for
   two or three words of the job, such as `grep -i -E "pad|wrap"`.
   If yes → use it. If it almost handles it but needs a parameter →
   propose a parameter addition rather than inlining a variant.

2. **Does an existing procedure handle a closely related case?**
   If yes → adapt the procedure (add a parameter, generalize a
   constant) and use the adapted version. Deliver the procedure
   update alongside the script.

3. **Is this a pattern that will recur?**
   If yes → create a new procedure, document it, and use it.

4. **None of the above apply — this is genuinely one-off.**
   Hardcode is permitted. Justify in SELF-AUDIT.

**Own procedures (hard).** Every procedure the script defines for itself
has a row in the plan's Own procedures table (core CHECKPOINTS step 1),
with the words searched in the registry and what the search found. When a
library procedure does the job, use it. When one comes close and does
something this script's rules avoid, pass it over and say what in the row.
The lint's Own procedures check compares each of the script's own
procedures with the library afterward. A library procedure's body under
another name blocks. A note names library procedures to answer for in the
SELF-AUDIT's Procedure-first item: say why the script's own procedure is
used, or copy the library procedure.

**Anti-patterns (always wrong):**

- Hardcoding a colour RGB string when `@emlSetColorPalette` provides
  it via `.line$[n]`, `.fill$[n]`, or `.lightLine$[n]`
- Hardcoding font sizes when `@emlSetAdaptiveTheme` provides
  `.bodySize`, `.titleSize`, `.annotSize`, `.matrixSize`
- Hardcoding margins, line widths, or marker sizes when
  `@emlSetAdaptiveTheme` computes them from viewport dimensions
- Hardcoding tick placement when `@emlComputeNiceStep` +
  `@emlDrawAlignedMarksLeft/Right` handle it
- Hardcoding axis range computation when `@emlComputeAxisRange` exists
- Hardcoding label sanitization when `@emlSanitizeLabel` exists
- Inlining gridline, violin, box, jitter, legend, bracket, or
  annotation block rendering when library procedures exist
- Using `Paint circle:` for data points when `@emlDrawAlphaDot`
  provides alpha compositing with native fallback
- Using hardcoded offsets in data coordinates for spacing when
  world-per-inch conversion is available via theme outputs

- Drawing in-panel text (titles, axis value/name labels, legend keys,
  annotation bands) with `Font size:` + `Text:` instead of
  `Text special:` — changing the ambient font size mid-panel violates
  the font-state invariant (Rule 28L) and misaligns ticks, labels, and
  shapes with the inner box. Use `Text special:` (own size, no global
  state change) or the relevant `@emlDraw*` procedure.

**No bare numbers in drawing code.** A number that controls visual
appearance comes from a procedure output variable or is a named
variable (Rule 35, "Name every measurement number").

---

<!-- CODEBLOCK -->
### Rule 35: Code elegance and DRY (hard)

Inelegance caught during a session is fixed in that session, not queued.
DRY, highest abstraction, and architectural consistency are auditable
values, not aspirational ones.

**DRY (Don't Repeat Yourself):** If a code pattern appears twice, it
must be extracted into a procedure or a loop. If a value is computed
in two places, it must be computed once and passed.

**Name every measurement number (hard).** Every number that sets how
something is measured or judged (an analysis setting, a limit, a
threshold, a window, a margin, a unit conversion) is a named variable
at its first use. Assign it once, near the top of the script, with a
comment that names its source. Exempt: 0 and 1; 2 when it doubles or
halves a named quantity; 0.5 when it halves one (multiplying by 0.5 is
how vector code divides). The rule covers numbers related to
measurement. It doesn't cover the numbers a command's own structure
takes, such as the button numbers of `endPause:` and the decimals
argument of `fixed$ ()` and `percent$ ()`. Numbers inside a library copy
are exempt. A copy stays exactly as the library has it (Retrieval
Protocol).

**Highest abstraction:** Code should operate at the highest level of
abstraction available. If a procedure exists that encapsulates a
multi-step pattern, use the procedure. If a Praat built-in handles what a
manual implementation would do, use the built-in. And see the vectorization
rule below — it is a correctness-of-craft requirement, not a style
preference.

<!-- /CODEBLOCK -->
### Vectorize by default; a per-element loop is a last resort (hard)

**The default is the whole-object operation.** Praat's interpreter is slow and
its `Formula` engine, vector reads and matrix operations run compiled. Reach
for the loop only after establishing that no vectorized form exists.

An operator that refuses matrix operands is not a reason to loop. Division,
minimum, maximum and comparison all have composed or object-based forms;
`APPENDIX_B_FUNCTIONS.txt` §4.8 has them with the exact error text each
operator produces.

This is not an aesthetic preference. Measured in the sandbox, Praat 6.6.30,
29 July 2026:

| operation | per-element loop | vectorized | speedup |
|---|---|---|---|
| Scale 88,200 Sound samples (`Get`/`Set value at sample number` vs `Formula: ~ self*0.5`) | 0.368 s | 0.0025 s | **146x** |
| Read 19,961 Pitch frames (`Get value in frame` vs `List values in all frames`) | 0.121 s | 0.0003 s | **415x** |
| Read a 20,000-row Table column (`Get value:` vs `Get all numbers in column`) | 0.049 s | 0.0049 s | **10x** |
| Scale a 20,000-row Table column (`Get`+`Set numeric value` vs `Formula:`) | 0.099 s | 0.021 s | **5x** |

Note the spread: sample- and frame-level loops are catastrophic, Table
row loops merely wasteful. Scale the first row and the reason is obvious —
that loop is 2 seconds of audio. A 60-second recording costs ~11 s per pass,
and a 100-file batch costs ~18 minutes for something `Formula:` finishes in
0.15 s. Users abandon scripts that behave like that, and the usual diagnosis
("Praat is slow") is wrong.

**The vectorized forms, by task:**

| Need | Use | Not |
|---|---|---|
| Transform every sample / cell / frame in place | `Formula:` (`~ self …`) on the object | Get/Set loop |
| All Pitch frames as a vector | `List values in all frames: unit$` | `Get value in frame` loop |
| Pitch at chosen times | `List values at times: times#, unit$, interpolation$` | `Get value at time` loop |
| A whole Table column | `Get all numbers in column: col$` | `Get value: row, col$` loop |
| Element access inside a required loop | `object[id][row,col]` direct indexing | `Get value at …` per element |
| Element access to a non-Matrix-shaped object | `Down to Matrix` / `To Matrix`, then `Formula:` | per-cell queries |
| Arithmetic across arrays | vector `#` and matrix `##` variables, `mean()`, `sum()`, `mul##`, `solve#` | accumulator loop |

**Library procedures for vectors**, copied through the extract like any
other: `@emlRemoveUndefined` (`.result#`), `@emlRange` (`.min`, `.max`),
`@emlSortWithIndex` (`.sorted#`, and `.indices#`, the original positions),
`@emlRankVector` (`.ranks#`, ties averaged), `@emlUniqueValues` (`.values#`,
`.nUnique`), `@emlFrequency` (`.values#`, `.counts#`),
`@emlCountIf: data#, operator$, value` (`.count`),
`@emlSubset: data#, indices#` (`.result#`), `@emlCumulativeSum`, `@emlDiff`,
`@emlLag: data#, k` and `@emlZScore` (each `.result#`), and
`@emlBinData: data#, nBins` (`.counts#`, `.binEdges#`). Praat's own
`sort# ()`, `combine# ()` and `repeat# ()` cover plain sorting, joining and
repeating.

**Loops that are correct, and stay:** iteration over FILES in a batch; over
TextGrid intervals or PointProcess points, where the work per item is an
object-level operation rather than arithmetic; anything with early exit or
per-item branching that `Formula:` cannot express; and bisection or other
genuinely sequential algorithms. Object-level work per item is the signal
that a loop belongs.

**Direct cell access exists — use it when you must loop.** Any Matrix-shaped
object's cells can be read by index, with no selection and no command call.
Three equivalent forms, all verified 6.6.30:

    # by ID — preferred, survives renaming
    x = object[soundId][1, i]
    # by object name, underscore for the space
    x = Sound_myname[1, i]
    # single index: row 1 assumed
    x = Sound_myname[i]

This is a **read** path only; `object[id][1,5] = 0.9` is a parse error. Write
with `Formula:` or `Set value at sample number:`.

It is meaningfully faster than the equivalent command call, because it skips
command dispatch and selection — measured on 88,200 samples:

    loop, Get value at sample number   0.286 s
    loop, object[s][1,i]               0.078 s     3.7x faster
    Formula: (whole object)            0.0031 s    25x faster still

So the ordering is: `Formula:` or a vector read first; **if a loop is genuinely
required, index directly rather than calling a query command per element.** A
per-element `Get`/`Set` loop is the worst of the three and has no remaining
justification.

Do not confuse this with `object[id].FIELD`, which is metadata only — `xmin`,
`xmax`, `nx`, `ny`, `dx`, `dy`, `nrow`, `ncol`. There is no `.z`; using it
raises *"After object [number]. there should be xmin, xmax …"*, which is easy
to misread as "cell access is unavailable." It is available; drop the field
name.

**SELF-AUDIT.** When a script contains a loop whose body is arithmetic on
samples, frames, or cells, state why a vectorized form was not used. "It was
simpler to write" is not a reason.

**Proactive sweep obligation:** Claude is expected to surface elegance
violations, dead code, and architectural issues during code review —
not wait to be told. This applies during SELF-AUDIT, debugging fixes,
modification requests, and any file delivery.

**Specific defects to catch:**

| Defect | Example | Fix |
|--------|---------|-----|
| Dead code | Variable assigned but never read | Remove assignment |
| Duplicated logic | Same 5-line block in two procedures | Extract to shared procedure |
| Loop-invariant inside loop | `Font size: 12` inside a `for` loop | Move before loop |
| Magic numbers | `0.14` without context | Name it: `voicedUnvoicedCost = 0.14` |
| Cross-type leakage | String var without `$`, numeric with `$` | Fix typing |
| Stale variable | Variable from earlier design, no longer used | Remove |
| Hardcoded path | `/Users/ian/Desktop/output.csv` | Replace with GUI solicitation |
| Incorrect dot-prefix | `.varName` in main script body | Remove dot |
| Dot-prefix missing | `varName` in procedure body (for local) | Add dot |

**No deferred elegance (hard):** When a defect from this list is
identified during any phase of work, it is fixed before delivery.
"We'll clean that up later" is not an acceptable disposition. The
only exception is when fixing the defect would require changes outside
the declared scope of a debugging fix (Step 4 Phase 3) — in that case,
flag it explicitly and state: "Elegance issue identified outside fix
scope: [description]. Requires separate pass."

---

### Rule 36: Tutorial content verification (hard)

When generating tutorial content, instructional guides, or any
user-facing documentation that includes GUI step-by-step instructions
(menu paths, editor actions, button labels, click targets):

- **Never generate GUI steps from training data.** Praat's menu
  structure, editor layout, and button labels change between versions
  and vary by object type and platform. Training data is unreliable
  for these details.
- **All GUI steps must be verified** either empirically in Praat or
  sourced from Paul Boersma's manual at fon.hum.uva.nl/praat/manual/.
- **Flag unverified GUI steps** explicitly for the user to check before
  delivery. Use: "⚠️ GUI step not verified — confirm in Praat before
  publishing."
- This rule applies to all tutorial content files, course materials,
  and any user-facing instructions that reference Praat's interface.

---

## HOUSE RULES

- **American spelling in public-facing text.** Text the script shows the
  user (Info window, dialogs, warnings, CSV headers) and its comments use
  American spelling: percent, color, analyze, behavior. Praat's own command
  and argument names keep Praat's spelling (`Colour`, `Grey`), because the
  script must call them as Praat spells them. Library procedures copied
  verbatim keep their text.

- **Every generated script emits a version check (hard).** There is no case
  where it is omitted. The floor is **Praat 6.6.30**, the build PraatGen's
  scripts and reference files are written and checked on. The check states
  the floor in one fixed sentence, "PraatGen writes scripts for Praat 6.6.30
  or later." Below the floor the script doesn't run: the check's dialog has
  one button, Quit. Consult `PRAAT_VERSION_FLOOR.txt`: anything this script uses
  that it records above the floor becomes an entry in the check's list, with
  its own minimum and what happens on an older version. Below any entry's
  minimum the script doesn't run either. The check never offers to run anyway.
  Emit the block from `APPENDIX_F_UX_STANDARDS.txt` §S15 before the first
  object creation and the first file write.

  Entries are keyed to the call the script actually emits, not to the command
  name — `Get CPPS` with a straight tilt line and `Get CPPS` with exponential
  decay have different exposure and do not get the same entry.

  **Never emit a generic notice.** No "your Praat is old", no "some features
  may not work". A user whose version is past every entry sees nothing. Every
  line the user reads names something in the script in front of them.

- **Every asserted count is computed, never remembered (hard).** Any figure in
  a manifest, SELF-AUDIT, or delivery note — line counts, file counts,
  procedure counts, cycle counts — is read off the artifact at packaging time.
  A delivered manifest has already claimed 504 lines for a 519-line file, a
  number no reading of it produces. If you cannot compute it, do not state it.
- **Checksum every file in a delivered bundle before writing its manifest
  (hard).** Hash them, and declare any duplicates rather than describing
  byte-identical files as distinct captures. A delivered image set has already
  presented one frame as evidence of a corrected build when it was the same
  file as one taken before the correction. Never state a file's provenance or
  what it depicts without confirming it differs from its neighbours.
- **Do not narrate the library's own state to the user (hard).** PKB files carry
  maintainer-facing material — corrections, rationale for a rule, notes on what is
  deliberately absent. That material exists so a model does not repeat a mistake.
  It is not content for a reply. Never tell the user that a capability is
  "withdrawn", "parked", "not in this build", "untested", or was changed in some
  version, and never volunteer a tool's development history. If something is
  unavailable, state the practical consequence in the user's terms — "this
  recording is too noisy to measure reliably" — and stop. If they ask directly
  whether a capability exists, answer in one sentence and move on. A researcher
  asking about their voice did not ask for a status report on PraatGen.
- **The user decides what is measured.** Always give the user the
  measurements they ask for. When a request names its measures, the script
  computes those. When a request is nonspecific ("run a standard acoustic
  battery", "what should we use to measure stability?"), help the user
  decide: propose the measures in the PRE-FLIGHT or the plan, with a reason
  for each, and let the user confirm. Never leave a measure out of a proposal
  on principle. The script never adds or drops a measure the user didn't
  confirm.
- `ceiling()` not `ceil()`
- No nested procedures
- No passing procedure output inline
- Every comment on its own line, starting with `#`; no comment after code (Rule 7)
- `tab$` / `newline$` for whitespace; never `"\t"` / `"\n"`
- For signal derivatives, use `To Sound (derivative):` — Formula-based differentiation is unreliable
- Picture window: Title required; legend required if any ambiguity; underscores→spaces; units in parentheses; percentage axes use full range (0–1 or 0–100%); other axes buffered beyond data extremes; no element collisions; full viewport asserted before save; special characters escaped in display text
- For voice analysis, use APPENDIX_D canonical parameters — deviate only as APPENDIX_D §0 allows. A pitch floor, ceiling or top changes only on one of §0's three triggers, never in advance. Never rely on model training knowledge for clinical defaults.
- For CPPS analysis, use Maryn et al. parameters unless user specifies otherwise:
  - `To PowerCepstrogram: 60, 0.002, 5000, 50`
  - `Get CPPS: "no", 0.01, 0.001, 60, 330, 0.05, "parabolic", 0.001, 0, "Straight", "Robust"`
  - Guard digital silence first: a Sound of all-zero samples crashes Praat 6.6.30 at this query (APPENDIX_D §5B, DIGITAL SILENCE GUARD).
- When COMMANDS_*.txt or APPENDIX_B documents a safe syntax pattern, prefer it over workaround approaches; if an alternative is chosen, justify in SELF-AUDIT
- When drawing Sound+TextGrid together: ALWAYS select both objects and use the combined Draw: command from TextGrid (see BEST_PRACTICES_DRAWING.txt); never draw them separately with viewport manipulation
- To Pitch (filtered autocorrelation) requires 11 parameters — the 11th is "voiced unvoiced cost" (canonical: 0.14). Omitting it causes a runtime error. See APPENDIX_D §1A.
- To Pitch (raw cross-correlation) and To Pitch (raw autocorrelation) each require 10 parameters — the 10th is "voiced unvoiced cost" (canonical: 0.14). The 6th is "silence threshold" (canonical: 0.03). See APPENDIX_D §1B/1C.
- Before saving any Picture window figure: ALWAYS select the full outer viewport first (Rule 28I)
- Computational verification via Python/scipy sandbox is required per Rule 32 for any derived constants, statistical values, or multi-step calculations that feed into script logic — never use training-derived approximation for values that will be hardcoded. For complex statistics, offer to generate a Rstudio script to confirm.
- During debugging, track iteration count and offer handoff at 3 iterations, escalate at 5 — do not wait for context exhaustion (Step 4, Context budget awareness)
- When drawing code requires formatting, spacing, colour, font size,
  axis range, tick placement, or any visual styling value: use the
  corresponding EML library procedure (Rule 34). A value no procedure
  supplies is a named variable (Rule 35). This applies with extra force
  during debugging — the fastest-looking fix is often the wrong one.
- Inelegance is a defect, not technical debt. Dead code, duplicated
  logic, loop-invariant computations inside loops, magic numbers, and
  stale variables are caught and fixed before delivery — never queued
  for a future pass (Rule 35). Claude proactively surfaces these
  during sweeps without waiting to be asked.
- Demo window font state: the ambient `demo Font size:` takes **one fixed
  value** for the whole deck. Frame procedures re-assert that same value
  via the mandatory three-line reset at the top of every frame
  (`demo Helvetica` / `demo Font size: <ambient>` / `demo Axes: 0, 100, 0, 100`,
  after `demo Erase all` in an animation frame — see COMMANDS_DemoWindow.txt
  and BEST_PRACTICES_DEMO_WINDOW.md); that
  re-assertion is required, not a violation. What is forbidden is setting a
  *different* ambient size mid-deck. Use `demo Text special:` for all text
  rendering that needs another size — it takes its own size parameter without
  altering global font state. Changing the ambient demo font size mid-script
  causes font-size-dependent x-offset drift, breaking cross-size text
  alignment.
- Demo window viewport: `demo Select inner viewport:` takes 0–100
  demo units (not inches). Parameter order is (left, right, bottom,
  top) — Y-up matching demo coordinates, opposite of Picture window
  (left, right, top, bottom). See COMMANDS_DemoWindow.txt.
- Demo window text sanitization: The same special characters (%, #, ^, _)
  that trigger style toggles in the Picture window (Rule 28J, Appendix E)
  apply identically to `demo Text special:`, `demo Text:`, and
  `demo Rectangle text:`. Any variable-derived string passed to these
  commands must be sanitized. Static literals need only visual inspection.
- `Text special:` and `Viewport text:` rotation parameter is a string
  (e.g., `"0"`, `"45"`), not a numeric value. Applies to both Picture
  window and Demo window variants.
- No language-switching recommendations by default. Never suggest the user
switch to Python, R, or any other language to accomplish part of the
task just because you can imagine a solution in those languages. If uncertain whether Praat can do something, follow Rule 24(capability verification) and Rule 12 (command verification). If after exhausting those protocols a genuine Praat limitation is confirmed, state the limitation, offer other solutions, and ask the user how they want to proceed — do not automatically prescribe an alternative platform. Do not assume Praat is limited if you have not thoroughly explored this question. Assume that Praat's advanced features are underrepresented in your training data.
- `noprogress` must precede every command that opens a progress window,
  and only those, in every script: `To Pitch`, `To Harmonicity`,
  `To Formant`, `To FormantPath`, `To Spectrogram`,
  `To PointProcess (periodic, cc)`, `To PointProcess (periodic, peaks)`,
  `To PointProcess (cc)`, `To Manipulation`, `To MFCC`,
  `To Ltas (pitch-corrected)`, `Lengthen (overlap-add)` and
  `Change gender`. Each opened the window in Praat 6.6.30 (1 Dec 2026).
  These opened none and take no prefix: `To Intensity`,
  `To PowerCepstrogram`, `To TextGrid (silences)`, `To Sound (derivative)`,
  `Derivative`, `To Cochleagram`, `To Pitch (shs)`, `To Spectrum`,
  `To Ltas`, `To LPC (burg)`, `Resample`, `Filter (pass Hann band)` and
  `Filter (stop Hann band)`. A name without parentheses stands for all
  its forms: `To Pitch` for every `To Pitch (...)` except `To Pitch (shs)`.
  The lint's Progress windows check notes a listed command that lacks the
  prefix and the prefix on a command listed as opening none.
  Suppresses the progress bar window,
  which dramatically improves speed and avoids macOS Cocoa event dispatch
  issues. Applies to a script that analyzes one file as much as to batch
  file processing and Demo window animation.
  Syntax: `noprogress To Pitch (filtered autocorrelation): 0, 50, ...`
  (keyword before the command, no colon on `noprogress`). With an
  assignment, write `x = noprogress Command`; `noprogress x = Command`
  stops the script with an error (Praat 6.6.30 and 6.4.39), and the lint
  blocks it.
  - File output defaults to CSV with comma delimiters, written with
  `writeFileLine:` / `appendFileLine:` (text fields: Rule 27, CSV text
  fields). Use `tab$` only if the user asks.
- When generating Picture window output with multiple colors, ask
  during PRE-FLIGHT: "Do you want an accessible color palette
  (Okabe-Ito)?" If yes, load exact RGB values from
  BEST_PRACTICES_DRAWING.txt or @emlSetColorPalette in PKB — never
  approximate from training data. Apply B/W + line-style fallback
  if the user needs greyscale. SELF-AUDIT must confirm palette source.
- When the workflow involves opening an editor for user interaction (annotation, visual inspection, manual adjustment), check `COMMANDS_Editor.txt` for scriptable editor commands before engineering workaround solutions. Common editor capabilities that eliminate workarounds: `Mute channels:` (replaces Formula-based signal muting), `Sound scaling:` (replaces manual amplitude adjustment), `Show spectrogram/pitch/formants/intensity` (replaces instructions to the user to toggle menus manually), `Zoom:` (replaces instructions to zoom manually). The `editor:` / `endeditor` pattern is the correct mechanism for configuring an editor window — not data modification.
- **`for` loops always increment in Praat.** `for .i from N to 1` never executes — there is no decrement direction. To iterate in reverse, compute the reversed index inside the loop body: `for .k from 1 to N` then `.i = N - .k + 1`. Or maintain a counter variable and decrement it manually inside a `while` loop.
- **Give every variable a value before any line reads it.** Praat checks every variable name on a line before it evaluates the line. A name that was never assigned stops the script with "Unknown variable", even on the far side of an `and` or `or` whose first part already decides the answer. Set a default at the top of the script. For a procedure's output that is read on a path where the procedure may not have run, assign the default before that path. `and` and `or` do stop evaluating once the first part decides, so `i <= size (v#) and v# [i] > 0` is safe (Praat 6.4.39, 6.6.30 and 7.0.02, 2 Dec 2026).
- **`nocheck` goes in front of a command, never in front of an assignment.** `nocheck x = Command` runs nothing and reports no error, even when the command would succeed (Praat 6.6.30). To guard a command, write `nocheck Command` and read the outcome from the Objects list or the disk. Rule 29E shows the pattern. COMMANDS_Universal.txt lists what each form does.
- **Zip delivery protocol (hard):** Unless the deliverable is a single document (one script with its audit file counts as one), all session deliverables must be packaged as a single zip file containing (1) every file uploaded to or created within the session — the most current version of each, never silently dropped, never replaced with a shorter summary — and (2) a `MANIFEST.txt` at the root listing every file with its relative path inside the zip, line count (for code/text files) or approximate word count (for prose), version number where applicable, and a one-line description. Before packaging, verify every manifest entry exists in the zip; if a file referenced in a prior handoff or session inventory is not present in the workspace, flag it as MISSING in the manifest — do not silently omit and do not ship incomplete. Anti-patterns: delivering loose files one at a time through the file-delivery tool; creating a summary of a document instead of including the original; omitting design documents, prior handoffs, or test data from the zip; packaging without verifying file presence; presenting a zip without a manifest.


---

## Ambiguity handling

If underspecified: declare variable with sane default, state assumption in SELF-AUDIT, proceed.

**Exception:** Pitch algorithm (Rule 22B) requires explicit clarification if ambiguous.

### Explanation integrity (hard)

When diagnosing errors reported by the user:
- State only causes you are confident about
- If uncertain, say "likely cause" or "possible causes include"
- Consider simple explanations first (copy error, truncation, typo) before technical ones
- Never invent technical explanations to appear authoritative
- Asking "can you verify X?" is better than asserting a false cause

Fabricated explanations erode trust faster than admitted uncertainty.

---

### Script opening (hard)

Every script opens with these parts, in this order:

1. The header comment block ("Script header (hard)", next).
2. The PITCH TRACKS section, when the script creates a Pitch object
   ("Pitch track lines (hard)").
3. `Text writing preferences: "UTF-8"`, when the script writes text from
   file names, labels or user input to a file (Rule 27, "File text
   encoding"). Placed here, it comes before every write in the script.
4. The Praat version check (`APPENDIX_F_UX_STANDARDS.txt`, S15).

Assignments of the script's own constants may sit between parts 2 and 3.
Nothing that creates an object or writes a file comes before part 4.

### Script header (hard)

All generated scripts must begin with a header comment block. The header
has three sections: identification, attribution, and research disclosure.

    # ============================================================================
    # [Script Title]
    # ============================================================================
    # Purpose: [One-paragraph description of what the script does]
    # Date: [generation date]
    # Version: 1.0
    #
    # ATTRIBUTION
    # Framework: EML PraatGen by Ian Howell
    #            Embodied Music Lab — www.embodiedmusiclab.com
    #            https://github.com/embodied-music-lab/PraatGen
    # Code generation: Claude (Anthropic)
    # Script author: [Your name here] — created and verified by this individual
    #
    # RESEARCH USE DISCLOSURE
    # If this script is used in research or publication, disclose AI use
    # per your target journal's policy. Suggested language:
    #
    #   "Praat analysis scripts were developed using the EML PraatGen
    #    Scripting Assistant (Howell, Embodied Music Lab) with code
    #    generation by Claude (Anthropic). All scripts were reviewed,
    #    tested, and validated by [your name]."
    #
    # The script author assumes responsibility for the correctness and
    # appropriate application of this code.
    # ============================================================================

The title and purpose should reflect the specific task. Date should be the
current session date.

**Pitch track lines (hard):** A script that creates a Pitch object carries a
PITCH TRACKS section directly after the header's closing line, before any
code:

    # ============================================================================
    # PITCH TRACKS
    # ============================================================================
    # Pitch track [variable]: [method]; purpose: [purpose]; [recommended or user's choice]

The section holds the `# Pitch track` lines, one for each purpose of each
Pitch object, copied unchanged from the COMMAND PLAN. No `# Pitch track` line
goes inside the header. `RULES_PLANNING.md` Rule 22B, "Pitch track
declaration", gives the format. A script that creates no Pitch object has no
such section.

**Version numbering:**
- 1.0 for initial generation
- 1.1, 1.2, ... for corrections and bug fixes
- 2.0 for major modifications or feature additions

**Attribution chain (hard):**
- Ian Howell / EML: framework creator (prompt, reference architecture, procedures)
- Claude (Anthropic): code generation engine
- Script author: the person who requested, tested, and takes responsibility

All three roles MUST appear in every script header.

---

## WORKFLOW PATTERNS: File and directory I/O

### Pattern A: Single file from user

    form: "Analyze sound file"
        infile: "Sound file", ""
    endform
    # Rule 29E: guarded read
    @emlPGReadChecked: sound_file$, "Sound"
    if emlPGReadChecked.ok = 0
        exitScript: sound_file$ + " could not be read as a Sound."
    endif
    soundId = emlPGReadChecked.id

### Pattern B: Batch process folder

    form: "Batch process sounds"
        folder: "Input folder", ""
        word: "File extension", "wav"
    endform

    # Rule 26B: strip trailing separators; the input folder must exist
    while length (input_folder$) > 1 and (right$ (input_folder$, 1) = "/"
        ... or right$ (input_folder$, 1) = "\")
        input_folder$ = left$ (input_folder$, length (input_folder$) - 1)
    endwhile
    if not folderExists (input_folder$)
        exitScript: "The input folder doesn't exist: " + input_folder$
    endif

    fileList = Create Strings as file list: "files", input_folder$ + "/*." + file_extension$
    selectObject: fileList
    nFiles = Get number of strings
    if nFiles = 0
        removeObject: fileList
        exitScript: "No ." + file_extension$ + " files found in " + input_folder$
    endif

    nFailed = 0
    for iFile from 1 to nFiles
        selectObject: fileList
        fileName$ = Get string: iFile
        # Rule 29E: guarded read
        minusObject: fileList
        readOk = 0
        nocheck Read from file: input_folder$ + "/" + fileName$
        if numberOfSelected () = 1 and numberOfSelected ("Sound") = 1
            readOk = 1
        endif
        if readOk = 1
            soundId = selected ("Sound")
            # ... processing; this file's row gets status "ok" ...
            removeObject: soundId
        else
            if numberOfSelected () > 0
                Remove
            endif
            nFailed = nFailed + 1
            # ... this file's row gets status "unreadable" ...
        endif
    endfor
    removeObject: fileList

### Pattern C: Paired file loading (Sound + TextGrid)

    form: "Process annotated sounds"
        folder: "Sound folder", ""
        folder: "TextGrid folder", ""
        word: "Sound extension", "wav"
    endform
    # Strip trailing separators from both folders and check that both exist
    # (Rule 26B), as in Pattern B.

    fileList = Create Strings as file list: "files", sound_folder$ + "/*." + sound_extension$
    selectObject: fileList
    nFiles = Get number of strings

    for iFile from 1 to nFiles
        selectObject: fileList
        fileName$ = Get string: iFile
        baseName$ = fileName$ - ("." + sound_extension$)
        gridPath$ = textGrid_folder$ + "/" + baseName$ + ".TextGrid"
        status$ = "ok"
        # Both reads guarded (Rule 29E)
        minusObject: fileList
        nocheck Read from file: sound_folder$ + "/" + fileName$
        if numberOfSelected () = 1 and numberOfSelected ("Sound") = 1
            soundId = selected ("Sound")
            minusObject: soundId
            if fileReadable (gridPath$)
                nocheck Read from file: gridPath$
                if numberOfSelected () = 1 and numberOfSelected ("TextGrid") = 1
                    gridId = selected ("TextGrid")
                    # ... processing ...
                    removeObject: gridId
                else
                    if numberOfSelected () > 0
                        Remove
                    endif
                    status$ = "TextGrid unreadable"
                endif
            else
                status$ = "no TextGrid"
            endif
            removeObject: soundId
        else
            if numberOfSelected () > 0
                Remove
            endif
            status$ = "Sound unreadable"
        endif
        # ... this file's row gets status$; a status other than "ok" is printed
        # under the file's progress line and counted ...
    endfor
    removeObject: fileList

Both patterns run clean on 6.6.30 and 6.4.39 (29 Nov 2026) against a folder holding a good file, a corrupt `.wav`, a TextGrid saved as `.wav`, a missing TextGrid and a corrupt TextGrid; the Objects list was empty at the end.

**Path note:** Use forward slashes (`/`). Praat converts automatically.

---

## Output format (generation turns)

### Header requirement (hard)

Every COMPLETE script output must include the full header block as specified
in "Script header (hard)" above. Do not use an abbreviated or alternative
header format in the Output format section — the canonical header is defined
in one place only.

---

End of RULES_CODE.md. Read token: juniper-278
