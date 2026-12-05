#!/usr/bin/env python3
"""Regenerate pkb/EML_PROCEDURE_REGISTRY.md and pkb/EML_PROCEDURE_INDEX.md from the
EML library sources. The registry has one row per procedure and is searched by
name. The index lists every procedure name by section and is read in full.

Usage (from work/):
    python3 tools/build_procedure_registry.py                  # read pkb/eml-*.txt
    python3 tools/build_procedure_registry.py --src PLUGIN_DIR # read a plugin tree
    python3 tools/build_procedure_registry.py --check          # exit 1 if the file is stale

PLUGIN_DIR is the folder that holds stats/, graphs/ and scripts/ (for example
.../EMLPraatTools-main/plugin_EML_StatsGraphs). The egg and vibrato libraries
have no plugin-tree source here, so they are always read from pkb/.

Every row is derived from the source: the name and parameter list come from the
`procedure` line (continuation lines joined), the purpose from the header
comment block directly above it, the scope from the name (`eml_` prefix =
internal, `eml` prefix = public), the version from the file's `# Version:` line.
The section table SECTIONS below is the only hand-kept data: it fixes the order,
the title and the plugin-tree path of each file. Adding a library file means
adding one row there.
"""
import argparse
import datetime
import os
import re
import sys

WORK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKB = os.path.join(WORK, "pkb")
OUT = os.path.join(PKB, "EML_PROCEDURE_REGISTRY.md")
INDEX_OUT = os.path.join(PKB, "EML_PROCEDURE_INDEX.md")

INDEX_PREAMBLE = """# EML Stats & Graphs — Procedure Index

Generated: {date} | Built by `tools/build_procedure_registry.py`

# Part of EML PraatGen GPL-3.0-or-later — Ian Howell, Embodied Music Lab

Read this file in full. It names every procedure in the EML library,
grouped as `EML_PROCEDURE_REGISTRY.md` groups them, and holds names only.

- For a procedure's purpose, parameters and source file, search
  `EML_PROCEDURE_REGISTRY.md` for its exact name. Never read the registry in
  full.
- The registry's Parameters column lists inputs only. Take a return variable
  from the `Outputs:` line of the procedure's own header, which the linter's
  `--procedure` extract prints.
- Get a procedure's source from the linter's `--procedure` extract, and copy
  it into the script. Generated code never uses `include`
  (`RULES_RETRIEVAL.md`, Retrieval Protocol step 12).
- A name that starts `eml_` is a helper outside the Stats & Graphs plugin's
  scripting interface, and the registry's Scope column calls it internal.
  That distinction belongs to the plugin. Copy any procedure listed here,
  of either kind.
"""

# (pkb stem, section title, plugin-tree path, subdir in a plugin checkout or None)
SECTIONS = [
    ("eml-core-descriptive", "Stats: Descriptive", "stats/eml-core-descriptive.praat", "stats"),
    ("eml-core-utilities", "Stats: Utilities", "stats/eml-core-utilities.praat", "stats"),
    ("eml-extract", "Stats: Extraction", "stats/eml-extract.praat", "stats"),
    ("eml-output", "Stats: Output", "stats/eml-output.praat", "stats"),
    ("eml-studentized-range", "Stats: Studentized Range", "stats/eml-studentized-range.praat", "stats"),
    ("eml-anova-kernel", "Stats: Two-Way ANOVA Kernel", "stats/eml-anova-kernel.praat", "stats"),
    ("eml-wilcoxon-interval", "Stats: Wilcoxon Intervals", "stats/eml-wilcoxon-interval.praat", "stats"),
    ("eml-inferential", "Stats: Inferential", "stats/eml-inferential.praat", "stats"),
    ("eml-psychometrics", "Stats: Psychometrics", "stats/eml-psychometrics.praat", "stats"),
    ("eml-categorical", "Stats: Categorical", "stats/eml-categorical.praat", "stats"),
    ("eml-result-writer", "Stats: Result Writer", "stats/eml-result-writer.praat", "stats"),
    ("eml-record", "Stats: Script Recorder", "stats/eml-record.praat", "stats"),
    ("eml-report", "Stats: Shared Reporters", "stats/eml-report.praat", "stats"),
    ("eml-analysis", "Stats: Analysis Dispatchers", "stats/eml-analysis.praat", "stats"),
    ("eml-graph-procedures", "Graphs: Core", "graphs/eml-graph-procedures.praat", "graphs"),
    ("eml-draw-procedures", "Graphs: Draw", "graphs/eml-draw-procedures.praat", "graphs"),
    ("eml-annotation-procedures", "Graphs: Annotation & Bridges", "graphs/eml-annotation-procedures.praat", "graphs"),
    ("eml-graphs", "Scripts: Graphs Main", "scripts/eml-graphs.praat", "scripts"),
    ("eml-graphs-form", "Scripts: Graphs Form & Workflow", "graphs/eml-graphs-form.praat", "graphs"),
    ("eml-batch-process", "Scripts: Batch Processing", "scripts/eml-batch-process.praat", "scripts"),
    ("eml-vibrato-procedures", "Vibrato", "vibrato/eml-vibrato-procedures.praat", None),
    ("eml-egg-procedures", "EGG: Electroglottogram", "egg/eml-egg-procedures.praat", None),
]

# Procedures left out of the registry (not in the PKB by author ruling).
EXCLUDE_NAMES = {"emlDrawLMMForest"}
EXCLUDE_PREFIXES = ("emlTest",)

# Prose that follows a section's table.
SECTION_NOTES = {
    "eml-output": (
        "All `@emlWizardExplain*` helpers set `emlWizardExplain$`, consumed by the "
        "next `@emlReportLine` / `@emlReportLineString` call. They are no-ops when "
        "`emlWizardMode = 0` (callers gate on the flag). They live in "
        "`eml-output.praat`, a **core** file — they are not part of the excluded "
        "wizard script."
    ),
}

PROC_RE = re.compile(r"^procedure\s+([A-Za-z_]\w*)\s*:?\s*(.*)$")
LABEL_RE = re.compile(
    r"^(Input|Inputs|Output|Outputs|Arguments|Argument|Args|Parameters|Returns|"
    r"Precondition|Preconditions|Notes?|Calls|Dependencies|Usage|Example|Provenance|Access pattern):?",
    re.I)


def read_lines(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read().split("\n")


def file_version(lines):
    for ln in lines[:120]:
        m = re.match(r"^#\s*Version:\s*([0-9][\w.]*)", ln)
        if m:
            return m.group(1)
    return "?"


def join_params(lines, i, rest):
    """Parameter text of the procedure line at i, with `...` continuations joined."""
    text = re.sub(r"\s+#.*$", "", rest).strip()
    j = i + 1
    while text.endswith("...") or (j < len(lines) and lines[j].lstrip().startswith("...")):
        if j >= len(lines) or not lines[j].lstrip().startswith("..."):
            break
        text = text.rstrip(".").rstrip() if text.endswith("...") else text
        text += " " + re.sub(r"\s+#.*$", "", lines[j].lstrip()[3:]).strip()
        j += 1
    text = text.replace("...", "").strip()
    return ", ".join(p.strip() for p in text.split(",") if p.strip())


def header_block(lines, i):
    """Contiguous comment lines directly above line i (text only, in order)."""
    j = i - 1
    while j >= 0 and not lines[j].strip():
        j -= 1
    out = []
    while j >= 0 and lines[j].lstrip().startswith("#"):
        out.append(lines[j].lstrip()[1:].strip())
        j -= 1
    return list(reversed(out))


def is_rule(s):
    return bool(s) and set(s) <= set("-=─ ")


SIG_RE = re.compile(r"^(?:[:\u2014\u2013-]*\s*)(?:\.\w+[$#]*,?\s*)*(?:->\s*\.\w+[$#]*)?\s*(?:\(private\))?\s*[-\u2014:]*\s*")
LEAD_RE = re.compile(r"^(?:/\s*@\w+\s*)?(?:punch\s+)?(?:item\s+\d+(?:\.\d+)?[^.:]{0,30}[.:]\s*)?", re.I)
CUT_RE = re.compile(r"\s(Output|Outputs|Input|Inputs|Example|Format|Arguments|Returns):")


def finish(words):
    """Shape collected header lines into one short purpose phrase."""
    words = [w for w in words]
    if words:
        words[0] = SIG_RE.sub("", words[0], count=1)
        words = [w for w in words if w]
    if words:
        words[0] = LEAD_RE.sub("", words[0], count=1)
        words = [w for w in words if w]
    para = " ".join(words).strip()
    para = CUT_RE.split(para)[0]
    guarded = re.sub(r"\b(e\.g|i\.e|vs|cf|etc)\.", lambda m: m.group(0).replace(".", "\x00"), para)
    m = re.search(r"(?<=[a-z)\"'])\.(\s|$)", guarded)
    if m:
        para = para[: m.start()]
    para = para.rstrip(".").strip()
    if len(re.findall(r"[A-Za-z]{3,}", para)) < 2:
        return ""
    if len(para) > 160:
        para = para[:160].rsplit(" ", 1)[0] + " ..."
    return para


def purpose_from_header(name, block):
    block = [b for b in block if not is_rule(b)]
    start = None
    for k, b in enumerate(block):
        if b.startswith("@" + name) and not re.match(r"@%s\w" % re.escape(name), b):
            start = k
            break
    if start is not None:
        first = re.sub(r"^@%s\s*[:—–-]*\s*" % re.escape(name), "", block[start]).strip()
        body = ([first] if first else []) + block[start + 1:]
    else:
        body = [b for b in block]
        # A banner such as "2. ONE-WAY ANOVA" is the only description some
        # procedures carry; use its text without the number.
        text = [b for b in body if b]
        if len(text) == 1:
            return re.sub(r"^\d+\.\s*", "", text[0]).strip()
    words = []
    for b in body:
        if not b or LABEL_RE.match(b):
            if words:
                break
            continue
        words.append(b)
    return finish(words)


def purpose_from_body(lines, i):
    """Fallback for a procedure with no header block: the comment lines that open its body."""
    j = i + 1
    while j < len(lines) and lines[j].lstrip().startswith("..."):
        j += 1
    words = []
    while j < len(lines) and lines[j].lstrip().startswith("#"):
        t = lines[j].lstrip()[1:].strip()
        if is_rule(t) or not t:
            if words:
                break
        else:
            words.append(t)
        j += 1
    return finish(words)


# Purposes for the procedures whose header the two readers above can't shape (a signature line
# with nothing after it, a header shared by several procedures, no header at all). Each line was
# written from the procedure's own header and body in the library file. A procedure whose header
# does parse never reaches this table.
PURPOSE_OVERRIDES = {
    'eml_strictOneCell': 'Strictness verdict for one literal value, by the same probe as @eml_strictNumericColumn; leaves nothing selected',
    'emlColumnIndex': 'Position of a column name in the most recent @emlTableColumnNames result, or 0 when it is absent',
    'emlKeepChoice': "The index to reseed an option menu with: the user's earlier choice when it still resolves, otherwise the fallback",
    'emlPublishAbsentMatrix': 'A k by k matrix with every cell undefined, for a quantity this run did not compute',
    'emlAsciiFold': 'Fold one string to plain ASCII on its way to a file: named substitutions, accents removed, anything else becomes ?',
    'emlCSVInit': 'Reset the long-format results collector (table, analysis, term, term_type, field, value) before an analysis',
    'emlCSVRewind': 'Go back to the row count @emlCSVMark recorded, discarding the rows added since',
    'eml_csvAppend': 'Append one quoted row to the long-format results collector',
    'emlExportResultFiles': 'Write the result files of the analysis just run: tidy, glance and augment when it declared results, otherwise the one long-format file',
    'emlWrapperCommonFields': 'The two dialog fields every statistics wrapper shares, added inside a beginPause: Clear Info window, Annotate results with explanations',
    'eml_auditTorColumnLabels': 'Classify the column labels of a TableOfReal or Matrix, read from the source object',
    'emlWrapperInit': 'Start a statistics wrapper from the selection: one Table, or one TableOfReal or Matrix converted to a Table, with at least .minCols columns',
    'emlWizardExplainSkewness': 'Plain-language reading of a skewness value',
    'emlWrapText': 'Word-wrap a string to a width, keeping a label = value unit whole; returns .nLines and .line$ []',
    'emlReportNote': "Wrap a note to the report's body width and print it indented",
    'emlStudentizedRangeQ': 'Upper-tail probability of the studentized range, P(Q > q), for k means and df error degrees of freedom',
    'emlPearsonCorrelation': 'Pearson correlation of two vectors: .r, .t, .df, .p',
    'emlTidyStr': 'One text cell in the current tidy row',
    'emlGlanceStr': 'One text cell in the glance row',
    'emlAugmentNum': 'One numeric cell in an augment row',
    'eml_rwQuote': 'RFC 4180 quoting for a result-writer cell: quoted only when it holds a comma, a quote or a newline',
    'emlResultStageExtra': 'Freeze the current tidy collector as an extra frame, written beside the others under .suffix$',
    'emlResultWrite': 'Write the tidy, glance and augment collectors that have content, as <base>_tidy.csv and so on',
    'emlRecordInit': "Establish the script recorder's globals; safe to call at any time",
    'emlRecordMetaSet': "Set one key in the recording session's key and value store",
    'emlRecordOrphanCheck': 'Report whether the recording buffer has been removed from the Objects window',
    'emlRecordBegin': 'Start a recording session',
    'emlRecordDrawStep': 'Record one draw call as a step',
    'emlRecordCreateStep': 'Record a Table coming into existence as a step',
    'emlRecordCaptureEnv': 'Capture the settings a draw reads from globals, for the recorded step',
    'emlRecordCapturePage': 'Capture which page the figure went on, and where on it',
    'emlRecordCaptureSeriesPens': 'Capture the line styles and the second-axis request in force',
    'emlRecordCaptureStats': 'Capture the statistics settings that no call carries',
    'emlRecordCaptureAnnotations': 'Capture the bracket and annotation state for the recorded step',
    'emlRecordStep': 'Add one step to the recording buffer',
    'emlRecordRewind': 'Go back to the step count @emlRecordMark recorded',
    'emlRecordMakeFolder': 'Create a folder and every missing level above it',
    'emlRecordStripStamp': 'Remove one trailing _YYYYMMDD_HHMMSS stamp from a name',
    'emlRecordReplaySave': "Save a replayed recording's outputs with no dialog",
    'emlRecordReplayRead': 'Read the file a recording was made from, with no dialog',
    'emlRecordReplayName': 'Rename the object just read to the name the recording used',
    'emlReportTwoGroupComparison': 'Print the full two-group comparison report',
    'emlReportAnovaComparison': 'Print the one-way ANOVA report, with Tukey pairs when asked',
    'emlReportKWComparison': 'Print the Kruskal-Wallis report, with Dunn pairs when asked',
    'emlReportCorrelationAnalysis': 'Print the correlation report',
    'emlReportPairedComparison': 'Print the paired comparison report',
    'emlReportTwoWayAnova': 'Print the two-way ANOVA report',
    'emlReportTwoWaySimpleEffects': 'Print the simple-effects section of the two-way report',
    'emlReportTwoWayPostHoc': 'Print the post hoc section of the two-way report for one factor',
    'eml_normalityPress': 'Initialize the normality collector once for each press of Run, so results accumulate across columns',
    'eml_completeCaseDisclosure': 'The sentence that says how many rows a complete-case analysis dropped',
    'emlDeclareTwoGroupEffects': 'Declare the effect sizes of a two-group comparison to the result writer',
    'emlDeclareTwoWayEffects': 'Declare the effect sizes of a two-way ANOVA to the result writer',
    'emlDeclarePairedEffects': 'Declare the effect sizes of a paired comparison to the result writer',
    'emlCSVAddDescriptiveRow': 'Add one descriptives row to the long-format results collector',
    'emlDeclareCategoricalResult': 'Declare a chi-square test of independence to the result writer',
    'emlDeclareProportionResult': 'Declare a proportion with its Wilson score interval to the result writer',
    'emlLookupLabelOverride': 'Look up the display label registered for a column name: .found, .result$',
    'emlDrawAnnotation': 'Render a free-positioned text box with optional background fill',
    'emlDrawAnnotations': 'Draw all pending annotations',
    'emlComparisonFromMenu': 'Translate one row of the comparison menu into test type, adjustment and post hoc choice',
    'emlAdjustMethodName': 'The p-adjustment key (bonferroni, holm or bh) for a menu index',
    'emlCheckStopSentinel': 'Report whether the STOP sentinel file asks the batch to stop: .shouldStop',
    'emlInitSentinel': 'Write the STOP sentinel file in its RUN state, with the instructions for stopping',
    'emlEnsureOutputFolder': 'Create every missing level of an output folder and prove it writable with a probe file: .writable. Output folders only',
    'emlStripTrailingSeparators': 'Remove trailing / and \\ from a folder path',
    'emlLastPathComponent': 'The last component of a path, for use in an output file name',
    'emlReadChecked': 'Guarded read of one file: .ok and .id; a failed or wrong-type read leaves nothing behind',
    'emlAddFlag': "Add one short code to a row's flags text",
    'emlEggCycleGuard': 'Check that a cycle falls between .floor and .ceiling before To TextGrid (closed glottis) or To AmplitudeTier (levels), which crash Praat otherwise: .safe',
}


# Purposes that replace what the header reader finds. These procedures carry their
# description inside the body, or under a long section header, so the reader returns a
# section title or a run of header prose. Written from the procedure's source.
PURPOSE_REPLACEMENTS = {
    "emlPadRight": "Pad text with trailing spaces to a target length; longer text comes back unchanged",
    "emlPadCell": "Pad or cut text to a fixed column width, always leaving one separating space",
    "emlClearInfo": "Clear the Info window",
    "emlReportDescriptiveHeader": "Print the column header row of the descriptive statistics table: Group, N, Mean, SD, Median",
    "emlReportAPA": "Format one APA 7th edition result string from a test statistic, its degrees of freedom, the p-value and an effect size",
    "emlRunRegressionAnalysis": "Simple regression of one Table column on another in one call, by ordinary least squares or Theil-Sen",
    "eml_fixed": "Format a number with exactly the asked count of decimals; corrects fixed$ (), which adds decimals to a value near zero and prints zero as a bare 0",
    "emlDrawF0Contour": "Draws a publication-quality F0 contour from a Pitch object",
    "emlNumberCell": "One number for a table cell: the stand-in text when the value is undefined, otherwise the value at exactly the asked decimals",
    "emlInfoRow": "Print one row of an Info window table, each cell padded or cut to its column width (APPENDIX_F S8D)",
    "eml_csvQuote": "Quote one CSV cell: a text cell in double quotes with inner quotes doubled, the text unchanged; a cell that is a number stays bare (Rule 27)",
    "emlRunDescriptiveAnalysis": "Descriptive statistics of a Table column in one call, overall and per group, with the full report",
    "emlRunNormalityAnalysis": "Normality check of a Table column in one call: skewness, kurtosis and Shapiro-Wilk, with one recommendation",
    "emlRunTwoGroupAnalysis": "Two-group comparison from a Table in one call: t-test, Mann-Whitney U or both, with effect sizes and the full report",
    "emlRunPairedAnalysis": "Paired comparison of two Table columns in one call: paired t-test, Wilcoxon signed-rank or both, with the full report",
    "emlRunAnovaAnalysis": "One-way ANOVA from a Table in one call, with optional Tukey HSD, the equal-spread check and the full report",
    "emlRunKruskalWallisAnalysis": "Kruskal-Wallis test from a Table in one call, with optional Dunn's test and the full report",
    "emlRunCorrelationAnalysis": "Correlation of two Table columns in one call: Pearson, Spearman or both, with the full report",
    "emlRunTwoWayAnalysis": "Two-way ANOVA from a Table in one call, with adjusted pairwise comparisons and the full report",
}


def parse_file(path):
    lines = read_lines(path)
    procs = []
    for i, ln in enumerate(lines):
        m = PROC_RE.match(ln)
        if not m:
            continue
        name = m.group(1)
        if name in EXCLUDE_NAMES or name.startswith(EXCLUDE_PREFIXES):
            continue
        params = join_params(lines, i, m.group(2))
        purpose = purpose_from_header(name, header_block(lines, i))
        if not purpose:
            purpose = purpose_from_body(lines, i)
        if not purpose:
            purpose = PURPOSE_OVERRIDES.get(name, "")
        purpose = PURPOSE_REPLACEMENTS.get(name, purpose)
        procs.append({
            "name": name,
            "purpose": purpose or "(see source header)",
            "params": params or "(none)",
            "scope": "internal" if name.startswith("eml_") else "public",
        })
    return file_version(lines), procs


def cell(s):
    return s.replace("|", "\\|")


def source_path(stem, subdir, src):
    if src and subdir:
        return os.path.join(src, subdir, stem + ".praat")
    return os.path.join(PKB, stem + ".txt")


PREAMBLE = """# EML Stats & Graphs — Procedure Registry

Generated: {date} | Source: plugin_EML_StatsGraphs (stats, graphs, scripts) + vibrato and egg libraries | Built by `tools/build_procedure_registry.py`

# Part of EML PraatGen GPL-3.0-or-later — Ian Howell, Embodied Music Lab

> **Path convention.** Every `**File:**` entry uses the *plugin tree* path
> (`stats/…`, `graphs/…`, `*.praat`). In Project Knowledge these ship
> **flattened**: `graphs/eml-graph-procedures.praat` is the file
> `eml-graph-procedures.txt` (drop the subdir, `.praat`→`.txt`). Retrieve an
> implementation with the linter's `--procedure` extract, never by reading
> the whole file or by a Project Knowledge search (`RULES_RETRIEVAL.md`, step 12).
> `include ../graphs/….praat` lines inside sources are plugin-tree references
> and are not expected to resolve in the flat PK layout.

> **Generated code must never `include` these files (hard).** The paths above
> describe a plugin tree that the end user is NOT assumed to have. When a
> generated script uses a library procedure, copy the procedure body into the
> delivered script (or into a sibling folder shipped with it) — never emit
> `include ../graphs/….praat`, `preferencesDirectory$`, or any absolute path.
> Copy transitively: a copied procedure's own `@eml…` calls come too. See
> `RULES_RETRIEVAL.md`, Retrieval Protocol step 12.

> **The `Parameters` column is inputs only — it does NOT list return
> variables.** A procedure that returns a value does so through a local
> `.something` / `.something$` in its own namespace, and that name is often NOT
> the input parameter name. `@emlGenerateUniquePath` is the trap: it takes
> `.path$` and returns `.result$`, so `emlGenerateUniquePath.path$` compiles,
> reads back the unchanged candidate path, and silently defeats the collision
> guard. **Read the `Outputs:` line in the procedure's own header comment, or
> the procedure body, before consuming a return value.** Never infer the return
> variable from this table or from a snippet elsewhere in the PKB — Retrieval Protocol step 11 (`RULES_RETRIEVAL.md`)
> applies: the source file governs.

> **The `Scope` column is the Stats & Graphs plugin's own.** `internal` marks a
> name that starts `eml_`, which sits outside that plugin's scripting
> interface. PraatGen copies a procedure of either scope.

> **Version discipline.** Each `**File:**` version below is the PLUGIN's version,
> copied verbatim into the PKB file header. PKB version == plugin version, always.
> A mismatch means the PKB has drifted and must be re-synced from source — that
> check is the whole point of carrying the number.

---
"""

TAIL = """---
**Total: {total} procedures** ({pub} public, {internal} internal) across {files} files.

**Withdrawn at 1.1:** `@emlEggSpectralThreshold`. Untested on real material — every figure behind it came from synthetic additive white Gaussian noise. Not distributed; do not reconstruct it. See `BEST_PRACTICES_EGG_CONTACT_QUOTIENT.md` §4.

All entries above are backed by source shipped in the PKB.

**Removed at 14.1.0:** the Demo-window layout-helper library (`eml-demo-procedures`, 31 procedures). It was never the source of truth for driving the Demo window — `COMMANDS_DemoWindow.txt` and `BEST_PRACTICES_DEMO_WINDOW.md` are, and neither depends on it. It was a convenience wrapper around documented `demo` commands, dated April 2026, of uncertain current quality, and its source could not be reconciled. Write Demo layout from the documented commands instead.

**Deliberately NOT in the PKB:** `stats/eml-lmm.praat` (linear mixed models, excluded by author ruling) and its private numerical dependencies `stats/eml-linalg.praat` and `stats/eml-optimizer.praat`, and `@emlDrawLMMForest`, the one procedure in `graphs/eml-draw-procedures.praat` that reads them. Also not in the PKB: `scripts/eml-wizard.praat`, `stats/eml-demo-tables.praat`, `graphs/eml-draw-qq.praat`, the test helpers (`eml-test-helpers`) and the menu wrapper scripts.
"""


def build(src):
    parts = []
    index = []
    total = pub = internal = files = 0
    seen = {}
    for stem, title, plugin_path, subdir in SECTIONS:
        path = source_path(stem, subdir, src)
        if not os.path.exists(path):
            sys.exit("missing source: " + path)
        version, procs = parse_file(path)
        for p in procs:
            if p["name"] in seen:
                sys.exit("duplicate procedure %s in %s and %s" % (p["name"], seen[p["name"]], stem))
            seen[p["name"]] = stem
        n_int = sum(1 for p in procs if p["scope"] == "internal")
        n_pub = len(procs) - n_int
        total += len(procs)
        pub += n_pub
        internal += n_int
        files += 1
        counts = "%d procedure%s" % (len(procs), "" if len(procs) == 1 else "s")
        if n_int:
            counts += " (%d public, %d internal)" % (n_pub, n_int)
        parts.append("## %s\n**File:** `%s` (v%s) — %s\n" % (title, plugin_path, version, counts))
        if procs:
            parts.append("| Procedure | Purpose | Parameters | Scope |\n|-----------|---------|------------|-------|")
            for p in procs:
                parts.append("| `@%s` | %s | %s | %s |" % (p["name"], cell(p["purpose"]), cell(p["params"]), p["scope"]))
            parts.append("")
        if stem in SECTION_NOTES:
            parts.append(SECTION_NOTES[stem] + "\n")
        names = [p["name"] for p in procs]
        if names:
            index.append("## %s (%d)\n%s\n" % (title, len(names), ", ".join(names)))
    date = datetime.date.today().strftime("%-d %B %Y")
    text = PREAMBLE.format(date=date) + "\n" + "\n".join(parts) + "\n" + TAIL.format(
        total=total, pub=pub, internal=internal, files=files)
    index_text = INDEX_PREAMBLE.format(date=date) + "\n" + "\n".join(index) + "\n**Total: %d procedures.**\n" % total
    return text, index_text, dict(procedures=total, public=pub, internal=internal, files=files)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", help="plugin tree (folder with stats/, graphs/, scripts/); default: pkb/eml-*.txt")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--index-out", default=INDEX_OUT)
    ap.add_argument("--check", action="store_true", help="compare with the existing file; ignore the date line")
    a = ap.parse_args()
    text, index_text, counts = build(a.src)
    if a.check:
        strip = lambda t: re.sub(r"^Generated: .*$", "", t, flags=re.M)
        stale = 0
        for label, path, new in (("registry", a.out, text), ("index", a.index_out, index_text)):
            old = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
            if strip(old) != strip(new):
                print(label + " is stale")
                stale = 1
            else:
                print(label + " is current")
        return stale
    with open(a.out, "w", encoding="utf-8") as fh:
        fh.write(text)
    print("wrote %s" % a.out)
    with open(a.index_out, "w", encoding="utf-8") as fh:
        fh.write(index_text)
    print("wrote %s" % a.index_out)
    print("procedures=%(procedures)d public=%(public)d internal=%(internal)d files=%(files)d" % counts)
    return 0


if __name__ == "__main__":
    sys.exit(main())
