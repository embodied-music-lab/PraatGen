#!/usr/bin/env python3
"""Tests for the linter's audit check (TOOL_PRAATGEN_LINT.py --audit).

    python3 tools/test_lint_audit_items.py

The check reads the two SELF-AUDIT templates from RULES_AUDIT.md and reports the items an
audit file lacks. Cases: an audit with every compressed item passes; one with an item
removed names that item; items written with the verbose names pass against the verbose
template; lines without a check mark still count; a renamed item is reported missing.
The check also reports the parts of the file beyond its items: the folder listing before
the first item, the lint output, with --review-start the listing made then, and with
--second-check-start the change list and the listing made then.
Exit 0 when every case passes.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('lint', os.path.join(HERE, 'praatgen_lint.py'))
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)

with open(os.path.join(HERE, os.pardir, 'src', 'RULES_AUDIT.md'), encoding='utf-8') as f:
    RULES = f.read()
T = lint.audit_templates(RULES)
results = []


def check(what, ok, detail=''):
    print(('pass  ' if ok else 'FAIL  ') + what)
    if not ok and detail:
        print('      ' + str(detail))
    results.append(ok)


def audit(key, mark='\u2713 ', drop=(), rename=None):
    lines = ['# SELF-AUDIT', '']
    for name, label in T[key]:
        if name in drop:
            continue
        text = rename[name] if rename and name in rename else label
        lines.append(f'- {mark}**{text}** \u2014 compliant')
    return '\n'.join(lines)


check('both templates are found, each with at least 30 items, and both carry the dialog-field item',
      set(T) == {'compressed', 'verbose'} and all(len(v) >= 30 for v in T.values())
      and all(any(n == "source of each dialog field's starting value" for n, _l in v) for v in T.values()),
      {k: len(v) for k, v in T.items()})
key, missing, total = lint.check_audit_items(audit('compressed'), T)
check('an audit with every compressed item passes against the compressed template',
      key == 'compressed' and missing == [] and total == len(T['compressed']), (key, missing))
key, missing, total = lint.check_audit_items(audit('compressed', drop=("source of each dialog field's starting value",)), T)
check('an audit without the dialog-field item names that item',
      key == 'compressed' and len(missing) == 1 and missing[0].startswith("Source of each dialog field's starting value"),
      (key, missing))
key, missing, total = lint.check_audit_items(audit('verbose'), T)
check('an audit written with the verbose names passes against the verbose template',
      key == 'verbose' and missing == [], (key, missing))
key, missing, total = lint.check_audit_items(audit('compressed', mark=''), T)
check('item lines without a check mark still count', missing == [], missing)
key, missing, total = lint.check_audit_items(
    audit('compressed', rename={"source of each dialog field's starting value": 'S0C Standard'}), T)
check('an item replaced by a line under another name is reported missing', len(missing) == 1, missing)
key, missing, total = lint.check_audit_items(audit('compressed', drop=('tutorial', 'elegance')), T)
check('two missing items are both reported', len(missing) == 2, missing)

LISTING = ('    -rw-r--r-- 1 root root 20512 2026-12-03 20:16:45 take_plan_sent.md\n'
           '    -rw-r--r-- 1 root root 68832 2026-12-03 20:31:14 take.praat\n')
LINT = ('    PraatGen lint: take.praat: 0 BLOCKING, 0 NOTE, 16 command calls (16 verified)\n'
        '    Command references: no findings\n'
        '    Tally: 0 BLOCKING; 0 NOTE\n')
AT_REVIEW = ('## Listing at review start\n\n'
             '    -rw-r--r-- 1 root root 68832 2026-12-03 20:31:14 take.praat\n'
             '    -rw-r--r-- 1 root root 41200 2026-12-03 20:40:02 take_audit_v1.0.md\n')
ITEMS = audit('compressed').split('\n', 2)[2]
WHOLE = '# SELF-AUDIT\n\n' + LISTING + '\n' + ITEMS + '\n\n## Lint output\n\n' + LINT


def parts(text, review_start=False):
    return lint.check_audit_parts(text, T, 'compressed', review_start)


check('an audit that opens with the folder listing and holds the lint output has every part',
      parts(WHOLE) == [], parts(WHOLE))
got = parts('# SELF-AUDIT\n\n' + ITEMS + '\n\n' + LINT)
check('an audit with no folder listing before the first item names that part',
      len(got) == 1 and got[0].startswith('the folder listing'), got)
got = parts('# SELF-AUDIT\n\n`take.praat` v1.0, 3 December 2026.\n\n' + ITEMS + '\n\n' + LISTING + LINT)
check('a listing placed after the items does not count as the opening listing',
      len(got) == 1 and got[0].startswith('the folder listing'), got)
got = parts('# SELF-AUDIT\n\n' + LISTING + '\n' + ITEMS + '\n\nLint: 0 BLOCKING, 0 NOTE (take_lint.txt)\n')
check('an audit that only cites the lint result lacks the lint output',
      len(got) == 1 and got[0].startswith('the lint output'), got)
got = parts(WHOLE.replace('    Tally: 0 BLOCKING; 0 NOTE\n', ''))
check('lint output cut off before its Tally line lacks the lint output',
      len(got) == 1 and got[0].startswith('the lint output'), got)
check('the review-start reminder is due while the audit has no such listing',
      lint.review_hint_due(WHOLE, T, 'compressed', False) is True)
check('the reminder is not due once the listing is in the audit',
      lint.review_hint_due(WHOLE + '\n' + AT_REVIEW, T, 'compressed', False) is False)
check('the reminder says it applies when a review follows',
      lint.REVIEW_HINT.startswith('If an independent review follows'))
check('the reminder is not due on a --review-start run',
      lint.review_hint_due(WHOLE, T, 'compressed', True) is False)
got = parts(WHOLE, review_start=True)
check('with --review-start, an audit without "Listing at review start" names that section',
      len(got) == 1 and got[0].startswith('the section "Listing at review start"'), got)
check('with --review-start, the section with the audit file\'s own row passes',
      parts(WHOLE + '\n' + AT_REVIEW, review_start=True) == [])
got = parts(WHOLE + '\n' + AT_REVIEW.replace('take_audit_v1.0.md', 'take_lint.txt'), review_start=True)
check('with --review-start, a section whose listing leaves out the audit file is reported',
      len(got) == 1 and got[0].startswith('the section "Listing at review start"'), got)

AT_SECOND = ('## Change list\n\n'
             '- Finding 1: lines 40 to 44 changed; line 90 reads pitchFloor.\n\n'
             '## Listing at second check start\n\n'
             '    -rw-r--r-- 1 root root 69120 2026-12-03 20:52:10 take.praat\n'
             '    -rw-r--r-- 1 root root 44410 2026-12-03 20:53:31 take_audit_v1.0.md\n')


def second(text):
    return lint.check_audit_parts(text, T, 'compressed', False, True)


check('both templates carry the second-check item',
      all(any(n == 'second check' for n, _l in v) for v in T.values()), T)
got = second(WHOLE)
check('with --second-check-start, an audit with neither section names both',
      len(got) == 2 and got[0].startswith('the section "Change list"')
      and got[1].startswith('the section "Listing at second check start"'), got)
check('with --second-check-start, the change list and the listing pass',
      second(WHOLE + '\n' + AT_SECOND) == [], second(WHOLE + '\n' + AT_SECOND))
got = second(WHOLE + '\n' + AT_SECOND.replace('take_audit_v1.0.md', 'take_lint.txt'))
check('with --second-check-start, a listing that leaves out the audit file is reported',
      len(got) == 1 and got[0].startswith('the section "Listing at second check start"'), got)
got = second(WHOLE + '\n' + AT_SECOND.replace('- Finding 1: lines 40 to 44 changed; line 90 reads pitchFloor.\n', ''))
check('with --second-check-start, an empty change list is reported',
      len(got) == 1 and got[0].startswith('the section "Change list"'), got)
check('the review-start check alone doesn\'t ask for the second-check sections',
      parts(WHOLE + '\n' + AT_REVIEW, review_start=True) == [])

print(f'{sum(results)} of {len(results)} pass')
sys.exit(0 if all(results) else 1)
