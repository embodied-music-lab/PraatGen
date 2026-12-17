#!/usr/bin/env python3
"""Tests for the linter's handling of a changed library procedure.

    python3 tools/test_lint_changed_procedures.py

A library procedure copied into a script keeps the library's text and its name after
the emlPG prefix. A library procedure the script has changed takes an emlPG name the
library doesn't use, with "# Changed from @emlName: what changed and why" directly
above it: the linter lists it as changed, doesn't compare it with the library, and
applies the script's own checks to it. Each case is a short script and what the
linter must say about it. Exit 0 when every case passes.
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
@emlPGMedianRounded: data#, medianDecimals
writeInfoLine: emlPGMedianRounded.result

# Changed from @emlMedian: rounds the median to a set number of decimals
procedure emlPGMedianRounded: .data#, .decimals
    .sorted# = sort# (.data#)
    .result = round (.sorted# [2] * 10 ^ .decimals) / 10 ^ .decimals
endproc
'''
NO_ORIGINAL = CHANGED.replace('@emlMedian:', '@emlNoSuchProcedure:')
NO_REASON = CHANGED.replace(': rounds the median to a set number of decimals', '')
COPY_NAME = CHANGED.replace('emlPGMedianRounded', 'emlPGMedian')
NOT_PG = CHANGED.replace('emlPGMedianRounded', 'medianRounded')
OWN = CHANGED.replace('# Changed from @emlMedian: rounds the median to a set number of decimals\n', '')
OLD_ALT = CHANGED.replace('emlPGMedianRounded', 'emlAltPGMedian').replace(
    '# Changed from @emlMedian: rounds the median to a set number of decimals\n', '')
WRONG_PREFIX = OLD_ALT.replace('emlAltPGMedian', 'emlAltMedian')
TRAILING = CHANGED.replace('    .sorted# = sort# (.data#)',
                           '    .sorted# = sort# (.data#) ; sorted copy')


def path_of(d, text):
    path = os.path.join(d, 'case.praat')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)
    return path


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


def changed_of(text):
    with tempfile.TemporaryDirectory() as d:
        return lint.check_changed_procedures(path_of(d, text), PROCS)


def copies_of(text):
    with tempfile.TemporaryDirectory() as d:
        return lint.check_library_copies(path_of(d, text), PROCS)


def run():
    results = []
    lines = lines_of(CHANGED)
    got = lint.check_prefix(lines, (), PROCS)
    results.append(report(got == [], 'a changed procedure, its call and its variable read '
                          'pass the prefix check', str(got)))
    findings, changed = changed_of(CHANGED)
    results.append(report(findings == [] and len(changed) == 1
                          and changed[0].startswith('emlPGMedianRounded (from emlMedian in '),
                          'it is listed as changed, with its library original',
                          f'{findings} {changed}'))
    findings, verified = copies_of(CHANGED)
    results.append(report(findings == [] and verified == [],
                          'it is not compared with the library', f'{findings} {verified}'))
    findings, changed = changed_of(NO_ORIGINAL)
    results.append(report(len(findings) == 1 and findings[0][0] == 'BLOCKING' and changed == []
                          and 'the EML library has no emlNoSuchProcedure' in findings[0][2],
                          'a Changed from line naming no library procedure is blocked',
                          f'{findings} {changed}'))
    findings, changed = changed_of(NO_REASON)
    results.append(report(len(findings) == 1 and 'say what changed and why' in findings[0][2],
                          'a Changed from line that says nothing about the change is blocked',
                          f'{findings} {changed}'))
    findings, changed = changed_of(COPY_NAME)
    results.append(report(len(findings) == 1 and 'under a library copy' in findings[0][2],
                          "a changed procedure under the library copy's name is blocked",
                          f'{findings} {changed}'))
    findings, changed = changed_of(NOT_PG)
    results.append(report(len(findings) == 1 and 'starts with emlPG' in findings[0][2],
                          'a changed procedure whose name lacks emlPG is blocked',
                          f'{findings} {changed}'))
    findings, verified = copies_of(OWN)
    results.append(report(findings == [] and verified == [] and changed_of(OWN) == ([], []),
                          "an emlPG name the library doesn't have is the script's own: "
                          'no comparison and nothing blocks', f'{findings} {verified}'))
    got = lint.check_prefix(lines_of(OLD_ALT), (), PROCS)
    results.append(report(len(got) == 3 and all(f[0] == 'BLOCKING' for f in got)
                          and all('emlAltPG prefix is retired' in f[2] for f in got),
                          'an emlAltPG name is blocked at its call, definition and read, '
                          'with the name it needs', str(got)))
    got = lint.check_prefix(lines_of(WRONG_PREFIX), (), PROCS)
    results.append(report(len(got) == 3 and all(f[0] == 'BLOCKING' for f in got),
                          'an eml name without emlPG is still blocked', str(got)))
    got = lint.check_comments(lines_of(TRAILING), [])
    results.append(report(len(got) == 1 and got[0][0] == 'BLOCKING',
                          "the script's own checks apply inside a changed procedure "
                          '(a comment after code is blocked)', str(got)))
    with tempfile.TemporaryDirectory() as d:
        path = path_of(d, CHANGED)
        out = subprocess.run([sys.executable, LINT, path], capture_output=True,
                             text=True).stdout.split('\n')
    line = [l for l in out if l.startswith('Library procedures changed by this script')]
    results.append(report(len(line) == 1 and 'emlPGMedianRounded (from emlMedian in ' in line[0]
                          and 'Changed library procedures: no findings' in out
                          and 'Procedure names: no findings' in out,
                          'the report names the changed procedure once',
                          str(line)))
    return results


if __name__ == '__main__':
    results = run()
    print(f'{sum(results)} of {len(results)} pass')
    sys.exit(0 if all(results) else 1)
