#!/usr/bin/env python3
"""Tests for the linter's handling of PraatGen's three procedure prefixes.

    python3 tools/test_lint_changed_procedures.py

emlPG plus a library name is an unchanged copy and is compared with the library;
emlAltPG plus a library name is a changed copy, listed and not compared; emlNewPG
starts a procedure written for the script, never compared. Each case is a short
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
@emlAltPGMedian: data#
writeInfoLine: emlAltPGMedian.result

procedure emlAltPGMedian: .data#
    .sorted# = sort# (.data#)
    .result = round (.sorted# [2])
endproc
'''
NO_ORIGINAL = CHANGED.replace('emlAltPGMedian', 'emlAltPGNoSuchProcedure')
NEW = CHANGED.replace('emlAltPGMedian', 'emlNewPGRoundedMiddle')
PG_UNKNOWN = CHANGED.replace('emlAltPGMedian', 'emlPGNoSuchProcedure')
WRONG_PREFIX = CHANGED.replace('emlAltPGMedian', 'emlAltMedian')
BARE = CHANGED.replace('emlAltPGMedian', 'emlMedian')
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
    got = lint.check_prefix(lines_of(CHANGED), (), PROCS)
    results.append(report(got == [], 'an emlAltPG procedure, its call and its variable read '
                          'pass the prefix check', str(got)))
    findings, changed = changed_of(CHANGED)
    results.append(report(findings == [] and len(changed) == 1
                          and changed[0].startswith('emlAltPGMedian (from emlMedian in '),
                          'it is listed as changed, with its library original',
                          f'{findings} {changed}'))
    findings, verified = copies_of(CHANGED)
    results.append(report(findings == [] and verified == [],
                          'it is not compared with the library', f'{findings} {verified}'))
    findings, changed = changed_of(NO_ORIGINAL)
    results.append(report(len(findings) == 1 and findings[0][0] == 'BLOCKING' and changed == []
                          and 'the EML library has no emlNoSuchProcedure' in findings[0][2],
                          'an emlAltPG name with no library original is blocked',
                          f'{findings} {changed}'))
    findings, verified = copies_of(NEW)
    results.append(report(findings == [] and verified == [] and changed_of(NEW) == ([], [])
                          and lint.check_prefix(lines_of(NEW), (), PROCS) == [],
                          'an emlNewPG procedure is the script\'s own: nothing compared, '
                          'nothing blocks', f'{findings} {verified}'))
    findings, verified = copies_of(PG_UNKNOWN)
    results.append(report(len(findings) == 1 and findings[0][0] == 'BLOCKING'
                          and 'emlNewPG' in findings[0][2],
                          'an emlPG name the library lacks is blocked, naming emlNewPG',
                          str(findings)))
    got = lint.check_prefix(lines_of(WRONG_PREFIX), (), PROCS)
    results.append(report(len(got) == 3 and all(f[0] == 'BLOCKING' for f in got),
                          'an eml name under none of the prefixes is blocked at its call, '
                          'definition and read', str(got)))
    got = lint.check_prefix(lines_of(BARE), (), PROCS)
    results.append(report(len(got) == 3 and all(f[0] == 'BLOCKING' for f in got),
                          'a library name used bare is blocked', str(got)))
    got = lint.check_procedure_names(lines_of(NEW), PROCS) + lint.check_procedure_names(
        lines_of(CHANGED), PROCS)
    results.append(report(got == [], 'the three prefixes raise no Procedure names note', str(got)))
    got = lint.check_comments(lines_of(TRAILING), [])
    results.append(report(len(got) == 1 and got[0][0] == 'BLOCKING',
                          "the script's own checks apply inside a changed procedure "
                          '(a comment after code is blocked)', str(got)))
    with tempfile.TemporaryDirectory() as d:
        path = path_of(d, CHANGED)
        out = subprocess.run([sys.executable, LINT, path], capture_output=True,
                             text=True).stdout.split('\n')
    line = [l for l in out if l.startswith('Library procedures changed by this script')]
    results.append(report(len(line) == 1 and 'emlAltPGMedian (from emlMedian in ' in line[0]
                          and 'Changed library procedures: no findings' in out
                          and 'Procedure names: no findings' in out,
                          'the report names the changed procedure once', str(line)))
    return results


if __name__ == '__main__':
    results = run()
    print(f'{sum(results)} of {len(results)} pass')
    sys.exit(0 if all(results) else 1)
