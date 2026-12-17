"""Build pkb/PRAATGEN_RULES_FULL.md from the core and the six RULES files in src/, and
pkb/PRAATGEN_RULES_CODEBLOCK.md from the parts of them that code-block mode reads.

The Claude app doesn't re-send project instructions on every turn. PraatGen's
project instructions therefore hold one rule: read PRAATGEN_RULES_FULL.md in
full at the start of every turn. This script writes that file: a short header,
the core and the six RULES files word for word, and a footer whose last line
is the marker each reply opens with.

    python3 tools/build_rules_full.py           # write both files
    python3 tools/build_rules_full.py --check   # exit 1 if either is out of date

Code-block mode (RULES_MODES.md STEP 2F) reads PRAATGEN_RULES_CODEBLOCK.md in
place of the full file: every part of the sources between a line
"<!-- CODEBLOCK -->" and a line "<!-- /CODEBLOCK -->", word for word, STEP 2F
first. The marker lines appear in neither file.

The build fails if the file reaches 393,216 bytes (APP_READ_LIMIT).
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'pkb', 'PRAATGEN_RULES_FULL.md')
OUT_CODEBLOCK = os.path.join(ROOT, 'pkb', 'PRAATGEN_RULES_CODEBLOCK.md')
RULES_ORDER = ['RETRIEVAL', 'PLANNING', 'AUDIT', 'CODE', 'MODES', 'SANDBOX']
MARKER = 'marsh-7316'
MARKER_CODEBLOCK = 'reed-4820'
OPEN, CLOSE = '<!-- CODEBLOCK -->', '<!-- /CODEBLOCK -->'
CODEBLOCK_FIRST = 'RULES_MODES.md'           # STEP 2F opens the file
APP_READ_LIMIT = 393216
RULE = '=' * 64


def sources():
    cores = glob.glob(os.path.join(ROOT, 'src', 'MASTER_PROMPT_CORE_v*.md'))
    if len(cores) != 1:
        sys.exit(f'expected one core in src/, found {len(cores)}')
    return cores + [os.path.join(ROOT, 'src', f'RULES_{n}.md') for n in RULES_ORDER]


def check_model_wording(text, name):
    """Exit if a sentence that mentions a subagent or the review says "Opus or higher".
    Every subagent and review runs on the session's own Opus model, never above it."""
    for para in re.split(r'\n\s*\n', text):
        flat = re.sub(r'\s+', ' ', para)
        for sentence in re.split(r'(?<=[.!?])\s+', flat):
            if 'opus or higher' in sentence.lower() and re.search(r'subagent|review', sentence, re.I):
                sys.exit(f'{name}: "Opus or higher" in a sentence about a subagent or the '
                         f'review: {sentence[:200]}')


def build():
    paths = sources()
    with open(paths[0], encoding='utf-8') as f:
        m = re.search(r'^\*\*Version:\*\* (\S+)', f.read(), re.M)
    version = m.group(1) if m else 'unknown'
    parts = [
        '# PRAATGEN RULES, FULL TEXT (read every turn)\n\n'
        f'This file is the whole PraatGen prompt: the Master Prompt core ({version}) '
        'followed by the six RULES files. At the start of every turn, before any '
        'other tool call, read this entire file with the Read tool, '
        'in consecutive pages as the skill instructions set out. '
        'Then open your reply with the line "Rules read this turn: " followed by '
        "the marker on this file's last line. The exceptions are the first turn's "
        'two fixed replies, scaffold discussion and code-block mode, set out in the skill '
        'instructions and Steps 2A and 2F.\n\n'
        'Wherever the text below says to read a RULES_*.md file (RULES_RETRIEVAL.md, '
        'RULES_PLANNING.md, RULES_AUDIT.md, RULES_CODE.md, RULES_MODES.md, '
        'RULES_SANDBOX.md), that file is the section of the same name below, which '
        "you read in full this turn. Don't look for it as a separate file. Its read "
        'token is at the end of its section.\n']
    for p in paths:
        with open(p, encoding='utf-8') as f:
            body = unmarked(f.read())
        parts.append(f'\n\n{RULE}\n=== SECTION: {os.path.basename(p)}\n{RULE}\n\n{body}')
    parts.append(f'\n\n{RULE}\nEnd of PRAATGEN_RULES_FULL.md. Read this whole file '
                 f'again at the start of the next turn, except on a scaffold '
                 f'discussion turn (Step 2A) or in code-block mode (Step 2F).\nMarker: {MARKER}\n')
    text = ''.join(parts)
    check_model_wording(text, 'PRAATGEN_RULES_FULL.md')
    size = len(text.encode('utf-8'))
    if size >= APP_READ_LIMIT:
        sys.exit(f'PRAATGEN_RULES_FULL.md would be {size} bytes, over the '
                 f'{APP_READ_LIMIT}-byte app read limit')
    return text, size


def unmarked(body):
    """A source with its code-block marker lines left out."""
    return ''.join(ln for ln in body.splitlines(keepends=True) if ln.rstrip('\n') not in (OPEN, CLOSE))


def marked(path):
    """The parts of a source between its code-block marker lines, in order."""
    with open(path, encoding='utf-8') as f:
        lines = f.read().splitlines(keepends=True)
    parts, part = [], None
    for n, ln in enumerate(lines, 1):
        s = ln.rstrip('\n')
        if s == OPEN:
            if part is not None:
                sys.exit(f'{os.path.basename(path)} line {n}: {OPEN} inside a marked part')
            part = []
        elif s == CLOSE:
            if part is None:
                sys.exit(f'{os.path.basename(path)} line {n}: {CLOSE} with no {OPEN}')
            parts.append(''.join(part).strip('\n') + '\n')
            part = None
        elif part is not None:
            part.append(ln)
    if part is not None:
        sys.exit(f'{os.path.basename(path)}: {OPEN} with no {CLOSE}')
    return parts


def build_codeblock():
    paths = sources()
    paths.sort(key=lambda p: os.path.basename(p) != CODEBLOCK_FIRST)
    parts = [
        '# PRAATGEN RULES FOR CODE-BLOCK MODE (read once, when the mode starts)\n\n'
        'This file holds the parts of the PraatGen rules that code-block mode uses: '
        'its own section (STEP 2F) and the code rules it applies, word for word from '
        'the full rules. Read it in full on the turn code-block mode starts, in '
        'consecutive pages as the skill instructions set out. Then open your reply with '
        '"Rules read this turn: " followed by the marker on this file\'s last line. '
        'Where a section below mentions the plan, the SELF-AUDIT, the review, '
        'CHECKPOINTS or a delivered script, that part doesn\'t apply in code-block '
        'mode.\n']
    for p in paths:
        for part in marked(p):
            parts.append(f'\n\n{RULE}\n=== FROM: {os.path.basename(p)}\n{RULE}\n\n{part}')
    if len(parts) == 1:
        sys.exit('no code-block parts are marked in src/')
    parts.append(f'\n\n{RULE}\nEnd of PRAATGEN_RULES_CODEBLOCK.md.\nMarker: {MARKER_CODEBLOCK}\n')
    text = ''.join(parts)
    check_model_wording(text, 'PRAATGEN_RULES_CODEBLOCK.md')
    return text


def main():
    full, size = build()
    outputs = [(OUT, full), (OUT_CODEBLOCK, build_codeblock())]
    if '--check' in sys.argv[1:]:
        for path, text in outputs:
            try:
                with open(path, encoding='utf-8') as f:
                    current = f.read()
            except FileNotFoundError:
                current = None
            if current != text:
                print(f'pkb/{os.path.basename(path)} is out of date: run tools/build_rules_full.py')
                sys.exit(1)
        print(f'pkb/PRAATGEN_RULES_FULL.md ({size} bytes) and pkb/PRAATGEN_RULES_CODEBLOCK.md '
              f'({len(outputs[1][1].encode("utf-8"))} bytes) are current')
        return
    for path, text in outputs:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text)
    print(f'wrote pkb/PRAATGEN_RULES_FULL.md ({size} bytes, '
          f'{APP_READ_LIMIT - size} under the app read limit) and '
          f'pkb/PRAATGEN_RULES_CODEBLOCK.md ({len(outputs[1][1].encode("utf-8"))} bytes)')


if __name__ == '__main__':
    main()
