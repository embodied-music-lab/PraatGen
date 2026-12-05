#!/usr/bin/env python3
"""Tests for the linter's Field labels check and its Script inventory.

    python3 tools/test_lint_inventory.py

Field labels: each case is a short script and the lines the check must block
(Rule 20, Referenceability). The label forms were run in Praat 6.4.39, 6.6.30
and 7.0.02: a hyphen before the parenthesis gives a variable a script can't
read, and a hyphen inside the parentheses is dropped with them.
Script inventory: one script whose contents are known, the rows the inventory
must give for it, and the place of the inventory in the linter's output.
Exit 0 when every case passes.
"""
import importlib.util
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
LINT = os.path.join(HERE, 'praatgen_lint.py')
spec = importlib.util.spec_from_file_location('lint', LINT)
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)

LABELS = [
    ('plain labels raise nothing', [], '''
form: "Settings"
    positive: "Pitch floor (Hz)", "75"
    word: "File extension", "wav"
    boolean: "Save figures", 1
endform
'''),
    ('a hyphen in a form label', [2], '''
form: "Settings"
    positive: "Pre-emphasis from (Hz)", "50"
endform
'''),
    ('a hyphen in a pause-dialog label', [2], '''
beginPause: "Settings"
    positive: "Low-pass cutoff (Hz)", 50
clicked = endPause: "Quit", "Run", 2, 0
'''),
    ('a slash and an apostrophe', [2, 3], '''
beginPause: "Settings"
    word: "Input/output name", "a"
    word: "Speaker's code", "b"
clicked = endPause: "Quit", "Run", 2, 0
'''),
    ('a label that starts with a digit', [2], '''
form: "Settings"
    positive: "2nd formant ceiling (Hz)", "2500"
endform
'''),
    ('a hyphen inside the parentheses raises nothing', [], '''
form: "Settings"
    real: "Time range (start-end)", "0"
endform
'''),
    ('a left and right pair raises nothing', [], '''
form: "Settings"
    real: "left Time range (s)", "0.0"
    real: "right Time range (s)", "1.0"
endform
'''),
    ('a text field with a number of lines in front', [3], '''
form: "Settings"
    text: 3, "Notes", ""
    text: 3, "Follow-up notes", ""
endform
'''),
    ('comment, option and button text may hold a hyphen', [], '''
beginPause: "Settings"
    comment: "Choose the low-pass cutoff."
    optionmenu: "Channel handling", 1
        option: "Left channel only (two-channel files)"
clicked = endPause: "Quit", "Run-all", 2, 0
'''),
    ('a Picture window Text: command is not a field', [], '''
Text: 50, "centre", 50, "half", "a-b"
'''),
]

KNOWN = '''form: "Inventory"
    sentence: "Out file", ""
endform
soundId = Read from file: "a.wav"
selectObject: soundId
pitchId = noprogress To Pitch (filtered autocorrelation): 0, 50, 800, 15, "no", 0.03, 0.09, 0.50, 0.055, 0.35, 0.14
for i from 1 to 3
    selectObject: pitchId
    f = Get value in frame: i, "Hertz"
endfor
repeat
    beginPause: "Continue?"
        comment: "Go on?"
    clicked = endPause: "Quit", "Go", 2, 0
until clicked = 2
selectObject: soundId
tgId = To TextGrid: "a", ""
writeFileLine: out_file$, "x"
selectObject: pitchId
Remove
removeObject: soundId
procedure helper: .x
    .y = .x
endproc
'''
ROWS = {
    'Loops': [(7, 'for'), (11, 'repeat')],
    'Pause dialogs': [(12, '')],
    'Procedures defined': [(22, 'helper')],
    'File writes': [(18, 'writeFileLine')],
    'Objects created': [(4, 'Read from file into soundId'),
                        (6, 'To Pitch (filtered autocorrelation) into pitchId'),
                        (17, 'To TextGrid into tgId')],
    'Removal lines': [(20, 'Remove'), (21, 'removeObject:')],
    'Created, named in no removal line': [(17, 'tgId')],
    'Numbers typed into command arguments': [
        (6, 'To Pitch (filtered autocorrelation): 50 800 15 0.03 0.09 0.50 0.055 0.35 0.14')],
}


VECTOR = '''partIds# = zero# (3)
for i from 1 to 3
    selectObject: soundId
    partIds# [i] = Extract part: i, i + 1, "rectangular", 1, "no"
endfor
for i from 1 to 3
    removeObject: partIds# [i]
endfor
'''


def lines_of(text):
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, 'case.praat')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text.lstrip('\n'))
        return lint.read_lines(path)


def run_label(case):
    name, want, text = case
    got = lint.check_field_labels(lines_of(text))
    ok = sorted(n for _level, n, _msg in got) == want and all(g[0] == 'BLOCKING' for g in got)
    print(('pass  ' if ok else 'FAIL  ') + name)
    if not ok:
        print(f'      wanted lines {want}')
        for level, n, msg in got:
            print(f'      got {level} line {n}: {msg}')
    return ok


def run_rows():
    got = dict(lint.inventory(lines_of(KNOWN)))
    results = []
    ok = list(got) == list(lint.INVENTORY_ROWS) and set(got) == set(ROWS)
    print(('pass  ' if ok else 'FAIL  ') + 'the inventory has its eight rows in order')
    results.append(ok)
    for title in lint.INVENTORY_ROWS:
        ok = got.get(title) == ROWS.get(title)
        print(('pass  ' if ok else 'FAIL  ') + f'inventory row: {title}')
        if not ok:
            print(f'      wanted {ROWS.get(title)}')
            print(f'      got    {got.get(title)}')
        results.append(ok)
    return results


def run_vector():
    got = dict(lint.inventory(lines_of(VECTOR)))
    ok = (got['Objects created'] == [(4, 'Extract part into partIds#')]
          and got['Created, named in no removal line'] == [])
    print(('pass  ' if ok else 'FAIL  ') + 'IDs kept in a vector and removed by element count as removed')
    if not ok:
        print(f"      got {got['Objects created']} / {got['Created, named in no removal line']}")
    return [ok]


def run_output():
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, 'known.praat')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(KNOWN)
        out = subprocess.run([sys.executable, LINT, path], capture_output=True,
                             text=True).stdout.split('\n')
    title = [i for i, l in enumerate(out) if l == lint.INVENTORY_TITLE]
    tally = [i for i, l in enumerate(out) if l.startswith('Tally:')]
    ok = len(title) == 1 and len(tally) == 1 and tally[0] == title[0] + len(lint.INVENTORY_ROWS) + 1
    print(('pass  ' if ok else 'FAIL  ') + 'the output prints the inventory once, before the tally')
    loops = [l for l in out if l.startswith('  Loops:')]
    ok2 = loops == ['  Loops: 2 -- line 7 for, line 11 repeat']
    print(('pass  ' if ok2 else 'FAIL  ') + 'a row prints its count and each script line')
    if not ok2:
        print(f'      got {loops}')
    return [ok, ok2]


if __name__ == '__main__':
    results = [run_label(c) for c in LABELS] + run_rows() + run_vector() + run_output()
    print(f'{sum(results)} of {len(results)} pass')
    sys.exit(0 if all(results) else 1)
