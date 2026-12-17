#!/usr/bin/env python3
"""Tests for the linter's --plan-table option: the plan it prints for an
existing script covers every command, with sources, and the lint then finds
nothing in Plan coverage or Checkpoint files.

    python3 tools/test_lint_plan_table.py

Exit 0 when every case passes.
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
LINT = os.path.join(HERE, 'praatgen_lint.py')

SCRIPT = """sound = selected ("Sound")
pitch = To Pitch (filtered autocorrelation): 0.0, 50, 800, 15, "no", 0.03, 0.09, 0.5, 0.055, 0.35, 0.14
mean = Get mean: 0, 0, "Hertz"
selectObject: sound
textGrid = To TextGrid: "notes", ""
Insert boundary: 1, 0.5
selectObject: sound
spectrum = To Spectrum: "yes"
energy = Get band energy: 0, 500
"""

passed = failed = 0


def check(name, ok, detail=''):
    global passed, failed
    print(f'{"PASS" if ok else "FAIL"}  {name}')
    if not ok:
        print('      ' + str(detail)[:1500])
        failed += 1
    else:
        passed += 1


with tempfile.TemporaryDirectory() as tmp:
    script = os.path.join(tmp, 'notes.praat')
    open(script, 'w', encoding='utf-8').write(SCRIPT)
    run = subprocess.run([sys.executable, LINT, '--plan-table', script], capture_output=True, text=True)
    out = run.stdout
    check('--plan-table exits 0', run.returncode == 0, run.stderr)
    check('it prints the Mode line first', out.startswith('Mode: modification\n'), out[:200])
    check('it prints the COMMAND PLAN columns', '| Command | Class | Object type | Arguments | Source |' in out, out)
    check('a verified command has its command file and line',
          '| To Pitch (filtered autocorrelation) | A | Sound |' in out and 'COMMANDS_Sound.txt:' in out, out)
    check('Insert boundary is class B (Rule 10)', '| Insert boundary | B |' in out, out)
    check('Get band energy has the Spectrum source', 'COMMANDS_Spectrum.txt:' in out
          and [l for l in out.splitlines() if l.startswith('| Get band energy |') and 'COMMANDS_Spectrum.txt:' in l], out)
    check('each command has one row', sum(1 for l in out.splitlines() if l.startswith('| selectObject |')) <= 1, out)
    plan = os.path.join(tmp, 'notes_plan.md')
    open(plan, 'w', encoding='utf-8').write(out)
    lint = subprocess.run([sys.executable, LINT, script, plan], capture_output=True, text=True).stdout
    check('the lint finds nothing in Plan coverage', 'Plan coverage: no findings' in lint, lint)
    check('the lint skips the sent-copy check', 'Checkpoint files: no findings' in lint, lint)
    bad = os.path.join(tmp, 'bad.praat')
    open(bad, 'w', encoding='utf-8').write('sound = selected ("Sound")\npitch = To Pitch (filtered autocorrelation): 0.0, 50, 800\n')
    out = subprocess.run([sys.executable, LINT, '--plan-table', bad], capture_output=True, text=True).stdout
    row = [l for l in out.splitlines() if l.startswith('| To Pitch (filtered autocorrelation) |')]
    check('an unverified command gets an empty Source and a line saying why',
          row and row[0].endswith('|  |') and 'ARITY MISMATCH' in out and 'give each one a source (Rule 12)' in out, out)
    run = subprocess.run([sys.executable, LINT, '--plan-table'], capture_output=True, text=True)
    check('--plan-table with no script prints the usage', run.returncode == 2 and '--plan-table' in run.stdout, run.stdout[:200])

print(f'{passed} of {passed + failed} passed')
sys.exit(1 if failed else 0)
