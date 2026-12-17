#!/usr/bin/env python3
"""Offline test of the PraatGen 0.6.0 skill text: SKILL.md, the mode commands,
the rules file's opening and connected-folder edits, the doubled skill name,
the copy list in BUILD.md, and the two packages (the release, with no hooks,
and the maintainer's test build with the usage log). Phrases come from
build/phrases.py, so each is stated once.

    python3 test_skill_text.py [--plugin DIR]
"""
import argparse, json, os, re, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True                  # nothing written into build/ or the plugin
COWORK = os.path.join(HERE, os.pardir)
ap = argparse.ArgumentParser()
ap.add_argument('--plugin', default=os.path.join(COWORK, 'plugin'))
ARGS = ap.parse_args()
sys.path.insert(0, os.path.join(COWORK, 'build'))
import phrases as P  # noqa: E402
import build_plugin as B  # noqa: E402

RESULTS = []


def check(name, cond, detail=''):
    RESULTS.append((name, bool(cond)))
    print(f'{"PASS" if cond else "FAIL"}  {name}' + ('' if cond else f'\n      {detail}'))


def read(*parts):
    with open(os.path.join(ARGS.plugin, *parts), encoding='utf-8') as f:
        return f.read()


def front(text):
    """(frontmatter fields, body) of a skill or command file."""
    m = re.match(r'---\n(.*?)\n---\n\n(.*)\Z', text, re.S)
    fields = dict(line.split(': ', 1) for line in m.group(1).splitlines())
    return {k: json.loads(v) for k, v in fields.items() if v.startswith('"')} | \
           {k: v for k, v in fields.items() if not v.startswith('"')}, m.group(2)


SKILL = read('skills', 'praatgen', 'SKILL.md')
FIELDS, BODY = front(SKILL)
RULES = read('skills', 'praatgen', 'PRAATGEN_RULES_FULL.md')
COMMANDS = {d: read('skills', d, 'SKILL.md') for d in sorted(os.listdir(os.path.join(ARGS.plugin, 'skills')))
            if d != 'praatgen'}
HOOK = open(os.path.join(B.USAGE_LOG, 'hooks', 'rules_check.py'), encoding='utf-8').read()   # maintainer-only
README = read('README.md')
OFF_FORM = re.search(r"OFF_FORM = re\.compile\(r'(.+?)', re\.I\)", HOOK).group(1)

# ==== 1. Starting PraatGen ====
WHEN = FIELDS['when_to_use']
check('the / menu text is the tagline', FIELDS['description'] == P.TAGLINE, FIELDS['description'])
check('when_to_use starts PraatGen by name in any wording or capitalization, and on a yes',
      'asks for PraatGen by name in any wording or capitalization' in WHEN and 'says yes' in WHEN, WHEN)
check('when_to_use carries the suggestion line, with "typing `/praatgen`"',
      P.SUGGESTION in WHEN and 'typing `/praatgen`' in P.SUGGESTION, WHEN)
check('when_to_use waits after the suggestion', 'reply with one plain line and wait' in WHEN, WHEN)
check('when_to_use: a reply that could mean yes, such as "yes, go ahead", is a yes',
      'A reply that could mean yes, such as "yes, go ahead", is a yes.' in WHEN, WHEN)
check('when_to_use: "go ahead without it" or the like declines, and the suggestion is not repeated',
      '"Go ahead without it", or the like, declines: help as usual and don\'t suggest it again' in WHEN, WHEN)
check('when_to_use is no longer than 0.6.0\'s first build (1,178 characters)', len(WHEN) < 1178, len(WHEN))
check('SKILL.md: after a yes, the request that came with or before it is the first message, not asked for again',
      'When it starts from a yes, the request that came with the yes or before it is their first message' in BODY
      and "don't ask them to repeat it" in BODY, BODY)
check('SKILL.md: asking for PraatGen by name with the task in the same message counts as a yes',
      'Asking for PraatGen by name' in B.BY_NAME_YES and 'states a task' in B.BY_NAME_YES
      and 'Use PraatGen to measure jitter' in B.BY_NAME_YES and B.BY_NAME_YES.endswith('counts as a yes.'),
      B.BY_NAME_YES)
check('SKILL.md: a / pick or a command is not a by-name yes, so the short opening stays for them',
      'without the / menu or a command' in B.BY_NAME_YES, B.BY_NAME_YES)
check('the by-name yes is defined once, in SKILL.md, and nowhere else the plugin ships',
      SKILL.count(B.BY_NAME_YES) == 1 and B.BY_NAME_YES not in RULES
      and not any(B.BY_NAME_YES in t for t in COMMANDS.values()) and B.BY_NAME_YES not in README
      and open(B.__file__, encoding='utf-8').read().count('counts as a yes') == 1)
check('the by-name yes stays in what Claude reads after PraatGen starts, not in when_to_use',
      B.BY_NAME_YES in BODY and B.BY_NAME_YES not in WHEN)
check('SKILL.md: a question carried by a yes gets the rules\' question line, by pointing to STEP 1',
      "If that request is a question, don't answer it: reply as the rules' STEP 1 sets out for a first "
      'message that is a question.' in BODY and P.QUESTION_LINE not in SKILL, BODY)
check('the rules: a start from a yes is handled as NOINTRO, with no second offer, by pointing to SKILL.md',
      'If the first message contains `NOINTRO`, or PraatGen started from a yes\n(skill '
      'instructions), the first exception applies instead.' in RULES)
check('the rules restate neither kind of yes: no suggestion and no by-name request in the opening exceptions',
      not re.search(r'its suggestion|by name[^.]*states a task|counts as a yes',
                    RULES[RULES.index('**First exception'):RULES.index('Respond with:')]))
check('nothing in the skill says a hook refuses a load, or that Claude must never load it',
      not re.search(r'hook|Never load it yourself', SKILL), re.findall(r'.{40}(?:hook|Never load).{40}', SKILL))

# ==== 2. The doubled name never appears in what Claude reads or says ====
DOUBLED = 'praatgen:praatgen'
SHIPPED = {'SKILL.md': SKILL, 'the rules file': RULES, 'plugin.json': read('.claude-plugin', 'plugin.json'),
           'README.md': README,
           **{f'the {n} command': t for n, t in COMMANDS.items()}}
for where, text in SHIPPED.items():
    check(f'no doubled skill name in {where}', DOUBLED not in text.lower())
check('when_to_use and SKILL.md each say once not to write the plugin-qualified name, from one definition',
      WHEN.count(B.NAMING) == 1 and BODY.count(B.NAMING) == 1
      and "never with the plugin's name and a colon in front" in B.NAMING
      and open(B.__file__, encoding='utf-8').read().count('colon in front') == 1)
check('the naming rule governs text written to the user, and says the Skill tool\'s argument is not that text',
      B.NAMING.startswith('Text you write to the user') and "the Skill tool's argument isn't text to the user"
      in B.NAMING, B.NAMING)

# ==== 3. Mode commands ====
CODEBLOCK_RULES = read('skills', 'praatgen', 'pkb', 'PRAATGEN_RULES_CODEBLOCK.md')
check('codeblock: the skill reads the short rules file in place of the full one on every codeblock turn, the '
      'short file opens with STEP 2F and ends with its own marker, and code opens with the credit header',
      "The other exception is code-block mode." in BODY and 'PRAATGEN_RULES_CODEBLOCK.md' in BODY
      and 'On that turn and on every later turn while CODEBLOCK mode is on' in BODY
      and 'codeblock mode is on."' not in BODY
      and 'CODEBLOCK mode ends when the user turns on another mode or accepts the offer of the full workflow.' in BODY
      and '| `/codeblock` | Experimental. Code for a task of limited scope, with no batching' in RULES
      and '- batch processing: the same analysis repeated over a set of files or a set' in CODEBLOCK_RULES
      and 'more than one input object' not in CODEBLOCK_RULES and 'in the chat' not in CODEBLOCK_RULES[:CODEBLOCK_RULES.index('**Turns.**')]
      and 'build the script' not in CODEBLOCK_RULES[:CODEBLOCK_RULES.index('**Turns.**')]
      and 'a few lines' not in RULES.lower() and 'a few lines' not in CODEBLOCK_RULES.lower()
      and '**Header (hard).**' in CODEBLOCK_RULES and '# Framework: EML PraatGen by Ian Howell' in CODEBLOCK_RULES
      and '# Code generation: Claude (Anthropic)' in CODEBLOCK_RULES
      and '# Written with CODEBLOCK mode (currently experimental). Please send feedback to office@embodiedmusiclab.com.' in CODEBLOCK_RULES
      and '**Guards (hard).**' in CODEBLOCK_RULES and '**Numbers (hard).**' in CODEBLOCK_RULES
      and '- removing any object' in CODEBLOCK_RULES and 'The code removes no object' in CODEBLOCK_RULES
      and '### Rule 29: Input validation guards (hard)' in CODEBLOCK_RULES and '**B) Duration sanity:**' in CODEBLOCK_RULES
      and '**C) Sampling rate awareness:**' in CODEBLOCK_RULES and '**D) Multi-channel' not in CODEBLOCK_RULES
      and '**PRE-FLIGHT channel query' not in CODEBLOCK_RULES and '### Rule 30: Post-query plausibility alerts (hard)' in CODEBLOCK_RULES
      and '@emlCheckPlausibility' not in CODEBLOCK_RULES and '### Rule 22: Info window output (hard)' in CODEBLOCK_RULES
      and '@eml_fixed' not in CODEBLOCK_RULES and '### Rule 37:' in CODEBLOCK_RULES and '### Rule 28:' not in CODEBLOCK_RULES
      and 'script header' not in CODEBLOCK_RULES[:CODEBLOCK_RULES.index('**Sources (hard).**')]
      and CODEBLOCK_RULES.index('### STEP 2F: CODEBLOCK MODE') < CODEBLOCK_RULES.index('### Rule 1: Modern syntax')
      and CODEBLOCK_RULES.rstrip().endswith('Marker: reed-4820') and '<!-- CODEBLOCK -->' not in CODEBLOCK_RULES
      and '<!-- CODEBLOCK -->' not in RULES and '### STEP 2F: CODEBLOCK MODE' in RULES)
check('one command per mode, plus off, verify, standard, fix, handoff, continue and testdata',
      sorted(COMMANDS) == sorted(['scaffold', 'sandbox', 'auto', 'debugging', 'codeblock', 'noreview', 'verbose',
                                  'sparse', 'nointro', 'off', 'verify', 'standard', 'fix', 'handoff', 'continue',
                                  'testdata']), sorted(COMMANDS))
for name in ('standard', 'fix', 'handoff', 'continue', 'testdata'):
    check(f'{name}: its / menu text is approved, and the introduction does not list it',
          front(COMMANDS[name])[0]['description'] not in P.DRAFTS and f'/{name}`' not in B.introduction(),
          front(COMMANDS[name])[0]['description'])
check('the rules prompt the reply commands where they apply',
      all(s in RULES for s in ('reply `/fix` to apply', 'Reply `/continue` to keep going here, or `/handoff`',
                               'Reply `/handoff`\nto export, or `/continue`', 'Reply `/standard` (or STANDARD or GATES ON)',
                               '`/testdata` for synthetic input files')) and 'AUTONOMOUS' not in RULES)
check('debugging mode rebuilds only when the user explicitly asks',
      '7. **Rebuilds (hard).** A rebuild, or any move from the scoped fix to the\n   standard workflow, happens only when the user explicitly asks for one.' in RULES
      and '18. **Rebuilds only on request.**' in RULES)
check('the intensity pitch floor is a named trigger, off the never-moves list, and += is allowed',
      'and the Intensity pitch floor for a voice that can go below 100 Hz' in read('skills', 'praatgen', 'pkb', 'APPENDIX_D_CLINICAL_DEFAULTS.txt')
      and 'and the Intensity\n  pitch floor (§6). Results' not in read('skills', 'praatgen', 'pkb', 'APPENDIX_D_CLINICAL_DEFAULTS.txt')
      and '`==`, `+=`' not in RULES and 'NOT emit `+=`' not in RULES)
check('a note name converts through semitones re 440 Hz, with no MIDI numbers',
      '`440 * 2 ^ (semitones / 12)`' in RULES and 'MIDI' not in RULES)
check('Rule 9B measures parts of a Sound, and codeblock points to it',
      '### Rule 9B: Measuring parts of a Sound (hard)' in RULES
      and 'offer the user a 5 ms fade in and fade out' in RULES
      and 'the start and end of the part go unmeasured' in RULES
      and 'Measure parts of a Sound under Rule 9B.' in RULES
      and 'analyze the whole Sound once' not in RULES and 'how many\nobjects the code leaves' not in RULES)
check('every file goes in the chat; files are in the user\'s folder only when one is connected and written to',
      "- Send every file in the chat, also when it is saved in the connected\n  folder. Say a file is in the user's folder only when a folder is connected\n  and you wrote it there." in RULES)
TEMPLATE = None
for name, text in COMMANDS.items():
    fields, body = front(text)
    keyword = B.COMMANDS[name][0]
    check(f'{name}: a plain-English description and the user\'s text placed after the keyword',
          set(fields) == {'name', 'description', 'disable-model-invocation'} and fields['description'] and body.rstrip().endswith('$ARGUMENTS'), text)
    if name == B.OFF_NAME:
        rule = B.off_paragraph()
        restated = [s for s in re.split(r'(?<=\.) ', rule[rule.index('PraatGen is off'):]) if s in body]
        check('off: points to the off rule in the skill instructions and restates none of it',
              "apply the off rule in PraatGen's skill instructions" in body and not restated, restated)
        check('off: never starts PraatGen', 'Skill tool' not in body and "don't start it" in body, body)
        continue
    general = body.replace(keyword, '<KEYWORD>')
    TEMPLATE = TEMPLATE or general
    check(f'{name}: points to the {keyword} rule, starts PraatGen if needed, and restates no mode rule',
          general == TEMPLATE and f'the PraatGen keyword {keyword} exactly as PraatGen\'s rules define it' in body
          and "If PraatGen isn't running" in body and 'load the praatgen skill with the Skill tool' in body, body)
    check(f'{name}: nothing in it reads as the off command', not re.search(OFF_FORM, text, re.I))
modes = RULES[RULES.index('**Modes.**'):RULES.index('Modes combine,')]          # the introduction's Modes table
table = {m.group(1): m.group(2) for m in re.finditer(r'^\| (`/[a-z]+`(?: and `/[a-z]+`)?) \| (.+) \|$', modes, re.M)}
check('the Modes table: each mode by its command in code font, codeblock after scaffold, verbose and sparse last',
      '| Command | What it does |' in modes and list(table) == [
          '`/scaffold`', '`/codeblock`', '`/debugging`', '`/sandbox`', '`/noreview`', '`/auto`', '`/nointro`',
          '`/verbose` and `/sparse`'], list(table))
for name in ('scaffold', 'sandbox', 'auto', 'debugging', 'codeblock', 'noreview'):
    check(f'{name}: its description is its row of the introduction\'s Modes table, word for word, without code font',
          front(COMMANDS[name])[0]['description'] == table[f'`/{name}`'].replace('`', ''))
SHARED = 'More or less detailed replies.'
for name, text in {'sparse': '`/sparse` is the default and uses fewer tokens.',
                   'verbose': '`/verbose` works at any step that waits for your GO.'}.items():
    check(f'{name}: its description is the verbose and sparse row\'s shared sentence, then its own',
          front(COMMANDS[name])[0]['description'] == f'{SHARED} {text}'.replace('`', '')
          and table['`/verbose` and `/sparse`'].startswith(SHARED) and text in table['`/verbose` and `/sparse`'],
          front(COMMANDS[name])[0]['description'])
check('nointro: its description is the nointro row with "this introduction" made "the introduction"',
      front(COMMANDS['nointro'])[0]['description'] == P.NOINTRO_MENU
      == table['`/nointro`'].replace('this introduction', 'the introduction'),
      front(COMMANDS['nointro'])[0]['description'])
check('verify: its description is the introduction\'s sentence on what /verify does',
      'On that command ' + front(COMMANDS['verify'])[0]['description'] in RULES)
check('off: its description is the introduction\'s sentence on what turning PraatGen off does',
      front(COMMANDS['off'])[0]['description'] == P.OFF_EFFECT and P.OFF_EFFECT in RULES)
COMPOSE = 'Keywords combine however they arrive'
check('SKILL.md states once how keywords and commands combine, with the SANDBOX AUTO NOINTRO example',
      BODY.count(COMPOSE) == 1 and 'SANDBOX AUTO NOINTRO' in BODY
      and not any(COMPOSE in t for t in COMMANDS.values()), BODY)
check('SKILL.md lists every command keyword', all(k in BODY for k, _ in B.COMMANDS.values()))
check('SKILL.md: a mode typed as its command counts anywhere; PraatGen names a mode by its command in code font',
      'A keyword typed as its command, such as /auto, counts as that keyword anywhere in the message, in any '
      'capitalization. When you name a mode or command to the user, write it as its command in code font, such as '
      '`/sandbox` or `/off`.' in BODY, BODY)
check('the introduction names no mode as a capitalized keyword',
      not re.search(r'\b(SCAFFOLD|SANDBOX|NOREVIEW|DEBUGGING|CODEBLOCK|VERBOSE|SPARSE|NOINTRO|AUTO)\b', B.introduction())
      and 'type `/off` in any message' in B.introduction() and 'type `/verify`' in B.introduction()
      and 'PRAATGEN OFF' not in B.introduction() and 'VERIFY YOUR STATE' not in B.introduction()
      and 'choose praatgen' not in B.introduction() and 'type `/praatgen`' in B.introduction(),
      re.findall(r'\b(SCAFFOLD|SANDBOX|NOREVIEW|DEBUGGING|CODEBLOCK|VERBOSE|SPARSE|NOINTRO|AUTO)\b', B.introduction()))
check('SKILL.md: every command but off starts PraatGen first',
      'and, except for off, starts PraatGen first if it isn\'t running' in BODY, BODY)
check('SKILL.md holds the one definition of the off rule',
      SKILL.count(B.off_paragraph()) == 1 and not any(B.off_paragraph() in t for t in COMMANDS.values()))
check('SKILL.md names the off command, accepted anywhere in any case',
      f'({P.OFF_COMMAND} in any capitalization, anywhere in the message' in BODY)
check('the off reply is one fixed line, "PraatGen is off." and the introduction\'s back-on sentence',
      P.OFF_REPLY == f'PraatGen is off. {P.BACK_ON}' and P.OFF_LINE.endswith(P.BACK_ON)
      and f'Reply "{P.OFF_REPLY}", then answer the rest of the message as usual.' in BODY, BODY)
check('the off reply is defined once: in phrases.py, and shipped only in the off rule',
      SKILL.count(P.OFF_REPLY) == 1 and P.OFF_REPLY not in RULES and P.OFF_REPLY not in README
      and not any(P.OFF_REPLY in t for t in COMMANDS.values())
      and open(P.__file__, encoding='utf-8').read().count("'PraatGen is off.") == 1)
check('a start after off reads the rules in full and returns to the current work, without the introduction',
      'When PraatGen starts again later in the conversation (the / menu pick, any command, or a request by name), '
      f"read {B.RULES} in full, then return to the conversation's current work with any mode the user asked for "
      "on. Don't give the introduction again." in BODY, BODY)

# ==== 4. The rules file ====
check('the full introduction opens with "I am PraatGen, and I offer expert help with ...", then the off line',
      f'"{P.INTRO_LINE}\n\n{P.OFF_LINE}\n' in RULES and f'\n{P.TAGLINE}\n' not in RULES
      and P.INTRO_LINE == 'I am PraatGen, and I offer expert help with study design, measurement selection, '
                          'and signal analysis for voice research and clinical measures in Praat.')
check('a first message that states the task gets the short opening: off line, tagline, restatement, offer',
      '**Second exception: a first message that already states the task.**' in RULES
      and "Reply with a short opening: the\nresponse's first two paragraphs (the line that says what PraatGen is, "
          "and\nthe line on turning PraatGen off)" in RULES
      and 'STEP 2 restatement (`RULES_PLANNING.md`)' in RULES and f'"{P.MISSING}" for each item' in RULES
      and f'"{P.OFFER_LINE}"' in RULES)
check('second exception: a yes goes straight to the PRE-FLIGHT when all four items are present; with items '
      'marked missing it asks for those first, then gives the PRE-FLIGHT',
      'If they say yes and all four items are\npresent, go straight to the PRE-FLIGHT. If any item is marked\n'
      f'"{P.MISSING}", ask only for those items first, then give the PRE-FLIGHT.' in RULES)
check('second exception: a yes to the scaffold offer starts the scaffold discussion',
      'instead, and a yes starts the scaffold discussion:' in RULES)
check('NOINTRO keeps its meaning, as the first of the two exceptions',
      '**First exception: `NOINTRO`.** If the user\'s first message contains `NOINTRO`, skip' in RULES
      and 'One exception' not in RULES)
second = RULES[RULES.index('**Second exception'):RULES.index('Respond with:')]
check('second exception: NOINTRO in the same message wins',
      'If the first message contains `NOINTRO`' in second and 'the first exception applies instead' in second)
check('second exception: other keywords take effect as normal; AUTO has no offer and no wait; '
      'SCAFFOLD offers the scaffold discussion',
      'Other mode keywords in the same message take effect as normal: with `AUTO`,\ngive no offer line and '
      "don't wait; with `SCAFFOLD`, end with this line\ninstead, and a yes starts the scaffold discussion:" in second
      and f'"{P.SCAFFOLD_OFFER_LINE}"' in second, second)
check('second exception: it covers a first message that states a task, and no longer a question',
      "If the\nuser's first message already states a task, don't make them restate it\nafter the full response."
      in second and 'or asks a question' not in second, second)
third = RULES[RULES.index('**Third exception'):RULES.index('Respond with:')]
second = second[:second.index('**Third exception')]
check('third exception: a first message that is a question is not answered and gets no restatement',
      "**Third exception: a first message that is a question.** If the user's\nfirst message asks a question and "
      "states no task, don't answer it, and\ndon't give the STEP 2 restatement." in third, third)
check('third exception: it holds however PraatGen started: / pick, command, by name or a yes',
      'This holds however PraatGen started:\nthe / menu pick, a command, a request by name, or a yes' in third, third)
check('third exception: exactly the approved line, after the off line and tagline, or without them with '
      'NOINTRO or a yes',
      "Reply with exactly this line, after the response's first\ntwo paragraphs, or without them when the message "
      f'contains `NOINTRO` or\nPraatGen started from a yes:\n\n"{P.QUESTION_LINE}"\n\nThen wait.' in third, third)
check('third exception: a yes or a task takes the script path (restatement, then PRE-FLIGHT as NOINTRO sets out)',
      'A yes or a task takes the script path: the STEP 2 restatement\nof what they\'ve given, with '
      f'"{P.MISSING}" for each item they haven\'t, then\nthe PRE-FLIGHT as NOINTRO sets out.' in third, third)
check('third exception: the scaffold command or SCAFFOLD goes to scaffold, the codeblock command or CODEBLOCK '
      'to code-block mode, and the paths never mix',
      'The scaffold command or `SCAFFOLD`\nstarts scaffold (STEP 2A, `RULES_MODES.md`). The codeblock command or\n'
      '`CODEBLOCK` starts code-block mode (STEP 2F, `RULES_MODES.md`). Take one\npath, never a mix.' in third, third)
check('third exception: a question with SCAFFOLD already on gets the off line and tagline as for a task, then '
      'the scaffold discussion, without the line',
      "When the first message itself turns `SCAFFOLD` on, give the\nresponse's first two paragraphs as the second "
      'exception does, then go to\nthe scaffold discussion, without this line.' in third, third)
check('after a yes (or a by-name request), the first reply opens with the off line once, defined in one place',
      "**After a yes.** When PraatGen started from a yes (skill instructions),\nits first reply opens with the "
      "response's second paragraph, the line on\nturning PraatGen off, once, then follows the exception that "
      'applies.' in RULES and RULES.count('**After a yes.**') == 1 and RULES.count(P.OFF_LINE) == 1)
check('the question line is defined once: one copy in the rules, none in SKILL.md, the commands or the README',
      RULES.count(P.QUESTION_LINE) == 1 and P.QUESTION_LINE not in SKILL and P.QUESTION_LINE not in README
      and not any(P.QUESTION_LINE in t for t in COMMANDS.values())
      and open(P.__file__, encoding='utf-8').read().count('Would you like to build a script now?') == 1)
gate = RULES[RULES.index('## HARD GATE'):RULES.index('## WEB ACCESS')]
check('HARD GATE: the short opening and the question line are not turn 1, like the introduction',
      "the introduction doesn't\n  count, and neither do the short opening and the question line in STEP 1's\n"
      '  second and third exceptions' in gate, gate)
cf = RULES[RULES.index('## CONNECTED FOLDERS AND RECORDINGS'):RULES.index('**Recordings of people.**')]
check('CONNECTED FOLDERS: a script task with no folder asks for one, through the folder tool',
      'The introduction suggests one for saving files.\nWhen a script task starts with no folder connected, ask for one whenever\nthe session can reach the user\'s folders.' in cf
      and 'When you ask\nfor one and the session has a tool that asks the user for access' in cf, cf)
check('CONNECTED FOLDERS: without that reach, the local route first; the linking line only when the user '
      'wants the session itself on their files',
      cf.index('offer the local\nroute first') < cf.index(P.LINK_LINE)
      and f'Say once "{P.LINK_LINE}"\nonly when the user wants the session itself to work with files on their\n'
          'computer.' in cf, cf)
check('CONNECTED FOLDERS: other files change when the user asks or the task needs it; new outputs go in the '
      'output folder; Rule 27 governs new output writes',
      'may be changed or reorganized when the user asks\n  or the task needs it.' in cf
      and '- New outputs still go in an output folder inside the connected folder.' in cf
      and '- Every new output goes through the unique-path rule (Rule 27).' in cf
      and 'Every write goes through' not in cf, cf)

rec = RULES[RULES.index('**Recordings of people.**'):RULES.index('## CHECKPOINTS')]
check('recordings of people: a folder connected after the PRE-FLIGHT gets the notice before any recording is read',
      'When such a\nfolder is connected after the PRE-FLIGHT, do it then, before reading any of\nthem:' in rec, rec[:400])

# ==== 5. README ====
REPO_README = open(os.path.join(COWORK, 'README.md'), encoding='utf-8').read()
WHAT = B.what_it_is()
check('README.md: the tagline, the repository README\'s "What PraatGen is" section word for word, and the '
      'off line, all reused, with no hooks sentence',
      README == f'# PraatGen\n\n{P.TAGLINE}\n\n## What PraatGen is\n\n' + '\n\n'.join(WHAT) + f'\n\n{P.OFF_LINE}\n'
      and len(WHAT) == 3 and all(p in REPO_README for p in WHAT) and 'hook' not in README.lower(), README)
PLUGIN_JSON = json.loads(read('.claude-plugin', 'plugin.json'))
check('plugin.json: the description is the first paragraph of "What PraatGen is", and no hook declaration',
      PLUGIN_JSON['description'] == B.PLUGIN_DESCRIPTION == WHAT[0]
      and WHAT[0].startswith('PraatGen is a Claude plugin that closes the distance between a question about voice')
      and len(WHAT[0]) <= 1024 and 'hooks' not in PLUGIN_JSON, PLUGIN_JSON)

# ==== 6. Copy awaiting Ian (maintainer tree only: BUILD.md isn't in the repository) ====
if os.path.exists(os.path.join(COWORK, 'BUILD.md')):
    build_md = open(os.path.join(COWORK, 'BUILD.md'), encoding='utf-8').read()
    section = build_md[build_md.rfind('Copy awaiting Ian'):]
    for text in P.DRAFTS:
        check(f'BUILD.md lists the draft verbatim: {text[:50]}', text in section)
    items = re.findall(r'^  > (.+)$', section, re.M)
    check('BUILD.md lists only the drafts', sorted(items) == sorted(P.DRAFTS), items)
    for text in (P.OFFER_LINE, P.SCAFFOLD_OFFER_LINE, P.QUESTION_LINE, B.PLUGIN_DESCRIPTION):
        check(f'approved, and so not a draft: {text[:50]}', text not in P.DRAFTS and text not in section)
    approved = build_md[build_md.rfind('### Approved copy'):build_md.rfind('### Copy awaiting Ian')]
    check('BUILD.md notes the two offer lines as approved, moved from the copy list',
          P.OFFER_LINE in approved and P.SCAFFOLD_OFFER_LINE in approved, approved)
    check('the linking line says how to link, and BUILD.md notes where its control names come from',
          'open the + menu in the message box, choose Devices, and pick your computer' in P.LINK_LINE
          and "control names come from Ian's own app, not Anthropic's docs" in section, section)

# ==== 7. The two packages ====
def entries(pkg):
    with zipfile.ZipFile(pkg) as z:
        return {n: z.read(n) for n in z.namelist()}


RELEASE, TEST = entries(B.PACKAGE), entries(B.PACKAGE_LOG)
LOG_FILES = {rel.replace(os.sep, '/'): data for rel, data in B.tree(B.USAGE_LOG).items()}
check('the release package is praatgen.plugin and the test package praatgen-usagelog.plugin; the version is in plugin.json',
      os.path.basename(B.PACKAGE) == 'praatgen.plugin'
      and os.path.basename(B.PACKAGE_LOG) == 'praatgen-usagelog.plugin'
      and B.PLUGIN_JSON['version'] == B.VERSION, (B.PACKAGE, B.PACKAGE_LOG))
check('the release package has no hooks folder and no hooks.json anywhere',
      not any(n.startswith('hooks/') or n.endswith('hooks.json') for n in RELEASE), sorted(RELEASE)[:5])
check('the release plugin folder has no hooks folder', not os.path.exists(os.path.join(B.PLUGIN, 'hooks')))
check('plugin.json names an icon, and both packages hold that file as a PNG',
      PLUGIN_JSON.get('icon') == './icon.png'
      and all(p.get('icon.png', b'')[:8] == b'\x89PNG\r\n\x1a\n' for p in (RELEASE, TEST)))
check('neither package declares hooks in plugin.json',
      all('hooks' not in json.loads(p['.claude-plugin/plugin.json']) for p in (RELEASE, TEST)))
check('the usage log ships as hooks/hooks.json and hooks/rules_check.py',
      sorted(LOG_FILES) == ['hooks/hooks.json', 'hooks/rules_check.py'], sorted(LOG_FILES))
check('the test package is the release plus the usage log, byte for byte',
      TEST == {**RELEASE, **LOG_FILES} and not set(RELEASE) & set(LOG_FILES), sorted(set(TEST) ^ set(RELEASE)))
check('the test package\'s hooks.json runs the usage log at typed messages and turn ends',
      set(json.loads(TEST['hooks/hooks.json'])['hooks']) == {'UserPromptSubmit', 'Stop'})

# ---- 0.6.1: scaffold discusses measures and settings (Ian, 28 Nov 2026) ----
check('scaffold: SKILL.md lets a no-read turn answer a settings question from the covering reference file',
      "read the reference file in the skill's pkb/ folder that covers it" in SKILL and 'never from memory' in SKILL)
check('scaffold: only code waits; the old ban on commands and parameter values is gone',
      "On a turn without the read, don't write code." in SKILL and 'propose parameter values' not in SKILL
      and 'choose specific commands or set parameter values' not in SKILL)
check('scaffold: Step 2A answers specifics under the Reference Retrieval Protocol and holds only code',
      'Code waits until scaffold ends.' in RULES and 'stays conceptual' not in RULES
      and 'stay conceptual' not in RULES)
check('scaffold: the Modes row drops its false clause and adds nothing',
      "While it's on, I don't reread my rules each turn. Tell me" in RULES
      and 'not commands or settings' not in RULES)
check('third exception: scaffold answers the opening question',
      'Scaffold answers the question in its discussion.' in RULES)

# ---- 0.6.2: mode commands are skills (the commands/ format is the older one) ----
check('no commands/ folder: every mode command is a skill folder with name, description and '
      'disable-model-invocation: true',
      not os.path.exists(os.path.join(ARGS.plugin, 'commands'))
      and all(front(t)[0].get('name') == n and front(t)[0].get('disable-model-invocation') == 'true'
              for n, t in COMMANDS.items()))
check('the praatgen skill itself stays model-invocable (start by name or by a yes)',
      'disable-model-invocation' not in SKILL)

check('the marketplace file names the plugin folder and the tagline',
      json.loads(open(B.MARKETPLACE).read()) == B.MARKETPLACE_JSON
      and B.MARKETPLACE_JSON['plugins'][0]['source'] == './plugin')

# ==== The first turn without the rules read; the order of the checks ====
check('first turn: the skill file carries the short opening word for word (off line, tagline, restatement, offer)',
      all(part in BODY for part in (P.OFF_LINE, P.INTRO_LINE, B.restatement(), P.FOLDER_LINE, P.OFFER_LINE))
      and f'{P.FOLDER_LINE}\n\n{P.OFFER_LINE}' in BODY and 'exactly these five parts' in BODY
      and B.restatement() in RULES and B.restatement().endswith('Producing: [outputs]'))
check('first turn: the skill file carries the full introduction word for word, for a first message with no task',
      B.introduction() in BODY and B.introduction() in RULES and B.introduction().startswith(f'{P.INTRO_LINE}\n\n{P.OFF_LINE}\n')
      and '**Models and effort.**' in B.introduction()
      and 'states no task and asks no question' in BODY)
check('first turn: no read when the first message states a task; every other first turn reads',
      "Don't read the file on that turn." in BODY and 'Every other first turn reads the file first.' in BODY
      and 'Read the file in full at the start of the next turn' in BODY
      and 'Always read the file in full on the first turn of the conversation' not in BODY
      and 'with two exceptions: scaffold discussion and code-block mode.' in BODY and 'one exception' not in BODY
      and 'second exception' not in BODY and 'The exception is scaffold discussion. While SCAFFOLD mode is on,' in BODY)
check('first turn: the skill file checks the first turn before it states the read rule, and that turn gets no '
      'announcement line and no rules line',
      0 < BODY.index('Check the first turn before anything else.')
        < BODY.index('On every turn except those two first-turn replies, before any other tool call, read the whole of')
        < BODY.index("Say what you're about to do.") < BODY.index('First turn. These two replies apply only on')
      and "For those, read nothing, write no line about what you're about to do, give no \"Rules read\" or "
          '"Rules not read" line, and give the reply set out under "First turn" below.' in BODY
      and 'Picking praatgen from the / menu, or running the plain praatgen command, is not a mode keyword.' in BODY
      and "On such a turn the PRE-FLIGHT hasn't started: it starts on the turn after the user's yes." in BODY
      and "A scaffold discussion turn, a short reply, and the first turn's two fixed replies get no such line." in BODY
      and "A scaffold discussion turn, a short reply, and the first turn's two fixed replies get no such line." in ' '.join(RULES.split())
      and 'At the start of every turn, before any other tool call, read the whole' not in BODY)
check('first turn: a start from a yes, NOINTRO and a mode keyword are outside the exception',
      "didn't start from a yes" in BODY and 'no NOINTRO and no mode keyword' in BODY)
check('checks before delivery: the SELF-AUDIT comes before the independent review, which is the last check',
      0 < RULES.index('   - **SELF-AUDIT.** Write it after the lint') < RULES.index('   - **Independent review.** The last check')
      and 'rewrite the SELF-AUDIT for what changed' in RULES)
FLAT = ' '.join(RULES.split())
check('checks before delivery: the reviewer starts only after the SELF-AUDIT is written, its faults fixed and the lint rerun',
      'Start the reviewer only when all of these are true: the SELF-AUDIT is written in full in '
      '`<name>_audit_v<version>.md`, every fault it found is fixed, and the lint has run on the script as it now stands. '
      'The audit check (`--audit`) reports no missing item by then. Never start the reviewer earlier to save time.' in FLAT
      and 'As the last step before starting it, after the audit check has passed, list the output folder with file '
          'times and save the listing in the audit file under "Listing at review start". The listing shows the audit '
          'file itself.' in FLAT
      and 'While the reviewer works, change nothing in the script, the plan or the audit, and run no checks.' in FLAT)
check('checks before delivery: the SELF-AUDIT is complete before the review starts',
      'The SELF-AUDIT is complete before the review starts. The review entry is the one part added afterward: '
      'the result, or "review not run: `/noreview`", with the second-check entry after it when the review had '
      'findings.' in FLAT
      and 'Its review entry is filled in after the independent review' not in FLAT)
def _pkb_src(name):
    with open(os.path.join(COWORK, 'pkb', name), encoding='utf-8') as f:
        return ' '.join(f.read().replace('#', ' ').split())
APP_D_SRC, APP_F_SRC = _pkb_src('APPENDIX_D_CLINICAL_DEFAULTS.txt'), _pkb_src('APPENDIX_F_UX_STANDARDS.txt')
check('framing: the core opens with WHAT YOU ARE, and no rule calls PraatGen a compiler',
      'You are PraatGen, a plugin that turns an LLM into a highly-resourced voice research collaborator, planner, '
      'Praat code writer, and voice signal analysis expert.' in FLAT
      and 'Above all else, seek to meet the user where they are, help them clarify their goals, and help them '
          'achieve those goals.' in FLAT
      and "Finishing that way ultimately spends more of the user's time and money." in FLAT
      and 'compiler' not in RULES.lower()
      and 0 < RULES.index('## WHAT YOU ARE (hard)') < RULES.index('## HOW THIS PROMPT IS ORGANIZED (hard)'))
check('registry: searched and never read in full; the index is read in full',
      'Never read `EML_PROCEDURE_REGISTRY.md` in full: search it for each exact procedure name you need' in FLAT
      and '`EML_PROCEDURE_INDEX.md` when the script uses or could use EML procedures' in FLAT
      and 'and `EML_PROCEDURE_REGISTRY.md` when the script uses EML procedures' not in FLAT
      and 'EML library source files and `EML_PROCEDURE_REGISTRY.md` are the exceptions: they are never read in full.' in FLAT
      and '| `EML_PROCEDURE_REGISTRY.md` | Never read in full.' in RULES
      and 'Load to identify which procedures exist' not in RULES)
check('delivery: a question goes in its own message before the delivery turn',
      'A question only the user can settle is asked before the delivery turn, in a message that holds the question '
      'and nothing else: no script, no delivery text, and no summary of the work.' in FLAT
      and 'The delivery message contains no question anywhere.' in FLAT
      and 'never ends with a question' not in FLAT
      and 'is a question for the user before delivery' not in FLAT)
check('before a long turn: the wait line, word for word, in the skill file and the rules',
      P.WAIT_LINE == 'Hold on, I have to go read my rules and reference files. This may take a few minutes, '
                     'depending on how complicated your task is.'
      and f'write exactly: "{P.WAIT_LINE}"' in BODY and f'the line is exactly: "{P.WAIT_LINE}"' in FLAT
      and 'before any other tool call and before writing any text' not in BODY
      and "The only text that may come before the read is the line that says what you're about to do" in BODY
      and "**Say what you're about to do (hard).** A long turn starts with a line to the user, before the read" in FLAT)
check('introduction: the four items for a script, then the other things, which lead to SCAFFOLD',
      "**If you know you'd like me to create a script, please give me:**" in RULES and '**To start, tell me:**' not in RULES
      and '**Other things I can do include:**' in RULES
      and all(item in RULES for item in (
          '- Think through a research question with you and what it needs measured.',
          '- Help you choose measurements and settings that fit your material.',
          "- Explain what a measurement or a result shows and what it can't.",
          '- Show you what Praat can do that you may not know to ask for.',
          '- Plan a larger project, such as a plugin or a multi-step workflow, before any code.'))
      and "For any of these, reply `/scaffold` and tell me what's on your mind. Scaffold is a conversation with no code." in RULES
      and "**If you know you'd like me to create a script, please give me:**" in BODY)
check('SCAFFOLD: the Modes table row and the / menu text say what scaffold is for',
      '| `/scaffold` | A conversation with no code: thinking through a research question, choosing measurements, or '
      'planning a project.' in RULES and 'A design discussion before any code, for larger projects.' not in RULES
      and 'A conversation with no code: thinking through a research question' in COMMANDS['scaffold'])
check('PRE-FLIGHT: the starting value of a field with no canonical default is a required question',
      'Required question: for every dialog field with no canonical default, ask what the field should start at. '
      'The expected pitch range always counts' in FLAT
      and 'A task that names the field as an input has not supplied its starting value.' in FLAT
      and "Naming an input isn't giving its value" in FLAT and "the singer's upper range" not in FLAT
      and 'Ask for the expected pitch range, lowest and highest, in every task that uses a pitch algorithm' in APP_D_SRC
      and 'PraatGen asks for the expected pitch range in the PRE-FLIGHT as well' in APP_D_SRC)
check('while the reviewer works: nothing changes in the script, plan or audit; open_items.md may be updated',
      'While the reviewer works, change nothing in the script, the plan or the audit, and run no checks. You may '
      'update `open_items.md` and tell the user what is happening. Never deliver before its reply arrives.' in FLAT
      and 'wait for its reply before doing anything else' not in FLAT)
check('delivery sends the script and its audit file',
      'Then send `<name>.praat` and `<name>_audit_v<version>.md` as files, in the delivery message' in FLAT
      and 'One script with its audit file counts as a single document under the zip delivery protocol' in FLAT
      and 'and sends the audit file, which holds the lint output and the review result' in FLAT
      and 'names the audit file for the lint output' not in FLAT)
check("SELF-AUDIT: the source of each dialog field's starting value is a top-level item in both templates",
      "✓ **Source of each dialog field's starting value (APPENDIX_F S0C):**" in RULES
      and "✓ Source of each dialog field's starting value (App F S0C) —" in RULES
      and 'the PRE-FLIGHT question that asked for it' in FLAT and 'Dialog defaults (S0C)' not in RULES)
check('library copies: Appendix F says when emlBuildDateStamp is needed, and the lint blocks an unused copy',
      "A script that names its output with @emlProposeName (S9D) doesn't need this procedure" in APP_F_SRC
      and 'Its Unused procedures check blocks a copy that no line of the file calls' in FLAT)
check('the stop sorts questions from choices by rule, and the audit check runs before the reviewer',
      "List everything that came up while you wrote that the approved plan didn't settle: each thing you settled "
      'yourself, and each question still open. An item is a question, never your own choice, when it is still open, '
      'when it drops or changes a feature the reference files make a default, or when it changes what the script '
      'measures, reports, or writes.' in FLAT
      and 'When nothing on the list is a question, say so in one line and go on to step 3.' in FLAT
      and 'A choice you made yourself is listed' not in FLAT
      and '`python3 <skill folder>/TOOL_PRAATGEN_LINT.py --audit <name>_audit_v<version>.md`' in FLAT
      and 'The audit check (`--audit`) reports no missing item by then.' in FLAT)
check('after the script is written: the stop for unplanned decisions and open questions is a hard gate',
      '**Stop for unplanned decisions and open questions (hard).** When the script is written, and before the lint, '
      'the SELF-AUDIT and the review, stop and take stock. The goal is a script that does what the user wants. '
      'Reaching the checks or the end of the turn sooner is never the goal.' in FLAT
      and 'When the list holds a question, end the turn there. Put every question in one message, as a numbered '
          'list, each with your recommendation, and end the message with this line:' in FLAT
      and P.STOP_LINE == 'Reply GO to continue with my recommendations, answer by number to change any of them, '
                         'or reply `/scaffold` to talk them through first.'
      and f'"{P.STOP_LINE}" That line is the final content of the turn, and nothing follows it. GO or EXECUTE accepts '
          'every recommendation.' in FLAT
      and 'ask any further question the same way, one per message' not in FLAT
      and 'one question per message' not in FLAT.lower() and 'one per message' not in FLAT.lower()
      and 'When there are several questions, list them all in that one message, each with your recommendation.' in FLAT
      and 'Stop for open questions' not in RULES and 'open-questions stop' not in RULES
      and 'When the stop for unplanned decisions and open questions (CHECKPOINTS step 2) holds a question, the turn '
          'ends at that stop' in FLAT
      and 'list the choices you made yourself at the stop in step 2, each with its reason' in FLAT
      and 'If scaffold was turned on at the stop for unplanned decisions and open questions:** give no SCAFFOLD REVIEW.' in FLAT
      and 0 < RULES.index('**Stop for unplanned decisions and open questions (hard).**') < RULES.index('3. **Check before delivery.**'))
check('file output: the two state files are written in place',
      "**The script's own state files are written in place (hard).** Two files never pass through "
      '`@emlGenerateUniquePath`' in FLAT)
check('Info window: data rows when the user asked for them',
      '4. Data rows, when the user asked to see them in the Info window.' in FLAT)
check('SELF-AUDIT: a dialog defaults item in both templates',
      "Source of each dialog field's starting value (APPENDIX_F S0C):** [each dialog field with its starting value" in FLAT
      and "✓ Source of each dialog field's starting value (App F S0C) —" in RULES)
PKB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'pkb')
def pkb_flat(name):
    with open(os.path.join(PKB, name), encoding='utf-8') as f:
        return ' '.join(f.read().replace('#', ' ').split())
APP_D, APP_F = pkb_flat('APPENDIX_D_CLINICAL_DEFAULTS.txt'), pkb_flat('APPENDIX_F_UX_STANDARDS.txt')
check('Appendix D: sustained-tone check required, tests the pitch center, and is a warning only',
      'RUNTIME GUARD (required in every script that measures jitter or shimmer)' in APP_D
      and 'take the median F0 in consecutive windows of 0.5 s' in APP_D and 'When it is 1 semitone or more' in APP_D
      and 'the check reads a filtered autocorrelation Pitch' in APP_D
      and 'From the filtered autocorrelation Pitch, take the median F0' in APP_D
      and 'From the raw cross-correlation Pitch, take the median F0' not in APP_D
      and 'has no fault for the lint, the SELF-AUDIT or the review to report' in APP_D
      and 'RUNTIME GUARD (recommended)' not in APP_D)
_RULES_FLAT = ' '.join(RULES.split())
_FLOOR = pkb_flat('PRAAT_VERSION_FLOOR.txt')
check('Praat 6.6.30 is the floor in the floor file, the dialog standard and the rules',
      'THE FLOOR: PRAAT 6.6.30' in _FLOOR and 'Generated scripts target Praat 6.6.30 or newer.' in _FLOOR
      and 'THE FLOOR: PRAAT 6.4.39' not in _FLOOR
      and 'The floor is Praat 6.6.30' in APP_F and 'The floor is Praat 6.4.39' not in APP_F
      and 'The floor is **Praat 6.6.30**' in _RULES_FLAT and '6.4.39 floor' not in _RULES_FLAT)
check('the version check states the floor in one sentence with no "needs" figure',
      'vc_floor = 6630' in APP_F
      and 'vc_floorText$ = "PraatGen writes scripts for Praat 6.6.30 or later."' in APP_F
      and 'comment: vc_floorText$' in APP_F and 'writeInfoLine: vc_floorText$' in APP_F
      and 'Everything in this script' not in APP_F and 'item(s) apply to your Praat.' not in APP_F
      and '"PraatGen writes scripts for Praat 6.6.30 or later."' in _RULES_FLAT
      and '{6439, 6462}' not in APP_F)
check('the script does not run below the floor or below any listed entry, with no Run anyway',
      'Below it the script does not run.' in APP_F
      and 'vc_clicked = endPause: "Quit", 1, 0 exitScript ()' in APP_F
      and 'Below any entry\'s minimum the script does not run either' in APP_F
      and 'a refusal is never suppressed' in APP_F
      and 'Run anyway' not in APP_F and 'vc_stops' not in APP_F
      and 'eml_version_check' not in APP_F and 'Check again next time' not in APP_F
      and 'vc_printed' not in APP_F and 'vc_printed' not in RULES
      and 'vc_url$ = "https://www.praat.org"' in APP_F and 'fon.hum.uva.nl/praat/"' not in APP_F
      and 'speech activity, Silero)"}' not in APP_F
      and "Below the floor the script doesn't run" in _RULES_FLAT
      and 'never refuses' not in _FLOOR and 'run anyway' not in _FLOOR
      and 'the script does not run.' in _FLOOR)
check('Appendix D section 6: energy is the default averaging method, with what to report',
      'DEFAULT FOR VOICE RESEARCH. Averages the squared pressure.' in APP_D
      and 'REPORT WITH EVERY LEVEL (hard)' in APP_D and 'the mouth-to-microphone distance' in APP_D
      and 'the calibration correction in dB, or "uncalibrated"' in APP_D
      and '"unweighted", since Praat applies none' in APP_D and 'the time span averaged' in APP_D
      and 'with "energy" selected' in APP_D)
_REFS = pkb_flat('praatgen_references_complete.md')
check('the reference list holds the two sound level sources',
      '10.1044/2017_JSLHR-S-17-0095' in _REFS and '10.1044/2018_AJSLP-17-0009' in _REFS
      and '8. Sound Level' in _REFS)
check('the delivery message offers a test run beside the test data offer',
      "\"If you'd like me to test it in my own copy of Praat, reply `/sandbox`.\"" in _RULES_FLAT
      and 'Reply `/testdata` for synthetic input files.' in _RULES_FLAT)
check('self-containment is stated without the plugin',
      'EML plugin installed' not in _RULES_FLAT and 'no plugin installation required' not in _RULES_FLAT
      and 'plugin path' not in _RULES_FLAT and 'with nothing beside it that the delivery' in _RULES_FLAT
      and 'plugin installed' not in pkb_flat('EML_PROCEDURE_GUIDE.md')
      and 'no plugin requirement' not in pkb_flat('EML_PROCEDURE_GUIDE.md'))
check('reference facts: matrix arithmetic, dialog row heights, Is interval tier, exitScript in a procedure',
      'It does not act as zero.' in pkb_flat('APPENDIX_B_FUNCTIONS.txt')
      and 'sets the dialog 520 pixels wide' in APP_F
      and 'gives 1 for an interval tier and 0 for a point' in pkb_flat('COMMANDS_TextGrid.txt')
      and 'Inside a procedure it stops the whole script' in pkb_flat('COMMANDS_Universal.txt')
      and 'is "energy", "sones" or "dB"' in pkb_flat('COMMANDS_Intensity.txt'))
check('Appendix D: the alternation warning has a threshold, and jitter is explained to a newcomer',
      'Warn when the ratio is 1.60 or below AND the file has 500 cycles or more.' in APP_D
      and 'Explain what jitter is only when the user asks or is new to it.' in APP_D
      and 'Never explain what jitter is' not in APP_D)
check('Appendix F: Standard resets only fields with a canonical default; state files are written in place',
      'resets each parameter field that has a canonical default to that default' in APP_F
      and 'A field like that starts at the value the user gave in the PRE-FLIGHT, and Standard returns it to that value.' in APP_F
      and APP_F.count('never passes through @emlGenerateUniquePath (RULES_CODE.md, Rule 27)') == 2
      and 'compiler' not in APP_F.lower())
with open(os.path.join(PKB, 'EML_PROCEDURE_INDEX.md'), encoding='utf-8') as f:
    INDEX = f.read()
with open(os.path.join(PKB, 'EML_PROCEDURE_REGISTRY.md'), encoding='utf-8') as f:
    REGISTRY = f.read()
import re as _re
_rows = set(_re.findall(r'^\| `@(eml\w+)` \|.*\| (?:public|internal) \|\s*$', REGISTRY, _re.M))
_names = set(_re.findall(r'\beml\w+', INDEX.split('\n## ', 1)[1]))
check('procedure index: names every procedure in the registry, the eml_ helpers included, and nothing else',
      len(_rows) > 600 and _rows == _names and 'eml_csvQuote' in _names and 'eml_fixed' in _names
      and "aren't listed" not in INDEX and 'every public procedure' not in RULES
      and 'Copy any procedure listed here, of either kind.' in ' '.join(INDEX.split())
      and 'PraatGen copies a procedure of either scope.' in ' '.join(REGISTRY.split()))
check('introduction: the Saving files paragraph sits before Your recordings; the short opening carries the folder line',
      f'{P.SAVING_FILES}\n\n**Your recordings.**' in B.introduction()
      and f'then these two lines,\neach as its own paragraph:\n\n"{P.FOLDER_LINE}"\n\n"{P.OFFER_LINE}"' in RULES
      and P.FOLDER_LINE == 'If you connect a folder to this conversation, I save the script and my working files '
                           'there as I work.')
check('script opening: one place gives the order (header, PITCH TRACKS, encoding line, version check)',
      RULES.index('### Script opening (hard)') < RULES.index('### Script header (hard)')
      and 'Every script opens with these parts, in this order:' in RULES
      and 'Placed here, it comes before every write in the script.' in FLAT
      and 'Nothing that creates an object or writes a file comes before part 4.' in FLAT
      and 'every run, at the place "Script opening (hard)" gives it, ahead of the version check: Praat keeps' in FLAT
      and 'directly before the check (RULES_CODE.md, "Script opening")' in ' '.join(APP_F.replace('#', ' ').split()))
check('checks before delivery: the reviewer gets each file as full text or by path',
      "Give it each file's full text in its prompt, or each file's path when the reviewer can read files." in FLAT
      and 'with the full text of each file, in its prompt' not in FLAT)

APP_E, GUIDE = pkb_flat('APPENDIX_E_SPECIAL_CHARACTERS.txt'), pkb_flat('EML_PROCEDURE_GUIDE.md')
check('pointers, run 59: the rule that states the need names the library procedure',
      'use `@eml_fixed: value, decimals` and print its `.result$`' in FLAT
      and 'Convert numbers with `string$()` or `fixed$()`.' not in FLAT
      and 'Pad a table cell with `@emlPadCell: text$, width`' in FLAT
      and 'run `@emlCheckSourceFile: path$` (APPENDIX_E Section 8)' in FLAT
      and "**A Table's columns.** A query on a column the Table doesn't have stops the script. Test with "
          '`@emlValidateTable: tableId, \"name1 name2\"`' in FLAT
      and 'Pad each cell with @emlPadCell: text$, width.' in APP_F
      and '@emlRemoveUndefined: values returns .result without the undefined entries, and @emlRange: values '
          'returns .min and .max' in APP_F
      and '@emlPGSaveInfoToFile: logPath$' in APP_F and 'writeFile: logPath$, info$' not in APP_F
      and 'fixed$ (minMeanF0, 1)' not in APP_F
      and '@emlCheckSourceFile: path$ scans a CSV as text before Praat reads it.' in APP_E
      and '@emlVibratoPitchSetup through @emlVibratoSummary; EML_PROCEDURE_GUIDE.md 5.6' in APP_D
      and 'read the frames with a vector command first' in GUIDE
      and 'A vector command first: `List values in all frames: unit$`' in GUIDE)

check('pointers, run 61: the remaining general helpers are named where the need is stated',
      '`@emlGraphsPitchWindowCheck: soundId, floor` makes the comparison and returns `.tooShort`' in FLAT
      and 'Print a p-value with `@emlFormatP: p`' in FLAT
      and '**Library procedures for vectors**, copied through the extract like any other:' in FLAT
      and '`@emlSortWithIndex` (`.sorted#`, and `.indices#`, the original positions)' in FLAT
      and "Praat's own `sort# ()`, `combine# ()` and `repeat# ()` cover plain sorting, joining and repeating." in FLAT
      and '@emlWrapText: text$, 56 returns .nLines and .line$ []' in APP_F
      and '@emlKeepChoice: chosenName$, fallbackIndex returns .idx' in APP_F
      and '@emlConfigMenu: val$, lo, hi returns .v' in APP_F and '@emlConfigFlag: val$ returns .v' in APP_F
      and 'The list is grouped by need. The library file follows in brackets.' in APP_F
      and all(g in APP_F for g in ('Folders, files and names', 'Reading input', 'Batch control',
                                   'Dialogs and settings', 'Info window and log', 'Summaries'))
      and 'In eml-batch-process.txt:' not in APP_F and '@emlPickFromMultiple' not in APP_F)
check('own procedures: Rule 34 covers them, the plan lists them, the stop adds late ones, the audit names them',
      "and before writing a procedure of the script's own or inline logic that formats, quotes, pads, wraps, "
      'parses, validates, sorts or summarizes, check whether an EML library procedure handles it:' in FLAT
      and "search the registry's Purpose column for two or three words of the job" in FLAT
      and '**Own procedures (hard).** Every procedure the script defines for itself has a row in the plan\'s '
          'Own procedures table (core CHECKPOINTS step 1)' in FLAT
      and 'An **Own procedures** table comes after them, with the columns '
          '`Procedure | What it does | Searched | Found`' in FLAT
      and "A procedure of the script's own that the plan didn't list goes on the list as your own choice" in FLAT
      and '6. List each procedure the script will define for itself in the Own procedures table' in FLAT
      and '✓ Procedure-first (34) — [each procedure the script defines for itself, with the registry words '
          'searched and what was found' in RULES
      and "The library's `@eml_csvQuote: text$` does it: its `.result$` is the text in double quotes with each quote "
          "inside it doubled, and the text itself unchanged. Don't type the quoting out by hand, and don't write a "
          "procedure of the script's own for it." in FLAT
      and "isn't used for these files" not in FLAT)
_out = open(os.path.join(PKB, 'eml-output.txt'), encoding='utf-8').read()
_q = _out[_out.index('procedure eml_csvQuote:'):]
_q = _q[:_q.index('endproc')]
_a = _out[_out.index('procedure eml_csvAppend:'):]
_a = _a[:_a.index('endproc')]
check('library: @eml_csvQuote quotes without folding and tests the whole cell for a number; the export folds first',
      'emlAsciiFold' not in _q and 'index_regex (.s$,' in _q and 'number (' not in _q
      and _a.count('@emlAsciiFold:') == 6 and _a.count('@eml_csvQuote: emlAsciiFold.result$') == 6)
check('review: the reviewer gets the procedure index and compares the Own procedures table with it',
      "When EML_PROCEDURE_INDEX.md is attached, compare each row of the plan's Own procedures table with it, and "
      "report a procedure of the script's own whose job a library procedure named there does, unless the row "
      'names that procedure and says why it was passed over.' in FLAT
      and '`BEST_PRACTICES_DRAWING.txt` when the script draws, and `EML_PROCEDURE_INDEX.md` when the script '
          'defines a procedure of its own.' in FLAT)
check('objects: Rule 4B names the mark and scope-close procedures',
      '**Library procedures for removing the script\'s objects.** `@emlObjMark` returns `.id`' in FLAT
      and '`@emlScopeCloseKeepVec: mark, keep#`' in FLAT and '`@emlScopeCloseKeepSel: mark`' in FLAT
      and '`@emlObjMark` and `@emlScopeClose` leave every object selected, so select again after either.' in FLAT)
check('audit check: it also requires the opening listing and the lint output, and --review-start the listing',
      'that a folder listing with file times and the script\'s name comes before the first item, and that the '
      'lint output is in the file, from its `PraatGen lint:` line to its `Tally:` line.' in FLAT
      and 'Then run the audit check once more with `--review-start` added after the file name: it blocks until '
          'that section holds the audit file\'s own row.' in FLAT)
check('lint: Rule 34 says what the Own procedures check does with a match',
      "A library procedure's body under another name blocks. A note names library procedures to answer "
      "for in the SELF-AUDIT's Procedure-first item" in FLAT)
_all_rows = set(_re.findall(r'^\| `@(eml\w+)` \|', REGISTRY, _re.M))
_named, _unknown = set(), set()
for _f in ([os.path.join(COWORK, 'src', n) for n in sorted(os.listdir(os.path.join(COWORK, 'src'))) if n.endswith('.md')]
           + [os.path.join(PKB, n) for n in sorted(os.listdir(PKB))
              if n.startswith(('APPENDIX_', 'BEST_PRACTICES_')) or n == 'EML_PROCEDURE_GUIDE.md']):
    with open(_f, encoding='utf-8') as _fh:
        for _m in _re.finditer(r'@(eml\w+)(\*?)', _fh.read()):
            _n = _re.sub(r'^eml(?:AltPG|PG)', 'eml', _m.group(1))
            if _m.group(2) or _n == 'eml':
                continue
            (_named if _n in _all_rows else _unknown).add(_n)
# Two names are allowed outside the registry: the guide names @emlDrawLMMForest as not shipped,
# and the EGG best-practices file names @emlEggSpectralThreshold as withdrawn.
check('procedure names: every procedure a rule, an appendix or the guide names is in the registry; '
      f'{len(_named)} of {len(_all_rows)} are named',
      _unknown <= {'emlDrawLMMForest', 'emlEggSpectralThreshold'} and len(_named) > 140, sorted(_unknown))
_batch = open(os.path.join(PKB, 'eml-batch-process.txt'), encoding='utf-8').read()
_appf = ' '.join(' '.join(_s.lstrip('#') for _s in open(os.path.join(PKB, 'APPENDIX_F_UX_STANDARDS.txt'), encoding='utf-8').read().splitlines()).split())
check('table rows: the library has @emlNumberCell and @emlInfoRow, and the rules name both',
      'procedure emlNumberCell: .value, .decimals, .missing$' in _batch
      and 'procedure emlInfoRow: .cells$#, .widths#' in _batch
      and 'use `@emlNumberCell: value, decimals, missing$`: its `.result$` is `missing$` for an undefined value '
          'and the `@eml_fixed` result otherwise.' in FLAT
      and 'Print a row of an Info window table with `@emlInfoRow: cells$#, widths#`' in FLAT
      and "Don't write a procedure of the script's own for either job." in FLAT
      and '`@emlNumberCell: value, decimals, missing$` writes that form for an undefined value' in FLAT
      and 'Print each padded row with @emlInfoRow: cells$#, widths#.' in _appf
      and '@emlPGInfoRow: { fileName$, jitterCell$, shimmerCell$ }, widths#' in _appf
      and {'emlNumberCell', 'emlInfoRow'} <= _named)
check('registry: every row has a purpose', '(see source header)' not in REGISTRY)
check('guide: names the whole-figure procedure for each graph type, the tests it had not routed and '
      'the one-call analyses',
      all('@' + _n in GUIDE for _n in (
          'emlDrawHistogram', 'emlDrawBoxPlot', 'emlDrawBarChart', 'emlDrawGroupedViolin',
          'emlDrawGroupedBoxPlot', 'emlDrawTimeSeries', 'emlDrawTimeSeriesCI', 'emlDrawSpaghettiPlot',
          'emlDrawF0Contour', 'emlDrawWaveform', 'emlDrawSpectrum', 'emlDrawLTAS', 'emlDrawTitle',
          'emlDrawGridlines', 'emlWelchAnova', 'emlGamesHowell', 'emlBrownForsythe', 'emlShapiroWilk',
          'emlCohenDz', 'emlHodgesLehmannTwoSample', 'emlHodgesLehmannPaired', 'emlTTestInterval',
          'emlPearsonFisherInterval', 'emlOLSInfluence', 'emlQuartiles', 'emlPercentile',
          'emlRunDescriptiveAnalysis', 'emlRunNormalityAnalysis', 'emlRunTwoGroupAnalysis',
          'emlRunPairedAnalysis', 'emlRunAnovaAnalysis', 'emlRunKruskalWallisAnalysis',
          'emlRunTwoWayAnalysis', 'emlRunCorrelationAnalysis', 'emlRunRegressionAnalysis'))
      and 'Verified in standalone scripts on Praat 6.4.39, 4 Dec 2026.' in GUIDE
      and 'it appends to the Info' in GUIDE and 'to clear and start' not in GUIDE
      and len(_named) > 200, len(_named))
_capitals = [_m.group(1) for _m in _re.finditer(r'^\| `@(eml\w+)` \| ([^|]*?) \| ', REGISTRY, _re.M)
             if _m.group(1) in _named and _m.group(2).strip().upper() == _m.group(2).strip()
             and len(_m.group(2).strip()) > 8]
check('registry: no purpose is a section title in capitals for a procedure the rules or the guide name',
      not _capitals, _capitals)

_sentences = [s for p in re.split(r'\n\s*\n', RULES)
              for s in re.split(r'(?<=[.!?])\s+', re.sub(r'\s+', ' ', p))]
check('no rule about a subagent or the review says "Opus or higher"',
      not [s for s in _sentences if 'opus or higher' in s.lower()
           and re.search(r'subagent|review', s, re.I)])
_same = "this session's own Opus model, the same Opus model and version that runs this PraatGen session"
check('the review and script subagents are limited to the session\'s own Opus model in every instance',
      re.sub(r'\s+', ' ', RULES).count(_same) == 8
      and 'The session never starts a subagent on a model above Opus.' in re.sub(r'\s+', ' ', RULES)
      and 'review not run: session not on Opus' in re.sub(r'\s+', ' ', RULES))

_guide = read('skills', 'praatgen', 'pkb', 'BEST_PRACTICES_PLUGIN_ARCHITECTURE.txt')
check('every procedure PraatGen writes takes emlPG, emlAltPG or emlNewPG',
      'Every procedure PraatGen writes takes one of three prefixes (hard).' in RULES
      and '`@emlAltPGPitchArgsFAC`' in RULES and '`emlNewPGSummarizeVowels`' in RULES
      and 'Changed from @' not in RULES
      and 'PRAATGEN PROCEDURE NAMES: emlPG, emlAltPG, emlNewPG' in _guide
      and 'RESERVED PREFIX' not in _guide and 'Changed from' not in _guide)

_flat = re.sub(r'\s+', ' ', RULES)
for _what, _phrases in [
    ('the reviewer skips verified library copies and changes no file',
     ['except the library copies named below as verified', 'Tell it which library copies to skip',
      'Change no file.', 'The main session makes every fix; the reviewer changes no file.']),
    ('a finding is one of five kinds and gives the fix the rules require',
     ['a line would stop the script with an error; or code doesn\'t do what the plan says',
      'the fix the rules require, citing the rule or reference file that sets it',
      'and tell it which library copies to skip, as for the review',
      'with the second-check entry after it when the review had findings',
      'Among fixes that meet every rule, give the one that changes the least code.']),
    ('a fix touches only its lines and the session writes a change list',
     ['`<name>_reviewed_v<version>.praat`', 'Never rewrite, reorganize, rename or move code that no finding names.',
      'This limit applies to fixes for review findings only.', 'under "Change list"']),
    ('the session stops instead of skipping a finding, in AUTO too',
     ['never ask the user whether one is worth fixing, and never deliver with a finding unfixed unless the user',
      'This stop holds in AUTO.', 'still apply in AUTO']),
    ('the second check runs on the fixes and ends at a stop',
     ['### Second-check prompt (use word for word)', '--second-check-start',
      'Report a difference that isn\'t on the change list as "Unlisted change"',
      'Start no third check without the user\'s go.', 'rerun the tests already run before the fixes, and add none']),
    ('in /debugging, approval of each fix replaces the stop and the second check still runs',
     ['the user\'s approval takes the place of the review stop', 'in DEBUGGING too']),
    ('subagent task names start with the model',
     ['Name each subagent\'s task with its model first']),
    ('testing outside /sandbox asks permission first',
     ['user turns on with the `/sandbox` command', 'ask the user\'s permission in plain words before installing or running Praat']),
    ('PraatGen asks for a folder and sends every file in the chat',
     ['When a script task starts with no folder connected, ask for one',
      'Send every file in the chat, also when it is saved in the connected folder.',
      'Either way, I send each file in the chat.']),
    ('the rules govern how the work is run, memory is no source, and the browser is off limits',
     ['or how the work is run (subagents and their models, review rounds, testing',
      'A memory about PraatGen, its rules or its benchmark is never a source',
      'Never use the user\'s web browser, or control their computer']),
]:
    check(_what, all(p in _flat for p in _phrases), [p for p in _phrases if p not in _flat])
check('the retired review wording is gone',
      'Fix only faults against the approved plan' not in _flat
      and 'ask for one only when the task gains from it' not in _flat
      and 'Without one, I send each file in the chat.' not in _flat)

check('memory: a saved preference is checked against the rules and named when followed; '
      'every entry PraatGen saves is scoped to PraatGen',
      all(p in _flat for p in [
          'A saved memory or preference is the user\'s general context; it is not a PraatGen rule.',
          'Where they conflict, the rules win. Where the rules say nothing, follow it and tell the user in one line '
          'which saved preference you\'re following.',
          'Begin every entry with "In PraatGen sessions only:" so it doesn\'t apply to other work.',
          'for example "Noted for PraatGen sessions only."']))

failed = [n for n, ok in RESULTS if not ok]
print(f'\n{len(RESULTS) - len(failed)} of {len(RESULTS)} checks passed')
sys.exit(1 if failed else 0)
