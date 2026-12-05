#!/usr/bin/env python3
"""Tests for three linter checks: "select all" under Old syntax, dialog comment
length under Pause dialogs (APPENDIX_F S0-WRAP), and the Stop sentinel check
(APPENDIX_F S5E).

    python3 tools/test_lint_dialogs.py

Each case is a short Praat script and the script lines the check must block.
Exit 0 when every case passes.
"""
import glob
import importlib.util
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('lint', os.path.join(HERE, 'praatgen_lint.py'))
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)

LONG = 'x' * 61
FITS = 'x' * 60

OLD_SYNTAX = [
    ('select all passes', [], '''
select all
n = numberOfSelected ()
'''),
    ('select all with wide spacing passes', [], '''
select   all
'''),
    ('select with an object name blocks', [1], '''
select Sound take
'''),
    ('plus and minus still block', [1, 2], '''
plus Sound take
minus Sound take
'''),
    ('select all followed by more words blocks', [1], '''
select all sounds
'''),
]

PAUSE = [
    ('a 60-character comment passes', [], f'''
beginPause: "Settings"
    comment: "{FITS}"
clicked = endPause: "Quit", "Run", 2, 0
'''),
    ('a 61-character comment blocks', [2], f'''
beginPause: "Settings"
    comment: "{LONG}"
clicked = endPause: "Quit", "Run", 2, 0
'''),
    ('literals joined with + are added up', [2], '''
beginPause: "Settings"
    comment: "''' + 'x' * 40 + '''" + "''' + 'y' * 21 + '''"
clicked = endPause: "Quit", "Run", 2, 0
'''),
    ('a continued comment is one line', [2], '''
beginPause: "Settings"
    comment: "''' + 'x' * 40 + '''" +
        ... "''' + 'y' * 21 + '''"
clicked = endPause: "Quit", "Run", 2, 0
'''),
    ('a variable of unknown length adds nothing', [], '''
beginPause: "Settings"
    comment: "Found " + string$ (nFiles) + " files in " + folderName$
clicked = endPause: "Quit", "Run", 2, 0
'''),
    ('the version check with entries at the stated lengths passes', [], '''
vc_needs# = {6439, 6462}
vc_what$# = {"''' + 'w' * 44 + '''",
    ... "short"}
vc_note$# = {"''' + 'n' * 58 + '''", "short"}
beginPause: "Praat version"
    for vc_i to 2
        comment: "- " + vc_what$# [vc_i] +
            ... "  (needs " + string$ (vc_needs# [vc_i]) + ")"
        comment: "  " + vc_note$# [vc_i]
    endfor
vc_clicked = endPause: "Quit", "Run anyway", 2, 0
'''),
    ('a version-check entry one character over blocks', [6], '''
vc_needs# = {6439}
vc_what$# = {"''' + 'w' * 45 + '''"}
vc_note$# = {"''' + 'n' * 58 + '''"}
beginPause: "Praat version"
    for vc_i to 1
        comment: "- " + vc_what$# [vc_i] +
            ... "  (needs " + string$ (vc_needs# [vc_i]) + ")"
        comment: "  " + vc_note$# [vc_i]
    endfor
vc_clicked = endPause: "Quit", "Run anyway", 2, 0
'''),
    ('a version-check note one character over blocks', [8], '''
vc_needs# = {6439}
vc_what$# = {"''' + 'w' * 44 + '''"}
vc_note$# = {"''' + 'n' * 59 + '''"}
beginPause: "Praat version"
    for vc_i to 1
        comment: "- " + vc_what$# [vc_i] +
            ... "  (needs " + string$ (vc_needs# [vc_i]) + ")"
        comment: "  " + vc_note$# [vc_i]
    endfor
vc_clicked = endPause: "Quit", "Run anyway", 2, 0
'''),
]

SENTINEL = [
    ('reset after the loop passes', [], '''
for iFile to nFiles
    @emlPGCheckStopSentinel: sentinelPath$
    if emlPGCheckStopSentinel.shouldStop
        goto BATCH_END
    endif
endfor
label BATCH_END
@emlPGInitSentinel: sentinelPath$
'''),
    ('reset only inside the stop branch blocks', [2], '''
for iFile to nFiles
    @emlPGCheckStopSentinel: sentinelPath$
    if emlPGCheckStopSentinel.shouldStop
        @emlPGInitSentinel: sentinelPath$
        goto BATCH_END
    endif
endfor
label BATCH_END
'''),
    ('reset before the loop and in the stop branch blocks', [3], '''
@emlPGInitSentinel: sentinelPath$
for iFile to nFiles
    @emlPGCheckStopSentinel: sentinelPath$
    if emlPGCheckStopSentinel.shouldStop
        @emlPGInitSentinel: sentinelPath$
        goto BATCH_END
    endif
endfor
label BATCH_END
'''),
    ('the check in an inner loop wants the reset after the outer loop', [3], '''
for pass to 2
    for iFile to nFiles
        @emlPGCheckStopSentinel: sentinelPath$
    endfor
    @emlPGInitSentinel: sentinelPath$
endfor
'''),
    ('a plugin copy under another prefix is read the same way', [], '''
repeat
    @myLabCheckStopSentinel: sentinelPath$
until done
@myLabInitSentinel: sentinelPath$
'''),
    ('a script with no sentinel check passes', [], '''
for iFile to nFiles
    appendInfoLine: iFile
endfor
'''),
    ('the procedure definitions themselves are not a loop that checks', [], '''
procedure emlPGCheckStopSentinel: .sentinelPath$
    .shouldStop = 0
endproc
procedure emlPGInitSentinel: .sentinelPath$
    writeFileLine: .sentinelPath$, "RUN"
endproc
'''),
]


def run(check, source, **kw):
    with tempfile.NamedTemporaryFile('w', suffix='.praat', delete=False,
                                     encoding='utf-8') as f:
        f.write(source.lstrip('\n'))
        path = f.name
    try:
        return check(lint.read_lines(path), **kw)
    finally:
        os.unlink(path)


def main():
    failed = total = 0
    for group, check, cases in (('Old syntax', lint.check_old_syntax, OLD_SYNTAX),
                                ('Pause dialogs', lint.check_pause, PAUSE),
                                ('Stop sentinel', lint.check_sentinel, SENTINEL)):
        for title, want, source in cases:
            findings = run(check, source)
            got = sorted(n for level, n, _msg in findings if level == 'BLOCKING')
            ok = got == sorted(want)
            failed += not ok
            total += 1
            print(f'{"ok  " if ok else "FAIL"} {group}: {title}: blocked lines {got}'
                  + ('' if ok else f', want {sorted(want)}'))
    # A comment inside a verified library copy is left out.
    findings = run(lint.check_pause, f'comment: "{LONG}"\n', skip=[(1, 1)])
    ok = not findings
    failed += not ok
    total += 1
    print(f'{"ok  " if ok else "FAIL"} Pause dialogs: a line inside a library copy is left out')
    # "select all" is the only old-syntax finding anywhere in the EML library.
    library = sorted(glob.glob(os.path.join(HERE, os.pardir, 'pkb', 'eml-*.txt')))
    keyword_hits = [(os.path.basename(p), n) for p in library
                    for _level, n, msg in lint.check_old_syntax(lint.read_lines(p))
                    if ' keyword -- ' in msg]
    ok = bool(library) and not keyword_hits
    failed += not ok
    total += 1
    print(f'{"ok  " if ok else "FAIL"} {len(library)} EML library files: old keywords {keyword_hits}')
    # The library's own batch script resets the sentinel after its loop.
    batch = os.path.join(HERE, os.pardir, 'pkb', 'eml-batch-process.txt')
    hits = lint.check_sentinel(lint.read_lines(batch))
    ok = not hits
    failed += not ok
    total += 1
    print(f'{"ok  " if ok else "FAIL"} eml-batch-process.txt: Stop sentinel findings {hits}')
    print(f'{total - failed} of {total} pass')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
