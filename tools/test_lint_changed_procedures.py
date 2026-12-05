#!/usr/bin/env python3
"""Tests for the linter's handling of a changed library procedure.

    python3 tools/test_lint_changed_procedures.py

A library procedure copied into a script keeps the library's text and takes
the emlPG prefix. A library procedure the script has changed takes the
emlAltPG prefix: the linter lists it as changed, doesn't compare it with the
library, and applies the script's own checks to it. Each case is a short
script and what the linter must say about it. Exit 0 when every case passes.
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
PROCS = lint.load_procedures(os.path.join(os.path.dirname(HERE), 'pkb'))

CHANGED = '''data# = {1, 2, 3}
medianDecimals = 2
@emlAltPGMedian: data#, medianDecimals
writeInfoLine: emlAltPGMedian.result

procedure emlAltPGMedian: .data#, .decimals
    .sorted# = sort# (.data#)
    .result = round (.sorted# [2] * 10 ^ .decimals) / 10 ^ .decimals
endproc
'''
NO_ORIGINAL = CHANGED.replace('emlAltPGMedian', 'emlAltPGNoSuchProcedure')
WRONG_PREFIX = CHANGED.replace('emlAltPGMedian', 'emlAltMedian')
TRAILING = CHANGED.replace('    .sorted# = sort# (.data#)',
                           '    .sorted# = sort# (.data#) ; sorted copy')


def lines_of(text):
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, 'case.praat')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text)
        return lint.read_lines(path)


def report(ok, name, detail=''):
    print(('pass  ' if ok else 'FAIL  ') + name)
    if not ok and detail:
        print('      ' + detail)
    return ok


def run():
    results = []
    lines = lines_of(CHANGED)
    got = lint.check_prefix(lines, (), PROCS)
    results.append(report(got == [], 'an emlAltPG procedure, its call and its variable read '
                          'pass the prefix check', str(got)))
    findings, changed = lint.check_changed_procedures(lines, PROCS)
    results.append(report(findings == [] and len(changed) == 1
                          and changed[0].startswith('emlAltPGMedian (from emlMedian in '),
                          'it is listed as changed, with its library original',
                          f'{findings} {changed}'))
    findings, changed = lint.check_changed_procedures(lines_of(NO_ORIGINAL), PROCS)
    results.append(report(len(findings) == 1 and findings[0][0] == 'BLOCKING' and changed == []
                          and 'the EML library has no emlNoSuchProcedure' in findings[0][2],
                          'an emlAltPG name with no library original is blocked',
                          f'{findings} {changed}'))
    got = lint.check_prefix(lines_of(WRONG_PREFIX), (), PROCS)
    results.append(report(len(got) == 3 and all(f[0] == 'BLOCKING' for f in got),
                          'an eml name with neither prefix is still blocked', str(got)))
    got = lint.check_comments(lines_of(TRAILING), [])
    results.append(report(len(got) == 1 and got[0][0] == 'BLOCKING',
                          "the script's own checks apply inside an emlAltPG procedure "
                          '(a comment after code is blocked)', str(got)))
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, 'changed.praat')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(CHANGED)
        out = subprocess.run([sys.executable, LINT, path], capture_output=True,
                             text=True).stdout.split('\n')
    line = [l for l in out if l.startswith('Library procedures changed by this script')]
    results.append(report(len(line) == 1 and 'emlAltPGMedian (from emlMedian in ' in line[0]
                          and 'Changed library procedures: no findings' in out,
                          'the report names the changed procedure once',
                          str(line)))
    return results


if __name__ == '__main__':
    results = run()
    print(f'{sum(results)} of {len(results)} pass')
    sys.exit(0 if all(results) else 1)
