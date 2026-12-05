#!/usr/bin/env python3
"""Tests for the linter's Comments check (Rule 7: no comment after code).

    python3 tools/test_lint_comments.py

Each case is a short script and the lines the check must block. The line kinds
were run in Praat 6.4.39, 6.6.30 and 7.0.02: a ; comment after a command with
no arguments stops the script, and a # after code stops it in nearly every
place. Exit 0 when every case passes.
"""
import importlib.util
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('lint', os.path.join(HERE, 'praatgen_lint.py'))
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)

CASES = [
    ('comments on their own lines raise nothing', [], [], '''
# a header comment
x = 3
    # an indented comment
selectObject: soundId
Remove
'''),
    ('a ; comment after a command with no arguments', [2], [], '''
selectObject: soundId
Remove ; done with it
'''),
    ('a ; comment after an assignment and after a command with arguments', [1, 2], [], '''
x = 3 ; the floor
Rename: "y" ; new name
'''),
    ('a # after code', [1, 2], [], '''
x = 3 # the floor
Remove # done with it
'''),
    ('vector and matrix names keep their #', [], [], '''
v# = zero# (3)
m## = zero## (2, 2)
c## = m## + m##
total = sum (v#) + v# [1]
names$# = { "a", "b" }
first$ = names$# [1]
'''),
    ('a ; or # inside a string raises nothing', [], [], '''
writeInfoLine: "a; b # c"
row$ = "x" + ";" + "y"
appendFileLine: outFile$, "# header", ";", "value"
'''),
    ('a comment on a continuation line reports that line', [2], [], '''
appendInfoLine: "a",
... "b" ; tail
'''),
    ('a line inside a verified library copy is left out', [], [(2, 3)], '''
x = 1
y = 2 ; library comment
z = 3 ; library comment
'''),
    ('a line that starts with ; is a comment line, not code', [], [], '''
; commented out
x = 1
'''),
]


def run(case):
    name, want, skip, text = case
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, 'case.praat')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text.lstrip('\n'))
        lines = lint.read_lines(path)
    got = lint.check_comments(lines, skip)
    ok = sorted(n for _l, n, _m in got) == want and all(g[0] == 'BLOCKING' for g in got)
    print(('pass  ' if ok else 'FAIL  ') + name)
    if not ok:
        print(f'      wanted lines {want}')
        for level, n, msg in got:
            print(f'      got {level} line {n}: {msg}')
    return ok


if __name__ == '__main__':
    results = [run(c) for c in CASES]
    print(f'{sum(results)} of {len(results)} pass')
    sys.exit(0 if all(results) else 1)
