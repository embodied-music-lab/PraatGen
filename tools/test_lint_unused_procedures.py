#!/usr/bin/env python3
"""Tests for the linter's Unused procedures check.

    python3 tools/test_lint_unused_procedures.py

Each case is a short script, where it is saved, the plugin registers in force, and the
findings the check must give as (level, line). A library copy that no line of the file
calls blocks. A copy called only by another copy is in use. The script's own procedure
that nothing calls is a note. A file inside a *_lib folder is left out, and in a plugin
every finding is a note. Exit 0 when every case passes.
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

USED = '''
@emlPGProposeName: "a"
name$ = emlPGProposeName.result$

procedure emlPGProposeName: .stem$
    @emlPGLastPathComponent: .stem$
    .result$ = emlPGLastPathComponent.result$
endproc

procedure emlPGLastPathComponent: .path$
    .result$ = .path$
endproc
'''
DEAD = USED + '''
procedure emlPGBuildDateStamp
    .result$ = "2026-01-01"
endproc
'''
OWN = '''
@padLeft: "a"

procedure padLeft: .s$
    .result$ = .s$
endproc

procedure neverUsed: .s$
    .result$ = .s$
endproc
'''
ALT = '''
x = 1

# Changed from @emlInfoBar: draws no bar
procedure emlPGInfoLine: .done
    .result$ = ""
endproc
'''
OWN_PG = '''
x = 1

procedure emlPGNoSuchLibraryName: .done
    .result$ = ""
endproc
'''

CASES = [
    ('a copy the script calls, and a copy only another copy calls, raise nothing', USED, '', (), []),
    ('a library copy no line calls blocks at its procedure line', DEAD, '', (), [('BLOCKING', 13)]),
    ("the script's own procedure that nothing calls is a note", OWN, '', (), [('NOTE', 7)]),
    ('a changed library procedure no line calls blocks', ALT, '', (), [('BLOCKING', 4)]),
    ("an emlPG procedure of the script's own that nothing calls is a note", OWN_PG, '', (),
     [('NOTE', 3)]),
    ('a file inside a *_lib folder is left out', DEAD, 'shared_lib', (), []),
    ('in a plugin, an unused copy is a note', DEAD, '', ('vox',), [('NOTE', 13)]),
]


def run(case):
    name, text, folder, registers, want = case
    with tempfile.TemporaryDirectory() as d:
        where = os.path.join(d, folder) if folder else d
        os.makedirs(where, exist_ok=True)
        path = os.path.join(where, 'case.praat')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text.lstrip('\n'))
        lines = lint.read_lines(path)
        changed = {d.split(' ', 1)[0] for d in lint.check_changed_procedures(path, PROCS)[1]}
        got = lint.check_unused_procedures(lines, path, registers, PROCS, changed)
    ok = [(level, n) for level, n, _m in got] == want
    print(('pass  ' if ok else 'FAIL  ') + name)
    if not ok:
        print(f'      wanted {want}')
        for level, n, msg in got:
            print(f'      got {level} line {n}: {msg}')
    return ok


if __name__ == '__main__':
    results = [run(c) for c in CASES]
    print(f'{sum(results)} of {len(results)} pass')
    sys.exit(0 if all(results) else 1)
