#!/usr/bin/env python3
"""Tests for the linter's --codeblock option (RULES_MODES.md STEP 2F): no plan
is needed, only the checks that apply to code-block mode run, File writes
blocks every line that writes a file, and Code-block scope blocks what needs
a full script.

    python3 tools/test_lint_codeblock.py

Each case is a short piece of Praat code, the BLOCKING count the lint must
report, and text its output must hold. Exit 0 when every case passes.
"""
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
LINT = os.path.join(HERE, 'praatgen_lint.py')

CASES = [
    ('correct calls pass with no plan', 0, ['VERIFIED line 6', 'File writes: no findings',
                                            'Code-block scope: no findings'], '''
# Framework: EML PraatGen by Ian Howell
#            https://github.com/embodied-music-lab/PraatGen
# Code generation: Claude (Anthropic)
# Written with CODEBLOCK mode (currently experimental). Please send feedback to office@embodiedmusiclab.com.
sound = selected ("Sound")
pitch = To Pitch (filtered autocorrelation): 0.0, 50, 800, 15, "no", 0.03, 0.09, 0.5, 0.055, 0.35, 0.14
'''),
    ('a wrong argument count blocks, with the command file line', 1, ['ARITY MISMATCH', 'COMMANDS_Sound.txt:186'], '''
sound = selected ("Sound")
pitch = To Pitch (filtered autocorrelation): 0.0, 50, 800
'''),
    ('writing a file blocks', 1, ['File writes: 1 BLOCKING', 'needs a script'], '''
writeFileLine: "out.csv", "a,b"
'''),
    ('a Save as command blocks', 1, ['File writes: 1 BLOCKING', 'VERIFIED line 2'], '''
sound = selected ("Sound")
Save as WAV file: "out.wav"
'''),
    ('reading a file blocks', 1, ['Code-block scope: 1 BLOCKING', 'reads a file or folder'], '''
sound = Read from file: "take.wav"
'''),
    ('an infile field blocks', 1, ['Code-block scope: 1 BLOCKING', 'reads a file or folder'], '''
form: "Input"
    infile: "Sound file", "take.wav"
endform
'''),
    ('removing an object blocks', 1, ['Code-block scope: 1 BLOCKING', 'removes an object', 'offer the full workflow'], '''
sound = selected ("Sound")
intensity = To Intensity: 100, 0, "yes"
removeObject: intensity
'''),
    ('a procedure blocks where it is defined and where it is called', 2, ['Code-block scope: 2 BLOCKING',
                                                                         'defines a procedure', 'calls a procedure'], '''
@half: 4
procedure half: .x
    .result = .x / 2
endproc
'''),
    ('a loop over the selection blocks as batch processing', 2, ['Code-block scope: 2 BLOCKING', 'batch processing'], '''
nSounds = numberOfSelected ("Sound")
for iSound to nSounds
    sound = selected ("Sound", iSound)
endfor
'''),
    ('a Sound and its TextGrid, measured per labeled interval, pass', 0, ['Code-block scope: no findings'], '''
sound = selected ("Sound")
textGrid = selected ("TextGrid")
selectObject: sound
intensity = To Intensity: 100, 0, "yes"
selectObject: textGrid
nIntervals = Get number of intervals: 1
for iInterval to nIntervals
    selectObject: textGrid
    startTime = Get start time of interval: 1, iInterval
    endTime = Get end time of interval: 1, iInterval
    selectObject: intensity
    meanDb = Get mean: startTime, endTime, "energy"
endfor
'''),
    ('two Sounds selected by position pass', 0, ['Code-block scope: no findings'], '''
first = selected ("Sound", 1)
second = selected ("Sound", 2)
selectObject: first
firstDuration = Get total duration
selectObject: second
secondDuration = Get total duration
'''),
    ('extracting each labeled interval passes', 0, ['Code-block scope: no findings'], '''
sound = selected ("Sound")
textGrid = selected ("TextGrid")
nIntervals = Get number of intervals: 1
for iInterval to nIntervals
    selectObject: textGrid
    startTime = Get start time of interval: 1, iInterval
    endTime = Get end time of interval: 1, iInterval
    selectObject: sound
    part = Extract part: startTime, endTime, "rectangular", 1, "no"
endfor
'''),
    ('a TextGrid boundary edit blocks', 1, ['Code-block scope: 1 BLOCKING', 'TextGrid boundary'], '''
textGrid = selected ("TextGrid")
Insert boundary: 1, 0.5
'''),
    ('drawing blocks', 1, ['Code-block scope: 1 BLOCKING', 'draws'], '''
sound = selected ("Sound")
Draw: 0, 0, 0, 0, "yes", "Curve"
'''),
    ('a form with readable labels passes', 0, ['Field labels: no findings'], '''
form: "Pitch range"
    positive: "Pitch floor (Hz)", "75"
    positive: "Pitch ceiling (Hz)", "600"
endform
writeInfoLine: pitch_floor, " ", pitch_ceiling
'''),
    ('Spectrum band energy queries are verified', 0, ['VERIFIED line 3: Get band energy: 0, 500',
                                                      'VERIFIED line 4: Get band energy difference'], '''
sound = selected ("Sound")
spectrum = To Spectrum: "yes"
low = Get band energy: 0, 500
difference = Get band energy difference: 0, 500, 500, 4000
'''),
    ('fading a part in and out is verified', 0, ['VERIFIED line 5: Fade in', 'VERIFIED line 6: Fade out'], '''
sound = selected ("Sound")
part = Extract part: 1.0, 1.2, "rectangular", 1, "yes"
startTime = Get start time
endTime = Get end time
Fade in: 0, startTime, 0.005, "no"
Fade out: 0, endTime, -0.005, "no"
'''),
    ('a label that gives no readable variable blocks', 1, ['Field labels: 1 BLOCKING'], '''
form: "Range"
    positive: "Floor/ceiling (Hz)", "75"
endform
'''),
]
SKIPPED = ('Plan coverage', 'Task coverage', 'Checkpoint files', 'Library copies', 'Stop sentinel',
           'Overwrite guard', 'CSV text fields', 'Pitch tracks:', 'Progress windows', 'Read tokens',
           'Hardcoded paths', 'Comments:')

failed = 0
with tempfile.TemporaryDirectory() as tmp:
    for name, blocking, wanted, code in CASES:
        path = os.path.join(tmp, 'code.praat')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(code.lstrip('\n'))
        run = subprocess.run([sys.executable, LINT, '--codeblock', path], capture_output=True, text=True)
        out = run.stdout
        m = re.search(r': (\d+) BLOCKING,', out)
        got = int(m.group(1)) if m else None
        missing = [w for w in wanted if w not in out]
        skipped_ran = [s for s in SKIPPED if s in out]
        status = (run.returncode == (1 if blocking else 0)) and got == blocking and not missing and not skipped_ran
        print(f'{"PASS" if status else "FAIL"}  {name}')
        if not status:
            failed += 1
            print(f'      exit {run.returncode}, BLOCKING {got}, missing {missing}, ran {skipped_ran}\n{out}')

    run = subprocess.run([sys.executable, LINT, '--codeblock'], capture_output=True, text=True)
    ok = run.returncode == 2
    print(f'{"PASS" if ok else "FAIL"}  --codeblock with no file prints the usage')
    failed += not ok

print(f'{len(CASES) + 1 - failed} of {len(CASES) + 1} passed')
sys.exit(1 if failed else 0)
