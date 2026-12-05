#!/usr/bin/env python3
"""Tests for the Plan features check and the linter changes made with it (5
December 2026): Info window strings under
Non-ASCII text, creation commands and Remove under Command references, the
Plan features check, the Perturbation pitch track check and --procedures-for.

    python3 tools/test_lint_plan_features.py

Exit 0 when every case passes.
"""
import importlib.util
import io
import os
import subprocess
import sys
import tempfile
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
LINT = os.path.join(HERE, 'praatgen_lint.py')
spec = importlib.util.spec_from_file_location('lint', LINT)
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)
PKB = os.path.normpath(os.path.join(HERE, os.pardir, 'pkb'))

results = []


def write(text, suffix='.praat'):
    f = tempfile.NamedTemporaryFile('w', suffix=suffix, delete=False, encoding='utf-8')
    f.write(text.lstrip('\n'))
    f.close()
    return f.name


def case(name, ok, detail=''):
    results.append(ok)
    print(('ok  ' if ok else 'FAIL'), name, detail if not ok else '')


def lines_of(text):
    return lint.read_lines(write(text))


# ---- Non-ASCII text on Info window lines
def non_ascii(text):
    return [(lvl, n) for lvl, n, _m in lint.check_non_ascii(lines_of(text))]


case('Info line with a dash is silent when nothing writes info$ ()',
     non_ascii('appendInfoLine: "Duration — ", 3\n') == [])
case('library Info procedure line is silent',
     non_ascii('@emlPGInfoLine: "F0 μ", "3"\n') == [])
case('same string in an assignment is still a note',
     non_ascii('label$ = "Duration — "\n') == [('NOTE', 1)])
case('Info line is a note again when info$ () is written to a file',
     non_ascii('appendInfoLine: "Duration — ", 3\nwriteFile: path$, info$ ()\n')[0] == ('NOTE', 1)
     or ('NOTE', 1) in non_ascii('appendInfoLine: "Duration — ", 3\nwriteFile: path$, info$ ()\n'))
case('a file-writing line still blocks',
     ('BLOCKING', 1) in non_ascii('appendFileLine: path$, "café"\n'))

# ---- Command references
curated = lint.load_curated(PKB)
catalogue = lint.load_catalogue(PKB)
types = {t for v in curated.values() for (t, *_r) in v} | {t for v in catalogue.values() for (t, *_r) in v}


def commands(text):
    lines = lines_of(text)
    rows = lint.command_rows(lines, types, lint.sole_owners(curated, catalogue))
    return lint.check_commands(rows, curated, catalogue)


f, v = commands('list = Create Strings as file list: "list", folder$ + "/*.wav"\n')
case('Create Strings as file list is verified against the Strings file',
     f == [] and len(v) == 1 and 'COMMANDS_Strings.txt' in v[0] and 'creates Strings' in v[0], str((f, v)))
f, v = commands('snd = Create Sound from formula: "s", 1, 0, 1, 44100, "0"\nselectObject: snd\n'
                'list = Create Strings as file list: "list", folder$ + "/*.wav"\n')
case('the same holds while another object is selected',
     f == [] and any('creates Strings' in x for x in v), str((f, v)))
f, v = commands('snd = Create Sound from formula: "s", 1, 0, 1, 44100, "0"\nRemove\n')
case('Remove is cited from the universal file',
     f == [] and any('Remove' in x and 'COMMANDS_Universal.txt' in x for x in v), str(v))
f, v = commands('x = Create Nonsense object: 1, 2\n')
case('an unknown creation command still blocks', any(lvl == 'BLOCKING' for lvl, _n, _m in f), str(f))

# ---- Plan features
PLAN = '''
**UX FEATURES (Appendix F):**
- Config persistence: default-ON
- Graceful interrupt:  %s
- Dry-run mode:       %s
- Post-completion:    %s
'''
FULL = '''
# Dry-run preview (S6)
@emlPGCheckStopSentinel: sentinelPath$
@emlPGInfoSection: "Complete"
'''


def features(script, a, b, c):
    return lint.check_plan_features(write(script), write(PLAN % (a, b, c), '.md'))


case('all three on and present passes', features(FULL, 'default-ON', 'default-ON', 'implemented') == [])
case('dry run on and absent blocks',
     [m for _l, _n, m in features('@emlPGCheckStopSentinel: p$\n@emlPGInfoSection: "Complete"\n',
                                  'default-ON', 'opt-in', 'implemented')
      if 'dry-run' in m] != [])
case('stop file on and absent blocks',
     len(features('# Dry-run preview\n@emlPGInfoSection: "Complete"\n',
                  'default-ON', 'default-ON', 'implemented')) == 1)
case('summary on and absent blocks',
     len(features('# Dry-run preview\n@emlPGCheckStopSentinel: p$\n',
                  'default-ON', 'default-ON', 'implemented')) == 1)
case('not applicable asks for nothing',
     features('x = 1\n', 'not applicable', 'not applicable', 'not applicable') == [])
case('the unfilled template line asks for nothing',
     features('x = 1\n', '[default-ON / opt-in / not applicable]',
              '[default-ON / opt-in / not applicable]', '[implemented / not applicable]') == [])
case('no plan, no finding', lint.check_plan_features(write('x = 1\n'), None) == [])

# ---- Perturbation pitch track
JIT = '''
pitch = To Pitch (raw cross-correlation): 0.0, 75, 600, 15, "no", 0.03, 0.45, 0.01, 0.35, 0.14
pp = To PointProcess (cc)
jit = Get jitter (local): 0, 0, 0.0001, 0.02, 1.3
'''
case('jitter without a filtered autocorrelation track blocks at the jitter line',
     [(l, n) for l, n, _m in lint.check_perturbation_track(lines_of(JIT))] == [('BLOCKING', 3)])
case('shimmer without one blocks',
     len(lint.check_perturbation_track(lines_of('shim = Get shimmer (local): 0, 0, 0.0001, 0.02, 1.3, 1.6\n'))) == 1)
case('jitter with a filtered autocorrelation track passes',
     lint.check_perturbation_track(lines_of(
         'fac = To Pitch (filtered autocorrelation): 0.0, 50, 800, 15, "no", 0.03, 0.09, 0.5, 0.055, 0.35, 0.14\n' + JIT)) == [])
case('a script with neither measure passes',
     lint.check_perturbation_track(lines_of('x = Get mean: 0, 0, "Hertz"\n')) == [])

# ---- --procedures-for
body = write('''
@emlPGInfoSection: "Complete"
@emlPGInfoLine: "Files", "3"
@myOwnProcedure: 1
procedure myOwnProcedure: .x
endproc
''')
run = subprocess.run([sys.executable, LINT, '--procedures-for', body], capture_output=True, text=True)
out = run.stdout
case('--procedures-for prints the called library procedures',
     run.returncode == 0 and 'procedure emlPGInfoSection' in out and 'procedure emlPGInfoLine' in out, run.stderr[-300:])
case('--procedures-for prints no procedure the script does not call or need',
     'procedure emlPGInfoRow' not in out and 'myOwnProcedure' not in out)
single = subprocess.run([sys.executable, LINT, '--procedure', 'emlInfoSection', 'emlInfoLine'],
                        capture_output=True, text=True).stdout
case('--procedures-for gives the same text as --procedure with those names', out == single)
none = subprocess.run([sys.executable, LINT, '--procedures-for', write('x = 1\n')], capture_output=True, text=True)
case('a script that calls none says so', none.returncode == 0 and 'calls no EML library procedure' in none.stdout)

print(f'{sum(results)} of {len(results)} pass')
sys.exit(0 if all(results) else 1)
