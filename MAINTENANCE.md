# PraatGen maintenance checks

Checks for the maintainer, not for a generating session. Deliberately **not**
in `pkb/` — nothing here should ever be retrieved into a script-writing
conversation.

---

## 1. Self-contradiction sweep

**The defect class.** A file states a prohibition, then uses the prohibited
construct in a block that is not labelled WRONG. The prohibition and the
counter-example live in the same file, so no cross-file comparison finds them,
and a model that loads the file and scrolls to the pattern matching its task
gets the wrong answer from the right source.

This class has produced two shipped defects:

- Master Prompt Rule 28H emitted `Marks left:` / `Marks bottom:`, which
  `BEST_PRACTICES_DRAWING.txt` prohibits and Rule 34 lists as an anti-pattern.
- `BEST_PRACTICES_DRAWING.txt`'s own "Pattern for Spectrum" used the same two
  commands, three hundred lines below its own prohibition. A model that loaded
  the file and followed the spectrum pattern — which is what a spectrum task
  does — got the prohibited form from the authoritative source.

Cross-file sweeps miss it. Run this one **within** files, and against the
library source they point at.

**Run it.**

    python3 tools/sweep_self_contradiction.py

Exit code 1 and a printed table if anything is found. Triage every hit — the
check is deliberately noisy and false positives are expected:

- Occurrences inside blocks labelled `WRONG`, `anti-pattern`, or `never` are
  correct and are already filtered.
- A command reference legitimately lists prohibited commands; the entry needs
  a DO-NOT-EMIT note, not deletion. See `COMMANDS_PictureWindow.txt`.
- A worked example demonstrating what the prohibited form produces is correct.
- Hits in `eml-*.txt` are **plugin source**. Fix a verified defect in the PKB
  copy, mark the edit with a `# Provenance: PraatGen-only edit` line, and log
  it in `UPSTREAM_CORRECTIONS.md` so the reconcile with the plugin picks it up.

**Extending it.** `BANNED` in the script maps a regex to the rule it violates.
Add an entry whenever a new hard prohibition enters the PKB. A prohibition
with no sweep entry is one nobody will notice being broken.

The `noprogress` entry is built from the linter's `PROGRESS_WINDOW` list. It
matches an analysis command that is assigned to a variable with no
`noprogress` in front. A line that only states a command is not matched.

---

## 2. Master Prompt code blocks versus their PKB sources

The core prompt and the RULES files carry a small number of Praat code blocks. Each is a
copyable answer that can drift from the source it summarises, and nothing
cross-checks them automatically.

    python3 tools/list_mp_code_blocks.py

Read each against the PKB file or library procedure it reflects. Check
procedure names, argument order and argument count against the source, not
against `EML_PROCEDURE_REGISTRY.md` — the registry lists inputs only, and
return variables must be read from the procedure body.

The standing preference is that a block that has drifted once gets **replaced
by a pointer**, not by a corrected block. A pointer cannot go stale and it
forces the load. Rule 28H is the worked example of this; Rule 27's
`@emlGenerateUniquePath` block is the other acceptable shape — it keeps the
code and states explicitly that the library source governs where the two
disagree.

---

## 2B. The Master Prompt is a core plus six RULES files, read as one file

The sources are `src/MASTER_PROMPT_CORE_v*.md` and the six `src/RULES_*.md`
files. Each is canonical for the rules it holds: edit it directly. Since
17.0.0 neither ships as a separate project file. `tools/build_rules_full.py`
joins them, word for word, into `pkb/PRAATGEN_RULES_FULL.md`, and the project
instructions (`PROJECT_INSTRUCTIONS.txt`) tell the session to read that file
in full at the start of every turn. Rebuild it after any change to `src/`, and
check that it is current before a release:

    python3 tools/build_rules_full.py
    python3 tools/build_rules_full.py --check

The build fails if the file reaches 393,216 bytes (`APP_READ_LIMIT` in
`tools/build_rules_full.py`). It also fails if a sentence about a subagent
or the review says "Opus or higher": every subagent and review runs on the
session's own Opus model.

The same script writes `pkb/PRAATGEN_RULES_CODEBLOCK.md`, which code-block
mode reads in place of the full file (`RULES_MODES.md` STEP 2F): every part
of the sources between a line `<!-- CODEBLOCK -->` and a line
`<!-- /CODEBLOCK -->`, word for word, with STEP 2F first. The marker lines
appear in neither built file. To change what code-block mode reads, move
the marker lines.

The core's rule index says which file
holds which rule; update it whenever a rule moves or a new one is added, and
keep rule numbers unchanged across files. `tools/split_prompt_v16.py` is the
one-time migration from 15.1.0, kept for provenance.

When a rule needs to bind at a particular workflow step, put it in the RULES
file that step reads, not in the core. The core stays short so that what it
says stays in view.

## 2C. The linter

`pkb/TOOL_PRAATGEN_LINT.zip` is generated from `tools/praatgen_lint.py` with
the command index embedded. It holds one file, `TOOL_PRAATGEN_LINT.txt`. It
ships zipped because the Claude app returns at most 256 KiB of a text project
file and saves nothing to disk, while a zip upload is saved to disk whole.
Regenerate it after any change to the linter, a `COMMANDS_*.txt` file or the
catalogue, and check that it is current before a release:

    python3 tools/build_lint.py
    python3 tools/build_lint.py --check

The linter's Own procedures check offers the library procedures that the rules,
an appendix, a best-practices file or the procedure guide name with an `@`, each
with its purpose from the procedure registry. Both lists are embedded when the
linter is built. Build the rules file and the registry first, then the linter:

    python3 tools/build_rules_full.py
    python3 tools/build_procedure_registry.py
    python3 tools/build_lint.py

In the rules and knowledge files, a line of example script code names a
library procedure by its copy name (`@emlPGName`, `emlPGName.variable`),
because that is what a generated script contains. A sentence, a signature
list and a printed excerpt of the library use the library name (`@emlName`).
The library files never carry `emlPG`.

After a change to the linter, run its tests:

    python3 tools/test_lint_csv_text.py
    python3 tools/test_lint_library_source.py
    python3 tools/test_lint_pitch_tracks.py
    python3 tools/test_lint_progress_windows.py
    python3 tools/test_lint_lead_ins.py
    python3 tools/test_lint_inventory.py
    python3 tools/test_lint_comments.py
    python3 tools/test_lint_changed_procedures.py
    python3 tools/test_lint_unused_procedures.py
    python3 tools/test_lint_own_procedures.py
    python3 tools/test_lint_audit_items.py
    python3 tools/test_lint_dialogs.py
    python3 tools/test_lint_plan_features.py
    python3 tools/test_lint_codeblock.py

The linter checks copied EML procedures against the library files in the
`pkb/` folder beside it (in the plugin's skill folder) or one level up (in the
repository). Only where no library files are there does it use the snapshot
built into it. Its report names which one it checked.

The check compares the text inside the zip with a fresh build. It ignores the
zip's own bytes, because GitHub's web upload compresses the file differently
from Python, and both copies hold the same text.

The lint reads a `COMMANDS_<Type>.txt` file's entries as commands on `<Type>`.
A line `## Object type: X` switches the entries after it, up to the next such
line or the end of the file, to type X. For commands that need several objects
selected together, write the types joined by ` & `, as in
`## Object type: Pitch & TextGrid`. When the file's own entries continue after
another type's section, add `## Object type: <FileType>` to switch back. A
section for another type without that line is read as the file's own type; a
`# Object type:` comment doesn't count.

A `# Returns:` line under an entry names the object type the command creates.
These lines came from the Praat 6.6.30 source (each command's registration and
its handler's closing macro), with a sample checked in Praat. When adding a
command that creates objects, add its Returns line from the same sources. The
lint ignores Returns lines.

## 2D. The catalogue

The catalogue is in the PKB as two parts, `PRAAT_DEFINITIVE_CATALOGUE_PART1.txt`
and `PRAAT_DEFINITIVE_CATALOGUE_PART2.txt`, because the Claude app returns at
most 256 KiB of a text project file and the whole catalogue is larger. Each
part opens with a note saying which part holds which object type. Everything
after the note is the catalogue text, unchanged. Edit the parts directly. To
replace the catalogue with a new extraction, split it, then check the parts and
rebuild the linter:

    python3 tools/split_catalogue.py split NEW_CATALOGUE.txt
    python3 tools/split_catalogue.py --check
    python3 tools/build_lint.py

`join OUT.txt` rebuilds the whole file from the parts.

A new hard prohibition with a mechanical signature belongs in the linter as
well as the sweep, so that sessions catch it before delivery.

---

## 3. Version and release discipline

- The **release number** advances with every build that goes out for
  installation, test builds included: the patch number by default, the minor
  number when the change warrants it. Two builds with different contents never
  share a number.
- The plugin's icon is `brand/praatgen-pg-icon.png`: the brand kit's square mark,
  `praatgen-pg.svg`, as supplied, at 512 by 512 pixels on white. The build ships
  it as `icon.png` and names it in `plugin.json`. Remake it only from the brand
  kit's file.
- The **Master Prompt number** versions the instruction set, core and RULES
  files together, and moves with rule changes. `main` is normally ahead of the last cut release; README
  and the changelog say so.
- Every Master Prompt change gets an entry in `PRAATGEN_CHANGELOG.md`, at
  the repository root, and an update to the version line in the core's
  CHANGELOG section. The changelog doesn't ship with the plugin. A change to a
  RULES file counts as a Master Prompt change.

## 4. What belongs in a changelog and what belongs in a PKB file

PKB files are read by a model that needs the current rule. They state what is
true now. They do not carry the history of how a rule was arrived at, which
earlier version was wrong, or what a previous session got wrong — that is
noise at the point of use and it invites a reader to weigh a superseded form.

The changelog carries the history. Corrections, reversals and the reasoning
behind them go there, in full.

## 5. Corrections found in the EML library copies

The PKB ships flattened copies of the EML Praat Tools sources.

When PraatGen work turns up a defect in one of those procedures, fix it in the
PKB copy and record it in `UPSTREAM_CORRECTIONS.md`: procedure, source line,
defect, verified fix, and the evidence. Mark the edit in the PKB file with a
`# Provenance: PraatGen-only edit` line. The ledger is the handoff to the
plugin maintainer and the checklist for reconciling the two trees.

Keep Praat-level behavior out of it. A constraint that holds with no library
code involved belongs in the PraatGen reference files.

## 6. The procedure registry

`pkb/EML_PROCEDURE_REGISTRY.md` and `pkb/EML_PROCEDURE_INDEX.md` are generated by one tool. After any change to a
`pkb/eml-*.txt` file, regenerate it and check that it is current:

    python3 tools/build_procedure_registry.py
    python3 tools/build_procedure_registry.py --check

To build it from a plugin checkout instead of the PKB copies, pass the folder
that holds `stats/`, `graphs/` and `scripts/`:

    python3 tools/build_procedure_registry.py --src PATH/plugin_EML_StatsGraphs

The script reads each procedure's name, parameters and header comment from the
source and takes the version from the file's `Version:` line. Its `SECTIONS`
table fixes the order, title and plugin-tree path of each file; add a row there
when a library file joins the PKB. Procedures named in `EXCLUDE_NAMES` and
`EXCLUDE_PREFIXES` stay out of the registry. `PURPOSE_OVERRIDES` gives a purpose
to a procedure whose header yields none, and `PURPOSE_REPLACEMENTS` replaces a
purpose the header reader gets wrong. Write both from the procedure's source. `EML_PROCEDURE_GUIDE.md` keeps its
own version table and file notes, which are edited by hand.
