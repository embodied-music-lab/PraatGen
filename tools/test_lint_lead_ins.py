#!/usr/bin/env python3
"""Tests for how the linter finds the command on a line.

    python3 tools/test_lint_lead_ins.py

Praat accepts noprogress, nocheck, nowarn, demo and asynchronous in front of a
command, in any order and any number, and it runs a command on the right of
=, +=, -=, *= and /=. The first group of cases gives a line and the command
name the linter must read from it, or None for a line that holds no command.
The second group gives a short script and the findings the "Words before a
command" check must give as (level, line) pairs. Every line in both groups was
run in Praat 6.4.39, 6.6.30 and 7.0.02; the cases that block are the ones where
Praat stopped, skipped the line or wrote a blank file. Exit 0 when every case
passes.
"""
import importlib.util
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('lint', os.path.join(HERE, 'praatgen_lint.py'))
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)

TYPES = {'Sound', 'Pitch', 'Polygon', 'Table', 'TextGrid'}

NAMES = [
    # --- one lead-in word
    ('Erase all', 'Erase all'),
    ('demo Erase all', 'Erase all'),
    ('demo Paint rectangle: "Blue", 20, 80, 30, 70', 'Paint rectangle'),
    ('asynchronous Play', 'Play'),
    ('noprogress To Pitch: 0, 75, 600', 'To Pitch'),
    ('nocheck Remove', 'Remove'),
    ('nowarn Save as WAV file: path$', 'Save as WAV file'),
    # --- several, in any order
    ('nocheck noprogress To Pitch: 0, 75, 600', 'To Pitch'),
    ('noprogress nocheck To Pitch: 0, 75, 600', 'To Pitch'),
    ('nowarn nocheck noprogress To Pitch: 0, 75, 600', 'To Pitch'),
    ('nocheck demo Draw: 0, 0, 0, 0, "no", "Curve"', 'Draw'),
    ('demo nocheck Draw: 0, 0, 0, 0, "no", "Curve"', 'Draw'),
    ('nocheck asynchronous Play', 'Play'),
    # --- after an assignment
    ('x = Get total duration', 'Get total duration'),
    ('pitchId = nocheck noprogress To Pitch: 0, 75, 600', 'To Pitch'),
    ('w = demo Horizontal mm to world coordinates: 10', 'Horizontal mm to world coordinates'),
    ('name$ = Get label of interval: 1, 2', 'Get label of interval'),
    ('.local = Get number of frames', 'Get number of frames'),
    ('a [1] = Get total duration', 'Get total duration'),
    ('total += Get total duration', 'Get total duration'),
    ('total -= Get total duration', 'Get total duration'),
    ('total *= Get total duration', 'Get total duration'),
    ('total /= Get total duration', 'Get total duration'),
    ('total += nocheck Get total duration', 'Get total duration'),
    # --- lines that hold no command
    ('total += 1', None),
    ('row$ = row$ + "," + name$', None),
    ('demoShow ()', None),
    ('demo = 1', None),
    ('asynchronous = 0', None),
    ('x = demoX ()', None),
]

BLOCKED = [
    ('drawing after demo raises nothing', [], '''
demo Erase all
demo Axes: 0, 100, 0, 100
demo Paint rectangle: "Blue", 20, 80, 30, 70
demoShow ()
'''),
    ('the Demo window save command raises nothing', [], '''
demo Erase all
demoShow ()
Save Demo window as PDF file: outputFolder$ + "/figure.pdf"
'''),
    ('the Picture window saves without demo raise nothing', [], '''
Erase all
Save as 300-dpi PNG file: outputFolder$ + "/figure.png"
Save as PDF file: outputFolder$ + "/figure.pdf"
'''),
    ('a PNG save after demo', [('BLOCKING', 2)], '''
demo Erase all
demo Save as 300-dpi PNG file: outputFolder$ + "/figure.png"
'''),
    ('the other two saves after demo', [('BLOCKING', 1), ('BLOCKING', 2)], '''
demo Save as 600-dpi PNG file: outputFolder$ + "/figure.png"
demo Save as PDF file: outputFolder$ + "/figure.pdf"
'''),
    ('the mouse commands after demo', [('BLOCKING', 1), ('BLOCKING', 2)], '''
demo Mouse selects outer viewport
demo Mouse selects inner viewport
'''),
    ('demo behind another lead-in word', [('BLOCKING', 1)], '''
nocheck demo Save as 300-dpi PNG file: outputFolder$ + "/figure.png"
'''),
    ('the words after the assignment sign raise nothing', [], '''
pitchId = nocheck noprogress To Pitch: 0, 75, 600
w = demo Horizontal mm to world coordinates: 10
d = nocheck asynchronous Get total duration
'''),
    ('variables named like the words raise nothing', [], '''
demo = 1
asynchronous = 2
nocheck = 3
total = demo + asynchronous + nocheck
'''),
    ('nocheck in front of an assignment', [('BLOCKING', 1), ('BLOCKING', 2)], '''
nocheck pitchId = To Pitch: 0, 75, 600
nocheck total += Get total duration
'''),
    ('nowarn, demo and asynchronous in front of an assignment',
     [('BLOCKING', 1), ('BLOCKING', 2), ('BLOCKING', 3)], '''
nowarn tg = To TextGrid: "a", ""
demo w = Horizontal mm to world coordinates: 10
asynchronous d = Get total duration
'''),
    ('noprogress in front of an assignment is left to the Progress windows check', [], '''
noprogress pitchId = To Pitch: 0, 75, 600
'''),
    ('asynchronous directly after the assignment sign', [('BLOCKING', 1), ('BLOCKING', 2)], '''
d = asynchronous Get total duration
total += asynchronous Get total duration
'''),
]


def lines_of(text):
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, 'case.praat')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text.lstrip('\n'))
        return lint.read_lines(path)


def run_name(case):
    line, want = case
    lines = lines_of(line + '\n')
    rows = lint.command_rows(lines, TYPES)
    got = rows[0][1] if rows else None
    ok = got == want
    print(('pass  ' if ok else 'FAIL  ') + line)
    if not ok:
        print(f'      wanted {want!r}, got {got!r}')
    return ok


def run_blocked(case):
    name, want, text = case
    got = lint.check_lead_ins(lines_of(text))
    pairs = sorted((level, n) for level, n, _msg in got)
    ok = pairs == sorted(want)
    print(('pass  ' if ok else 'FAIL  ') + name)
    if not ok:
        print(f'      wanted {sorted(want)}')
        for level, n, msg in got:
            print(f'      got {level} line {n}: {msg}')
    return ok


if __name__ == '__main__':
    results = [run_name(c) for c in NAMES] + [run_blocked(c) for c in BLOCKED]
    print(f'{sum(results)} of {len(results)} pass')
    sys.exit(0 if all(results) else 1)
