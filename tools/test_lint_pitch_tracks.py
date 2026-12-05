#!/usr/bin/env python3
"""Tests for the linter's Pitch tracks check (Rule 22B, "Pitch track declaration").

    python3 tools/test_lint_pitch_tracks.py

Each case is a short Praat script, with the findings the check must give as
(level, line) pairs, or none. A case may carry the text of a command plan.
Exit 0 when every case passes.
"""
import importlib.util
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('lint', os.path.join(HERE, 'praatgen_lint.py'))
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)

FAC = '# Pitch track facPitchId: filtered autocorrelation; purpose: vocal-fold vibration frequency; recommended'
RCC = '# Pitch track rccPitchId: raw cross-correlation; purpose: voice analysis; recommended'
RCC_F0 = "# Pitch track rccPitchId: raw cross-correlation; purpose: vocal-fold vibration frequency; user's choice"
FAC_VA = "# Pitch track facPitchId: filtered autocorrelation; purpose: voice analysis; user's choice"
MAKE_FAC = 'facPitchId = noprogress To Pitch (filtered autocorrelation): 0.0, 50, 800, 15, "no", 0.03, 0.09, 0.5, 0.055, 0.35, 0.14'
MAKE_RCC = 'rccPitchId = noprogress To Pitch (raw cross-correlation): 0.0, 75, 600, 15, "no", 0.03, 0.45, 0.01, 0.35, 0.14'

CASES = [
    # --- the script agrees with its lines
    ('two tracks, each used for its declared purpose', [], f'''
# Version: 1.0
{FAC}
{RCC}
selectObject: soundId
{MAKE_FAC}
meanF0 = Get mean: 0, 0, "Hertz"
selectObject: soundId
{MAKE_RCC}
selectObject: soundId, rccPitchId
ppId = noprogress To PointProcess (cc)
appendFileLine: out$, meanF0
'''),
    ('no Pitch object and no line', [], '''
# Version: 1.0
selectObject: soundId
dur = Get total duration
'''),
    ('the limits of a voice analysis track go to a guard procedure', [], f'''
{RCC}
selectObject: soundId
{MAKE_RCC}
rccMinF0 = Get minimum: 0, 0, "Hertz", "parabolic"
@emlPGWarnNearFloor: rccMinF0, 75, 0.07, "jitter and shimmer", "lowest expected F0"
'''),
    ('raw cross-correlation values reported because the user chose that', [], f'''
{RCC}
{RCC_F0}
selectObject: soundId
{MAKE_RCC}
meanF0 = Get mean: 0, 0, "Hertz"
appendInfoLine: "Mean F0: ", fixed$ (meanF0, 1)
'''),
    ('filtered autocorrelation for perturbation because the user chose that', [], f'''
{FAC}
{FAC_VA}
selectObject: soundId
{MAKE_FAC}
selectObject: soundId, facPitchId
ppId = noprogress To PointProcess (cc)
'''),
    ('a variable local to a procedure, declared with the procedure name', [], '''
# Pitch track emlPGVibratoPitchSetup.pitchId: filtered autocorrelation; purpose: vocal-fold vibration frequency; recommended
@emlPGVibratoPitchSetup: soundId
procedure emlPGVibratoPitchSetup: .soundId
    selectObject: .soundId
    .pitchId = noprogress To Pitch (filtered autocorrelation): 0.0, 50, 800, 15, "no", 0.03, 0.09, 0.5, 0.055, 0.35, 0.14
    .mean = Get mean: 0, 0, "Hertz"
endproc
'''),
    ('a Pitch object stored with selected ()', [], '''
# Pitch track pitchId: filtered autocorrelation; purpose: vocal-fold vibration frequency; recommended
selectObject: soundId
noprogress To Pitch (filtered autocorrelation): 0.0, 50, 800, 15, "no", 0.03, 0.09, 0.5, 0.055, 0.35, 0.14
pitchId = selected ("Pitch")
'''),
    ('a purpose the appendix does not name, as the user chose', [], '''
# Pitch track vuvPitchId: raw autocorrelation; purpose: voiced and unvoiced stretches; user's choice
selectObject: soundId
vuvPitchId = noprogress To Pitch (raw autocorrelation): 0.0, 75, 600, 15, "no", 0.03, 0.45, 0.01, 0.35, 0.14
ppId = noprogress To PointProcess
'''),
    ('a method outside the four, as the user chose', [], '''
# Pitch track shsId: shs; purpose: vocal-fold vibration frequency; user's choice
selectObject: soundId
shsId = To Pitch (shs): 0.01, 50, 15, 1250, 15, 0.84, 600, 48
'''),
    ('a smoothed copy belongs to its source track', [], f'''
{FAC}
selectObject: soundId
{MAKE_FAC}
smoothId = Smooth: 10
meanF0 = Get mean: 0, 0, "Hertz"
appendFileLine: out$, meanF0
'''),
    ('each line is in the command plan', [], f'''
{FAC}
selectObject: soundId
{MAKE_FAC}
''', f'## Command plan\n\n    {FAC}\n'),
    # --- the script and its lines disagree: blocking
    ('a Pitch object with no line', [('BLOCKING', 3)], f'''
# Version: 1.0
selectObject: soundId
{MAKE_FAC}
'''),
    ('the line names another method than the command', [('BLOCKING', 1)], f'''
# Pitch track facPitchId: raw autocorrelation; purpose: pure periodicity; recommended
selectObject: soundId
{MAKE_FAC}
'''),
    ('a line for a variable no To Pitch command assigns', [('BLOCKING', 2)], f'''
{FAC}
{RCC}
selectObject: soundId
{MAKE_FAC}
'''),
    ('recommended on a pairing the appendix does not recommend', [('BLOCKING', 1)], f'''
# Pitch track rccPitchId: raw cross-correlation; purpose: vocal-fold vibration frequency; recommended
selectObject: soundId
{MAKE_RCC}
'''),
    ('a line that is not in the format', [('BLOCKING', 1), ('BLOCKING', 3)], f'''
# Pitch track facPitchId - filtered autocorrelation, recommended
selectObject: soundId
{MAKE_FAC}
'''),
    ('a local variable declared without its procedure name', [('BLOCKING', 1), ('BLOCKING', 4)], '''
# Pitch track pitchId: filtered autocorrelation; purpose: vocal-fold vibration frequency; recommended
procedure emlPGVibratoPitchSetup: .soundId
    selectObject: .soundId
    .pitchId = noprogress To Pitch (filtered autocorrelation): 0.0, 50, 800, 15, "no", 0.03, 0.09, 0.5, 0.055, 0.35, 0.14
endproc
'''),
    ('a Pitch object no variable holds', [('BLOCKING', 2)], '''
selectObject: soundId
noprogress To Pitch (filtered autocorrelation): 0.0, 50, 800, 15, "no", 0.03, 0.09, 0.5, 0.055, 0.35, 0.14
meanF0 = Get mean: 0, 0, "Hertz"
selectObject: soundId
'''),
    ('a line that is not in the command plan', [('BLOCKING', 1)], f'''
{RCC_F0}
selectObject: soundId
{MAKE_RCC}
''', f'## Command plan\n\n    {RCC}\n'),
    # --- the code uses a track for a purpose no line gives it: a note
    ('a voice analysis track whose mean is written to a file', [('NOTE', 5)], f'''
{RCC}
selectObject: soundId
{MAKE_RCC}
meanF0 = Get mean: 0, 0, "Hertz"
appendFileLine: out$, fixed$ (meanF0, 2)
'''),
    ('a voice analysis track whose maximum is put in a Table', [('NOTE', 6)], f'''
{RCC}
selectObject: soundId
{MAKE_RCC}
maxF0 = Get maximum: 0, 0, "Hertz", "parabolic"
selectObject: tableId
Set numeric value: 1, "max_F0_Hz", maxF0
'''),
    ('a smoothed copy of a voice analysis track, its mean printed', [('NOTE', 6)], f'''
{RCC}
selectObject: soundId
{MAKE_RCC}
smoothId = Smooth: 10
meanF0 = Get mean: 0, 0, "Hertz"
appendInfoLine: meanF0
'''),
    ('a vocal-fold vibration frequency track that supplies a PointProcess', [('NOTE', 5)], f'''
{FAC}
selectObject: soundId
{MAKE_FAC}
selectObject: soundId, facPitchId
ppId = noprogress To PointProcess (cc)
'''),
    # --- where the lines sit
    ('a line inside the header blocks', [('BLOCKING', 3)], f'''
# Purpose: one track
# Version: 1.0
{FAC}
#
# ATTRIBUTION
# Framework: EML PraatGen by Ian Howell
#
# RESEARCH USE DISCLOSURE
# The script author assumes responsibility.
selectObject: soundId
{MAKE_FAC}
meanF0 = Get mean: 0, 0, "Hertz"
appendFileLine: out$, meanF0
'''),
    ('a PITCH TRACKS section after the header passes', [], f'''
# ============================================================================
# One track
# ============================================================================
# Purpose: one track
# Version: 1.0
#
# ATTRIBUTION
# Framework: EML PraatGen by Ian Howell
#
# RESEARCH USE DISCLOSURE
# The script author assumes responsibility.
# ============================================================================

# ============================================================================
# PITCH TRACKS
# ============================================================================
{FAC}

selectObject: soundId
{MAKE_FAC}
meanF0 = Get mean: 0, 0, "Hertz"
appendFileLine: out$, meanF0
'''),
]


def run(case):
    name, want, text = case[:3]
    plan = case[3] if len(case) > 3 else None
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, 'case.praat')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text.lstrip('\n'))
        plan_path = None
        if plan is not None:
            plan_path = os.path.join(d, 'plan.md')
            with open(plan_path, 'w', encoding='utf-8') as f:
                f.write(plan)
        got = lint.check_pitch_tracks(path, lint.read_lines(path), plan_path)
    pairs = sorted((level, n) for level, n, _msg in got)
    ok = pairs == sorted(want)
    print(('pass  ' if ok else 'FAIL  ') + name)
    if not ok:
        print(f'      wanted {sorted(want)}')
        for level, n, msg in got:
            print(f'      got {level} line {n}: {msg}')
    return ok


if __name__ == '__main__':
    results = [run(c) for c in CASES]
    print(f'{sum(results)} of {len(results)} cases pass')
    sys.exit(0 if all(results) else 1)
