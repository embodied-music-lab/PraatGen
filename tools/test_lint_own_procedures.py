#!/usr/bin/env python3
"""Tests for the linter's Own procedures check (Rule 34).

    python3 tools/test_lint_own_procedures.py

Each case is a short script and the findings the check must give as (level, line, a
phrase the message holds). A procedure of the script's own
whose body is a library procedure's body under other names blocks. A note names the
library procedures the rules point to whose names match. Three patterns the rules name
a library procedure for are notes. Library copies and changed copies are left out.
Exit 0 when every case passes.
"""
import importlib.util
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('lint', os.path.join(HERE, 'praatgen_lint.py'))
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)

PROCS = lint.library_procedures()
POINTERS = lint.library_pointers()
SAVE_COPY = lint.extract(['emlSaveInfoToFile'], PROCS, {})[0]
PAD_COPY = lint.extract(['emlPadRight'], PROCS, {})[0]

SAME_BODY = '''
@cellText: "a", 8

# Fits text to a column.
procedure cellText: .label$, .columns
    .shown$ = .label$
    if length (.shown$) > .columns - 1
        .shown$ = left$ (.shown$, .columns - 1)
    endif
    while length (.shown$) < .columns
        .shown$ = .shown$ + " "
    endwhile
    .result$ = .shown$
endproc
'''
CHANGED_BODY = SAME_BODY.replace('.columns - 1)\n    endif', '.columns - 2)\n    endif')
WHOLE_NAME = '''
@trackRange: 1, 0, 2

# Widens a running minimum and maximum by one value.
procedure trackRange: .value, .currentMin, .currentMax
    .min = min (.value, .currentMin)
    .max = max (.value, .currentMax)
endproc
'''
HEAD_WORD = '''
@paddedRow: "a", 12

# Builds one padded Info window row.
procedure paddedRow: .cell$, .width
    .result$ = .cell$
endproc
'''
TWO_WORDS = '''
@ensureFolder: "out"

procedure ensureFolder: .path$
    createFolder: .path$
endproc
'''
NO_MATCH = '''
@measureOneFile: "a.wav"

# Measures jitter and shimmer for one sound file.
procedure measureOneFile: .path$
    .jitter = undefined
endproc
'''
CSV_QUOTER = '''
@csvText: "a"

# Wraps one CSV text field in double quotes and doubles the quotes inside it.
procedure csvText: .text$
    .result$ = """" + replace$ (.text$, """", """""", 0) + """"
endproc
'''
FIXED_WRAPPER = '''
@numberText: 1.5, 2, "NA"

# Formats one number for a cell.
procedure numberText: .value, .decimals, .missing$
    if .value = undefined
        .result$ = .missing$
    else
        .result$ = fixed$ (.value, .decimals)
    endif
endproc
'''
FIXED_ONLY = '''
@threeDecimals: 1.5

procedure threeDecimals: .value
    .result$ = fixed$ (.value, 3)
endproc
'''
ROW_BUILDER = '''
@paddedRow: { "a", "b" }, 12

# Builds one padded Info window row.
procedure paddedRow: .cells$#, .width
    .result$ = "  "
    for .iCell from 1 to size (.cells$#)
        @emlPGPadRight: .cells$# [.iCell], .width
        .result$ = .result$ + emlPGPadRight.result$
    endfor
endproc

''' + PAD_COPY
INFO_BY_HAND = '''
logPath$ = "log.txt"
writeFile: logPath$, info$ ()
'''
INFO_IN_COPY = '''
@emlPGSaveInfoToFile: "log.txt"

''' + SAVE_COPY
PAD_BY_HAND = '''
cell$ = "a"
while length (cell$) < 12
    cell$ = cell$ + " "
endwhile
'''
PAD_IN_COPY = '''
@emlPGPadRight: "a", 12

''' + PAD_COPY
CHANGED_COPY = '''
@emlPGPadRightSpaces: "a", 12

# Changed from @emlPadRight: pads with spaces only
procedure emlPGPadRightSpaces: .text$, .targetLength
    .result$ = .text$
    while length (.result$) < .targetLength
        .result$ = .result$ + " "
    endwhile
endproc
'''
PLUGIN_OWN = '''
@voxPaddedRow: "a", 12

procedure voxPaddedRow: .cell$, .width
    .result$ = .cell$
endproc
'''
PLUGIN_COPY = PAD_COPY.replace('emlPG', 'vox')
GENERIC_NAME = '''
@runAnalysis: "a.wav"

procedure runAnalysis: .path$
    .jitter = undefined
endproc
'''
SHORT_BODY = '''
@wipe

procedure wipe
    writeInfoLine: ""
endproc
'''

CASES = [
    ("a library procedure's body under other names blocks", SAME_BODY,
     [('BLOCKING', 4, 'emlPadCell')]),
    ('the same procedure with one line changed is not a copy; its padding line is a note',
     CHANGED_BODY, [('NOTE', 10, '@emlPadRight')]),
    ('every word of a library name in the procedure name is a note', WHOLE_NAME,
     [('NOTE', 4, '@emlRange (')]),
    ('a utility word that starts a library name is a note, with both procedures', HEAD_WORD,
     [('NOTE', 4, '@emlPadCell (')]),
    ('two common words shared with library names raise nothing', GENERIC_NAME, []),
    ('a name that shares only format with @emlFormatP raises nothing',
     GENERIC_NAME.replace('runAnalysis', 'formatRow'), []),
    ('all but one word of a library name, one of them rare, is a note', TWO_WORDS,
     [('NOTE', 3, '@emlEnsureOutputFolder (')]),
    ('a task procedure whose name matches nothing raises nothing', NO_MATCH, []),
    ('a CSV text field quoted by hand is a note naming @eml_csvQuote', CSV_QUOTER,
     [('NOTE', 5, '@eml_csvQuote')]),
    ('a procedure that writes a number or a stand-in for undefined is a note naming @emlNumberCell',
     FIXED_WRAPPER, [('NOTE', 4, '@emlNumberCell')]),
    ('a procedure that only wraps fixed$ () is a note naming @eml_fixed', FIXED_ONLY,
     [('NOTE', 3, '@eml_fixed')]),
    ('a procedure that pads cells in a loop is one note, naming @emlInfoRow', ROW_BUILDER,
     [('NOTE', 4, '@emlInfoRow')]),
    ('info$ () written to a file by hand is a note', INFO_BY_HAND,
     [('NOTE', 2, '@emlSaveInfoToFile')]),
    ('the same line inside the library copy raises nothing', INFO_IN_COPY, []),
    ('text padded one space at a time is a note', PAD_BY_HAND,
     [('NOTE', 3, '@emlPadRight')]),
    ('the same line inside the library copy raises nothing', PAD_IN_COPY, []),
    ('a changed library copy is left out', CHANGED_COPY, []),
    ("in a plugin, the plugin's own procedure is checked", PLUGIN_OWN,
     [('NOTE', 3, '@emlPadCell (')]),
    ("a library copy under a plugin's prefix blocks: copies take emlPG", PLUGIN_COPY,
     [('BLOCKING', PLUGIN_COPY.lstrip('\n').split('\n').index(
         next(s for s in PLUGIN_COPY.lstrip('\n').split('\n') if s.startswith('procedure '))) + 1,
       'emlPadRight')]),
    ('a body of fewer than three lines never blocks', SHORT_BODY, []),
]


def run(case):
    name, text, want = case
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, 'case.praat')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text.lstrip('\n'))
        got = lint.check_own_procedures(path, PROCS, POINTERS)
    ok = (len(got) == len(want)
          and all(g[0] == w[0] and g[1] == w[1] and w[2] in g[2] for g, w in zip(got, want)))
    print(('pass  ' if ok else 'FAIL  ') + name)
    if not ok:
        print(f'      wanted {want}')
        for level, n, msg in got:
            print(f'      got {level} line {n}: {msg}')
    return ok


def pointers_ok():
    """The procedures offered are the ones the rules point to, each with a purpose, and
    the library's CSV quoter is among them."""
    ok = ({'emlPadRight', 'emlPadCell', 'eml_fixed', 'emlSaveInfoToFile', 'emlRange',
           'emlNumberCell', 'emlInfoRow'} <= set(POINTERS)
          and 'eml_csvQuote' in POINTERS
          and all(p and p != '(see source header)' for p in POINTERS.values())
          and len(POINTERS) > 140)
    print(('pass  ' if ok else 'FAIL  ') + f'the pointed-to procedures: {len(POINTERS)}, each with a purpose')
    return ok


def skill_folder_ok():
    """In the plugin's skill folder the rules file sits one level above pkb/. A procedure
    only the rules file names is still offered."""
    import shutil
    pkb = lint.library_folder()
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, 'pkb'))
        shutil.copy(os.path.join(pkb, lint.REGISTRY_FILE), os.path.join(d, 'pkb'))
        with open(os.path.join(d, 'PRAATGEN_RULES_FULL.md'), 'w', encoding='utf-8') as f:
            f.write('Sort with `@emlSortWithIndex: data#`.\n')
        got = lint.load_pointers(os.path.join(d, 'pkb'))
    ok = list(got) == ['emlSortWithIndex']
    print(('pass  ' if ok else 'FAIL  ') + 'the rules file one level above pkb/ is read')
    return ok


if __name__ == '__main__':
    results = [run(c) for c in CASES] + [pointers_ok(), skill_folder_ok()]
    print(f'{sum(results)} of {len(results)} pass')
    sys.exit(0 if all(results) else 1)
