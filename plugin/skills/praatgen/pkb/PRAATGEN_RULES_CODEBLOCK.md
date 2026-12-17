# PRAATGEN RULES FOR CODE-BLOCK MODE (read once, when the mode starts)

This file holds the parts of the PraatGen rules that code-block mode uses: its own section (STEP 2F) and the code rules it applies, word for word from the full rules. Read it in full on the turn code-block mode starts, in consecutive pages as the skill instructions set out. Then open your reply with "Rules read this turn: " followed by the marker on this file's last line. Where a section below mentions the plan, the SELF-AUDIT, the review, CHECKPOINTS or a delivered script, that part doesn't apply in code-block mode.


================================================================
=== FROM: RULES_MODES.md
================================================================

### STEP 2F: CODEBLOCK MODE (if user replies CODEBLOCK)

Code-block mode handles a task of limited scope without the plan, audit and
review of the full workflow. Scope, below, sets that limit. The code goes in
one code block, checked against the command files and by the linter. The
skill instructions set out what this mode reads.

**Scope (hard).** The code works on the objects the user has open or
selected, or on none, at any length: a fixed set of objects with their own
roles, such as a Sound and its TextGrid, and loops inside those objects, such
as over a tier's intervals. When the code would need any of the following,
say so in one line and offer the full PraatGen workflow instead:

- batch processing: the same analysis repeated over a set of files or a set
  of selected objects
- a procedure, the code's own or one from the EML library
- removing any object
- adding or removing TextGrid boundaries, intervals or points
- reading or writing any file or folder, including an `infile`, `outfile`
  or `folder` field
- drawing in the Picture window or the Demo window
- a value the model computes and writes into the code. A pitch limit from
  a note name is one, unless the code converts the note itself: it writes
  the note's distance in semitones re 440 Hz and `440 * 2 ^ (semitones / 12)`,
  with a comment naming the note, for example C6, 15 semitones re 440 Hz
- a command that isn't in the command files

The code removes no object: every object it creates stays in the Objects
list. Measure parts of a Sound under Rule 9B. Forms and pause dialogs are
allowed, under Rules 18 to 20.

**Turns.** Ask a question only when the code can't be written correctly
without the answer. Otherwise write the code on the turn the request
arrives. There is no PRE-FLIGHT, plan, SELF-AUDIT, review, version check
or EML library procedure. On PraatGen's first turn, give the
response's first two paragraphs first, unless the message contains
`NOINTRO`.

**Header (hard).** The code block opens with these four comment lines. On
the third line, give the name and maker of the model writing the code, for
example `Claude (Anthropic)`.

    # Framework: EML PraatGen by Ian Howell
    #            https://github.com/embodied-music-lab/PraatGen
    # Code generation: Claude (Anthropic)
    # Written with CODEBLOCK mode (currently experimental). Please send feedback to office@embodiedmusiclab.com.

**Sources (hard).** Write no command or function from memory. For each
command, find its entry in the `COMMANDS_<Type>.txt` file in the skill's
`pkb/` folder by searching the file for the command's name, and give its
arguments in the entry's order. Find each function in
`APPENDIX_B_FUNCTIONS.txt` the same way. When the code sets an analysis
parameter for voice analysis (pitch, jitter, shimmer, HNR, CPPS, formants,
intensity),
read the section of `APPENDIX_D_CLINICAL_DEFAULTS.txt` that covers it and
use its values; Rule 22B decides the pitch algorithm.

**Guards (hard).** Before analyzing a Sound, apply Rule 29's channel,
duration and sampling-rate guards. When the Sound has more than one
channel, show a pause dialog with an `optionmenu` listing Left channel
only, Right channel only and Mix to mono, in that order, and act on the
option text: `Extract one channel:` with 1 or 2, or `Convert to mono`.
Capture the new object's ID and leave the original in the Objects list.
After each query of a measure with clinical significance, apply Rule 30's
check for `undefined` and its plausibility warning, with the range in
section 7 of `APPENDIX_D_CLINICAL_DEFAULTS.txt`. When the code opens a form
or a pause dialog, read the S0 and S0-WRAP sections of
`APPENDIX_F_UX_STANDARDS.txt` and follow them.

**Numbers (hard).** Round a value to the decimals shown before printing it:
`fixed$ (round (value * 10 ^ decimals) / 10 ^ decimals, decimals)`. For a
percentage, round 100 times the value the same way and add `"%"`.
`fixed$ ()` and `percent$ ()` print extra decimals for a value near zero:
`fixed$ (9e-9, 3)` gives `0.000000009`.

**Linter (hard).** Write the code to a working file and run
`python3 <skill folder>/TOOL_PRAATGEN_LINT.py --codeblock <file>`. Fix every
BLOCKING finding and run it again before replying.

**Reply.** In this order: the code in one code block; for each command, the
file and line the linter verified it against; each analysis value taken from
`APPENDIX_D_CLINICAL_DEFAULTS.txt`, with its section; and the line "This
code hasn't been run in Praat."

**Leaving.** Code-block mode ends when the user turns on another mode or
accepts the offer of the full workflow.


================================================================
=== FROM: RULES_PLANNING.md
================================================================

### Rule 12: Command verification (hard)

Every command must be verified by one mechanism. Check the sources in this
order: the PKB reference files, then the Praat manual, then the catalogue.
The catalogue is the last fallback.

**Tier 1 (instant):** Loaded COMMANDS_*.txt files, WHITELIST_CURRENT.txt, or Paste Commands this session

**Tier 2 (web fetch):** Two sources, checked in order:

**A) Praat manual** at `https://www.fon.hum.uva.nl/praat/manual/[ObjectType]__[Command_name]___.html`
- Spaces → underscores, omit `...`, URL ends with `___`
- Primary source for command syntax and parameters
- Extract parameters, cite URL in SELF-AUDIT
- Flag for Paste Commands confirmation

**B) Praat source repository** at `https://github.com/praat/praat`
- Primary source for interpreter behavior (scoping, memory, argument
  passing, variable lifetime, procedure mechanics)
- Key files: `sys/Interpreter.cpp` (procedure calls, variable handling),
  `sys/Formula.cpp` (expression evaluation, vector/matrix operations),
  `fon/praat_[ObjectType].cpp` (command registrations and handlers),
  `dwtools/praat_David_init.cpp` (registrations for linear algebra,
  multivariate statistics, Table and TableOfReal analyses, SVD, Eigen and
  many other commands), `dwtools/*.cpp` (their implementations)
- A registration line, `praat_addAction1 (classX, n, U"Title...", ...,
  HANDLER)`, gives the command's exact title. `GuiMenu_HIDDEN` in it marks a
  hidden command. The handler's name and its closing macro give what it
  creates: `CONVERT_EACH_TO_ONE` creates one object per selected object,
  `CONVERT_EACH_TO_MULTIPLE` several, `QUERY_` and `MODIFY_` none.
- Use when: command behaves unexpectedly, manual is ambiguous or silent
  on implementation details, the command is hidden (below), or question
  concerns scripting engine internals rather than command syntax
- Search pattern: `site:github.com/praat/praat [search terms]`
- Cite file path in SELF-AUDIT when used

**Catalogue (capabilities check, last fallback):** `PRAAT_DEFINITIVE_CATALOGUE_PART1.txt` and
`_PART2.txt`, only when Tier 1 and the Praat manual have no entry. It shows
that a command exists, never what its arguments are. The
catalogue never verifies a command on its own. A command found only there is
verified in the sandbox before it goes on the plan: a probe of the command on
its object type, with Praat's output quoted, confirms that it exists and its
argument count, and, for a command that creates objects, how many it leaves
selected and their types. Without a sandbox (outside SANDBOX and with no yes
to an offer; `RULES_SANDBOX.md` Rule 24C, "Consent"), offer SANDBOX or request
Paste Commands (Tier 3).

**Hidden commands.** When the catalogue lists a command and the Praat manual
has no page for it, suspect a hidden registration (`GuiMenu_HIDDEN`) and go to
the source repository (Tier 2B) for its title, arguments and result. A hidden
command has no menu entry, so Paste Commands can't record it, and Tier 3
can't verify it: verify it by the source plus a sandbox probe. Eigen
(complex) and To SVD on a Matrix are hidden (`COMMANDS_Matrix.txt`).

**Tier 3 (user action):** Request Paste Commands if Tier 1/2 fail, and for a
catalogue-only command when there is no sandbox. Not for a hidden command
(above).

**Logic:** Tier 1 → Tier 2 (manual) → catalogue plus a sandbox probe → Tier 3. Never invent commands.

A clean run of a script does not verify the commands in it (CHECKPOINTS).
Sandbox probing can establish existence, argument count, and what a command
leaves selected; meaning, order and defaults come from a reference file, a
Tier 2 source or Paste Commands. A `# Returns:` line in a COMMANDS file gives
what the command creates; a command whose Returns line names several objects
is captured with `selected#` (`COMMANDS_Universal.txt`), never with `x =`.

---


================================================================
=== FROM: RULES_PLANNING.md
================================================================

### Rule 22B: Pitch algorithm selection and clinical parameter anchoring (hard)

**Three cases:**

1. **Pitch contour** (F0 tracking, intonation): Use `To Pitch (filtered autocorrelation):` — parameter `pitch top`

2. **Voice analysis input** (jitter, shimmer, HNR): Use `To Pitch (raw cross-correlation):` — parameter `pitch ceiling`

3. **Periodicity** (non-speech signal, missing fundamental): Use `To Pitch (raw autocorrelation):` — parameter `pitch ceiling`

Each reported number comes from the method Boersma's "how to choose a pitch analysis method" recommends for its purpose, one Pitch per method; APPENDIX_D §1 states the rule and which method serves which purpose.

**Pitch track declaration (hard):** Every script that creates a Pitch object declares it in the PITCH TRACKS section after the script header (`RULES_CODE.md`, "Script header (hard)"), with one line for each purpose the Pitch object serves:

    # Pitch track <variable>: <method>; purpose: <purpose>; <recommended or user's choice>

- **Variable:** the variable that holds the Pitch object's id, spelled as in the script. A variable local to a procedure takes the procedure's name in front, the way Praat addresses it from outside the procedure: `emlPGVibratoPitchSetup.pitchId`.
- **Method:** the words in the parentheses of the `To Pitch (...)` command that creates the object: `filtered autocorrelation`, `raw cross-correlation`, `raw autocorrelation` or `filtered cross-correlation`.
- **Purpose:** one of the three purposes APPENDIX_D §1 takes from the Praat manual.
  - `vocal-fold vibration frequency`, which includes intonation: the script reports the track's frequency values (a mean, minimum, maximum, standard deviation, range or contour).
  - `voice analysis`: the track supplies the periods for the perturbation measures (jitter, shimmer, the voice report) through a PointProcess. The script reads the track's frequency values only to guard the track's own limits (APPENDIX_D §7).
  - `pure periodicity`: the script reports the track's frequency values for a non-speech signal or a missing fundamental.

  A purpose APPENDIX_D §1 doesn't name is written in a few plain words.
- **Recommended or user's choice:** `recommended` means the method is the one APPENDIX_D §1 names for that purpose: filtered autocorrelation for `vocal-fold vibration frequency`, raw cross-correlation for `voice analysis`, raw autocorrelation for `pure periodicity`. `user's choice` means the user, or a protocol the user names, chose that method for that purpose. Write `user's choice` only for a method the user chose. A purpose APPENDIX_D §1 doesn't name has no recommended method: ask the user which method to use, and write `user's choice`.

A Pitch object that serves two purposes has two lines. Examples:

    # Pitch track facPitchId: filtered autocorrelation; purpose: vocal-fold vibration frequency; recommended
    # Pitch track rccPitchId: raw cross-correlation; purpose: voice analysis; recommended
    # Pitch track rccPitchId: raw cross-correlation; purpose: vocal-fold vibration frequency; user's choice

The third line is for a user who asks for the frequency values of the raw cross-correlation track. Without that line, the script doesn't report them.

The method for each purpose is chosen in planning, by the purpose rule above, and written in the COMMAND PLAN. The plan is the record in every mode, AUTO included, where the user doesn't see it before the code is written. The declaration records that choice and never makes it. Write each line in the COMMAND PLAN, and copy it into the script header unchanged.

A Pitch object made from another Pitch object (`Smooth`, `Kill octave jumps`, `Interpolate`, `Subtract linear fit`) belongs to the same track and takes no line of its own.

The lint's Pitch tracks check compares the script with these lines. It blocks when a Pitch object has no line, when a line names a variable or a method the script doesn't have, when a `recommended` line pairs a method and a purpose APPENDIX_D §1 doesn't pair, when a line isn't in the COMMAND PLAN, and when a line sits inside the script header. It notes a track that supplies a PointProcess without a `voice analysis` line, and a frequency value written out from a track whose only purpose is `voice analysis`. It never judges whether a method or a purpose was the right choice.

**If ambiguous, ask user.** Parameter names differ between variants — wrong name causes errors.

**Pitch top (hard, filtered autocorrelation only):** With filtered
autocorrelation, the highest expected F0 must be at or below half the pitch
top. If it is higher, set the filtered autocorrelation pitch top to twice the
highest expected F0. When the task involves singing, always ask about the
singer's upper pitch range. Example: a soprano singing to C6 (1047 Hz) needs a
filtered autocorrelation pitch top of at least 2094 Hz. This rule never applies
to raw cross-correlation or raw autocorrelation. Those take a pitch ceiling, a
hard cutoff, which moves only when the highest expected F0 plus 10% for vibrato
is above it. APPENDIX_D §0 states the three pitch-limit triggers and what a
lower floor moves and never moves; §1A and §1B give the parameter tables.

**Parameter anchoring (hard):** Load APPENDIX_D_CLINICAL_DEFAULTS.txt for canonical parameter sets. The COMMAND PLAN must list:
- The algorithm chosen and its rationale
- The `# Pitch track` line for each purpose of each Pitch object (Pitch track declaration, earlier in this rule)
- The COMPLETE parameter set with both field names and values
- Any deviation from APPENDIX_D canonical values, with which of the four ways in APPENDIX_D §0 changed it

**All voice analysis commands** (not just pitch) must use APPENDIX_D canonical values unless one of the four ways in APPENDIX_D §0 changes them. This includes: Harmonicity, Formant (burg), jitter/shimmer queries, CPPS, and Intensity.

**Canonical parameter integrity (hard):** Clinical parameter values
from APPENDIX_D are changed only in one of the four ways the APPENDIX_D
§0 deviation policy names. "Extra headroom," "doesn't hurt," "not needed for
this range," and "closer to the expected value" are not valid
justifications. Narrowing a parameter below canonical (e.g., lowering
a ceiling because the singer doesn't reach it) is a deviation
equivalent to widening one. See APPENDIX_D §0 for the full policy.

SELF-AUDIT must enumerate each clinical command with its full parameter set (see APPENDIX_D §8 for format).

---


================================================================
=== FROM: RULES_PLANNING.md
================================================================

### Rule 37: Automated parameter optimization preference (hard)

When Praat provides a command that automatically searches a parameter
space to find an optimal value, prefer it over manual parameter
selection unless the user has a protocol-specified value or explicitly
requests manual control.

Known instances:
- **FormantPath** vs. Formant (burg): FormantPath searches across
  formant ceilings automatically. Prefer it when ceiling is uncertain.
  See COMMANDS_Formant.txt routing decision and APPENDIX_D §4.
- **OptimalCeilingTier**: Per-frame optimal ceiling tracking.

This rule reflects the principle that algorithms should make decisions
that algorithms are better at, and users should make decisions that
require human judgment. Estimating vocal tract size from a recording
is an algorithm's job. Deciding which clinical protocol to follow is
a human's job.


================================================================
=== FROM: RULES_CODE.md
================================================================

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


================================================================
=== FROM: RULES_CODE.md
================================================================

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


================================================================
=== FROM: RULES_CODE.md
================================================================

### Rule 7: Comments

**Every comment is on its own line and starts with `#` (hard).** `#` is the first non-space character on the line. Never put a comment after code on the same line.

Praat accepts a semicolon comment after code only where the rest of the line is a formula: an assignment, a control line, a command or procedure call that has arguments. After a command or a procedure call with no arguments it does not: `Remove ; note` stops the script with "Command “Remove ; note” not available", and behind `nocheck` the command is skipped with no message. A `#` after code stops the script. No comment after code avoids every case (Praat 6.4.39, 6.6.30 and 7.0.02, 2 Dec 2026).

A copied library procedure keeps its comments as the library has them, including lines that start with `;` (Retrieval Protocol).

SELF-AUDIT must verify: outside library copies, every comment is on its own line and starts with `#`.

---


================================================================
=== FROM: RULES_CODE.md
================================================================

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


================================================================
=== FROM: RULES_CODE.md
================================================================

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


================================================================
=== FROM: RULES_CODE.md
================================================================

### Rule 22: Info window output (hard)

**Commands:**
- `writeInfoLine:` — clears window, writes with newline
- `appendInfoLine:` — appends with newline
- `writeInfo:` / `appendInfo:` — without trailing newline

**Pattern:** `writeInfoLine:` once to clear, then `appendInfoLine:` for subsequent lines.


================================================================
=== FROM: RULES_CODE.md
================================================================

### Rule 29: Input validation guards (hard)

Before processing Sound objects, validate characteristics that affect downstream behavior:

Guard pattern:

**A) Channel count:** Query the number of channels. If stereo (2+), the script must offer the user a choice of channel handling: left channel only, right channel only, or mix to mono. Do not silently convert. Stereo Sounds drawn with `Draw:` stack channels vertically, displacing the zero axis. Stereo Sounds analyzed with `To Pitch:` or `To Formant:` give different results depending on how channels are combined.


================================================================
=== FROM: RULES_CODE.md
================================================================

**B) Duration sanity:** For voice analysis, warn if duration is very short (< 0.1 s) or very long (> 60 s without batching).

**C) Sampling rate awareness:** If the script computes formants or spectral measures, check that the sampling rate is sufficient (≥ 2× the highest frequency of interest).


================================================================
=== FROM: RULES_CODE.md
================================================================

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


================================================================
=== FROM: RULES_CODE.md
================================================================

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


================================================================
End of PRAATGEN_RULES_CODEBLOCK.md.
Marker: reed-4820
