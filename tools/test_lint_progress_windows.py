#!/usr/bin/env python3
"""Tests for the linter's Progress windows check (the noprogress house rule).

    python3 tools/test_lint_progress_windows.py

Each case is a short Praat script, with the findings the check must give as
(level, line) pairs, or none. In the repository, one more test compares the
linter's two command lists with the lists in src/RULES_CODE.md. Exit 0 when
everything passes.
"""
import importlib.util
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('lint', os.path.join(HERE, 'praatgen_lint.py'))
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)

CASES = [
    ('every listed command carries the prefix', [], '''
selectObject: soundId
pitchId = noprogress To Pitch (filtered autocorrelation): 0.0, 50, 800, 15, "no", 0.03, 0.09, 0.5, 0.055, 0.35, 0.14
selectObject: soundId
harmId = noprogress To Harmonicity (cc): 0.01, 75, 0.1, 1.0
selectObject: soundId
formantId = noprogress To Formant (burg): 0.005, 5, 5500, 0.025, 50
selectObject: soundId
intId = To Intensity: 100, 0.0, "yes"
'''),
    ('nocheck and noprogress together, either order', [], '''
selectObject: soundId
a = nocheck noprogress To Pitch (raw cross-correlation): 0.0, 75, 600, 15, "no", 0.03, 0.45, 0.01, 0.35, 0.14
selectObject: soundId
b = noprogress nocheck To Pitch (raw cross-correlation): 0.0, 75, 600, 15, "no", 0.03, 0.45, 0.01, 0.35, 0.14
'''),
    ('a command the rule lists in neither list', [], '''
selectObject: soundId
tgId = noprogress To TextGrid: "a", ""
selectObject: soundId
mfId = To MelSpectrogram: 0.015, 0.005, 100, 100, 0
'''),
    ('the prefix on a continuation line', [], '''
selectObject: soundId
pitchId =
... noprogress To Pitch (filtered autocorrelation): 0.0, 50, 800, 15, "no", 0.03, 0.09, 0.5, 0.055, 0.35, 0.14
'''),
    ('a listed command with no prefix', [('NOTE', 2), ('NOTE', 4), ('NOTE', 6)], '''
selectObject: soundId
pitchId = To Pitch (filtered autocorrelation): 0.0, 50, 800, 15, "no", 0.03, 0.09, 0.5, 0.055, 0.35, 0.14
selectObject: soundId
To Harmonicity (cc): 0.01, 75, 0.1, 1.0
selectObject: soundId, pitchId
ppId = To PointProcess (cc)
'''),
    ('a Change gender and a Lengthen with no prefix', [('NOTE', 2), ('NOTE', 4)], '''
selectObject: soundId
a = Change gender: 75, 600, 1.2, 0, 1, 1
selectObject: soundId
b = Lengthen (overlap-add): 75, 600, 1.5
'''),
    ('the prefix on commands that open no window', [('NOTE', 2), ('NOTE', 4), ('NOTE', 6)], '''
selectObject: soundId
intId = noprogress To Intensity: 100, 0.0, "yes"
selectObject: soundId
cepId = noprogress To PowerCepstrogram: 60, 0.002, 5000, 50
selectObject: soundId
shsId = noprogress To Pitch (shs): 0.01, 50, 15, 1250, 15, 0.84, 600, 48
'''),
    ('the prefix in front of an assignment', [('BLOCKING', 2)], '''
selectObject: soundId
noprogress pitchId = To Pitch (filtered autocorrelation): 0.0, 50, 800, 15, "no", 0.03, 0.09, 0.5, 0.055, 0.35, 0.14
'''),
    ('To Formant on an LPC object is not the tested command', [], '''
selectObject: soundId
lpcId = To LPC (burg): 16, 0.025, 0.005, 50
formantId = To Formant
'''),
]


def run(case):
    name, want, text = case
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, 'case.praat')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text.lstrip('\n'))
        lines = lint.read_lines(path)
        rows = lint.command_rows(lines, {'Sound', 'Pitch', 'LPC', 'Formant', 'Intensity',
                                         'Harmonicity', 'PointProcess', 'TextGrid'})
        got = lint.check_progress_windows(lines, rows)
    pairs = sorted((level, n) for level, n, _msg in got)
    ok = pairs == sorted(want)
    print(('pass  ' if ok else 'FAIL  ') + name)
    if not ok:
        print(f'      wanted {sorted(want)}')
        for level, n, msg in got:
            print(f'      got {level} line {n}: {msg}')
    return ok


def rule_lists():
    """The two lists as src/RULES_CODE.md states them, or None outside the repository."""
    path = os.path.join(HERE, os.pardir, 'src', 'RULES_CODE.md')
    if not os.path.isfile(path):
        return None
    with open(path, encoding='utf-8') as f:
        text = f.read()
    start = text.index('`noprogress` must precede every command that opens a progress window')
    middle = text.index('These opened none and take no prefix', start)
    end = text.index('A name without parentheses stands for all', middle)
    names = lambda part: {n for n in re.findall(r'`([^`]+)`', part) if n != 'noprogress'}
    return names(text[start:middle]), names(text[middle:end])


def lists_match_rule():
    found = rule_lists()
    if found is None:
        print('skip  the lists against src/RULES_CODE.md (no src folder here)')
        return True
    opens, none = found
    ok = opens == set(lint.PROGRESS_WINDOW) and none == set(lint.NO_PROGRESS_WINDOW)
    print(('pass  ' if ok else 'FAIL  ') + 'the linter\'s two lists equal the lists in src/RULES_CODE.md')
    if not ok:
        print('      opens, rule only:', sorted(opens - set(lint.PROGRESS_WINDOW)),
              'linter only:', sorted(set(lint.PROGRESS_WINDOW) - opens))
        print('      opens none, rule only:', sorted(none - set(lint.NO_PROGRESS_WINDOW)),
              'linter only:', sorted(set(lint.NO_PROGRESS_WINDOW) - none))
    return ok


if __name__ == '__main__':
    results = [run(c) for c in CASES] + [lists_match_rule()]
    print(f'{sum(results)} of {len(results)} pass')
    sys.exit(0 if all(results) else 1)
