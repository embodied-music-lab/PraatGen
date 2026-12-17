#!/usr/bin/env python3
"""Static checks for a Praat script produced by PraatGen.

Usage:  python3 praatgen_lint.py SCRIPT.praat [PLAN.md] [PKB_FOLDER]
        python3 praatgen_lint.py --procedure NAME [NAME ...]
        python3 praatgen_lint.py --procedures-for SCRIPT.praat
        python3 praatgen_lint.py --audit AUDIT.md [--review-start | --second-check-start]
        python3 praatgen_lint.py --codeblock CODE.praat
        python3 praatgen_lint.py --plan-table SCRIPT.praat [PKB_FOLDER]

--audit checks a SELF-AUDIT file: every item of the SELF-AUDIT template is
there, a folder listing with file times and the script's name comes before
the first item, and the lint output is in the file. With --review-start it
also requires the section "Listing at review start", holding the audit
file's own row. With --second-check-start it requires the section "Change
list", with an entry, and the section "Listing at second check start",
holding the audit file's own row.

--codeblock checks code written in code-block mode (RULES_MODES.md STEP 2F).
It needs no plan and runs only the checks that apply to a short piece of
code: command references, functions, form numeric defaults, non-ASCII text,
procedure calls resolve, reserved names, old syntax, pause dialogs, field
labels, nested queries, the perturbation pitch track, words before a
command, and File writes, which blocks every line that writes a file.

--procedure prints EML library procedures ready to paste at the end of a
script: each named procedure and every library procedure it calls or whose
variables it reads, with its header comment, renamed to the emlPG prefix and
otherwise verbatim. NAME may
carry @, the eml prefix or the emlPG prefix. Exit status 1 names any NAME the
library doesn't have.

--procedures-for prints the same text for exactly the library procedures
SCRIPT.praat calls, and the procedures those call or read, so the pasted
copies hold no procedure the script never calls.

--plan-table prints the plan for an existing script: the line "Mode:
modification" and a COMMAND PLAN table with one row for each command the
script calls, its object type, the arguments of its first call, and its
source in the command files. A command the command files don't verify gets
an empty Source and a line under the table saying why. Class is A except for
Rule 10's B and C commands.

With PKB_FOLDER, the command reference files are read from that folder.
Without it, the index embedded at the end of this file is used (the PKB copy,
TOOL_PRAATGEN_LINT.txt, carries one). With neither, the pkb folder beside the
folder that holds this file is used. PLAN.md holds the command plan: a
markdown table whose header row has the columns Command and Source.

Every procedure PraatGen writes starts with emlPG. A name that is emlPG
followed by an EML library procedure's name, less its leading eml, is a copy
of that procedure (emlPGMedian copies emlMedian) and must match it. Any other
emlPG name is the script's own procedure. A changed library procedure takes
an emlPG name the library doesn't use, with the line "# Changed from
@emlMedian: what changed and why" directly above it.

A file that lives inside a plugin declares the plugin's procedure prefix in
its plan, as a line "Plugin register: emlRt" (several, comma-separated, are
allowed). It may then include a sibling file by bare name, a procedure it
defines and doesn't call is a note, and only names that are EML library
procedures count as unrenamed library copies. Its library copies take emlPG
like any other.

Each finding is BLOCKING or NOTE, with its script line. Resolve every
BLOCKING finding before the script ships; a NOTE names what to check, and
the SELF-AUDIT answers each one (CHECKPOINTS step 3). The
first output line is a summary; each check follows, with its findings or
"no findings"; the last line is a one-line tally per severity.

Checks:
  Command references   Every command call against the COMMANDS_*.txt files
                       and the two catalogue part files (outcomes below).
                       The command is read after noprogress, nocheck, nowarn,
                       demo and asynchronous, in any order, and after an
                       assignment, including x += Command.
  Plan coverage        Every command called is a row of the command plan
                       (Rule 17); every row has a Source.
  Task coverage        The plan quotes the task under "Task as given" and has
                       a Requested | Produced by table; every row names what
                       produces it, or "dropped:" with the user's words.
  Plan features        A feature the plan's UX FEATURES block turns on is in
                       the script: graceful interrupt (a stop-file check),
                       dry-run mode (a preview) and the post-completion
                       summary.
  Form numeric defaults  real/positive/integer/natural (and vector) fields in
                       form ... endform have a quoted default (Rule 18).
  Non-ASCII text       Non-ASCII in a string on a line that writes a file
                       blocks; elsewhere it is a note, except inside a
                       library copy that matches its source. Writing
                       info$ () to a file is a note: that text comes from
                       procedures this check does not follow. A string on
                       an Info window line is not reported when no line
                       writes info$ () to a file, since it can't reach one.
  Plugin includes      include only from a relative folder named *_lib, or
                       a sibling file by bare name inside a plugin.
  Library prefix       eml library procedures are copied as emlPG<Name>, and
                       reads of their variables use the same name. A name
                       under the retired emlAltPG prefix blocks, with the
                       name it needs.
  Procedure names      A procedure the file defines whose name doesn't start
                       with emlPG is a note: a procedure PraatGen writes
                       starts with emlPG, and one already in the user's
                       script or plugin keeps its name.
  Procedure calls      Every @name call has a procedure definition, and every
                       emlPG<Name>.variable read names a procedure the script
                       defines.
  Unused procedures    A procedure the file defines and no line in it calls.
                       A library copy or a changed library procedure blocks;
                       the script's own procedure, or any procedure in a
                       plugin, is a note. A file inside a *_lib folder is
                       left out.
  Own procedures       Each procedure the script defines for itself (Rule 34).
                       One whose body is a library procedure's body, under
                       another name, blocks: copy the library procedure. A
                       note names up to three library procedures whose names
                       match the procedure's name, out of those the rules,
                       appendices and procedure guide name. A
                       note also marks a procedure that wraps fixed$ (), one
                       that writes a number or a stand-in for an undefined
                       one, one that pads cells in a loop to build a row, a
                       line that writes info$ () to a file, a line that
                       quotes a CSV text field by hand, and a line that pads
                       text one space at a time, each with the library
                       procedure the rules name for it.
  Library copies       Every emlPG copy of a library procedure, in the script
                       or an included file, matches its EML library source
                       line for line, apart from the prefix on procedure
                       names and on reads of their variables. An emlPG name
                       the library doesn't have is the script's own.
  Changed library procedures
                       A procedure with "# Changed from @emlName: what
                       changed and why" directly above it is a library
                       procedure the script has changed. The library must
                       have emlName, the procedure's own name starts with
                       emlPG and isn't a library copy's name, and the line
                       says what changed. It is listed in the report as
                       changed and is not compared with the library; every
                       other check treats it as the script's own code.
  Reserved names       No assignment, loop variable or procedure parameter
                       named e, pi or undefined.
  Old syntax           No do ( / do$ ( / call / select / plus / minus / echo /
                       printline / fileappend, no "Command... arguments"
                       form, and no free-standing 'variable' interpolation
                       outside a string ('name' inside a string is allowed).
                       The line "select all" is current syntax and passes.
  Comments             No comment after code on the same line, with ; or with
                       # (Rule 7). Verified library copies are left out.
  Pause dialogs        endPause: ends with 0, the cancel-button index. A
                       comment: line of the script's own blocks when the
                       text the check can count is more than 60 characters
                       (APPENDIX_F S0-WRAP). It counts string literals, the
                       longest element of a vector the script sets from a
                       literal list, and one character for any other
                       string$ (). Verified library copies are left out.
  Stop sentinel        A script that calls a *CheckStopSentinel procedure
                       inside a loop calls an *InitSentinel procedure after
                       that loop, so the file reads RUN after a normal
                       finish and after a stop (APPENDIX_F S5E).
  Field labels         Every form: and beginPause: field label gives a
                       variable name a script can read: a letter, then
                       letters, digits and underscores (Rule 20,
                       Referenceability). A hyphen, slash or apostrophe
                       before the parenthesis blocks.
  Hardcoded paths      No absolute path, file:// URL or UNC path in a string.
  Overwrite guard      A script that writes files checks fileReadable or
                       calls a *UniquePath* procedure. A note.
  CSV text fields      Text from a file list, an object name, a TextGrid
                       label or a form text field, joined bare to a ","
                       separator in a line written to a file, blocks: Rule
                       27 puts every CSV text field in double quotes, inner
                       quotes doubled. Text the check can't trace to one of
                       those sources isn't checked.
  Nested queries       No query command inside an expression (Rule 5E).
  Pitch tracks         Every Pitch object the script creates has a "# Pitch
                       track" line after the header that names the command's
                       method. No such line sits inside the header (above
                       its Version, ATTRIBUTION or RESEARCH USE DISCLOSURE
                       line). Every line names a variable a To Pitch
                       command assigns, is in the command plan, and says
                       recommended only for a pairing APPENDIX_D section 1
                       recommends (Rule 22B). A note when a track supplies
                       a PointProcess without a voice analysis line, or
                       when a frequency value from a track declared only
                       for voice analysis is written to a file, a Table or
                       the Info window. The check follows a value only
                       while its own variable, or a plain copy of it, is on
                       the line that writes it. It doesn't follow included
                       files, and it never judges a user's choice line.
  Perturbation pitch track  A script that measures jitter or shimmer also
                       builds a filtered autocorrelation Pitch, which its
                       sustained-tone check reads (APPENDIX_D section 3D).
  Progress windows     A note when a command the noprogress house rule lists
                       as opening a progress window has no noprogress, and
                       when noprogress is on a command the rule lists as
                       opening none. noprogress in front of an assignment
                       blocks: Praat stops the script there. Commands the
                       rule lists in neither list raise nothing.
  Words before a command  noprogress, nocheck, nowarn, demo and asynchronous
                       where Praat stops or skips the line: in front of an
                       assignment (nocheck there skips the line without a
                       message), and asynchronous directly after the
                       assignment sign. Also the commands that fail after
                       demo: the two Mouse selects commands (Praat stops),
                       and Save as PDF file and the two Save as PNG file
                       commands (the file is blank).
  Functions            Every function call is spelled as
                       APPENDIX_B_FUNCTIONS.txt spells it.
  Read tokens          Each line "RULES_NAME.md: token" in the plan names
                       that file's real read token. RULES_CODE.md must be
                       listed. The linter holds only a one-way hash of each
                       pairing, so it can confirm a token but never reveal it.

Command references. The selection's type is inferred from the commands that
created the selected objects, from a literal file extension in Read from file:,
and from object arguments passed to procedures. Entries in
COMMANDS_Universal.txt, COMMANDS_PictureWindow.txt, COMMANDS_DemoWindow.txt
and COMMANDS_Editor.txt apply whatever the selection is.
  VERIFIED        Name and argument count match a curated COMMANDS_*.txt
                  entry for the selection's type or for any type.
  ARITY MISMATCH  A curated entry documents the name's arguments with a
                  different count. Blocks.
  ARGS UNDOCUMENTED  The curated entries list the name with no argument list
                  and the script passes arguments. A note.
  CATALOGUE ONLY  No curated entry. Only the catalogue (two PART files) lists
                  the name, with the same argument count. The catalogue is the
                  last fallback and its counts run low, so this blocks until
                  the Praat manual, a sandbox probe or Paste Commands confirms
                  the call (Rule 12).
  NO ARGUMENT LIST  Only the catalogue lists the name, with no arguments or a
                  different count. The catalogue drops some fields, so its
                  count can't confirm the call. Blocks.
  TYPE UNKNOWN    The selection's type isn't inferred, or the name has no
                  listing for it, and the listing types disagree on the
                  count. A note when the script's count matches a listing;
                  blocks when it matches none.
  NOT FOUND       No reference file lists the name. Blocks.
A blocked call is cleared by a Praat manual citation or Paste Commands output.
Script inventory. After the checks the linter prints what the script holds,
one row each: loops, pause dialogs, procedures defined, file writes, objects
created, removal lines, created variables that no removal line names, and
numbers typed into command arguments (0 and 1 left out). Each row gives its
count, then every script line. The SELF-AUDIT takes its counts and its "no",
"every" and "all" claims about the script from these rows. A row counts what
is written: an ID copied to another variable and removed under that name,
or removed inside a procedure that takes it as a parameter, still shows under
its first name.

Exit status: 1 when any finding blocks, 0 otherwise, 2 on a usage error.
"""
import bisect
import hashlib
import os
import re
import sys
from collections import defaultdict

QUERY_WORDS = ('Get', 'Count', 'Is', 'List', 'Report')
QUERY = tuple(w + ' ' for w in QUERY_WORDS)
# Assignment target: a name, possibly built with 'interpolation' (.row'.i'$),
# possibly indexed (a# [2]).
ASSIGN = re.compile(r"^[.\w]+(?:'[.\w]+[$#]?'[.\w]*)*[$#]*\s*(?:\[[^\]]*\]\s*)?=\s*(?!=)")
PREFIXES = ('noprogress ', 'nocheck ', 'nowarn ')
# Every word Praat accepts in front of a command, in any order and any number
# (sys/praat_script.cpp): the three above, demo and asynchronous.
LEAD_INS = PREFIXES + ('demo ', 'asynchronous ')
# x += Command, and -=, *=, /=: Praat runs the command and uses its result.
COMPOUND = re.compile(r"^[.\w]+(?:'[.\w]+[$#]?'[.\w]*)*[$#]*\s*(?:\[[^\]]*\]\s*)?[-+*/]=\s*")
# Commands that fail when demo stands in front of them. Praat's source gives
# each a separate branch for the Demo window (sys/praat_picture.cpp).
DEMO_MOUSE = 'Praat stops with "Mouse commands are not available inside pictures."'
DEMO_SAVE = ('the file it writes is blank; save the Demo window with "Save Demo '
             'window as PDF file:" (COMMANDS_DemoWindow.txt Section 15)')
DEMO_BLOCKED = {'Mouse selects inner viewport': DEMO_MOUSE,
                'Mouse selects outer viewport': DEMO_MOUSE,
                'Save as PDF file': DEMO_SAVE,
                'Save as 300-dpi PNG file': DEMO_SAVE,
                'Save as 600-dpi PNG file': DEMO_SAVE}
ASYNC_ONLY = ('asynchronous goes only in front of a command whose result is not '
              'assigned')
ASYNC_ASSIGNED = ('asynchronous directly after the assignment sign stops the script: '
                  'Praat reads the rest as a formula; ' + ASYNC_ONLY)
NON_ARG_FIELDS = {'COMMENT'}

# Reference files (COMMANDS_<name>.txt) and catalogue sections whose commands
# apply whatever the selection is.
TYPE_FREE = {'Universal', 'PictureWindow', 'DemoWindow', 'Editor',
             'Objects', 'Picture', 'Daata'}
EDITOR = 'Editor'

# Commands whose new object has the same type as the selection.
SAME_TYPE = {'Copy', 'Extract part', 'Extract one channel', 'Resample',
             'Filter (pass Hann band)', 'Filter (stop Hann band)',
             'Convert to mono', 'Convert to stereo', 'Remove noise',
             'Lengthen (overlap-add)'}
# Name prefixes of commands that create an object and select it.
CREATORS = ('To ', 'Extract ', 'Create ', 'Read ', 'Down to ', 'Up to ',
            'Open ', 'Concatenate', 'Merge')
# Commands whose result type the name does not spell out. Derivative is the
# Electroglottogram command, which returns a Sound (COMMANDS_Electroglottogram).
FIXED_RESULT = {'Open long sound file': 'LongSound', 'Derivative': 'Sound'}
# Read from file: result type by literal file extension (lower case). An
# extension that names a type (.Pitch, .Table) gives that type.
READ_EXT = {'textgrid': 'TextGrid', 'csv': 'Table', 'tsv': 'Table',
            'txt': 'Table', 'table': 'Table', 'wav': 'Sound', 'aif': 'Sound',
            'aiff': 'Sound', 'aifc': 'Sound', 'flac': 'Sound', 'mp3': 'Sound',
            'ogg': 'Sound', 'nist': 'Sound'}

# form fields whose default must be a quoted string (Rule 18).
NUMERIC_FIELDS = ('real', 'positive', 'integer', 'natural',
                  'realvector', 'positivevector', 'integervector')
FILE_WRITERS = ('writeFile', 'writeFileLine', 'appendFile', 'appendFileLine')
RESERVED = ('e', 'pi', 'undefined')
OLD_KEYWORDS = ('select', 'plus', 'minus', 'echo', 'printline', 'fileappend')
# An absolute path at the start of a string, after a space or after "=".
ABS_PATH = re.compile(r'(?:^|[\s=])(/Users\b|/home/|/Volumes/|/tmp/|/mnt/|'
                      r'/var/|/opt/|/Applications/|~/|file://|[A-Za-z]:[\\/])')
# Forms recognized only at the start of a string: UNC path, C:folder.
ABS_PATH_START = re.compile(r'^(\\\\|[A-Za-z]:[A-Za-z])')
LIB_PREFIX = 'emlPG'
# The retired prefix for a changed library procedure, reported with the name it needs.
OLD_ALT_PREFIX = 'emlAltPG'
# The line above a changed library procedure: # Changed from @emlMedian: what changed and why
CHANGED_FROM = re.compile(r'^[#;]\s*Changed from @(eml\w+)(?:\s*:\s*(.*))?$')
# The header --procedure writes above each copy: # --- emlPGMedian, copied verbatim from eml-x.txt ---
COPY_HEADER = re.compile(r'^#\s*---\s*(emlPG\w+), copied verbatim from (\S+)\s*---$')
BODY_WIDTH = 70
LIST_WIDTH = 6


# ---------------------------------------------------------------- parsing

def split_args(text):
    """Split an argument list at top-level commas."""
    if text.strip() == '':
        return []
    args, depth, cur, quote = [], 0, '', False
    i = 0
    while i < len(text):
        c = text[i]
        if quote:
            cur += c
            if c == '"':
                if i + 1 < len(text) and text[i + 1] == '"':
                    cur += '"'
                    i += 1
                else:
                    quote = False
        elif c == '"':
            quote = True
            cur += c
        elif c in '([{':
            depth += 1
            cur += c
        elif c in ')]}':
            depth -= 1
            cur += c
        elif c == ',' and depth == 0:
            args.append(cur.strip())
            cur = ''
        else:
            cur += c
        i += 1
    args.append(cur.strip())
    return args


def scan_strings(text):
    """Return (code, strings): code is text with every string literal's
    contents blanked (quotes kept, offsets unchanged); strings is a list of
    (offset of the opening quote, literal contents with "" undoubled)."""
    code, strings = [], []
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c != '"':
            code.append(c)
            i += 1
            continue
        start, buf = i, []
        code.append('"')
        i += 1
        while i < n:
            if text[i] == '"':
                if i + 1 < n and text[i + 1] == '"':
                    buf.append('"')
                    code.append('  ')
                    i += 2
                    continue
                break
            buf.append(text[i])
            code.append(' ')
            i += 1
        if i < n:
            code.append('"')
            i += 1
        strings.append((start, ''.join(buf)))
    return ''.join(code), strings


class Line:
    """One logical line: continuation lines joined, with a map back to the
    physical line of any offset."""

    def __init__(self, n, text, in_form):
        self.n = n
        self.text = text
        self.in_form = in_form
        self.starts = [0]
        self.lines = [n]
        self._scan = None

    def join(self, n, more):
        self.text += ' '
        self.starts.append(len(self.text))
        self.lines.append(n)
        self.text += more

    def line_at(self, offset):
        return self.lines[bisect.bisect_right(self.starts, offset) - 1]

    @property
    def code(self):
        if self._scan is None:
            self._scan = scan_strings(self.text)
        return self._scan[0]

    @property
    def strings(self):
        if self._scan is None:
            self._scan = scan_strings(self.text)
        return self._scan[1]


def read_lines(path):
    """Logical lines of a script, comments removed, form lines marked."""
    with open(path, encoding='utf-8') as f:
        raw = f.read().split('\n')
    out = []
    in_form = False
    for n, line in enumerate(raw, 1):
        s = line.strip()
        if s.startswith('...') and out:
            out[-1].join(n, s[3:].strip())
            continue
        if s == '' or s[0] in '#;!':
            continue
        if not in_form and (s == 'form' or s.startswith('form ')
                            or s.startswith('form:')):
            in_form = True
            out.append(Line(n, s, True))
            continue
        out.append(Line(n, s, in_form))
        if in_form and s == 'endform':
            in_form = False
    return out


def lead_ins(body):
    """(the lead-in words at the start of body, the rest of body)."""
    found, again = [], True
    while again:
        again = False
        for p in LEAD_INS:
            if body.startswith(p):
                found.append(p.strip())
                body = body[len(p):].lstrip()
                again = True
    return found, body


def strip_prefixes(body):
    return lead_ins(body)[1]


def assignment(text):
    """(assignment target or None, the text after the sign). x += Command
    counts as an assignment when a command follows the sign."""
    m = ASSIGN.match(text)
    if m:
        return text[:m.end()].split('=')[0].strip(), text[m.end():]
    c = COMPOUND.match(text)
    if c and re.match(r'[A-Z]', strip_prefixes(text[c.end():])):
        return re.sub(r'\s*[-+*/]=\s*$', '', text[:c.end()]), text[c.end():]
    return None, text


def statement(text):
    """(assignment target or None, statement body without target/prefixes)."""
    target, body = assignment(text)
    return target, strip_prefixes(body)


def is_assignment(text):
    """True for x = ..., x += ... and the like."""
    return bool(ASSIGN.match(text) or re.match(r'^[.\w]+[$#]*\s*[-+*/]=', text))


def short(text):
    return text if len(text) <= BODY_WIDTH else text[:BODY_WIDTH - 3] + '...'


def name_list(names):
    names = sorted(names)
    if len(names) <= LIST_WIDTH:
        return ', '.join(names)
    return ', '.join(names[:LIST_WIDTH]) + f' and {len(names) - LIST_WIDTH} more'


# ------------------------------------------------------ command references

OBJECT_TYPE_HEADER = re.compile(r'^## Object type: ([A-Z]\w*(?:\s*&\s*[A-Z]\w*)*)')


def load_curated(pkb):
    """name -> list of (type, arity, file, line). A COMMANDS file's type comes
    from its name; a "## Object type: X" line sets it to X for the entries
    after it in that file (the SVD section of COMMANDS_Matrix.txt)."""
    ref = defaultdict(list)
    for fn in sorted(os.listdir(pkb)):
        if not (fn.startswith('COMMANDS_') and fn.endswith('.txt')):
            continue
        otype = fn[len('COMMANDS_'):-len('.txt')]
        path = os.path.join(pkb, fn)
        with open(path, encoding='utf-8') as f:
            raw_lines = f.read().split('\n')
        for n, raw in enumerate(raw_lines, 1):
            s = raw.strip()
            header = OBJECT_TYPE_HEADER.match(raw)
            if header:
                otype = re.sub(r'\s*&\s*', ' & ', header.group(1))
                continue
            if s.startswith('# Verified:'):
                call = s[len('# Verified:'):].strip()
                name, _, args = call.partition(':')
                ref[name.strip()].append(
                    (otype, len(split_args(args)), fn, n))
                continue
            if not raw.startswith('  ') or s.startswith('#') or not s:
                continue
            if not re.match(r'[A-Z]', s):
                continue
            # An argument list continued on the next line with "...".
            k = n
            while k < len(raw_lines) and raw_lines[k].strip().startswith('...'):
                s += ' ' + raw_lines[k].strip()[3:].strip()
                k += 1
            # A trailing verification tag: [V], [V-n], [S].
            s = re.sub(r'\s+\[[A-Z][\w-]*\]$', '', s)
            name, colon, params = s.partition(':')
            name = name.strip().rstrip('?').strip()
            arity = len(split_args(params)) if colon else 0
            ref[name].append((otype, arity, fn, n))
    return ref


TOKEN_LINE = re.compile(r"^\s*[-*|]?\s*`?(RULES_[A-Z]+\.md)`?\s*[:|]\s*`?([a-z]+-\d{3})`?", re.M)


def token_hash(name, token):
    return hashlib.sha256(f'{name}:{token}'.encode('utf-8')).hexdigest()


def load_token_hashes(pkb):
    """RULES file name -> hash of the pairing with the token on its last
    line ("End of RULES_X.md. Read token: word-NNN")."""
    out = {}
    for fn in sorted(os.listdir(pkb)):
        if not (fn.startswith('RULES_') and fn.endswith('.md')):
            continue
        with open(os.path.join(pkb, fn), encoding='utf-8') as f:
            lines = [s.strip() for s in f.read().split('\n') if s.strip()]
        m = re.search(r'Read token:\s*([a-z]+-\d{3})\s*$', lines[-1]) if lines else None
        if m:
            out[fn] = token_hash(fn, m.group(1))
    return out


FUNCTIONS_FILE = 'APPENDIX_B_FUNCTIONS.txt'
FUNCTION_NAME = re.compile(r"(?<![\w.$#@'])([a-z][A-Za-z0-9_]*(?:\$##|\$#|\$|##|#)?)\s*\(")
FUNCTION_ENTRY = re.compile(r"^ ([a-z][A-Za-z0-9_]*(?:\$##|\$#|\$|##|#)?)\s*\(")


GHOST_MARK = re.compile(r"\[(?:CATALOGUE GHOST|MANUAL-LISTED, IMPLEMENTATION ABSENT[^\]—]*)(?:\s*[—-]+\s*(.*?))?\]")


def load_ghosts(pkb):
    """name -> advice for functions APPENDIX_B_FUNCTIONS.txt marks
    [CATALOGUE GHOST] or [MANUAL-LISTED, IMPLEMENTATION ABSENT]: listed by
    Praat, refused when run."""
    out = {}
    path = os.path.join(pkb, FUNCTIONS_FILE)
    if not os.path.isfile(path):
        return out
    with open(path, encoding='utf-8') as f:
        for raw in f.read().split('\n'):
            m = FUNCTION_ENTRY.match(raw)
            g = GHOST_MARK.search(raw) if m else None
            if g:
                out.setdefault(m.group(1), (g.group(1) or '').strip())
    return out


def load_functions(pkb):
    """name -> line in APPENDIX_B_FUNCTIONS.txt where it first appears."""
    out = {}
    path = os.path.join(pkb, FUNCTIONS_FILE)
    if not os.path.isfile(path):
        return out
    with open(path, encoding='utf-8') as f:
        for n, raw in enumerate(f.read().split('\n'), 1):
            # Entry lines only: a space, the name, then "(". Words followed
            # by "(" in the notes are not function names.
            m = FUNCTION_ENTRY.match(raw)
            if m:
                out.setdefault(m.group(1), n)
    return out


CATALOGUE_PARTS = ('PRAAT_DEFINITIVE_CATALOGUE_PART1.txt',
                   'PRAAT_DEFINITIVE_CATALOGUE_PART2.txt')


def load_catalogue(pkb):
    """name -> list of (type, arity, file, line). Arity excludes COMMENT
    fields. The catalogue is in two parts; each line is counted in its part."""
    cat = defaultdict(list)
    for part in CATALOGUE_PARTS:
        path = os.path.join(pkb, part)
        if not os.path.exists(path):
            continue
        with open(path, encoding='utf-8') as f:
            lines = f.read().split('\n')
        otype, entry = None, None
        for n, raw in enumerate(lines, 1):
            m = re.match(r'^  (\S.*?)\s+\(\d+ commands?\)\s*$', raw)
            if m and n > 1 and lines[n - 2].startswith('====='):
                otype = m.group(1)
                entry = None
                continue
            if otype is None:
                continue
            if re.match(r'^  [A-Z]', raw) and not raw.startswith('   '):
                name = re.sub(r'\s*\[alias\]\s*$', '', raw.strip())
                entry = [otype, 0, part, n]
                cat[name].append(entry)
                continue
            fm = re.match(r'^    ([A-Z_]+)\s', raw)
            if fm and entry is not None and fm.group(1) not in NON_ARG_FIELDS:
                entry[1] += 1
    return {k: [tuple(e) for e in v] for k, v in cat.items()}


def sole_owners(curated, catalogue):
    """name -> the one object type that lists it, for names that no
    type-free reference lists and exactly one object type lists."""
    owners = defaultdict(set)
    for src in (curated, catalogue):
        for name, entries in src.items():
            owners[name].update(e[0] for e in entries)
    out = {}
    for name, ts in owners.items():
        if ts & TYPE_FREE:
            continue
        ts = {t for t in ts if re.match(r'[A-Z]', t)}
        if len(ts) == 1 and ' & ' not in next(iter(ts)):
            out[name] = next(iter(ts))
    return out


def infer_type(name, argtext, selection_type, types):
    """Type of the object a command creates, or None."""
    if name in SAME_TYPE:
        return selection_type
    if name in FIXED_RESULT:
        return FIXED_RESULT[name]
    if name == 'Read from file':
        args = split_args(argtext)
        m = re.match(r'^"[^"]*\.(\w+)"$', args[0]) if args else None
        if m:
            ext = m.group(1).lower()
            if ext in READ_EXT:
                return READ_EXT[ext]
            return next((t for t in types if t.lower() == ext), None)
        return None
    m = re.match(r'^Read (\w+) from ', name)
    if m:
        return m.group(1) if m.group(1) in types else None
    for verb in ('To ', 'Extract ', 'Create ', 'Down to ', 'Up to '):
        if name.startswith(verb):
            rest = name[len(verb):]
            if verb == 'Create ':
                rest = re.sub(r'^simple ', '', rest)  # Create simple Matrix
            base = re.sub(r'\s*\(.*\)\s*$', '', rest).strip()
            first = base.split(' ')[0]
            for cand in (base, first):
                if cand in types:
                    return cand
    return None


def selection_changers(lines):
    """procedure name -> whether its body can change the selection."""
    out, cur = {}, None
    for ln in lines:
        m = re.match(r'^procedure\s+([A-Za-z_][\w.]*)', ln.text)
        if m:
            cur = m.group(1)
            out[cur] = False
            continue
        if re.match(r'^endproc\b', ln.text):
            cur = None
            continue
        if cur is None:
            continue
        _t, body = statement(ln.text)
        if (body.startswith('@')
                or re.match(r'^(selectObject|plusObject|minusObject|removeObject)\b', body)
                or (re.match(r'[A-Z]', body) and not body.startswith(QUERY))):
            out[cur] = True
    return out


TEXT = 'text of '  # var_type key prefix for a string variable's literal value


def _walk(lines, types, owners, param_types, changers):
    """One pass of type tracking. Returns (rows, call sites), where a call
    site list holds, per procedure, the types of each call's arguments."""
    var_type = {}
    sel = []
    rows = []
    sites = defaultdict(list)
    chains = []
    outside = None
    in_editor = False
    count = [0]

    def anonymous(t):
        count[0] += 1
        key = f'<object {count[0]}>'
        var_type[key] = t
        return key

    def type_of(v):
        if v in var_type:
            return var_type[v]
        m = re.match(r'^"(\w+) ', v)
        return m.group(1) if m and m.group(1) in types else None

    def restore(vars_, selection):
        var_type.clear()
        var_type.update(vars_)
        sel[:] = selection

    for ln in lines:
        if ln.in_form:
            continue
        s = ln.text
        kw = re.match(r'^(if|elsif|elif|else|endif)\b', s)
        if kw:
            k = kw.group(1)
            if k == 'if':
                chains.append({'vars': dict(var_type), 'sel': list(sel),
                               'ends': [], 'else': False})
            elif chains:
                ch = chains[-1]
                ch['ends'].append((dict(var_type), list(sel)))
                if k == 'endif':
                    chains.pop()
                    if not ch['else']:
                        ch['ends'].append((ch['vars'], ch['sel']))
                    # A variable typed differently by two branches is untyped.
                    merged = {}
                    for key in set().union(*(d for d, _s in ch['ends'])):
                        vals = {d.get(key) for d, _s in ch['ends']}
                        merged[key] = vals.pop() if len(vals) == 1 else None
                    sels = [x for _d, x in ch['ends']]
                    restore(merged, sels[0] if all(x == sels[0] for x in sels) else [])
                else:
                    ch['else'] = ch['else'] or k == 'else'
                    restore(dict(ch['vars']), list(ch['sel']))
            continue
        if re.match(r'^editor\b', s):
            in_editor = True
            continue
        if re.match(r'^endeditor\b', s):
            in_editor = False
            continue
        proc = re.match(r'^procedure\s+([A-Za-z_][\w.]*)\s*(?::\s*(.*))?$', s)
        if proc:
            outside = list(sel)
            sel[:] = []
            params = [a.strip() for a in split_args(proc.group(2) or '')]
            for prm, t in zip(params, param_types.get(proc.group(1), [])):
                var_type[prm] = t
            continue
        if re.match(r'^endproc\b', s):
            if outside is not None:
                sel[:] = outside
                outside = None
            continue
        call = re.match(r'^@([A-Za-z_][\w.]*)\s*(?::\s*(.*))?$', s)
        if call:
            args = [a.strip() for a in split_args(call.group(2) or '')]
            sites[call.group(1)].append([type_of(a) for a in args])
            if changers.get(call.group(1), True):
                sel[:] = []
            continue
        target, body = statement(s)
        m = re.match(r'^(selectObject|plusObject|minusObject|removeObject)\s*:\s*(.*)$', body)
        if m:
            ids = [a.strip() for a in split_args(m.group(2))]
            if m.group(1) == 'selectObject':
                sel[:] = ids
            elif m.group(1) == 'plusObject':
                sel[:] = sel + ids
            else:
                sel[:] = [v for v in sel if v not in ids]
            continue
        if not re.match(r'[A-Z]', body):
            if target:
                # x = y copies y's type; x = selected ("Sound") is a Sound.
                b = body.strip()
                picked = re.match(r'^selected\s*\(\s*(?:"(\w+)")?', b)
                if target.endswith('$'):
                    # Kept so Read from file: path$ can use the extension.
                    lit = re.fullmatch(r'"([^"]*)"', b)
                    var_type[TEXT + target] = lit.group(1) if lit else None
                elif re.fullmatch(r'[.\w]+', b):
                    var_type[target] = type_of(b)
                elif picked and picked.group(1):
                    var_type[target] = picked.group(1) if picked.group(1) in types else None
                elif picked:
                    ts = {type_of(v) for v in sel}
                    var_type[target] = ts.pop() if len(ts) == 1 else None
                else:
                    var_type[target] = None
            continue
        name, colon, argtext = body.partition(':')
        name = name.strip()
        if '...' in name:
            continue  # old "Command... arguments" form; Old syntax reports it
        arity = len(split_args(argtext)) if colon else 0
        if in_editor:
            rows.append((ln.n, name, arity, [EDITOR], body))
            continue
        sel_types = sorted({type_of(v) for v in sel} - {None})
        if not sel_types and name in owners and len(sel) <= 1:
            # A command only one object type has tells the selection's type.
            t = owners[name]
            if sel:
                var_type[sel[0]] = t
            else:
                sel[:] = [anonymous(t)]
            sel_types = [t]
        rows.append((ln.n, name, arity, sel_types, body))
        if name.startswith(QUERY):
            continue
        if name == 'Read from file':
            first = split_args(argtext)[:1]
            if first and var_type.get(TEXT + first[0]) is not None:
                argtext = '"' + var_type[TEXT + first[0]] + '"'
        created = infer_type(name, argtext,
                             sel_types[0] if len(sel_types) == 1 else None, types)
        if target and not target.endswith('$'):
            var_type[target] = created
            sel[:] = [target]
        elif not target and (created or name in SAME_TYPE or name.startswith(CREATORS)):
            sel[:] = [anonymous(created)]
    return rows, sites


def command_rows(lines, types, owners=None):
    """(line, name, arity, selection types, body) for every command call.
    Repeats the pass so procedures defined above their calls get the types
    of the objects passed to them; a parameter passed different types at
    different call sites stays untyped."""
    owners = owners or {}
    changers = selection_changers(lines)
    param_types = {}
    for _pass in range(4):
        rows, sites = _walk(lines, types, owners, param_types, changers)
        found = {}
        for proc, calls_ in sites.items():
            width = max(len(c) for c in calls_)
            merged = []
            for i in range(width):
                vals = {c[i] if i < len(c) else None for c in calls_}
                merged.append(vals.pop() if len(vals) == 1 else None)
            found[proc] = merged
        if found == param_types:
            break
        param_types = found
    return rows


def where(e):
    """file:line of a reference entry, curated or catalogue."""
    return f'{e[2]}:{e[3]}'


def settle(arity, cur, cat, free):
    """Outcome for a call against the listings that apply to it: cur and
    cat for the selection's type, free for the type-free curated files."""
    hits = [e for e in cur if e[1] == arity]
    if hits:
        return 'VERIFIED', ', '.join(where(e) for e in hits)
    for entries in (cur, None, free):
        if entries is None:
            hit = next((e for e in cat if e[1] == arity), None)
            if hit:
                return 'CATALOGUE ONLY', where(hit)
            continue
        if not entries:
            continue
        if arity and all(e[1] == 0 for e in entries):
            return 'ARGS UNDOCUMENTED', (
                f'argument list not documented in {where(entries[0])}; '
                f'cite the Praat manual or Paste Commands')
        listed = ', '.join(sorted({f'{e[1]} in {where(e)}' for e in entries}))
        return 'ARITY MISMATCH', f'script passes {arity}; listed {listed}'
    if cat:
        listed = ', '.join(sorted({f'{e[1]} ({e[0]}, {e[2]}:{e[3]})' for e in cat}))
        return 'NO ARGUMENT LIST', f'script passes {arity}; catalogue lists {listed}'
    return 'NOT FOUND', ''


OUTCOME_LEVEL = [('BLOCKING', 'NOT FOUND'), ('BLOCKING', 'TYPE UNKNOWN'),
                 ('BLOCKING', 'NO ARGUMENT LIST'), ('BLOCKING', 'ARITY MISMATCH'),
                 ('BLOCKING', 'CATALOGUE ONLY'),
                 ('NOTE', 'TYPE UNKNOWN'), ('NOTE', 'ARGS UNDOCUMENTED')]


def check_commands(rows, curated, catalogue):
    """Findings for the command reference check, in outcome order."""
    groups = defaultdict(list)
    verified = []
    for n, name, arity, sel_types, body in rows:
        cur_all = curated.get(name, [])
        cat_all = catalogue.get(name, [])
        free = [e for e in cur_all if e[0] in TYPE_FREE]
        hit = (next((e for e in free if e[1] == arity and e[0] == 'Universal'), None)
               or next((e for e in free if e[1] == arity), None))
        if hit:
            verified.append(f'line {n}: {short(body)} -- {where(hit)} (any type)')
            continue
        if name.startswith('Create '):
            # A creation command needs no selection: its listing is the one
            # for the type it creates.
            made = infer_type(name, '', None, {e[0] for e in cur_all})
            hit = next((e for e in cur_all if made and e[0] == made and e[1] == arity), None)
            if hit:
                verified.append(f'line {n}: {short(body)} -- {where(hit)} (creates {made})')
                continue
        want = set(sel_types)
        cur = [e for e in cur_all if e[0] not in TYPE_FREE and (
            e[0] in want or set(e[0].split(' & ')) == want)]
        cat = [e for e in cat_all if want and (
            e[0] in want or e[0] in TYPE_FREE or set(e[0].split(' & ')) == want)]
        if want and (cur or cat):
            scope = '+'.join(sel_types)
        else:
            scope = '+'.join(sel_types) + ' (no listing)' if want else 'any type'
            cur = [e for e in cur_all if e[0] not in TYPE_FREE]
            cat = cat_all
            arities = {e[1] for e in cur_all + cat_all}
            if len(arities) > 1:
                matches = {e[0] for e in cur_all + cat_all if e[1] == arity}
                lead = (f'no listing for {"+".join(sel_types)}' if want
                        else 'type not inferred')
                cur_matches = {e[0] for e in cur_all if e[1] == arity}
                if cur_matches:
                    groups[('NOTE', 'TYPE UNKNOWN')].append(
                        (n, body, f'{lead}; argument count matches {name_list(matches)}'))
                elif matches:
                    groups[('BLOCKING', 'CATALOGUE ONLY')].append(
                        (n, body, f'{lead}; argument count matches only catalogue '
                         f'entries for {name_list(matches)}'))
                else:
                    owners = {e[0] for e in cur_all + cat_all}
                    groups[('BLOCKING', 'TYPE UNKNOWN')].append(
                        (n, body, f'{lead}; script passes {arity}; listed on '
                         f'{name_list(owners)} with counts '
                         + ', '.join(str(a) for a in sorted(arities))))
                continue
        outcome, detail = settle(arity, cur, cat, free)
        if outcome == 'VERIFIED':
            verified.append(f'line {n}: {short(body)} -- {detail} ({scope})')
            continue
        level = 'NOTE' if outcome == 'ARGS UNDOCUMENTED' else 'BLOCKING'
        groups[(level, outcome)].append(
            (n, body, f'{detail} ({scope})' if detail else scope))
    findings = []
    for key in OUTCOME_LEVEL:
        for n, body, info in groups.get(key, []):
            findings.append((key[0], n, f'{key[1]}: {short(body)} -- {info}'))
    return findings, verified


# --------------------------------------------------------- plan coverage

def table_cells(line):
    s = line.strip()
    if not s.startswith('|'):
        return None
    s = s[1:]
    if s.endswith('|'):
        s = s[:-1]
    return [c.strip() for c in s.split('|')]


def plan_name(cell):
    return cell.strip().strip('`').strip().rstrip(':').strip()


def read_plan(path):
    """List of (plan line, command, source) from every table whose header
    has Command and Source columns."""
    with open(path, encoding='utf-8') as f:
        lines = f.read().split('\n')
    rows = []
    i = 0
    while i < len(lines):
        cells = table_cells(lines[i])
        heads = [c.strip('*').lower() for c in cells] if cells else []
        if 'command' in heads and 'source' in heads:
            ci, si = heads.index('command'), heads.index('source')
            i += 1
            while i < len(lines):
                row = table_cells(lines[i])
                if row is None:
                    break
                if not all(re.fullmatch(r':?-{2,}:?', c) for c in row if c):
                    cmd = plan_name(row[ci]) if ci < len(row) else ''
                    src = row[si].strip() if si < len(row) else ''
                    if cmd:
                        rows.append((i + 1, cmd, src))
                i += 1
            continue
        i += 1
    return rows


def plugin_registers(plan_path):
    """Prefixes from the plan's 'Plugin register:' line, longest first. A plan
    with this line describes a file that lives inside a plugin."""
    if plan_path is None:
        return []
    with open(plan_path, encoding='utf-8', errors='replace') as f:
        m = re.search(r'^[\s*_>#-]*Plugin register:[\s*_]*(.+)$', f.read(), re.M | re.I)
    if not m:
        return []
    regs = [r for r in re.findall(r'[A-Za-z_]\w*', m.group(1)) if r != LIB_PREFIX]
    return sorted(set(regs), key=len, reverse=True)


def is_pg(name):
    """A name PraatGen gave a procedure: emlPG followed by the rest of the name."""
    return name.startswith(LIB_PREFIX) and len(name) > len(LIB_PREFIX)


def library_original(name, procs):
    """The library procedure an emlPG name copies, or None: emlPGMedian copies emlMedian."""
    if is_pg(name) and 'eml' + name[len(LIB_PREFIX):] in procs:
        return 'eml' + name[len(LIB_PREFIX):]
    return None


def comment_above(raw, i):
    """The comment lines directly above line i (0-based) of raw, stripped."""
    k = i
    while k > 0 and raw[k - 1].strip().startswith(('#', ';')):
        k -= 1
    return [s.strip() for s in raw[k:i]]


def changed_from(comment):
    """(library name, what changed) from a "# Changed from @emlName: ..." line, or None."""
    for s in comment:
        m = CHANGED_FROM.match(s)
        if m:
            return m.group(1), (m.group(2) or '').strip()
    return None


def check_checkpoint_files(script_path, plan_path):
    """The plan as sent must exist, predate the script, and still be covered
    by the current plan (CHECKPOINTS steps 1 and 2)."""
    if plan_path is None:
        return []
    if not plan_path.endswith('_plan.md'):
        return [('NOTE', 0, f'plan file is not named <name>_plan.md: {plan_path}')]
    with open(plan_path, encoding='utf-8', errors='replace') as f:
        head = f.read(4000)
    if re.search(r'^\s*Mode:\s*(DEBUGGING|modification)', head, re.M | re.I):
        return []  # DEBUGGING and modification requests have no sent plan
    sent = plan_path[:-len('_plan.md')] + '_plan_sent.md'
    if not os.path.isfile(sent):
        return [('BLOCKING', 0, f'missing {os.path.basename(sent)} (the plan as sent, never edited)')]
    findings = []
    if os.path.getmtime(sent) > os.path.getmtime(script_path):
        findings.append(('BLOCKING', 0, f'{os.path.basename(sent)} is newer than the script: the plan was not sent before the code'))
    sent_rows = {cmd for _l, cmd, _s in read_plan(sent)}
    now_rows = {cmd for _l, cmd, _s in read_plan(plan_path)}
    for cmd in sorted(sent_rows - now_rows):
        findings.append(('BLOCKING', 0, f'{cmd} was in the plan as sent but is missing from {os.path.basename(plan_path)}'))
    return findings


def check_plan(rows, plan_path):
    if plan_path is None:
        return [('BLOCKING', 0, 'plan not supplied')]
    plan = read_plan(plan_path)
    if not plan:
        return [('BLOCKING', 0, f'no table with Command and Source columns in {plan_path}')]
    findings = []
    planned = {cmd for _l, cmd, _s in plan}
    used = {}
    for n, name, *_rest in rows:
        used.setdefault(name, n)
    for name, n in sorted(used.items(), key=lambda kv: kv[1]):
        if name not in planned:
            findings.append(('BLOCKING', n, f'not in the command plan: {name}'))
    for pl, cmd, src in plan:
        if src == '':
            findings.append(('BLOCKING', 0, f'plan line {pl}: no Source for {cmd}'))
        # Rule 17's universal safe commands and dialog keywords are not
        # command calls the linter counts, so their rows are expected.
        if cmd not in used and 'rule 17' not in src.lower() and 'appendix_c' not in src.lower():
            findings.append(('NOTE', 0, f'plan line {pl}: {cmd} is never called'))
    return findings


TASK_HEADING = re.compile(r'^#{1,6}\s*Task as given\s*$', re.I)


def check_task_coverage(plan_path):
    """The plan quotes the task under "Task as given" and maps each requested
    item in a Requested | Produced by table. Returns (findings, summary)."""
    if plan_path is None:
        return [], ''
    with open(plan_path, encoding='utf-8') as f:
        lines = f.read().split('\n')
    findings = []
    start = next((i for i, s in enumerate(lines) if TASK_HEADING.match(s.strip())), None)
    if start is None:
        findings.append(('BLOCKING', 0, 'the plan has no "Task as given" section quoting the task'))
    else:
        body = []
        for s in lines[start + 1:]:
            if s.lstrip().startswith('#') or table_cells(s) is not None:
                break
            if s.strip():
                body.append(s)
        if not body:
            findings.append(('BLOCKING', 0,
                             f'plan line {start + 1}: "Task as given" quotes nothing'))
    rows, dropped, found = 0, 0, False
    i = 0
    while i < len(lines):
        cells = table_cells(lines[i])
        heads = [c.strip('*').lower() for c in cells] if cells else []
        if 'requested' in heads and 'produced by' in heads:
            found = True
            ri, pi = heads.index('requested'), heads.index('produced by')
            i += 1
            while i < len(lines):
                row = table_cells(lines[i])
                if row is None:
                    break
                if not all(re.fullmatch(r':?-{2,}:?', c) for c in row if c):
                    req = row[ri].strip() if ri < len(row) else ''
                    prod = row[pi].strip() if pi < len(row) else ''
                    if req:
                        rows += 1
                        if not prod:
                            findings.append(('BLOCKING', 0, f'plan line {i + 1}: nothing produces {short(req)}'))
                        elif prod.lower().startswith('dropped'):
                            dropped += 1
                            if len(prod.split(':', 1)[-1].strip()) < 3 or ':' not in prod:
                                findings.append(('BLOCKING', 0, f'plan line {i + 1}: {short(req)} dropped without '
                                                 "the user's words agreeing"))
                i += 1
            continue
        i += 1
    if not found:
        findings.append(('BLOCKING', 0, 'the plan has no table with Requested and Produced by columns'))
    elif rows == 0:
        findings.append(('BLOCKING', 0, 'the Requested | Produced by table has no rows'))
    summary = f'{rows} requested items mapped, {dropped} dropped' if found else ''
    return findings, summary


# ------------------------------------------------------- script checks

PLAN_FEATURES = [
    ('graceful interrupt', r'CheckStopSentinel|sentinel',
     'stop-file check (APPENDIX_F S5)'),
    ('dry-run mode', r'dry[\s_-]?run|preview',
     'dry-run preview (APPENDIX_F S6)'),
    ('post-completion', r'complete|summary',
     'post-completion summary (APPENDIX_F S8)'),
]
FEATURE_OFF = re.compile(r'not applicable|n/a|\boff\b|\bnone\b|not triggered|not used', re.I)


def check_plan_features(script_path, plan_path):
    """A feature the plan's UX FEATURES block turns on is in the script. The
    script is searched whole, comments included, for the feature's words."""
    if plan_path is None:
        return []
    with open(plan_path, encoding='utf-8', errors='replace') as f:
        plan = f.read().split('\n')
    with open(script_path, encoding='utf-8', errors='replace') as f:
        text = f.read()
    findings = []
    for i, row in enumerate(plan, 1):
        m = re.match(r'^[\s>*_-]*([A-Za-z][A-Za-z -]*?)[\s*_]*:[\s*_`]*(.*)$', row)
        if not m:
            continue
        label, value = m.group(1).strip().lower(), m.group(2).strip()
        for name, marker, what in PLAN_FEATURES:
            if label != name or not value or FEATURE_OFF.search(value):
                continue
            if not re.search(marker, text, re.I):
                findings.append(('BLOCKING', 0,
                                 f'plan line {i} turns on "{name}: {short(value)}" and '
                                 f'the script has no {what}'))
    return findings


def form_variable(label):
    """Praat's variable name for a form field label."""
    label = re.split(r'[(:]', label)[0].strip()
    if not label:
        return None
    return (label[0].lower() + label[1:]).replace(' ', '_')


def check_form_defaults(lines):
    findings = []
    for ln in lines:
        if not ln.in_form:
            continue
        m = re.match(r'^(' + '|'.join(NUMERIC_FIELDS) + r')(:\s*|\s+)(.*)$', ln.text)
        if not m:
            continue
        kind, sep, rest = m.groups()
        if ':' in sep:
            args = split_args(rest)
            if len(args) < 2:
                continue
            default = args[1]
            if not (default.startswith('"') and default.endswith('"')):
                findings.append(('BLOCKING', ln.n,
                                 f'{kind}: default {default} is not quoted -- {short(ln.text)}'))
        else:
            parts = rest.split(None, 1)
            default = parts[1].strip() if len(parts) > 1 else ''
            if default and not default.startswith('"'):
                findings.append(('BLOCKING', ln.n,
                                 f'old {kind} field, default {default} is not quoted -- '
                                 f'{short(ln.text)}'))
    return findings


def writes_file(body):
    if re.match(r'^(' + '|'.join(FILE_WRITERS) + r')\s*:', body):
        return True
    return bool(re.match(r'^(Save as\b|Write to .*\bfile\b)', body))


INFO_LINE = re.compile(r'^(?:(?:writeInfo|writeInfoLine|appendInfo|appendInfoLine)\s*:'
                       r'|@(?:emlPG|eml)Info(?:Line|Row|Rule|Section|Bar)\b)')


def check_non_ascii(lines, skip=()):
    """skip: (first, last) line ranges of library copies already verified
    against their source; a NOTE there would only repeat the library's own
    text. A file-writing line is still BLOCKING inside them."""
    findings = []
    info_to_file = any(writes_file(statement(ln.text)[1])
                       and re.search(r'\binfo\$\s*\(', ln.code) for ln in lines)
    for ln in lines:
        _t, body = statement(ln.text)
        level = 'BLOCKING' if writes_file(body) else 'NOTE'
        if level == 'NOTE' and not info_to_file and INFO_LINE.match(body):
            continue
        if level == 'BLOCKING' and re.search(r'\binfo\$\s*\(', ln.code):
            findings.append(('NOTE', ln.n,
                             'writes info$ () to a file -- the written text includes Info '
                             'window output from every procedure this script calls, which '
                             'this check does not follow. One non-ASCII character anywhere '
                             'in that output makes Praat write the whole file UTF-16 BE '
                             'by default (Rule 24C)'))
        if level == 'NOTE' and any(a <= ln.n <= b for a, b in skip):
            continue
        for start, lit in ln.strings:
            bad = sorted({c for c in lit if ord(c) > 127})
            if bad:
                off = start + 1 + lit.index(bad[0])
                chars = ' '.join(f'U+{ord(c):04X}' for c in bad)
                where_ = 'in a line that writes a file' if level == 'BLOCKING' \
                    else 'in a string (check it does not reach a file)'
                findings.append((level, ln.line_at(off),
                                 f'{chars} {where_} -- {short(lit)}'))
    return findings


def include_target(ln):
    m = re.match(r'^include\s+(.+)$', ln.text)
    return m.group(1).strip() if m else None


def check_includes(lines, registers=()):
    """A delivered script includes only from a relative *_lib folder. A file
    inside a plugin (the plan declares a plugin register) may also include a
    sibling file by bare name."""
    findings = []
    for ln in lines:
        path = include_target(ln)
        if path is None:
            continue
        p = path.replace('\\', '/')
        if registers and '/' not in p and not p.startswith(('~', "'")) \
                and not re.match(r'^[A-Za-z]:', p):
            continue
        absolute = p.startswith(('/', '~')) or re.match(r'^[A-Za-z]:', p)
        parent = p.rsplit('/', 1)[0] if '/' in p else ''
        if absolute or not parent.split('/')[-1].endswith('_lib'):
            findings.append(('BLOCKING', ln.n,
                             f'include outside a relative *_lib folder: {path}'))
    return findings


def procedures(lines):
    out = {}
    for ln in lines:
        m = re.match(r'^procedure\s+([A-Za-z_][\w.]*)', ln.text)
        if m:
            out.setdefault(m.group(1), ln.n)
    return out


def calls(ln):
    return [(m.group(1), m.start()) for m in
            re.finditer(r'@([A-Za-z_][\w.]*?)(?=[\s:(]|$)', ln.code)]


def check_prefix(lines, registers=(), procs=None):
    """An eml name that doesn't start with emlPG: a library procedure called, defined or
    read under its library name, or a name under the retired emlAltPG prefix. Inside a
    plugin (a plugin register is declared), only names that are library procedures
    count: the plugin's own procedures keep the names they have."""
    def flagged(name):
        if is_pg(name):
            return False
        if registers and procs is not None:
            return name in procs
        return True

    def why(name):
        if name.startswith(OLD_ALT_PREFIX) and name != OLD_ALT_PREFIX:
            return (f'the {OLD_ALT_PREFIX} prefix is retired: a changed library procedure '
                    f'takes an {LIB_PREFIX} name the library doesn\'t use, with '
                    f'"# Changed from @eml{name[len(OLD_ALT_PREFIX):]}: what changed and why" '
                    f'directly above it')
        return f'library procedures are copied as {LIB_PREFIX}<Name>'
    findings = []
    for ln in lines:
        for name, off in calls(ln):
            if re.match(r'eml[A-Z]', name) and flagged(name):
                findings.append(('BLOCKING', ln.line_at(off), f'@{name} -- {why(name)}'))
    for name, n in procedures(lines).items():
        if re.match(r'eml[A-Z]', name) and flagged(name):
            findings.append(('BLOCKING', n, f'procedure {name} -- {why(name)}'))
    for ln in lines:
        for m in LIB_QUALIFIED.finditer(ln.code):
            name = m.group(1)
            if re.match(r'eml(?:[A-Z]|_[a-z])', name) and flagged(name):
                var = re.match(r'\.([\w$#]+)', ln.code[m.end():]).group(1)
                if name.startswith(OLD_ALT_PREFIX):
                    msg = f'{name}.{var}: {why(name)}'
                else:
                    msg = (f'{name}.{var} reads a library procedure by its unprefixed '
                           f'name; the copy is {LIB_PREFIX}{name[3:]}, so read '
                           f'{LIB_PREFIX}{name[3:]}.{var}')
                findings.append(('BLOCKING', ln.line_at(m.start()), msg))
    return sorted(findings, key=lambda f: f[1])


def check_procedure_names(lines, procs):
    """A procedure this file defines whose name doesn't start with emlPG. Every procedure
    PraatGen writes starts with emlPG; one already in the user's script or plugin keeps
    its name, so this is a note the SELF-AUDIT answers. A library name or an emlAltPG
    name is left to the Library prefix check, which blocks it."""
    out = []
    for name, n in sorted(procedures(lines).items(), key=lambda kv: kv[1]):
        if is_pg(name) or name in procs or name.startswith(OLD_ALT_PREFIX):
            continue
        out.append(('NOTE', n, f'procedure {name} doesn\'t start with {LIB_PREFIX}: a '
                               f'procedure PraatGen writes starts with {LIB_PREFIX}, and one '
                               f'already in the user\'s script or plugin keeps its name'))
    return out


LIBRARY_FILE = re.compile(r'^eml-[\w-]+\.txt$')
PROC_DEF = re.compile(r'^procedure\s+([A-Za-z_]\w*)')


def load_procedures(pkb):
    """name -> [file, header comment, body] for every procedure in the PKB
    copies of the EML library (eml-*.txt). The body runs from the procedure
    line to its endproc, trailing spaces removed; the header is the block of
    comment lines directly above the procedure line."""
    out = {}
    for fn in sorted(os.listdir(pkb)):
        if not LIBRARY_FILE.match(fn):
            continue
        with open(os.path.join(pkb, fn), encoding='utf-8') as f:
            raw = [s.rstrip() for s in f.read().split('\n')]
        i = 0
        while i < len(raw):
            m = PROC_DEF.match(raw[i])
            if not m:
                i += 1
                continue
            j = i
            while j < len(raw) and not raw[j].startswith('endproc'):
                j += 1
            k = i
            while k > 0 and raw[k - 1].startswith('#'):
                k -= 1
            out.setdefault(m.group(1), [fn, '\n'.join(raw[k:i]),
                                        '\n'.join(raw[i:j + 1])])
            i = j + 1
    return out


LIB_NAME = re.compile(r'(@|^procedure\s+)(eml\w+)', re.M)
# A qualified read of another procedure's variables: emlMedian.result
LIB_QUALIFIED = re.compile(r'(?<![\w.@$#])(eml\w+)(?=\.[A-Za-z_])')
PG_NAME = re.compile(r'(?<!\w)emlPG(?=\w)')


def to_pg(text, names):
    """Rename library procedures to the emlPG prefix: at definitions, at calls,
    and where one procedure reads another's variables (emlMedian.result), so the
    read finds the variables the renamed procedure sets."""
    text = LIB_NAME.sub(lambda m: m.group(1) + LIB_PREFIX + m.group(2)[3:]
                        if m.group(2) in names else m.group(0), text)
    return LIB_QUALIFIED.sub(lambda m: LIB_PREFIX + m.group(1)[3:]
                             if m.group(1) in names else m.group(0), text)


def from_pg(text):
    """Undo to_pg. The library has no emlPG names, so this is its exact inverse."""
    return PG_NAME.sub('eml', text)


def reads_of(body, procs, own):
    """Library procedures whose variables the body reads by qualified name."""
    return [m.group(1) for m in LIB_QUALIFIED.finditer(body)
            if m.group(1) in procs and m.group(1) != own]


def code_of(body):
    """The body's code: Praat comment lines dropped and string literal contents blanked."""
    return '\n'.join(scan_strings(s)[0] for s in body.split('\n')
                     if not s.lstrip().startswith(('#', ';')))


def callees_of(body):
    return re.findall(r'@(eml\w+)', code_of(body))


# A file-level assignment: name = ..., name$ = ..., name# = ... (continuation lines follow it).
SETTING_DEF = re.compile(r'^([A-Za-z_]\w*[$#]?)\s*=(?!=)')
SETTINGS_NOTE = '# Library settings read by the procedures below'


def load_settings(pkb):
    """file -> [(variable names, lines)] of the top-level assignments, in file order,
    in each PKB library file; includes, calls and procedure bodies are left out."""
    out = {}
    for fn in sorted(os.listdir(pkb)):
        if not LIBRARY_FILE.match(fn):
            continue
        with open(os.path.join(pkb, fn), encoding='utf-8') as f:
            raw = [s.rstrip() for s in f.read().split('\n')]
        items, depth = [], False
        for i, s in enumerate(raw):
            if PROC_DEF.match(s):
                depth = True
            elif s.startswith('endproc'):
                depth = False
            elif not depth and (m := SETTING_DEF.match(s)):
                j = i + 1
                while j < len(raw) and raw[j].lstrip().startswith('...'):
                    j += 1
                items.append((m.group(1), raw[i:j]))
        if items:
            out[fn] = items
    return out


def settings_for(order, procs, settings):
    """The top-level assignment lines of every file that defines a variable read by
    the procedures in order, file by file in file order."""
    code = '\n'.join(code_of(procs[n][2]) for n in order)
    def read(var):
        tail = r'(?![\w$#])' if var[-1] not in '$#' else ''
        return re.search(r'(?<![\w.])' + re.escape(var) + tail, code)
    return [ln for fn, items in settings.items() if any(read(v) for v, _ in items)
            for _, lines in items for ln in lines]


def with_callees(names, procs):
    """The requested procedures, then every library procedure they call or whose
    variables they read, in turn."""
    order, queue = [], list(names)
    while queue:
        n = queue.pop(0)
        if n in order or n not in procs:
            continue
        order.append(n)
        code = code_of(procs[n][2])
        queue += [c for c in callees_of(procs[n][2]) if c != n]
        queue += reads_of(code, procs, n)
    return order


def extract(names, procs, settings=None):
    """Praat text for the procedures, renamed to emlPG, with their callees.
    Returns (text, unknown names)."""
    wanted, unknown = [], []
    for n in names:
        n = n.lstrip('@').rstrip(':')
        if n.startswith(LIB_PREFIX):
            n = 'eml' + n[len(LIB_PREFIX):]
        (wanted if n in procs else unknown).append(n)
    order = with_callees(wanted, procs)
    added = [n for n in order if n not in wanted]
    called = {c for n in order for c in callees_of(procs[n][2])}
    read_only = [n for n in added if n not in called]
    out = [f'# EML library procedures: {", ".join(wanted) or "none"}'
           + (f'; called or read by them: {", ".join(added)}' if added else '')]
    if read_only:
        out.append('# These are not called by the procedures above; those procedures read '
                   'variables these set. Call each before the procedures that read it: '
                   + ', '.join(LIB_PREFIX + n[3:] for n in read_only))
    lines = settings_for(order, procs, settings or {})
    if lines:
        out += ['', SETTINGS_NOTE] + lines
    for n in order:
        fn, header, body = procs[n]
        out.append('')
        out.append(f'# --- {LIB_PREFIX}{n[3:]}, copied verbatim from {fn} ---')
        if header:
            out.append(to_pg(header, procs))
        out.append(to_pg(body, procs))
    return '\n'.join(out) + '\n', unknown


def script_copies(path, seen=None):
    """(file, line number, name, body, comment above) for every emlPG procedure in the
    script and in the files it includes that exist on disk."""
    seen = set() if seen is None else seen
    path = os.path.normpath(path)
    if path in seen or not os.path.isfile(path):
        return []
    seen.add(path)
    with open(path, encoding='utf-8') as f:
        raw = [s.rstrip() for s in f.read().split('\n')]
    out = []
    for i, s in enumerate(raw):
        m = PROC_DEF.match(s.strip())
        if m and is_pg(m.group(1)):
            j = i
            while j < len(raw) and not raw[j].strip().startswith('endproc'):
                j += 1
            out.append((path, i + 1, m.group(1), raw[i:j + 1], comment_above(raw, i)))
    for ln in read_lines(path):
        target = include_target(ln)
        if target:
            out += script_copies(os.path.join(os.path.dirname(path), target), seen)
    return out


def check_library_copies(script_path, procs):
    """Every emlPG copy of a library procedure matches its library source, apart from
    the prefix. An emlPG name the library doesn't have is the script's own procedure,
    unless the header --procedure writes above a copy says it was copied: then the
    library has lost the procedure it came from. Returns (findings, verified names)."""
    findings, verified = [], []
    top = os.path.normpath(script_path)
    for path, n, name, body, above in script_copies(script_path):
        where_ = '' if path == top else f'{os.path.basename(path)} '
        orig = library_original(name, procs)
        if orig is None:
            header = next((m for s in above for m in [COPY_HEADER.match(s)]
                           if m and m.group(1) == name), None)
            if header:
                findings.append(('BLOCKING', 0 if where_ else n,
                                 f'{where_}{"line " + str(n) + ": " if where_ else ""}'
                                 f'procedure {name}: its header says it was copied from '
                                 f'{header.group(2)}, and the EML library has no '
                                 f'eml{name[len(LIB_PREFIX):]}'))
            continue
        lib = procs[orig][2].split('\n')
        got = from_pg('\n'.join(body)).split('\n')
        if got == lib:
            verified.append(name)
            continue
        k = next((i for i, (a, b) in enumerate(zip(got, lib)) if a != b),
                 min(len(got), len(lib)))
        expected = lib[k].strip() if k < len(lib) else '(the procedure ends here)'
        findings.append(('BLOCKING', 0 if where_ else n + k,
                         f'{where_}{"line " + str(n + k) + ": " if where_ else ""}'
                         f'{name} differs from {orig} in {procs[orig][0]} '
                         f'at its line {k + 1}; the source has: {short(expected)}. '
                         f'A copy keeps the library text: a changed procedure takes an '
                         f'{LIB_PREFIX} name the library doesn\'t use, with "# Changed from '
                         f'@{orig}: what changed and why" directly above it'))
    return findings, verified


def check_changed_procedures(script_path, procs):
    """Procedures with "# Changed from @emlName: what changed and why" directly above
    them: library procedures the script has changed. The library has emlName, the
    procedure's name starts with emlPG and isn't a library copy's name, and the line
    says what changed. Returns (findings, one description per changed procedure)."""
    with open(script_path, encoding='utf-8', errors='replace') as f:
        raw = [s.rstrip() for s in f.read().split('\n')]
    findings, changed = [], []
    for i, s in enumerate(raw):
        m = PROC_DEF.match(s.strip())
        mark = changed_from(comment_above(raw, i)) if m else None
        if mark is None:
            continue
        name, (orig, reason) = m.group(1), mark
        if orig not in procs:
            findings.append(('BLOCKING', i + 1,
                             f'procedure {name}: the EML library has no {orig}; the '
                             f'"Changed from" line names the library procedure this one changes'))
        elif not is_pg(name):
            findings.append(('BLOCKING', i + 1,
                             f'procedure {name} changes {orig}: a changed library procedure\'s '
                             f'name starts with {LIB_PREFIX}'))
        elif library_original(name, procs):
            findings.append(('BLOCKING', i + 1,
                             f'procedure {name} changes {orig} under a library copy\'s name, '
                             f'so it is compared with {library_original(name, procs)}: give '
                             f'it an {LIB_PREFIX} name the library doesn\'t use'))
        elif not reason:
            findings.append(('BLOCKING', i + 1,
                             f'procedure {name}: say what changed and why after '
                             f'"Changed from @{orig}:"'))
        else:
            changed.append(f'{name} (from {orig} in {procs[orig][0]})')
    return findings, changed


def lib_procedures(lines, script_dir, seen=None):
    """Procedures defined in included *_lib files that exist on disk."""
    seen = set() if seen is None else seen
    out = {}
    for ln in lines:
        path = include_target(ln)
        if path is None:
            continue
        full = os.path.normpath(os.path.join(script_dir, path))
        if full in seen or not os.path.isfile(full):
            continue
        seen.add(full)
        inc = read_lines(full)
        out.update(procedures(inc))
        out.update(lib_procedures(inc, os.path.dirname(full), seen))
    return out


def check_calls(lines, script_dir):
    defined = set(procedures(lines)) | set(lib_procedures(lines, script_dir))
    findings = []
    for ln in lines:
        for name, off in calls(ln):
            if name not in defined:
                findings.append(('BLOCKING', ln.line_at(off),
                                 f'@{name} has no procedure definition'))
        for m in LIB_QUALIFIED.finditer(ln.code):
            if is_pg(m.group(1)) and m.group(1) not in defined:
                findings.append(('BLOCKING', ln.line_at(m.start()),
                                 f'{m.group(1)}. reads the variables of a procedure '
                                 f'this script does not define'))
    return findings


def check_unused_procedures(lines, script_path, registers=(), procs=None, changed=()):
    """A procedure this file defines and no line in it calls (Rule 35). A copied
    library procedure (an emlPG name the library has, or one in changed, the names
    of changed library procedures) that nothing calls is dead code and blocks. The
    script's own procedure is a note, and so is any procedure in a plugin, where
    another file may call it. A file inside a *_lib folder holds procedures for other
    scripts and is left out."""
    folders = os.path.normpath(os.path.abspath(script_path)).split(os.sep)[:-1]
    if any(f.endswith('_lib') for f in folders):
        return []
    called = {name for ln in lines for name, _off in calls(ln)}
    findings = []
    for name, n in sorted(procedures(lines).items(), key=lambda kv: kv[1]):
        if name in called:
            continue
        copy = library_original(name, procs or {}) is not None or name in changed
        if copy and not registers:
            what = 'changed library procedure' if name in changed else 'library copy'
            findings.append(('BLOCKING', n, f'{what} {name} is defined and no line of this file '
                                            f'calls it: remove it, or call it'))
        else:
            findings.append(('NOTE', n, f'procedure {name} is defined and no line of this file calls it'))
    return findings


# ---- Own procedures (Rule 34) ------------------------------------------------

# Files that point a session to a library procedure by name.
POINTER_FILE = re.compile(r'^(PRAATGEN_RULES_FULL\.md|EML_PROCEDURE_GUIDE\.md|APPENDIX_\w+\.txt'
                          r'|BEST_PRACTICES_\w+\.(?:md|txt))$')
REGISTRY_FILE = 'EML_PROCEDURE_REGISTRY.md'
REGISTRY_ROW = re.compile(r'^\| `@(eml\w+)` \| (.*?) \| ')

def load_pointers(pkb):
    """name -> registry purpose, for every library procedure that the rules, an appendix,
    a best-practices file or the procedure guide names with an @. These are the
    procedures a session has been pointed to; the Own procedures check offers only these.
    The rules file is read from the folder, or from the one above it, where the plugin's
    skill folder keeps it."""
    reg = os.path.join(pkb, REGISTRY_FILE)
    if not os.path.isfile(reg):
        return {}
    purpose = {}
    with open(reg, encoding='utf-8') as f:
        for line in f:
            m = REGISTRY_ROW.match(line)
            if m:
                purpose[m.group(1)] = m.group(2).strip()
    named = set()
    paths = [os.path.join(pkb, fn) for fn in sorted(os.listdir(pkb)) if POINTER_FILE.match(fn)]
    above = os.path.join(pkb, os.pardir, 'PRAATGEN_RULES_FULL.md')
    if not os.path.isfile(os.path.join(pkb, 'PRAATGEN_RULES_FULL.md')) and os.path.isfile(above):
        paths.append(above)
    for path in paths:
        with open(path, encoding='utf-8') as f:
            for m in re.finditer(r'@(eml\w+)(\*?)', f.read()):
                if not m.group(2):
                    named.add(from_pg(m.group(1)))
    return {n: purpose[n] for n in sorted(named) if n in purpose}


OWN_STOP = frozenset(
    'a an and are as at be by for from if in into is it its of on one or so that the their '
    'then this to with when which each every not no does do can all any per also only than '
    'them these those was were will has have how what where who whose out up'.split())


def own_stem(w):
    for suf in ('ization', 'ation', 'ing', 'ed', 'es', 's'):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            w = w[:-len(suf)]
            break
    if len(w) > 3 and w[-1] == w[-2]:
        w = w[:-1]
    if len(w) > 3 and w.endswith('e'):
        w = w[:-1]
    return w


def own_words(text, letters=False):
    """The words of a name or a comment, in order: camel case split, lower case,
    common words dropped, endings trimmed so pad, pads and padded agree. A name keeps
    its single letters (letters=True), so FormatP is format and p, not format alone."""
    text = re.sub(r'([a-z0-9])([A-Z])', r'\1 \2', text)
    text = re.sub(r'([A-Z]+)([A-Z][a-z])', r'\1 \2', text)
    return [own_stem(w) for w in re.findall(r'[a-z]+', text.lower())
            if (w not in OWN_STOP and len(w) > 1) or (letters and len(w) == 1)]


def library_name_words(name):
    return own_words(re.sub(r'^eml_?', '', name), letters=True)


LOCAL_VAR = re.compile(r'(?<![\w$#\]])\.([A-Za-z_]\w*)')


def body_shape(body, name):
    """A procedure body reduced to what it does: comment and blank lines dropped, white
    space removed, the procedure's own name and its local variable names replaced by
    placeholders in order of first use. Two procedures with one shape differ only in
    their names. None when fewer than three lines of code sit between procedure and
    endproc."""
    code = [s.strip() for s in body if s.strip() and s.strip()[0] not in '#;!']
    if len(code) < 5:
        return None
    text = from_pg('\n'.join(code))
    text = re.sub(r'(?<![\w.])' + re.escape(from_pg(name)) + r'(?![\w])', 'P', text)
    seen = {}
    text = LOCAL_VAR.sub(lambda m: '.v%d' % seen.setdefault(m.group(1), len(seen)), text)
    return tuple(''.join(s.split()) for s in text.split('\n'))


def script_procedures(path, procs):
    """(kind, first line, last line, name, comment, body) for each procedure in the file.
    kind is 'alt' for a changed library procedure (a "Changed from" line above it, or
    the retired emlAltPG prefix, which the Library prefix check blocks), 'copy' for a
    library copy, 'own' otherwise. The comment is the block of comment
    lines directly above the procedure line."""
    with open(path, encoding='utf-8') as f:
        raw = [s.rstrip() for s in f.read().split('\n')]
    out, i = [], 0
    while i < len(raw):
        m = PROC_DEF.match(raw[i].strip())
        if not m:
            i += 1
            continue
        name = m.group(1)
        j = i
        while j < len(raw) - 1 and not raw[j].strip().startswith('endproc'):
            j += 1
        above = comment_above(raw, i)
        comment = ' '.join(s.lstrip('#;').strip() for s in above
                           if re.search(r'[A-Za-z]{2}', s))
        if changed_from(above) or name.startswith(OLD_ALT_PREFIX):
            kind = 'alt'
        elif library_original(name, procs):
            kind = 'copy'
        else:
            kind = 'own'
        out.append((kind, i + 1, j + 1, name, comment, raw[i:j + 1]))
        i = j + 1
    return out


# First words of a library name that name a utility job by themselves (Rule 34).
UTILITY_HEADS = frozenset(own_stem(w) for w in
                          ('pad', 'wrap', 'sort', 'rank', 'validate', 'sanitize'))


def pointer_candidates(name, comment, pointers, uses=()):
    """Up to three pointed-to library procedures whose names match this procedure's name:
    every word of the library name is in this name; or this name has all but one of the
    library name's words, at least two of them, and one of those is in at most three
    pointed-to names; or the library name starts with one of the utility words above
    and this name has it.
    Words the comment shares with the library name only order the matches. A library
    procedure this procedure already calls (uses) is not offered."""
    mine = set(own_words(re.sub(r'^emlPG_?', '', name), letters=True))
    said = mine | set(own_words(comment))
    names = {lib: library_name_words(lib) for lib in pointers}
    count = {}
    for words in names.values():
        for word in set(words):
            count[word] = count.get(word, 0) + 1
    found = []
    for lib, words in names.items():
        if not words or lib in uses:
            continue
        w = set(words)
        whole = w <= mine
        two = (len(w & mine) >= 2 and len(w - mine) <= 1
               and any(count[word] <= 3 for word in w & mine))
        head = words[0] in mine and words[0] in UTILITY_HEADS
        if whole or two or head:
            found.append((-(3 * len(w & mine) + len(w & said)), lib))
    return [lib for _score, lib in sorted(found)[:3]]


FIXED_ON_PARAM = re.compile(r'fixed\$\s*\(\s*(\.[A-Za-z_]\w*)\s*,')
INFO_TO_FILE = re.compile(r'^(?:writeFile|writeFileLine|appendFile|appendFileLine)\s*:.*\binfo\$\s*\(\s*\)')
PAD_BY_SPACE = re.compile(r'^(\.?[A-Za-z_][\w.]*\$)\s*=\s*\1\s*\+\s*" "$')
# A quote, then text with its quotes doubled, then a quote: Rule 27's quoting typed out.
QUOTE_BY_HAND = re.compile(r'""""\s*\+\s*replace\$\s*\(.*,\s*""""\s*,\s*""""""\s*,\s*0\s*\)\s*\+\s*""""')


def check_own_procedures(script_path, procs, pointers):
    """The procedures the script defines for itself, compared with the library (Rule 34).
    A body that is a library procedure's body under other names blocks. The rest are
    notes: library procedures the rules point to whose names match, and three patterns
    the rules name a library procedure for."""
    if not procs:
        return []
    found = script_procedures(script_path, procs)
    shapes = {}
    for lib, entry in procs.items():
        shape = body_shape(entry[2].split('\n'), lib)
        if shape is not None:
            shapes.setdefault(shape, lib)
    findings = []
    inside = [(a, b) for kind, a, b, *_rest in found if kind != 'own']
    for kind, n, end, name, comment, body in found:
        if kind != 'own':
            continue
        shape = body_shape(body, name)
        if shape is not None and shape in shapes:
            lib = shapes[shape]
            findings.append(('BLOCKING', n,
                             f'procedure {name} has the body of the library\'s {lib} under '
                             f'other names: copy {lib} with --procedure and call it as '
                             f'@{LIB_PREFIX}{lib[3:]} (Rule 34)'))
            inside.append((n, end))
            continue
        code = [s.strip() for s in body[1:] if s.strip() and s.strip()[0] not in '#;!']
        uses = {from_pg(c) for s in code for c in re.findall(r'@([A-Za-z_]\w*)', s)}
        pads = {'emlPadCell', 'emlPadRight'}
        builds_row = (bool(uses & pads) and 'emlInfoRow' not in uses
                      and any(s.startswith('for ') for s in code))
        cands = pointer_candidates(name, comment, pointers, uses | pads if builds_row else uses)
        if cands:
            listed = '; '.join(f'@{c} ({pointers[c]})' for c in cands)
            findings.append(('NOTE', n,
                             f'procedure {name} is the script\'s own, and the library has '
                             f'{listed}. In the SELF-AUDIT\'s Procedure-first item, say why '
                             f'the script\'s own procedure is used, or copy the library '
                             f'procedure (Rule 34)'))
        params = body[0].split(':', 1)[1] if ':' in body[0] else ''
        numeric = {p.strip() for p in params.split(',') if p.strip() and p.strip()[-1] not in '$#'}
        hit = next((m for s in body for m in [FIXED_ON_PARAM.search(s)]
                    if m and m.group(1) in numeric and not s.strip().startswith(('#', ';'))), None)
        formats = hit or 'eml_fixed' in uses
        tests = any(re.search(re.escape(p) + r'\s*(?:=|<>)\s*undefined\b', s)
                    for s in code for p in numeric)
        if formats and tests and 'emlNumberCell' not in uses:
            findings.append(('NOTE', n,
                             f'procedure {name} writes a number or a stand-in for an '
                             f'undefined one: @emlNumberCell does it (Rule 22)'))
        elif hit:
            findings.append(('NOTE', n,
                             f'procedure {name} formats a number with fixed$ (): for a '
                             f'column of numbers, and wherever the count of decimals was '
                             f'asked for, Rule 22 names @eml_fixed'))
        if builds_row:
            findings.append(('NOTE', n,
                             f'procedure {name} pads cells in a loop to build a row: '
                             f'@emlInfoRow does it (APPENDIX_F S8D)'))
    for ln in read_lines(script_path):
        if any(a <= ln.n <= b for a, b in inside):
            continue
        if INFO_TO_FILE.match(ln.text):
            findings.append(('NOTE', ln.n,
                             'the Info window is written to a file by hand: '
                             '@emlSaveInfoToFile does it and returns the path it wrote '
                             '(APPENDIX_F S8C)'))
        elif QUOTE_BY_HAND.search(ln.text):
            findings.append(('NOTE', ln.n,
                             'a text field is quoted by hand: @eml_csvQuote does it '
                             '(Rule 27, CSV text fields)'))
        elif PAD_BY_SPACE.match(ln.text):
            findings.append(('NOTE', ln.n,
                             'text is padded one space at a time: @emlPadRight pads to a '
                             'length, and @emlPadCell pads and cuts to a column width '
                             '(Rule 22)'))
    return sorted(findings, key=lambda f: f[1])


def check_reserved(lines):
    findings = []
    names = '|'.join(RESERVED)
    assign = re.compile(r'^(' + names + r')\s*[-+*/]?=(?!=)')
    loop = re.compile(r'^for\s+(' + names + r')\s+(?:from|to)\b')
    proc = re.compile(r'^procedure\s+[\w.]+\s*:\s*(.*)$')
    for ln in lines:
        if ln.in_form:
            continue
        m = assign.match(ln.text)
        if m:
            findings.append(('BLOCKING', ln.n,
                             f'assignment to reserved name {m.group(1)} -- {short(ln.text)}'))
        m = loop.match(ln.text)
        if m:
            findings.append(('BLOCKING', ln.n,
                             f'loop variable named {m.group(1)} -- {short(ln.text)}'))
        m = proc.match(ln.text)
        if m:
            for prm in split_args(m.group(1)):
                if prm.strip() in RESERVED:
                    findings.append(('BLOCKING', ln.n,
                                     f'procedure parameter named {prm.strip()} -- '
                                     f'{short(ln.text)}'))
    return findings



INTERP = re.compile(r"'([A-Za-z_.][\w.]*[$#]?)(?::\d+)?'")
# Outside strings, interpolation glued to a name builds a variable name
# (.cell'.i'_'.j'); only a free-standing 'var' is the old command syntax.
INTERP_FREE = re.compile(r"(?<![\w.'])" + INTERP.pattern + r"(?![\w.'])")
OLD_KEYWORD = re.compile(r'^(' + '|'.join(OLD_KEYWORDS) + r') ')
# The old command form: To Pitch... 0 75 600
DOT_FORM = re.compile(r'^[A-Z][^:"]*?\.\.\.(?:\s|$)')


def check_old_syntax(lines):
    findings = []
    for ln in lines:
        if ln.in_form:
            continue
        code = ln.code
        for m in re.finditer(r'(?<![\w.$#])do\$?\s*\(', code):
            findings.append(('BLOCKING', ln.line_at(m.start()),
                             f'old do ( ... ) call -- {short(ln.text)}'))
        if re.match(r'^call\s+\S', ln.text):
            findings.append(('BLOCKING', ln.n, f'old call keyword -- {short(ln.text)}'))
        m = OLD_KEYWORD.match(ln.text)
        # "select all" is current syntax (COMMANDS_Universal.txt; Rule 17,
        # universal safe). Nothing else that starts with select is.
        if m and not is_assignment(ln.text) and ln.text.split() != ['select', 'all']:
            findings.append(('BLOCKING', ln.n,
                             f'old {m.group(1)} keyword -- {short(ln.text)}'))
        _t, body = statement(code)
        if DOT_FORM.match(body):
            findings.append(('BLOCKING', ln.n,
                             f'old "Command... arguments" form -- {short(ln.text)}'))
        # A 'name' inside a string literal is allowed: Praat fills it in, and
        # a script may print it that way.
        hits = [m for m in INTERP_FREE.finditer(code)]
        if hits:
            findings.append(('BLOCKING', ln.n,
                             f"'{hits[0].group(1)}' interpolation -- {short(ln.text)}"))
    return findings


DIALOG_LINE = 60
COMMENT_LINE = re.compile(r'^comment\s*:\s*(.*)$')
VECTOR_LITERAL = re.compile(r'^([A-Za-z_][\w.]*\$?#)\s*=\s*\{(.*)\}$')
INDEXED = re.compile(r'^([A-Za-z_][\w.]*\$?#)\s*\[.*\]$')
STRING_OF = re.compile(r'^string\$\s*\((.*)\)$')
SENTINEL_CHECK = re.compile(r'^@\w*CheckStopSentinel\b')
SENTINEL_RESET = re.compile(r'^@\w*InitSentinel\b')
LOOP_CLOSE = re.compile(r'^(endfor|endwhile|until)\b')


def vector_widths(lines):
    """{vector name: characters in its longest element}, for each vector the
    script sets from a literal list."""
    widths = {}
    for ln in lines:
        m = VECTOR_LITERAL.match(ln.text)
        if not m:
            continue
        longest = widths.get(m.group(1), 0)
        for item in split_args(m.group(2)):
            lit = _literal(item)
            if lit is not None:
                longest = max(longest, len(lit))
            elif NUMBER.match(item):
                longest = max(longest, len(item))
        widths[m.group(1)] = longest
    return widths


def known_width(expr, widths):
    """The characters of a string expression that can be counted before the
    script runs: its string literals, the longest element of an indexed vector
    set from a literal list, and one character for any other string$ ()."""
    total = 0
    for op in split_ops(expr):
        lit = _literal(op)
        if lit is not None:
            total += len(lit)
            continue
        as_text = STRING_OF.match(op)
        inner = as_text.group(1).strip() if as_text else op
        element = INDEXED.match(inner)
        if element and element.group(1) in widths:
            total += widths[element.group(1)]
        elif as_text:
            total += 1
    return total


def check_sentinel(lines):
    """APPENDIX_F S5E: the STOP sentinel is reset after the loop that checks it."""
    depth, in_proc = 0, False
    checked = closed = None
    reset = False
    for ln in lines:
        if PROC_DEF.match(ln.text):
            in_proc = True
        elif ln.text.split()[0] == 'endproc':
            in_proc = False
        if in_proc:
            continue
        if LOOP_OPEN.match(ln.text):
            depth += 1
        elif LOOP_CLOSE.match(ln.text):
            depth -= 1
            if depth == 0 and checked is not None and closed is None:
                closed = ln.n
        elif SENTINEL_CHECK.match(ln.text) and depth > 0 and checked is None:
            checked = ln.n
        elif SENTINEL_RESET.match(ln.text) and closed is not None:
            reset = True
    if closed is not None and not reset:
        return [('BLOCKING', checked, 'the STOP sentinel is checked in this loop and no '
                 f'*InitSentinel call follows the loop (it ends at line {closed}); call it '
                 'once after the loop, so the file reads RUN after a normal finish and '
                 'after a stop (APPENDIX_F S5E)')]
    return []


def check_pause(lines, skip=()):
    findings = []
    widths = vector_widths(lines)
    for ln in lines:
        _t, body = statement(ln.text)
        line = COMMENT_LINE.match(body)
        if line and not any(a <= ln.n <= b for a, b in skip):
            count = known_width(line.group(1), widths)
            if count > DIALOG_LINE:
                findings.append(('BLOCKING', ln.n, f'comment: line of {count} characters '
                                 f'or more; keep each to {DIALOG_LINE} or fewer, one idea '
                                 f'to a comment: (APPENDIX_F S0-WRAP) -- {short(ln.text)}'))
        m = re.match(r'^endPause:\s*(.*)$', body)
        if not m:
            continue
        args = split_args(m.group(1))
        # Button labels come first; the numbers after them are the default
        # button and then the cancel button. 0 as the cancel index hides
        # Praat's Stop button (APPENDIX_F S0A).
        numbers = []
        for a in reversed(args):
            if a.startswith('"') or re.search(r'\$\s*(\[.*\])?$', a):
                break
            numbers.append(a)
        if len(numbers) < 2:
            findings.append(('NOTE', ln.n, f'endPause: has no cancel index; '
                             f'end it with 0 -- {short(ln.text)}'))
        elif args[-1] != '0':
            findings.append(('NOTE', ln.n, f'endPause: cancel index is {args[-1]}; '
                             f'end it with 0 -- {short(ln.text)}'))
    return findings


def check_paths(lines):
    findings = []
    for ln in lines:
        for start, lit in ln.strings:
            if ABS_PATH.search(lit) or ABS_PATH_START.match(lit):
                findings.append(('BLOCKING', ln.line_at(start),
                                 f'absolute path in a string: "{short(lit)}"'))
    return findings


# Code-block mode (RULES_MODES.md STEP 2F): the checks that apply to a short piece of code.
CODEBLOCK_CHECKS = ('Command references', 'Form numeric defaults', 'Non-ASCII text',
                    'Procedure calls resolve', 'Reserved names', 'Old syntax', 'Pause dialogs',
                    'Field labels', 'Nested queries', 'Perturbation pitch track',
                    'Words before a command', 'Functions')


# Code-block mode's scope (RULES_MODES.md STEP 2F): each of these needs a full script.
CB_TEXTGRID_EDIT = re.compile(r'^(Insert (boundary|point|interval)|Add point|'
                              r'Remove (left |right )?boundar|Remove points?\b|Remove interval)')
CB_READS = re.compile(r'^(Read |Open long sound file|Create Strings as (file|folder|directory) list)')
CB_READ_FUNCS = re.compile(r'\b(fileNames\$#|folderNames\$#|readFile\$?|readLinesFromFile\$#|'
                           r'fileReadable|folderExists|runScript)\s*[:(]')
CB_SELECTION_LOOP = re.compile(r'\bnumberOfSelected\s*\(|\bselected\$?#\s*\(|'
                               r'\bselected\$?\s*\(\s*"[^"]*"\s*,(?!\s*\d+\s*\))')
CB_PATH_FIELD = re.compile(r'^(infile|outfile|folder)\s*:')
CB_DRAW_TYPES = {'PictureWindow', 'DemoWindow', 'Picture'}


def check_codeblock_scope(lines, rows, curated):
    """Code-block mode: batch processing over the selected objects, procedures,
    removals, TextGrid edits, file and folder reads and drawing each need the
    full workflow."""
    findings = []
    def block(n, what):
        findings.append(('BLOCKING', n, f'{what}; this is beyond code-block scope, so offer the '
                         'full workflow'))
    drawn = set()
    for n, name, _arity, _sel, body in rows:
        if (name.startswith(('Draw', 'Paint')) or body.startswith('demo')
                or any(e[0] in CB_DRAW_TYPES for e in curated.get(name, []))):
            drawn.add(n)
            block(n, f'draws ({short(body)})')
    for ln in lines:
        _t, body = statement(ln.text)
        if re.match(r'^procedure\b', body):
            block(ln.n, f'defines a procedure ({short(body)})')
        elif calls(ln):
            block(ln.n, f'calls a procedure ({short(body)})')
        if re.match(r'^(removeObject\s*:|Remove\s*$)', body):
            block(ln.n, f'removes an object ({short(body)})')
        if CB_TEXTGRID_EDIT.match(body):
            block(ln.n, f'adds or removes a TextGrid boundary, interval or point ({short(body)})')
        if CB_READS.match(body) or CB_READ_FUNCS.search(ln.code) or CB_PATH_FIELD.match(body):
            block(ln.n, f'reads a file or folder ({short(body)})')
        if CB_SELECTION_LOOP.search(ln.code):
            block(ln.n, f'batch processing over the selected objects ({short(body)})')
    return findings


def check_file_writes(lines):
    """Code-block mode: no line writes a file."""
    findings = []
    for ln in lines:
        _t, body = statement(ln.text)
        if writes_file(body):
            findings.append(('BLOCKING', ln.n, f'writes a file ({short(body)}); code in code-block mode '
                             'never writes one, so this needs a script'))
    return findings


def check_overwrite(lines):
    writer = None
    guarded = False
    for ln in lines:
        _t, body = statement(ln.text)
        if writer is None and writes_file(body):
            writer = ln.n
        if re.search(r'\bfileReadable\s*\(', ln.code):
            guarded = True
        if any('UniquePath' in name for name, _o in calls(ln)):
            guarded = True
    if writer is not None and not guarded:
        return [('NOTE', writer, 'writes files with no fileReadable check and no '
                 '*UniquePath* procedure call')]
    return []


# Rule 27, CSV text fields. Text from these sources is a text field.
TEXT_QUERIES = re.compile(r'^(Get string|Get label of interval|Get label of point|'
                          r'Get column label)\s*:')
TEXT_FIELDS = ('sentence', 'text', 'word', 'infile', 'outfile', 'folder')
TEXT_FUNCTIONS = ('replace$', 'replace_regex$', 'left$', 'right$', 'mid$')
STRING_VAR = re.compile(r'^\.?[A-Za-z_][\w.]*\$$')
STRING_APPEND = re.compile(r'^(\.?[A-Za-z_][\w.]*\$)\s*\+=\s*')


def appended(text):
    """name$ += x written out as Praat runs it: name$ = name$ + x."""
    m = STRING_APPEND.match(text)
    if m and not re.match(r'[A-Z]', strip_prefixes(text[m.end():])):
        return f'{m.group(1)} = {m.group(1)} + {text[m.end():]}'
    return text
INLINE_SOURCE = re.compile(r'^selected\$\s*\(')
QUOTE_LIT = '""""'


def split_ops(text, ops='+'):
    """Split an expression at top-level operators, outside strings and brackets."""
    parts, depth, cur, quote = [], 0, '', False
    i = 0
    while i < len(text):
        c = text[i]
        if quote:
            cur += c
            if c == '"':
                if i + 1 < len(text) and text[i + 1] == '"':
                    cur += '"'
                    i += 1
                else:
                    quote = False
        elif c == '"':
            quote = True
            cur += c
        elif c in '([{':
            depth += 1
            cur += c
        elif c in ')]}':
            depth -= 1
            cur += c
        elif c in ops and depth == 0:
            parts.append(cur.strip())
            cur = ''
        else:
            cur += c
        i += 1
    parts.append(cur.strip())
    return parts


def _literal(op):
    """The contents of an operand that is one string literal, else None."""
    if len(op) >= 2 and op[0] == '"' and op[-1] == '"':
        inner = op[1:-1]
        if '"' not in inner.replace('""', ''):
            return inner.replace('""', '"')
    return None


def _separator(op, side, commas):
    """True when an operand next to a text field ends a CSV cell: the
    literal ",", a variable holding it, or a literal with no space that
    starts with a comma (right side) or ends with one (left side)."""
    if op in commas:
        return True
    lit = _literal(op)
    if lit is None:
        return False
    if lit == ',':
        return True
    if ' ' in lit or '\t' in lit:
        return False
    return lit.startswith(',') if side == 'right' else lit.endswith(',')


def _text_function(op, tainted):
    m = re.match(r'^(' + '|'.join(re.escape(f) for f in TEXT_FUNCTIONS) + r')\s*\((.*)\)$', op)
    if not m:
        return False
    args = split_args(m.group(2))
    return bool(args) and args[0] in tainted


def _bare_text(op, tainted):
    return op in tainted or bool(INLINE_SOURCE.match(op))


def _bare_joins(expr, tainted, commas):
    """Text-field operands joined bare to a separator by + in expr."""
    ops = split_ops(expr)
    out = []
    for i, op in enumerate(ops):
        if not _bare_text(op, tainted):
            continue
        left = ops[i - 1] if i > 0 else None
        right = ops[i + 1] if i + 1 < len(ops) else None
        if (left is not None and _separator(left, 'left', commas)) or \
                (right is not None and _separator(right, 'right', commas)):
            out.append(op)
    return out


def check_csv_text(lines):
    """Rule 27, CSV text fields: a traced text field joined bare to a comma
    separator in a line written to a file, directly or through a row
    variable built earlier."""
    findings = []
    tainted = set()     # string variables holding a text field
    commas = set()      # string variables holding ","
    quotes = set()      # string variables holding a double quote
    rows = {}           # string variable -> (line, field) of a bare join in it
    seen = set()
    fields = '|'.join(TEXT_FIELDS)

    def report(ln, field):
        n = ln.line_at(max(ln.text.find(field), 0))
        if (n, field) not in seen:
            seen.add((n, field))
            findings.append(('BLOCKING', n,
                             f'{field} joined bare to a "," separator in a file line -- '
                             f'pass it to @eml_csvQuote and write the .result$ '
                             f'(Rule 27, CSV text fields)'))

    def is_quote(op):
        return op in quotes or _literal(op) == '"'

    for ln in lines:
        m = re.match(r'^(' + fields + r')(\s*:\s*|\s+)(.*)$', ln.text)
        if m and (ln.in_form or ':' in m.group(2)):
            if ':' in m.group(2):
                label = next((_literal(a) for a in split_args(m.group(3))
                              if _literal(a) is not None), None)
            else:
                label = m.group(3).split(' ')[0]
            var = form_variable(label) if label else None
            if var:
                tainted.add(var + '$')
            continue
        if ln.in_form:
            continue
        target, body = statement(appended(ln.text))
        expr = body.strip()
        if target is not None and STRING_VAR.match(target):
            ops = split_ops(expr, '+-')
            joins = _bare_joins(expr, tainted, commas)
            if joins:
                rows.setdefault(target, (ln, joins[0]))
            else:
                carried = next((o for o in split_ops(expr) if o in rows), None)
                if carried is not None:
                    rows[target] = rows[carried]
                else:
                    rows.pop(target, None)
            source = (TEXT_QUERIES.match(expr) or INLINE_SOURCE.match(expr)
                      or (all(_bare_text(o, tainted) or _literal(o) is not None
                              or _text_function(o, tainted) for o in ops)
                          and any(_bare_text(o, tainted) or _text_function(o, tainted)
                                  for o in ops)))
            quoted = len(ops) >= 3 and is_quote(ops[0]) and is_quote(ops[-1])
            for s in (tainted, commas, quotes):
                s.discard(target)
            if _literal(expr) == ',':
                commas.add(target)
            elif _literal(expr) == '"':
                quotes.add(target)
            elif source and not quoted:
                tainted.add(target)
            continue
        if re.match(r'^(' + '|'.join(FILE_WRITERS) + r')\s*:', body):
            args = split_args(body.split(':', 1)[1])[1:]
            for i, arg in enumerate(args):
                for field in _bare_joins(arg, tainted, commas):
                    report(ln, field)
                if _bare_text(arg, tainted):
                    left = split_ops(args[i - 1])[-1] if i > 0 else None
                    right = split_ops(args[i + 1])[0] if i + 1 < len(args) else None
                    if (left is not None and _separator(left, 'left', commas)) or \
                            (right is not None and _separator(right, 'right', commas)):
                        report(ln, arg)
                for op in split_ops(arg):
                    if op in rows:
                        report(*rows[op])
    return findings


# A command inside a function call: round (Get mean: ...), abs (Is ...).
NESTED_CALL = re.compile(r'\b[a-z]\w*[$#]?\s*\(\s*('
                         r'[A-Z][\w\-]*(?: [\w\-()]+)*?\s*:'
                         r'|(?:' + '|'.join(QUERY_WORDS) + r') [a-z]\w*)')
# A query command anywhere in the code. Variable names start in lower case,
# so a capitalized query word outside a string is a command.
QUERY_ANYWHERE = re.compile(r"(?<![\w.$#@'])(?:" + '|'.join(QUERY_WORDS)
                            + r') [a-z(]')


def body_offset(code):
    """Offset where the statement body starts: after an assignment target
    and the noprogress/nocheck/nowarn/demo prefixes."""
    m = ASSIGN.match(code)
    off = m.end() if m else 0
    again = True
    while again:
        again = False
        for p in LEAD_INS:
            if code.startswith(p, off):
                off += len(p)
                again = True
    return off


def check_nested(lines):
    findings = []
    for ln in lines:
        if ln.in_form:
            continue
        code = ln.code
        start = body_offset(code)
        # On a command line, the command's own name may carry a qualifier in
        # parentheses ("Report correlation (Pearson r):"); only text after
        # the name's colon can hold a nested call.
        name_end = start
        if code[start:start + 1].isupper():
            colon = code.find(':', start)
            name_end = colon if colon != -1 else len(code)
        offsets = [m.start(1) for m in NESTED_CALL.finditer(code) if m.start(1) >= name_end]
        offsets += [m.start() for m in QUERY_ANYWHERE.finditer(code) if m.start() != start]
        if offsets:
            findings.append(('BLOCKING', ln.line_at(min(offsets)),
                             f'query command inside an expression -- {short(ln.text)}'))
    return findings


def check_read_tokens(plan_path, hashes):
    """The plan's "RULES_NAME.md: token" lines name real pairings.
    Returns (findings, verified "name token" strings)."""
    if plan_path is None:
        return [], []
    with open(plan_path, encoding='utf-8', errors='replace') as f:
        text = f.read()
    findings, verified, seen = [], [], set()
    for name, token in TOKEN_LINE.findall(text):
        if (name, token) in seen:
            continue
        seen.add((name, token))
        if name not in hashes:
            findings.append(('BLOCKING', 0, f'{name} is not a RULES file in the reference set'))
        elif token_hash(name, token) != hashes[name]:
            findings.append(('BLOCKING', 0, f'{token} is not the read token of {name}'))
        else:
            verified.append(f'{name} {token}')
    if not seen:
        findings.append(('BLOCKING', 0, 'the plan lists no read tokens: add one line '
                         '"RULES_NAME.md: token" for each RULES file read in full'))
    elif not any(v.startswith('RULES_CODE.md ') for v in verified):
        findings.append(('BLOCKING', 0, 'RULES_CODE.md has no verified read token in the plan'))
    return findings, verified


# Words that can stand before "(" in a script without being a function call.
NOT_FUNCTIONS = {'if', 'elsif', 'elif', 'while', 'until', 'for', 'from', 'to',
                 'and', 'or', 'not', 'then', 'else', 'repeat', 'return',
                 'mod', 'div'}


def check_functions(lines, functions, ghosts=None):
    """Every function call must be spelled as APPENDIX_B_FUNCTIONS.txt spells it,
    and must not be one it marks [CATALOGUE GHOST].
    Returns (findings, verified names)."""
    ghosts = ghosts or {}
    findings, verified = [], {}
    for ln in lines:
        if ln.in_form:
            continue
        code = ln.code
        start = body_offset(code)
        # A command's own name can hold words in parentheses ("Get jitter
        # (local):"); function calls can only follow the name's colon.
        name_end = start
        if code[start:start + 1].isupper():
            colon = code.find(':', start)
            name_end = colon if colon != -1 else len(code)
        for m in FUNCTION_NAME.finditer(code):
            if m.start(1) < name_end and m.start(1) >= start:
                continue
            name = m.group(1)
            if name in NOT_FUNCTIONS:
                continue
            if name in ghosts:
                advice = ghosts[name].replace('see top of file; ', '')
                findings.append(('BLOCKING', ln.line_at(m.start(1)),
                                 f'{name} is a catalogue ghost: Praat refuses it when run'
                                 + (f' ({advice})' if advice else '') + f' -- {short(ln.text)}'))
            elif name in functions:
                verified.setdefault(name, functions[name])
            else:
                findings.append(('BLOCKING', ln.line_at(m.start(1)),
                                 f'{name} is not in {FUNCTIONS_FILE} -- {short(ln.text)}'))
    return findings, verified


# ------------------------------------------------------------ pitch tracks

# Rule 22B, "Pitch track declaration". The check compares the script with its
# own "# Pitch track" lines. It never judges whether a method or a purpose was
# the right choice: that is settled in the command plan.
PITCH_LINE = re.compile(r'^#\s*Pitch track\b')
# Lines that belong to the script header. A "# Pitch track" line above the last
# of them is inside the header (RULES_CODE.md, "Pitch track lines").
HEADER_FIELD = re.compile(r'^#\s*(?:Version\s*:|ATTRIBUTION\s*$|RESEARCH USE DISCLOSURE\s*$)')
PITCH_DECL = re.compile(r"^#\s*Pitch track\s+([A-Za-z_.][\w.]*)\s*:\s*([^;]+?)\s*;"
                        r"\s*purpose\s*:\s*([^;]+?)\s*;\s*(recommended|user's choice)\s*$")
# The pairings APPENDIX_D §1 recommends: method -> purpose.
PITCH_RECOMMENDED = {'filtered autocorrelation': 'vocal-fold vibration frequency',
                     'raw cross-correlation': 'voice analysis',
                     'raw autocorrelation': 'pure periodicity'}
PITCH_PERIODS = 'voice analysis'
PITCH_COMMAND = re.compile(r'^To Pitch(?:\s*\(([^)]*)\))?\s*(?::|$)')
# Commands that make a Pitch object from a Pitch object: the same track.
PITCH_DERIVED = ('Smooth', 'Kill octave jumps', 'Interpolate', 'Subtract linear fit')
# Queries that return a frequency value of the track.
PITCH_VALUES = ('Get mean', 'Get minimum', 'Get maximum', 'Get standard deviation',
                'Get quantile', 'Get value at time', 'Get value in frame',
                'Get mean absolute slope', 'Get slope without octave jumps')
INFO_WRITERS = ('writeInfo', 'writeInfoLine', 'appendInfo', 'appendInfoLine')
OUTPUT_LINE = re.compile(r'^(?:' + '|'.join(FILE_WRITERS + INFO_WRITERS) + r')\s*:'
                         r'|^Set (?:numeric|string) value\s*:')
NAME_TOKEN = re.compile(r"(?<![\w.$#'])\.?[A-Za-z_][\w.]*(?![\w.$#(])")
UNNAMED = '<pitch>'


def pitch_declarations(script_path):
    """The "# Pitch track" lines of the script: the comment lines before
    the first line of code. Returns (declarations, findings); a declaration
    is (line, variable, method, purpose, basis, text). A line above the last
    header line (HEADER_FIELD) is inside the header, which blocks."""
    with open(script_path, encoding='utf-8') as f:
        raw = f.read().split('\n')
    decls, findings = [], []
    pitch_at, header_last = [], 0
    for n, line in enumerate(raw, 1):
        s = line.strip()
        if s == '':
            continue
        if s[0] not in '#;!':
            break
        if HEADER_FIELD.match(s):
            header_last = n
        if not PITCH_LINE.match(s):
            continue
        pitch_at.append(n)
        m = PITCH_DECL.match(s)
        if m:
            decls.append((n, m.group(1), m.group(2), m.group(3), m.group(4), s))
        else:
            findings.append(('BLOCKING', n,
                             'not in the form "# Pitch track <variable>: <method>; '
                             'purpose: <purpose>; recommended" (or "user\'s choice") -- '
                             + short(s)))
    for n in pitch_at:
        if n < header_last:
            findings.append(('BLOCKING', n,
                             '"# Pitch track" line inside the script header; it belongs '
                             'in the PITCH TRACKS section after the header'))
    return decls, findings


def check_pitch_tracks(script_path, lines, plan_path=None):
    decls, findings = pitch_declarations(script_path)
    proc = None
    sel = []
    track = {}      # variable -> the variable its track was created in
    created = {}    # (variable, method) -> line of the To Pitch command
    unnamed = None  # a Pitch object no variable holds yet: ('new', line, method) or ('of', track)
    lost = []       # lines of Pitch objects never stored in a variable
    feeds = {}      # track -> line where it first supplies a PointProcess
    values = {}     # variable -> (track, line, query) for a frequency value read from a track
    written = []    # (line, variable) for a frequency value on an output line

    def q(v):
        return proc + v if proc and v.startswith('.') else v

    def drop_unnamed():
        nonlocal unnamed
        if unnamed and unnamed[0] == 'new':
            lost.append(unnamed[1])
        unnamed = None

    for ln in lines:
        if ln.in_form:
            continue
        s = ln.text
        m = re.match(r'^procedure\s+([A-Za-z_][\w.]*)', s)
        if m:
            drop_unnamed()
            proc, sel = m.group(1), []
            continue
        if re.match(r'^endproc\b', s):
            drop_unnamed()
            proc, sel = None, []
            continue
        if s.startswith('@'):
            sel = []
            continue
        target, body = statement(s)
        m = re.match(r'^(selectObject|plusObject|minusObject|removeObject)\s*:\s*(.*)$', body)
        if m:
            ids = [q(a.strip()) for a in split_args(m.group(2))]
            if m.group(1) == 'selectObject':
                sel = ids
            elif m.group(1) == 'plusObject':
                sel = sel + ids
            else:
                sel = [v for v in sel if v not in ids]
            continue
        if OUTPUT_LINE.match(body):
            for tok in NAME_TOKEN.findall(ln.code):
                if q(tok) in values:
                    written.append((ln.n, q(tok)))
            continue
        if not re.match(r'[A-Z]', body):
            if target and not target.endswith('$'):
                t, b = q(target), body.strip()
                if re.fullmatch(r'\.?[A-Za-z_][\w.]*', b):
                    src = q(b)
                    if src in track:
                        track[t] = track[src]
                    if src in values:
                        values[t] = values[src]
                elif re.match(r'^selected\s*\(\s*(?:"Pitch"\s*(?:,\s*-?\d+\s*)?)?\)', b):
                    if sel == [UNNAMED] and unnamed:
                        if unnamed[0] == 'new':
                            track[t] = t
                            created.setdefault((t, unnamed[2]), unnamed[1])
                        else:
                            track[t] = unnamed[1]
                        unnamed = None
                        sel = [t]
                    elif len(sel) == 1 and sel[0] in track:
                        track[t] = track[sel[0]]
            continue
        name = body.partition(':')[0].strip()
        m = PITCH_COMMAND.match(body)
        if m:
            drop_unnamed()
            method = (m.group(1) or '').strip() or None
            if target and not target.endswith('$'):
                t = q(target)
                track[t] = t
                created.setdefault((t, method), ln.n)
                sel = [t]
            else:
                unnamed = ('new', ln.n, method)
                sel = [UNNAMED]
            continue
        if name in PITCH_DERIVED and len(sel) == 1 and (sel[0] in track or sel[0] == UNNAMED):
            source = track.get(sel[0]) or (unnamed[1] if unnamed and unnamed[0] == 'of' else None)
            if source is None:
                continue
            if target and not target.endswith('$'):
                track[q(target)] = source
                sel = [q(target)]
            else:
                unnamed = ('of', source)
                sel = [UNNAMED]
            continue
        if name.startswith('To PointProcess'):
            for v in sel:
                if v in track:
                    feeds.setdefault(track[v], ln.n)
        if name in PITCH_VALUES and target and len(sel) == 1 and sel[0] in track:
            values[q(target)] = (track[sel[0]], ln.n, name)
        if name.startswith(QUERY):
            continue
        if target and not target.endswith('$'):
            drop_unnamed()
            sel = [q(target)]
        elif name in SAME_TYPE or name.startswith(CREATORS):
            drop_unnamed()
            sel = ['<object>']
    drop_unnamed()

    for n in lost:
        findings.append(('BLOCKING', n,
                         'no variable holds the id of the Pitch object created here, '
                         'so the PITCH TRACKS section cannot declare it'))
    for (var, method), n in sorted(created.items(), key=lambda kv: kv[1]):
        same_var = [d for d in decls if d[1] == var]
        if any(method is None or d[2] == method for d in same_var):
            continue
        made = f'To Pitch ({method})' if method else 'To Pitch'
        if same_var:
            d = same_var[0]
            findings.append(('BLOCKING', d[0],
                             f'{var} is created with {made} at line {n}, '
                             f'and this line says {d[2]}'))
        else:
            findings.append(('BLOCKING', n,
                             f'no "# Pitch track" line in the PITCH TRACKS section for {var}, '
                             f'created here with {made}'))
    made_vars = {var for var, _m in created}
    plan_text = None
    if plan_path is not None:
        with open(plan_path, encoding='utf-8') as f:
            plan_text = f.read()
    for n, var, method, purpose, basis, text in decls:
        if var not in made_vars:
            findings.append(('BLOCKING', n,
                             f'no To Pitch command stores a Pitch object in {var}'))
        if basis == 'recommended' and PITCH_RECOMMENDED.get(method) != purpose:
            findings.append(('BLOCKING', n,
                             f'APPENDIX_D section 1 does not pair {method} with '
                             f'"{purpose}", and this line says recommended; correct '
                             f'the line from the command plan'))
        if plan_text is not None and text not in plan_text:
            findings.append(('BLOCKING', n,
                             'this line is not in the command plan; the script copies '
                             'each "# Pitch track" line from the plan unchanged'))
    named = set(PITCH_RECOMMENDED.values())
    purposes = defaultdict(set)
    for _n, var, _method, purpose, _basis, _text in decls:
        purposes[var].add(purpose)
    for var, n in sorted(feeds.items(), key=lambda kv: kv[1]):
        p = purposes.get(var)
        if p and p <= named and PITCH_PERIODS not in p:
            findings.append(('NOTE', n,
                             f'{var} supplies the periods for a PointProcess here, and no '
                             f'"# Pitch track" line gives it the purpose {PITCH_PERIODS}'))
    for n, value in written:
        var, qn, query = values[value]
        if purposes.get(var) == {PITCH_PERIODS}:
            findings.append(('NOTE', n,
                             f'{value}, read from {var} with {query} at line {qn}, is '
                             f'written out here, and the only purpose declared for '
                             f'{var} is {PITCH_PERIODS}'))
    return sorted(findings, key=lambda f: (f[1], f[0]))


# -------------------------------------------------------- progress windows

# The two lists of the noprogress house rule (RULES_CODE.md).
# tools/test_lint_progress_windows.py compares them with the rule's text.
# A name without parentheses also stands for its "(...)" forms.
PROGRESS_WINDOW = ('To Pitch', 'To Harmonicity', 'To Formant', 'To FormantPath',
                   'To Spectrogram', 'To PointProcess (periodic, cc)',
                   'To PointProcess (periodic, peaks)', 'To PointProcess (cc)',
                   'To Manipulation', 'To MFCC', 'To Ltas (pitch-corrected)',
                   'Lengthen (overlap-add)', 'Change gender')
NO_PROGRESS_WINDOW = ('To Intensity', 'To PowerCepstrogram', 'To TextGrid (silences)',
                      'To Sound (derivative)', 'Derivative', 'To Cochleagram',
                      'To Pitch (shs)', 'To Spectrum', 'To Ltas', 'To LPC (burg)',
                      'Resample', 'Filter (pass Hann band)', 'Filter (stop Hann band)')
# The object types the rule's commands were tested on. To PointProcess (cc)
# takes a Sound and a Pitch.
PROGRESS_TYPES = {'Sound', 'Pitch', 'Electroglottogram'}
PREFIX_FIRST = re.compile(r'^(?:(?:nocheck|nowarn)\s+)*noprogress\s+(?:(?:nocheck|nowarn)\s+)*'
                          r'[.\w]+[$#]*\s*(?:\[[^\]]*\]\s*)?=(?!=)')


PERTURBATION = re.compile(r'\bGet (?:jitter|shimmer) \(')
FILTERED_AC = re.compile(r'\bTo Pitch \(filtered a(?:c|utocorrelation)\)')


def check_perturbation_track(lines):
    """A jitter or shimmer script builds a filtered autocorrelation Pitch:
    its sustained-tone check reads one (APPENDIX_D section 3D; Rule 22B)."""
    first = next((ln for ln in lines if PERTURBATION.search(ln.text)), None)
    if first is None or any(FILTERED_AC.search(ln.text) for ln in lines):
        return []
    return [('BLOCKING', first.n,
             'jitter or shimmer is measured and the script builds no filtered '
             'autocorrelation Pitch -- the sustained-tone check reads one '
             '(APPENDIX_D section 3D, RUNTIME GUARD; Rule 22B)')]


def opens_progress_window(name):
    """True or False as the house rule lists the command; None when it lists
    the command in neither list."""
    if name in NO_PROGRESS_WINDOW:
        return False
    if name in PROGRESS_WINDOW:
        return True
    base = name.partition(' (')[0]
    if base != name and base in PROGRESS_WINDOW:
        return True
    return None


def has_noprogress(text):
    m = ASSIGN.match(text)
    rest = text[m.end():] if m else text
    found, again = False, True
    while again:
        again = False
        for p in LEAD_INS:
            if rest.startswith(p):
                found = found or p == 'noprogress '
                rest = rest[len(p):].lstrip()
                again = True
    return found


def before_assignment(words):
    if 'nocheck' in words:
        return ('nocheck in front of an assignment: Praat skips the line without a '
                'message and the variable keeps its old value; write x = nocheck Command')
    if 'asynchronous' in words:
        return 'asynchronous in front of an assignment stops the script; ' + ASYNC_ONLY
    return (f'{words[0]} in front of an assignment stops the script; '
            f'write x = {words[0]} Command')


def check_lead_ins(lines):
    """The words that go in front of a command, where Praat stops or skips
    the line, and the commands that fail after demo."""
    findings = []
    for ln in lines:
        if ln.in_form:
            continue
        first, rest = lead_ins(ln.text)
        if first and (ASSIGN.match(rest) or COMPOUND.match(rest)):
            # noprogress first is reported by the Progress windows check.
            if not PREFIX_FIRST.match(ln.text):
                findings.append(('BLOCKING', ln.n,
                                 before_assignment(first) + ' -- ' + short(ln.text)))
            continue
        target, after = assignment(ln.text)
        found, body = lead_ins(after)
        if not re.match(r'[A-Z]', body):
            continue
        if target is not None and found[0:1] == ['asynchronous']:
            findings.append(('BLOCKING', ln.n, ASYNC_ASSIGNED + ' -- ' + short(ln.text)))
        name = body.partition(':')[0].strip()
        if 'demo' in found and name in DEMO_BLOCKED:
            findings.append(('BLOCKING', ln.n, f'demo {name}: {DEMO_BLOCKED[name]}'))
    return findings


# Rule 7. A ; outside a string on a code line starts a comment, and so would a
# # that follows a space. A vector or matrix name keeps its # against the name.
COMMENT_SEMI = ('comment after code (;) -- put it on its own line, starting with # '
                '(Rule 7). After a command with no arguments Praat takes the comment '
                'for part of the command name')
COMMENT_HASH = ('# after code stops the script -- put the comment on its own line '
                '(Rule 7)')
HASH_AFTER_CODE = re.compile(r'\s#(?:\s|$)')


def check_comments(lines, skip=()):
    """No comment after code on the same line (Rule 7)."""
    findings = []
    for ln in lines:
        if any(a <= ln.n <= b for a, b in skip):
            continue
        if ';' in ln.code:
            findings.append(('BLOCKING', ln.line_at(ln.code.index(';')),
                             COMMENT_SEMI + ' -- ' + short(ln.text)))
        elif HASH_AFTER_CODE.search(ln.code):
            findings.append(('BLOCKING', ln.line_at(HASH_AFTER_CODE.search(ln.code).start()),
                             COMMENT_HASH + ' -- ' + short(ln.text)))
    return findings


# Rule 20, Referenceability. Every field type that makes a variable.
FIELD_TYPES = ('real', 'positive', 'integer', 'natural', 'word', 'sentence',
               'text', 'boolean', 'choice', 'optionmenu', 'infile', 'outfile',
               'folder', 'realvector', 'positivevector', 'integervector',
               'naturalvector')
FIELD = re.compile(r'^(' + '|'.join(FIELD_TYPES) + r')\s*:\s*(.*)$')
READABLE_NAME = re.compile(r'^[A-Za-z][A-Za-z0-9_]*$')


def check_field_labels(lines):
    """A field label must give a variable name a script can read."""
    findings = []
    for ln in lines:
        m = FIELD.match(ln.text)
        if not m:
            continue
        # text: may carry a number of lines in front of its label.
        label = next((_literal(a) for a in split_args(m.group(2))[:2]
                      if _literal(a) is not None), None)
        name = form_variable(label) if label else None
        if name and not READABLE_NAME.match(name):
            findings.append(('BLOCKING', ln.n,
                             f'field label "{label}" gives the variable {name}, which '
                             'a script cannot read; keep the label to letters, digits '
                             'and spaces before the parenthesis (Rule 20, '
                             'Referenceability)'))
    return findings


# ---------------------------------------------------------------- inventory

INVENTORY_TITLE = ('Script inventory (the SELF-AUDIT takes every count and every "no", '
                   '"every" and "all" claim about the script from these rows)')
INVENTORY_ROWS = ('Loops', 'Pause dialogs', 'Procedures defined', 'File writes',
                  'Objects created', 'Removal lines',
                  'Created, named in no removal line',
                  'Numbers typed into command arguments')
LOOP_OPEN = re.compile(r'^(for|while|repeat)\b')
NUMBER = re.compile(r'^-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?$')
OBJECT_NAME = re.compile(r"(?<![\w.$#'])\.?[A-Za-z_][\w.]*#?(?![\w.$(])")


def inventory(lines):
    """What the script holds: [(row title, [(script line, detail)])] in the
    order of INVENTORY_ROWS. A created variable counts as removed when a
    removeObject: line names it, or a selectObject: or plusObject: line names
    it and a bare Remove follows before the next selectObject:."""
    rows = {title: [] for title in INVENTORY_ROWS}
    created, removed, selected = {}, set(), set()
    for ln in lines:
        if ln.in_form:
            continue
        loop = LOOP_OPEN.match(ln.text)
        if loop:
            rows['Loops'].append((ln.n, loop.group(1)))
        head = PROC_DEF.match(ln.text)
        if head:
            rows['Procedures defined'].append((ln.n, head.group(1)))
        target, body = statement(ln.text)
        name = body.partition(':')[0].strip()
        if name == 'beginPause':
            rows['Pause dialogs'].append((ln.n, ''))
        if writes_file(body):
            rows['File writes'].append((ln.n, name))
        names = set(OBJECT_NAME.findall(ln.code[body_offset(ln.code):]))
        if name == 'selectObject':
            selected = names
        elif name == 'plusObject':
            selected = selected | names
        elif name == 'removeObject':
            rows['Removal lines'].append((ln.n, 'removeObject:'))
            removed |= names
        elif body == 'Remove':
            rows['Removal lines'].append((ln.n, 'Remove'))
            removed |= selected
        elif re.match(r'[A-Z]', body) and (body.startswith(CREATORS) or name in SAME_TYPE):
            variable = re.split(r'[\s\[]', target, maxsplit=1)[0] if target else ''
            rows['Objects created'].append(
                (ln.n, name + (f' into {variable}' if variable else ', no variable')))
            if variable:
                created.setdefault(variable, ln.n)
        if re.match(r'[A-Z]', body) and ':' in body:
            typed = [a for a in split_args(body.partition(':')[2])
                     if NUMBER.match(a) and float(a) not in (0, 1)]
            if typed:
                rows['Numbers typed into command arguments'].append(
                    (ln.n, name + ': ' + ' '.join(typed)))
    rows['Created, named in no removal line'] = sorted(
        (n, variable) for variable, n in created.items() if variable not in removed)
    return [(title, rows[title]) for title in INVENTORY_ROWS]


def inventory_text(rows, lib_ranges=()):
    """The inventory as output lines: the title, then one line per row with
    its count, how many of its lines are in verified library copies, and each
    script line with its detail."""
    out = [INVENTORY_TITLE]
    for title, entries in rows:
        inside = sum(1 for n, _d in entries if any(a <= n <= b for a, b in lib_ranges))
        line = f'  {title}: {len(entries)}'
        if inside:
            line += f' ({inside} in verified library copies)'
        if entries:
            line += ' -- ' + ', '.join(f'line {n}' + (f' {d}' if d else '')
                                       for n, d in entries)
        out.append(line)
    return out


def check_progress_windows(lines, rows):
    findings = []
    text_of = {}
    for ln in lines:
        text_of[ln.n] = ln.text
        if not ln.in_form and PREFIX_FIRST.match(ln.text):
            findings.append(('BLOCKING', ln.n,
                             'noprogress in front of an assignment stops the script; '
                             'write x = noprogress Command -- ' + short(ln.text)))
    for n, name, _arity, sel_types, _body in rows:
        if sel_types and not PROGRESS_TYPES & set(sel_types):
            continue
        opens = opens_progress_window(name)
        if opens is None:
            continue
        prefixed = has_noprogress(text_of.get(n, ''))
        if opens and not prefixed:
            findings.append(('NOTE', n,
                             f'{name} opens a progress window and has no noprogress'))
        elif not opens and prefixed:
            findings.append(('NOTE', n,
                             f'noprogress on {name}, which opens no progress window'))
    return sorted(findings, key=lambda f: (f[1], f[0]))


# ---------------------------------------------------------------- main

def usage():
    print(__doc__)
    sys.exit(2)


AUDIT_COMPRESSED = '**Compressed SELF-AUDIT template:**'   # the two templates in RULES_AUDIT.md
AUDIT_VERBOSE = '### SELF-AUDIT template'


def audit_item_name(line):
    """The name a SELF-AUDIT line opens with: the text after an optional bullet and check
    mark, up to its first parenthesis, colon or dash, in lower case."""
    m = re.match(r'^\s*(?:[-*]\s+)?(?:[\u2713\u2717]\s*)?(.+)$', line)
    if not m:
        return ''
    s = m.group(1).replace('**', '').replace('`', '').strip()
    s = re.split(r'\s*\(|:|\s+\u2014|\s+--\s|\s+-\s', s, maxsplit=1)[0]
    return ' '.join(s.lower().split())


def audit_templates(rules):
    """The item names of the compressed and the verbose SELF-AUDIT template, in order, as
    {template: [(name, label as the template writes it)]}."""
    out = {}
    for key, start in (('compressed', AUDIT_COMPRESSED), ('verbose', AUDIT_VERBOSE)):
        if start not in rules:
            continue
        block = rules[rules.index(start) + len(start):]
        ends = [i for i in (block.find('\n**Deactivation'), block.find('\n### '), block.find('\n## '),
                            block.find('\n*End of RULES_AUDIT'), block.find('\nEnd of RULES_AUDIT')) if i > 0]
        block = block[:min(ends)] if ends else block
        items = []
        for ln in block.split('\n'):
            if re.match(r'^    \u2713', ln):
                name = audit_item_name(ln)
                label = re.split(r'\s+\u2014|:\*\*|\*\*\s*$', ln.strip()[1:].strip().replace('**', '', 1), maxsplit=1)[0].strip()
                if name and name not in [n for n, _l in items]:
                    items.append((name, label))
        if items:
            out[key] = items
    return out


def audit_rules_text():
    """RULES_AUDIT's text: the rules file beside the linter, or the source file in a maintainer tree."""
    here = os.path.dirname(os.path.abspath(__file__))
    for path in (os.path.join(here, 'PRAATGEN_RULES_FULL.md'),
                 os.path.join(here, os.pardir, 'src', 'RULES_AUDIT.md'),
                 os.path.join(here, os.pardir, 'pkb', 'PRAATGEN_RULES_FULL.md')):
        if os.path.isfile(path):
            with open(path, encoding='utf-8') as f:
                return f.read(), os.path.abspath(path)
    return None, None


def check_audit_items(audit_text, templates):
    """The template the audit follows most closely, and the items of that template the audit
    lacks. An item is present when a line of the audit opens with its name."""
    opens = {audit_item_name(ln) for ln in audit_text.split('\n')} - {''}
    best = None
    for key, items in templates.items():
        missing = [label for name, label in items
                   if not any(o == name or o.startswith(name + ' ') for o in opens)]
        if best is None or len(missing) < len(best[1]):
            best = (key, missing, len(items))
    return best


FILE_TIME = re.compile(r'(?<!\d)\d{1,2}:\d{2}(?!\d)')
PRAAT_FILE = re.compile(r'[\w.-]+\.praat\b')
AUDIT_FILE = re.compile(r'[\w.-]*_audit_v[\w.-]*\.md\b')
REVIEW_LISTING = 'listing at review start'
SECOND_LISTING = 'listing at second check start'
CHANGE_LIST = 'change list'


def audit_bare(line):
    """A line of an audit file without its quote, list, heading and code-block marks."""
    return line.strip().lstrip('>#*-` ').strip()


def section_rows(lines, bare, title):
    """The lines under a section of an audit file, up to the next heading, or None when the
    file has no section with that title."""
    at = next((i for i, s in enumerate(bare) if s.rstrip(':').strip().lower() == title), None)
    if at is None:
        return None
    rows = []
    for ln in lines[at + 1:]:
        if ln.lstrip().startswith('#'):
            break
        rows.append(ln)
    return rows


def check_audit_parts(audit_text, templates, key, review_start=False, second_check=False):
    """The parts of an audit file beyond its items (CHECKPOINTS step 3): the folder listing
    it opens with, the lint output, the listing made when the review is about to start, and,
    when the second check is about to start, the change list and the listing made then.
    Returns one message per missing part."""
    lines = audit_text.split('\n')
    names = [name for name, _label in templates.get(key, [])]
    first = next((i for i, ln in enumerate(lines)
                  if any(audit_item_name(ln) == n or audit_item_name(ln).startswith(n + ' ')
                         for n in names)), len(lines))
    missing = []
    if not any(FILE_TIME.search(ln) and PRAAT_FILE.search(ln) for ln in lines[:first]):
        missing.append('the folder listing the file opens with: no line before the first '
                       'SELF-AUDIT item shows a file time and the script\'s .praat name')
    bare = [audit_bare(ln) for ln in lines]
    start = next((i for i, s in enumerate(bare) if s.startswith('PraatGen lint:')), None)
    if start is None or not any(s.startswith('Tally:') for s in bare[start + 1:]):
        missing.append('the lint output: no "PraatGen lint:" line followed by its "Tally:" '
                       'line; paste the final lint output whole')
    if review_start:
        rows = section_rows(lines, bare, REVIEW_LISTING) or []
        if not any(FILE_TIME.search(ln) and AUDIT_FILE.search(ln) for ln in rows):
            missing.append('the section "Listing at review start": no such section with a row '
                           'that shows a file time and the audit file\'s own name')
    if second_check:
        rows = section_rows(lines, bare, CHANGE_LIST)
        if not rows or not any(r.strip() for r in rows):
            missing.append('the section "Change list": no such section with an entry for '
                           'each finding')
        rows = section_rows(lines, bare, SECOND_LISTING) or []
        if not any(FILE_TIME.search(ln) and AUDIT_FILE.search(ln) for ln in rows):
            missing.append('the section "Listing at second check start": no such section with '
                           'a row that shows a file time and the audit file\'s own name')
    return missing


REVIEW_HINT = ('If an independent review follows: before it starts, write "Listing at review '
               'start" and run this check again with --review-start.')


def review_hint_due(text, templates, key, review_start):
    """True while the audit file has no review-start listing and the check ran
    without --review-start: the one case where the reminder is news."""
    if review_start:
        return False
    return any('Listing at review start' in message
               for message in check_audit_parts(text, templates, key, True))


def main_audit(args):
    review_start = '--review-start' in args
    second_check = '--second-check-start' in args
    args = [a for a in args if a not in ('--review-start', '--second-check-start')]
    if len(args) != 1 or not os.path.isfile(args[0]):
        print('Usage: TOOL_PRAATGEN_LINT.py --audit <name>_audit_v<version>.md '
              '[--review-start | --second-check-start]')
        sys.exit(2)
    rules, where = audit_rules_text()
    templates = audit_templates(rules) if rules else {}
    if not templates:
        print('audit check not run: the SELF-AUDIT templates were not found beside the linter')
        sys.exit(2)
    with open(args[0], encoding='utf-8') as f:
        text = f.read()
    key, missing, total = check_audit_items(text, templates)
    parts = check_audit_parts(text, templates, key, review_start, second_check)
    blocking = len(missing) + len(parts)
    print(f'PraatGen audit check: {args[0]}: {blocking} BLOCKING')
    if missing:
        print(f'SELF-AUDIT items: {len(missing)} BLOCKING, 0 NOTE')
        for label in missing:
            print(f'  BLOCKING SELF-AUDIT item missing: {label}')
    else:
        print('SELF-AUDIT items: no findings')
    print(f'SELF-AUDIT items checked against the {key} template in {where}: '
          f'{total - len(missing)} of {total} present')
    if parts:
        print(f'Audit file parts: {len(parts)} BLOCKING, 0 NOTE')
        for message in parts:
            print(f'  BLOCKING missing from the audit file: {message}')
    else:
        print('Audit file parts: no findings')
    if review_hint_due(text, templates, key, review_start):
        print(REVIEW_HINT)
    detail = ', '.join(f'{t} {c}' for t, c in (('SELF-AUDIT items', len(missing)),
                                                ('Audit file parts', len(parts))) if c)
    print(f'Tally: {blocking} BLOCKING' + (f' ({detail})' if detail else '') + '; 0 NOTE')
    sys.exit(1 if blocking else 0)


def tally(checks):
    """One line: count per severity, with the checks that contributed."""
    parts = []
    for level in ('BLOCKING', 'NOTE'):
        per = [(title, sum(1 for f in fs if f[0] == level)) for title, fs in checks]
        per = [(t, c) for t, c in per if c]
        total = sum(c for _t, c in per)
        detail = ' (' + ', '.join(f'{t} {c}' for t, c in per) + ')' if per else ''
        parts.append(f'{total} {level}{detail}')
    return 'Tally: ' + '; '.join(parts)


LIBRARY_SOURCE = 'no EML library'


def library_folder():
    """The folder of EML library files beside this file: pkb/ next to it (the plugin's
    skill folder) or one level up (the repository's tools/). None if neither holds any."""
    here = os.path.dirname(os.path.abspath(__file__))
    for folder in (os.path.join(here, 'pkb'), os.path.join(here, os.pardir, 'pkb')):
        folder = os.path.normpath(folder)
        if os.path.isdir(folder) and any(f.startswith('eml-') and f.endswith('.txt')
                                         for f in os.listdir(folder)):
            return folder
    return None


def library_index(key, load):
    """A library index, read from the library files beside this file when they are there,
    else from the snapshot embedded when this copy was built. Sets LIBRARY_SOURCE."""
    global LIBRARY_SOURCE
    folder = library_folder()
    if folder is not None:
        LIBRARY_SOURCE = f'the EML library files in {folder}'
        return load(folder)
    if EMBEDDED_INDEX is not None:
        LIBRARY_SOURCE = 'the EML library snapshot built into this linter'
        return {k: list(v) for k, v in EMBEDDED_INDEX[key].items()}
    LIBRARY_SOURCE = 'no EML library'
    return {}


def library_procedures():
    return library_index('procedures', load_procedures)


def library_pointers():
    """name -> purpose of the library procedures the rules point to, from the files
    beside this file when the library is there, else from the embedded snapshot."""
    folder = library_folder()
    if folder is not None:
        return load_pointers(folder)
    if EMBEDDED_INDEX is not None:
        return dict(EMBEDDED_INDEX.get('pointers', {}))
    return {}


def main_procedure(names):
    procs = library_procedures()
    if not names:
        usage()
    text, unknown = extract(names, procs, library_index('settings', load_settings))
    print(f'# Library source: {LIBRARY_SOURCE}', file=sys.stderr)
    for n in unknown:
        print(f'# NOT IN THE EML LIBRARY: {n}')
    sys.stdout.flush()
    sys.stdout.buffer.write(text.encode('utf-8'))
    sys.exit(1 if unknown else 0)


def main_procedures_for(args):
    """The library procedures a script calls, as --procedure prints them."""
    if len(args) != 1 or not os.path.isfile(args[0]):
        usage()
    procs = library_procedures()
    lines = read_lines(args[0])
    own = set(procedures(lines))
    names = []
    for ln in lines:
        for name, _pos in calls(ln):
            lib = 'eml' + name[len(LIB_PREFIX):] if name.startswith(LIB_PREFIX) else name
            if name.startswith('eml') and name not in names and (lib in procs or name not in own):
                names.append(name)
    if not names:
        print(f'# {os.path.basename(args[0])} calls no EML library procedure.')
        sys.exit(0)
    main_procedure(names)


def load_references(pkb):
    """The command, function and library references, from PKB_FOLDER, the
    embedded index, or the pkb folder beside this file."""
    global LIBRARY_SOURCE
    beside = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, 'pkb')
    if pkb is None and EMBEDDED_INDEX is None and os.path.isdir(beside):
        pkb = os.path.normpath(beside)
    if pkb is not None:
        LIBRARY_SOURCE = f'the EML library files in {os.path.abspath(pkb)}'
        return (load_curated(pkb), load_catalogue(pkb), load_functions(pkb), load_ghosts(pkb),
                load_token_hashes(pkb), load_procedures(pkb), load_pointers(pkb))
    if EMBEDDED_INDEX is not None:
        return ({k: [tuple(e) for e in v] for k, v in EMBEDDED_INDEX['curated'].items()},
                {k: [tuple(e) for e in v] for k, v in EMBEDDED_INDEX['catalogue'].items()},
                dict(EMBEDDED_INDEX['functions']), dict(EMBEDDED_INDEX.get('ghosts', [])),
                dict(EMBEDDED_INDEX['tokens']), library_procedures(), library_pointers())
    print('No reference folder given, no embedded index and no pkb folder '
          'beside this file.')
    sys.exit(2)


RULE10_CLASS = {'Insert boundary': 'B', 'Insert point': 'B', 'Add point': 'B', 'Insert interval': 'B',
                'Remove boundary': 'C', 'Remove point': 'C', 'Remove interval': 'C'}


def main_plan_table(args):
    """The COMMAND PLAN of an existing script, with each source filled in."""
    if not 1 <= len(args) <= 2 or not os.path.isfile(args[0]) or (len(args) == 2 and not os.path.isdir(args[1])):
        usage()
    curated, catalogue, *_rest = load_references(args[1] if len(args) == 2 else None)
    types = {t for v in curated.values() for (t, *_r) in v}
    types |= {t for v in catalogue.values() for (t, *_r) in v}
    lines = read_lines(args[0])
    rows = command_rows(lines, types, sole_owners(curated, catalogue))
    table, unverified = {}, []
    for row in rows:
        n, name, _arity, _sel, body = row
        findings, verified = check_commands([row], curated, catalogue)
        entry = table.setdefault(name, {'types': [], 'args': '', 'source': '', 'lines': []})
        entry['lines'].append(n)
        if not entry['args'] and ':' in body:
            entry['args'] = body.split(':', 1)[1].strip()
        if verified:
            m = re.search(r' -- (.+) \((.+)\)$', verified[0])
            if m:
                scope = 'any' if m.group(2) == 'any type' else re.sub(r'^creates ', '', m.group(2))
                if scope not in entry['types']:
                    entry['types'].append(scope)
                if not entry['source']:
                    entry['source'] = m.group(1)
        else:
            unverified.extend(f'line {n}: {f[2]}' for f in findings)
    name = os.path.basename(args[0])
    print('Mode: modification')
    print()
    print(f'COMMAND PLAN of {name}, written by TOOL_PRAATGEN_LINT.py --plan-table from the command files.')
    print()
    print('| Command | Class | Object type | Arguments | Source |')
    print('|---|---|---|---|---|')
    for cmd, e in table.items():
        args_ = e['args'].replace('|', '\\|')
        print(f"| {cmd} | {RULE10_CLASS.get(cmd, 'A')} | {', '.join(e['types'])} | {args_} | {e['source']} |")
    if unverified:
        print()
        print('No source filled in for these; give each one a source (Rule 12) before the lint passes:')
        for u in unverified:
            print(f'- {u}')
    sys.exit(0)


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    args = sys.argv[1:]
    if args[:1] == ['--plan-table']:
        main_plan_table(args[1:])
    if args[:1] == ['--procedure']:
        main_procedure(args[1:])
    if args[:1] == ['--procedures-for']:
        main_procedures_for(args[1:])
    if args[:1] == ['--audit']:
        main_audit(args[1:])
    codeblock = args[:1] == ['--codeblock']
    if codeblock:
        args = args[1:]
        if len(args) != 1:
            usage()
    if not 1 <= len(args) <= 3:
        usage()
    script, plan, pkb = args[0], None, None
    for a in args[1:]:
        if os.path.isdir(a):
            pkb = a
        elif os.path.isfile(a):
            plan = a
        else:
            print(f'Not a file or folder: {a}')
            sys.exit(2)
    curated, catalogue, functions, ghosts, token_hashes, procs, pointers = load_references(pkb)
    types = {t for v in curated.values() for (t, *_r) in v}
    types |= {t for v in catalogue.values() for (t, *_r) in v}

    lines = read_lines(script)
    rows = command_rows(lines, types, sole_owners(curated, catalogue))
    cmd_findings, verified = check_commands(rows, curated, catalogue)
    fn_findings, fn_verified = check_functions(lines, functions, ghosts)
    tok_findings, tok_verified = check_read_tokens(plan, token_hashes)
    registers = plugin_registers(plan)
    lib_findings, lib_verified = check_library_copies(script, procs)
    alt_findings, alt_changed = check_changed_procedures(script, procs)
    changed_names = {d.split(' ', 1)[0] for d in alt_changed}
    top_script = os.path.normpath(script)
    lib_ranges = [(n, n + len(body) - 1)
                  for path, n, name, body, _above in script_copies(script)
                  if path == top_script and name in lib_verified]
    task_findings, task_summary = check_task_coverage(plan)
    checks = [
        ('Command references', cmd_findings),
        ('Plan coverage', check_plan(rows, plan)),
        ('Task coverage', task_findings),
        ('Plan features', check_plan_features(script, plan)),
        ('Checkpoint files', check_checkpoint_files(script, plan)),
        ('Form numeric defaults', check_form_defaults(lines)),
        ('Non-ASCII text', check_non_ascii(lines, lib_ranges)),
        ('Plugin includes', check_includes(lines, registers)),
        ('Library procedure prefix', check_prefix(lines, registers, procs)),
        ('Procedure names', check_procedure_names(lines, procs)),
        ('Procedure calls resolve', check_calls(lines, os.path.dirname(os.path.abspath(script)))),
        ('Unused procedures', check_unused_procedures(lines, script, registers, procs,
                                                      changed_names)),
        ('Own procedures', check_own_procedures(script, procs, pointers)),
        ('Library copies', lib_findings),
        ('Changed library procedures', alt_findings),
        ('Reserved names', check_reserved(lines)),
        ('Old syntax', check_old_syntax(lines)),
        ('Comments', check_comments(lines, lib_ranges)),
        ('Pause dialogs', check_pause(lines, lib_ranges)),
        ('Stop sentinel', check_sentinel(lines)),
        ('Field labels', check_field_labels(lines)),
        ('Hardcoded paths', check_paths(lines)),
        ('Overwrite guard', check_overwrite(lines)),
        ('CSV text fields', check_csv_text(lines)),
        ('Nested queries', check_nested(lines)),
        ('Pitch tracks', check_pitch_tracks(script, lines, plan)),
        ('Perturbation pitch track', check_perturbation_track(lines)),
        ('Progress windows', check_progress_windows(lines, rows)),
        ('Words before a command', check_lead_ins(lines)),
        ('Functions', fn_findings),
        ('Read tokens', tok_findings),
    ]
    if codeblock:
        checks = [c for c in checks if c[0] in CODEBLOCK_CHECKS] + [
            ('File writes', check_file_writes(lines)),
            ('Code-block scope', check_codeblock_scope(lines, rows, curated))]
    blocking = sum(1 for _c, fs in checks for f in fs if f[0] == 'BLOCKING')
    notes = sum(1 for _c, fs in checks for f in fs if f[0] == 'NOTE')
    print(f'PraatGen lint: {script}: {blocking} BLOCKING, {notes} NOTE, '
          f'{len(rows)} command calls ({len(verified)} verified)')
    for title, fs in checks:
        if not fs and not (title == 'Command references' and verified):
            print(f'{title}: no findings')
            continue
        nb = sum(1 for f in fs if f[0] == 'BLOCKING')
        print(f'{title}: {nb} BLOCKING, {len(fs) - nb} NOTE')
        for level, n, msg in fs:
            at = f'line {n}: ' if n else ''
            print(f'  {level} {at}{msg}')
        if title == 'Command references':
            for v in verified:
                print(f'  VERIFIED {v}')
    if fn_verified:
        print(f'Functions verified in {FUNCTIONS_FILE}: '
              + ', '.join(sorted(fn_verified)))
    if tok_verified:
        print('Read tokens verified: ' + '; '.join(sorted(tok_verified)))
    if task_summary:
        print('Task coverage in the plan: ' + task_summary)
    if lib_verified:
        print(f'Library copies verified against {LIBRARY_SOURCE}: '
              + ', '.join(sorted(lib_verified)))
    if alt_changed:
        print('Library procedures changed by this script, not compared with the '
              'library: ' + ', '.join(alt_changed))
    if not codeblock:
        for line in inventory_text(inventory(lines), lib_ranges):
            print(line)
    print(tally(checks))
    sys.exit(1 if blocking else 0)


EMBEDDED_INDEX = None  # replaced in the PKB copy by tools/build_lint.py

if __name__ == '__main__':
    main()
