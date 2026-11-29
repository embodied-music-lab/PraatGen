#!/usr/bin/env python3
"""Tests for where the linter reads the EML library from (run after tools/build_lint.py).

The built linter (pkb/TOOL_PRAATGEN_LINT.zip) is placed the way the plugin ships it,
TOOL_PRAATGEN_LINT.py with a pkb/ folder beside it. Checks:
  1. With the library files beside it, a copied procedure verifies and the report names the files.
  2. With that procedure deleted from the files, the same copy is BLOCKING, and --procedure
     reports it as not in the library.
  3. With no library files beside it, the linter falls back to its built-in snapshot and says so.
"""
import os, shutil, subprocess, sys, tempfile, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKB = os.path.join(ROOT, 'pkb')
PROC, FILE = 'emlCheckChannels', 'eml-graph-procedures.txt'
fails = []


def check(ok, what):
    print(('ok   ' if ok else 'FAIL ') + what)
    if not ok:
        fails.append(what)


def run(lint, *args):
    r = subprocess.run([sys.executable, lint, *args], capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


with tempfile.TemporaryDirectory() as tmp:
    skill = os.path.join(tmp, 'praatgen')
    os.makedirs(skill)
    lint = os.path.join(skill, 'TOOL_PRAATGEN_LINT.py')
    with zipfile.ZipFile(os.path.join(PKB, 'TOOL_PRAATGEN_LINT.zip')) as z:
        open(lint, 'wb').write(z.read('TOOL_PRAATGEN_LINT.txt'))
    shutil.copytree(PKB, os.path.join(skill, 'pkb'))

    code, body, err = run(lint, '--procedure', PROC)
    check('procedure emlPGCheckChannels' in body and 'library files' in err, '--procedure reads the files beside it')
    script = os.path.join(tmp, 't.praat')
    open(script, 'w', encoding='utf-8').write(
        'writeInfoLine: "x"\n@emlPGCheckChannels: 1\n\n' + body)

    code, out, _ = run(lint, script)
    lib = [l for l in out.splitlines() if l.startswith('Library copies')]
    check(any('no findings' in l or '0 BLOCKING' in l for l in lib), '1. verbatim copy passes against the files')
    check('verified against the EML library files in' in out, '1. report names the library files')

    path = os.path.join(skill, 'pkb', FILE)
    text = open(path, encoding='utf-8').read()
    start = text.index(f'procedure {PROC}')
    end = text.index('endproc', start) + len('endproc')
    open(path, 'w', encoding='utf-8').write(text[:start] + text[end:])
    code, out, _ = run(lint, script)
    check('BLOCKING' in '\n'.join(l for l in out.splitlines() if 'emlPGCheckChannels' in l or l.startswith('Library copies')),
          '2. copy of a procedure deleted from the files is BLOCKING')
    code, body, _ = run(lint, '--procedure', PROC)
    check(f'NOT IN THE EML LIBRARY: {PROC}' in body, '2. --procedure reports the deleted procedure as missing')

    shutil.rmtree(os.path.join(skill, 'pkb'))
    code, out, _ = run(lint, script)
    check('verified against the EML library snapshot built into this linter' in out, '3. without files, falls back to the snapshot and says so')

print(f'{6 - len(fails)} of 6 pass')
sys.exit(1 if fails else 0)
