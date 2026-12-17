<picture>
<source media="(prefers-color-scheme: dark)" srcset="brand/praatgen-wordmark-reverse.svg">
   <img alt="PraatGen" src="brand/praatgen-wordmark.svg" width="360">
</picture>

# EML PraatGen

**Expert help with study design, measurement selection, and signal analysis for voice research and clinical measures in Praat.**

## [Download the latest release](https://github.com/embodied-music-lab/PraatGen/releases/latest)

**Which version you need.** This page is PraatGen 3.1.29, a plugin for the Claude app. For PraatGen in a Claude project in the older format, use [release 2.2.7](https://github.com/embodied-music-lab/PraatGen/releases/tag/v2.2.7).

Please send feedback to [office@embodiedmusiclab.com](mailto:office@embodiedmusiclab.com).

**Author:** Ian Howell, Embodied Music Lab — [www.embodiedmusiclab.com](http://www.embodiedmusiclab.com)  
**Development:** Prompt engineering and code generation in collaboration with Claude (Anthropic)  
**Version:** 3.1.29  
**Release:** 17 December 2026  
**License:** Part of EML PraatGen GPL-3.0-or-later — Ian Howell, Embodied Music Lab

PraatGen is not affiliated with Praat.

---

## What PraatGen is

PraatGen is a Claude plugin that closes the distance between a question about voice and a working tool that answers it. It guides you through a process that will challenge you, teach you about voice research and measurements, help you to explore Praat and maximize its capabilities, and generate durable scripts, plugins, and complex workflows that ensure you can create repeatable analyses tailored to each project.

While it is helpful to have domain knowledge about the signals you will bring into Praat, no Praat scripting experience is required. In fact, do not try to *think* like Praat. Praat has an object-oriented hierarchy; commands are connected to specific object types rather than organized by tasks or outcomes. Some of the most advanced and useful built-in functions are hidden in the menus by default, so it is likely that you do not even know what Praat is capable of.

Ask PraatGen questions. Push it to do what you want, not what you currently know how to do. In fact, you can ask it to do what you *wish* you knew how to do. Want to validate by generating confidence images of every nth measurement? Great. Ask it to wireframe the layout of any Picture window output. Create animations in the Demo window. Ask it to make art, or to imagine beautiful and elegant presentations of your data. PraatGen rewards divergent thinkers.

## What problem PraatGen addresses

Although PraatGen will maximize the capacity of any level of researcher to write accurate analysis code customized to their workflows, voice practitioners (Vocologists, singers and voice teachers, SLPs) are especially well served by it. They tend to have great questions and a firsthand knowledge of what the field needs to explore. However, the knowledge needed to get a research study started stops most practitioners before they begin. The field's standing answer is access to a collaborating scientist. I think that access largely does not exist. Those scientists are already mentoring their own students, and they collaborate with people who already understand enough that no mentoring is needed. Imagine a voice scientist who wanted to understand more about how to sing and what the process of that training is like. It would be nonsensical to suggest they go "collaborate" with someone on a conservatory faculty. It is the wrong scale of response for what someone in that position needs to get started. Researchers who do get started often spend more time extracting data manually from software that was not designed for batch processing than they do on their questions. Everything that can be measured with pointing and clicking can be significantly accelerated with computational approaches. Simply using computers to assist in measurement and analysis can mean a shift from case study to pilot or pilot to large-n samples.

With PraatGen, the questions you ask in the studio and the clinic become questions you can investigate. Analysis workflows come together in less time. The scripts you deliver are ones other people can run and share. Work that would have left Praat stays in Praat, because PraatGen shows what Praat is actually capable of.

PraatGen helps with any step of the research process, including:

**Study design.** PraatGen works out with you whether your question is answerable as posed, what you need to record, and what the design has to control for.

**Measurement selection.** PraatGen tells you which measures address your question and which parameters the published conventions require. It applies canonical settings without asking you first. It warns you when a stated range crosses a convention. The output records any deviation you ask for.

**Reading the results.** PraatGen helps you read the signals themselves. It also helps with the measurements extracted from them, which is a separate problem.

**Figures and statistics.** The scripts PraatGen writes produce publication-ready figures and run the statistics your design calls for. All of it happens inside Praat. PraatGen doesn't leave the Praat work environment unless Praat is actually incapable of the task.

**The tool you keep.** PraatGen writes a Praat script or a full plugin, reviews it independently, tests it in a running Praat, and delivers something that runs on your own machine without the AI.

PraatGen does all of this while prioritizing fast, elegant, accurate code, aesthetically-pleasing and accessible figures, and the quality of the end user's experience.

## Who built it

Ian Howell (hi) built PraatGen. He is an associate professor of vocal pedagogy and a vocology researcher. The measurement conventions PraatGen holds to, the sequence it works in, and the command knowledge it verifies against were built by him. Each one carries a judgment about what matters in voice measurement and how a project should be organized. When PraatGen tells you which measure addresses your question, you are drawing on those judgments.

## How it runs

A master prompt governs PraatGen's behavior through pre-verification gates, so an AI model that might bungle its way through a sparsely documented language like Praat's will be forced to slow down and methodically verify everything it tells you. PraatGen checks every command against its own reference files before writing code, stops for your approval at the command plan, and runs an independent review of the finished script by default. You need no API key, no local installation, no command line, and no Praat scripting experience.

---

## Requirements

- **Claude Pro or higher account.** PraatGen can burn tokens quickly on complex projects; for serious code production, a Max or Ultra plan is recommended. On a Team or Enterprise plan, the organization owner's "User-created skills" setting can hide the option to add a plugin.
- **Other AI options:** As of mid-2026, no other frontier model accommodates the modular design of PraatGen. Use with ChatGPT, Gemini, etc. is untested and unsupported — no guarantees. A port to OpenAI's GPT is in progress. PraatGen is structured to work within Claude's plugin and skill framework. All LLMs are not equal in training or their harnesses. PraatGen's structure will NOT work if ported directly over to another LLM, if the PKB is flattened, or if the master prompt instructions are fed in once. If you would like to work on a port reach out and I'll be happy to answer structural questions. Any errors arising from off-label use are to be expected.
- **Claude model:** Claude Opus 5 is the current recommendation. Opus 5.5 works; watch for over-agentic behavior. Opus 4.8 down to 4.6 (with Extended Thinking) works if you want to conserve tokens. Sonnet and Haiku are not supported. See "Choosing a model" below.
- **Claude modality:** PraatGen runs as a plugin in the Claude app, in conversations and Cowork tasks. To work with your own folders, it needs a conversation linked to your computer through the Claude desktop app. It can't start in an incognito chat, which has no file tools. PraatGen isn't recommended in Claude Code or in the new Code-based Projects. It reaches a good result there but uses far more tokens.
- **Praat:** Version 6.6.30 or later. A script PraatGen writes doesn't run on an older Praat: it shows the version it was written for and where to update. Sandbox Mode installs 6.6.30 (pinned) in Claude's own workspace. No PraatGen feature requires 7.0.02 or later. Praat 7.0.02 and later add a security feature that slows development: a script that writes a file or runs a system command stops to ask your permission, each run. Anything that runs on 6.6.30 also runs on the current version. Direct downloads for 6.6.30: [Mac](https://www.fon.hum.uva.nl/praat/praat6630_mac.dmg), [Windows](https://www.fon.hum.uva.nl/praat/praat6630_win-x64v3.zip) ([ARM](https://www.fon.hum.uva.nl/praat/praat6630_win-arm64.zip)), [Linux](https://www.fon.hum.uva.nl/praat/praat6630_linux-x64v3.tar.gz).

### Choosing a model

The model is a variable — keep the one you're using in mind.

- **Opus 5** is the current recommendation and the ceiling.
- **Opus 5.5** works. Watch for over-agentic behavior: it can tend to make decisions that PraatGen should put to you. Evaluation of this model is ongoing.
- **Opus 4.8** also performs well.
- **Opus 4.7** is fine but more agentic by default; it wants to take initiative. That suits large-scale refactors with `/auto` and `/sandbox`, but in close collaborative work watch that it doesn't run ahead of your decisions. Superseded by Opus 5.
- **Opus 4.6 + Extended Thinking** is the original development-and-validation baseline for PraatGen and remains solid, particularly if you are token-conscious.
- **Sonnet and Haiku are not supported.** Simple scripts may succeed, but command-verification reliability decreases with complexity and silent failures are possible.

**A note on thinking and effort.** Extended thinking as a user-facing on/off toggle was retired in Opus 4.8. On 4.6/4.7, where the toggle still exists, PraatGen will tell you during pre-flight when you can safely turn thinking off. On 4.8 and later, the same pre-flight and Phase 3B assessments read as effort guidance instead — and that guidance is provisional, so take it as a starting point rather than a rule:

- Currently there does not appear to be an advantage to setting effort higher than the default ("high").
- Setting it higher can actually derail a project, largely through context exhaustion.
- There is some evidence that effort may be set lower once the command plan is established.

Please experiment with this setting and find what works best for your own workflows. As better evidence accumulates this guidance will get sharper.

---

## Setup

### 1. Install PraatGen

Download [`praatgen.plugin`](https://github.com/embodied-music-lab/PraatGen/releases/latest/download/praatgen.plugin) from [the latest release](https://github.com/embodied-music-lab/PraatGen/releases/latest). In Claude, go to **Customize > Plugins > Add > Upload plugin** and choose the file. An uploaded copy doesn't update itself: for a newer release, download it and upload it again.

**Coming soon: the marketplace.** PraatGen will be installable from the marketplace, with automatic updates.

### 2. Choose the model

Choose Opus 5 in the conversation's model menu.

### 3. Start PraatGen

Type `/praatgen`, or ask for PraatGen by name. If Claude suggests PraatGen, say yes to start it.

### 4. Link your computer

> Linking this conversation to your computer lets me work with your folders directly. To link it, open the + menu in the message box, choose Devices, and pick your computer. The Claude desktop app has to be open on that computer.

### 5. Turn PraatGen off

> To turn PraatGen off, type `/off` in any message. I'll stop reading and applying my rules for the rest of this session, so ordinary conversation costs nothing extra. To turn me back on, type `/praatgen`.

---

## How to Use PraatGen

### The Basic Workflow

**A real session, from the task to the delivered script (time lapse, 2 minutes):**

https://github.com/user-attachments/assets/be40f76c-4e30-4946-a103-0204f1fcb8d4

0. **Verify your model and settings:** Opus 5 recommended (4.8 down to 4.6 with Extended Thinking fine for conserving tokens — see "Choosing a model"). Default effort ("high") is a sensible starting point; see the note on thinking and effort.

1. **Describe your task.** PraatGen asks for four things:
   - What should the script accomplish?
   - What objects are open when the script runs?
   - What information does the script need from the user?
   - What should remain when the script finishes?

   If you name a task in your first message, PraatGen restates it and offers to go straight to the PRE-FLIGHT. If you open with a question, it asks whether to build a script or talk it over in scaffold.

2. **Review the pre-flight.** PraatGen verifies it has the right references loaded and flags any ambiguities. It notes a model tier and, where relevant, thinking or effort settings. You approve this step or raise concerns.

3. **Reply EXECUTE (or GO).** PraatGen sends you its command plan, with the reference file that verifies each command, and a one-line complexity note. On 4.6/4.7 the note says whether to keep Thinking on; on 4.8+ it says whether a lower effort setting may serve. Then it stops. Review the plan, correct it if you need to, and reply GO again for the code. (With `/auto` there's no stop.)

4. **Checks before delivery.** PraatGen runs its linter on the script and fixes what it finds. A fresh Opus reviewer also checks the script against the code rules and clinical defaults, PraatGen fixes each finding, and a second Opus check confirms the fixes. The SELF-AUDIT, sent as a file with the script, shows you the linter output and the reviewer's result, or says which check didn't run and why.

5. **Test in Praat.** PraatGen delivers the script as a downloadable `.praat` file rather than a code block — open it in Praat's script editor and run it. (The file matters: copying source out of a rendered code block can substitute curly quotes and en-dashes for the plain characters Praat needs.) If it works, you're done. To have PraatGen test the script first in its own copy of Praat, reply `/sandbox`.

6. **Report errors if any.** Paste the exact error message (with line number) and tell it you are debugging. PraatGen diagnoses before changing code — no guesswork fixes. You can also screenshot errors; Claude can read the images.

### Modes

Type a mode's command in place of your task or before it. Modes combine except where noted. Each command is in the / menu. Beside them there, `/off` turns PraatGen off, and `/verify` has PraatGen check its state against its saved files. The menu also holds `/standard`, `/fix`, `/handoff`, `/continue`, and `/testdata`, and PraatGen tells you when each one applies.

**A scaffold session (3 minutes 26 seconds):**

https://github.com/user-attachments/assets/5a9f13db-038c-4b46-9dea-905563cd1ae7

- **`/scaffold`** — collaborative design review *before* any code. PraatGen walks through the proposed workflow, GUI design, object lifecycle, and edge cases for your approval. While scaffold is on, PraatGen doesn't reread its rules on discussion turns; tell it when to leave scaffold, and it reads the rules and checks the design against them. Best for batch pipelines, multi-panel figures, and clinical analysis chains.
- **`/codeblock`** (experimental) — for a task of limited scope, with no batching, procedures, files, drawing or object removal. It works on any objects you have open or selected, such as a Sound and its TextGrid. PraatGen skips the plan, audit and review of the full workflow, reads a short set of rules on every turn, checks every command against its command files and runs its linter on the code. The code opens with comment lines crediting EML PraatGen by Ian Howell and the model that wrote it, and saying where to send feedback. When a task needs batch processing, a procedure, removing an object, TextGrid boundary edits, files or folders, drawing, a computed value or a command outside the command files, PraatGen offers the full workflow instead. `/codeblock` combines only with `/nointro`.
- **`/debugging`** — strict targeted-fix mode. Requires your approval for any change, declares the scope of each fix as a binding contract, and avoids elective refactoring. Use this for errors and refactors.
- **`/sandbox`** — makes PraatGen test every script in its own copy of Praat before delivering it, including running the script through its real dialogs. PraatGen can install Praat in any session when it needs to check something; `/sandbox` makes testing required. It downloads the pinned Praat 6.6.30 from Praat's GitHub releases, since the Praat website hosts only current builds. It never asks you to change network or environment settings. If GitHub is refused too, PraatGen offers a manual-upload fallback.
- **`/noreview`** — skips the independent check before delivery. By default a fresh Opus reviewer reads the code rules and the clinical defaults and checks the script's clinical parameters, pitch limits, file output, dialogs, drawing and task coverage. `/noreview` is faster. You can add it in any message up to the GO for code.
- **`/auto`** — suppresses the approval gates and intermediate status reports for batch work: task lists, multi-file refactors, or known sequences of changes. PraatGen executes the whole list and delivers once at the end, with a handoff document. Reply `/standard` to restore normal gating.
- **`/nointro`** — put this in your *first* message to skip the opening menu. PraatGen goes straight to PRE-FLIGHT if you have supplied the four items (task, starting state, inputs, outputs), and otherwise asks only for what is missing. It suppresses the greeting and nothing else — every rule still applies.
- **`/off`** — To turn PraatGen off, type `/off` in any message. I'll stop reading and applying my rules for the rest of this session, so ordinary conversation costs nothing extra. To turn me back on, type `/praatgen`.
- **`/verbose`** and **`/sparse`** — PraatGen runs sparse by default: compressed pre-flights, command plans, and self-audits to conserve tokens. Reply `/verbose` at any execution gate for fully expanded output, and `/sparse` to return to compressed. This affects scaffolding only; code, deviation justifications, and debugging hypotheses are never compressed.

**Composition examples:** `/sandbox` with `/auto` (install Praat, work through a task list autonomously, test as it goes, deliver once), `/sandbox` with `/debugging` (strict debugging with empirical verification on hand), `/scaffold` with `/sandbox` (collaborative design with empirical checks), `/auto` with `/noreview` (autonomous work without the independent check). `/auto` and `/debugging` are mutually exclusive; if a bug surfaces during an `/auto` run, PraatGen applies debugging discipline to that one item, then resumes.

### Work survives a long session: the output folder

**PraatGen writes as it goes.** Each step leaves a file: the plan (`<name>_plan.md`, with an unedited copy as sent, `<name>_plan_sent.md`), the script, the linter output (`<name>_lint.txt`) and one audit per script version (`<name>_audit_v<version>.md`). The current script, test results, and open items are kept in its output folder and updated in the same turn as the work that changed them — not held in the conversation to be restated later. The folder survives both a context compaction and a page reload, so there is always a current copy to come back to that does not depend on anything being remembered.

You get the finished script as a downloadable `.praat` file. That delivery is for you; the folder is what PraatGen reads back from. You can ask for anything in it at any point.

### When you see "compacting", or after a reload or error: `/verify`

Long conversations get **compacted** — Claude replaces the earlier part of the conversation with a summary, and you see the word "compacting" while it happens. Sessions also get interrupted: an error telling you to reload the page, a response that fails partway and regenerates, a long gap before you come back. In any of these, work rebuilt from memory can quietly lose corrections you already made.

**Type `/verify`.** PraatGen re-reads what is actually saved in its output folder — the current script, notes, open items — and reports where that disagrees with its own recollection, before touching anything. The saved file wins: it reconciles by reading, and never regenerates delivered work from memory. In Sandbox Mode it also checks whether its Praat environment is still alive, since a reload can coincide with the container being recycled.

Use it whenever you are unsure what landed. After a compaction, PraatGen runs the same check by itself as soon as it sees the summary, before anything else.

### Tips for Best Results

- **Be specific about your starting state.** "I have a Sound and TextGrid open" is much better than "I have some files."
- **State your output format.** "Results in the Info window as a tab-delimited table" vs. "save to CSV" produce different scripts.
- **Mention your voice type or analysis context.** PraatGen adjusts pitch-tracking parameters for speech vs. singing, and clinical vs. research contexts. (Singing above ~C4, in particular, needs a raised pitch ceiling/top — tell it the range.)
- **Paste exact error messages.** Include the line number. PraatGen's debugging protocol depends on precise error information.
- **Verify everything.** Ask PraatGen to review scripts it provides and to look for errors or inelegant solutions. Some projects are large enough that it makes sense to spend a session planning, take a handoff document, and write the code in a fresh session.
- **Accessible color palettes.** When generating multi-color figures, PraatGen asks if you want an accessible palette (Okabe-Ito, safe for color-vision deficiency). The exact RGB values are loaded from the PKB, not approximated. B/W with line-style redundancy is also available.

---

## What's in the Box

### Top-level files

| File | Purpose |
|------|---------|
| `.claude-plugin/marketplace.json` | The file a marketplace install will read. The marketplace route isn't set up yet. |
| `plugin/` | The built plugin the app installs: `.claude-plugin/plugin.json`, `README.md`, `skills/praatgen/` (`SKILL.md`, `PRAATGEN_RULES_FULL.md`, `TOOL_PRAATGEN_LINT.py` and `pkb/`), and one folder per mode command in `skills/`. |
| `src/` | The sources of `PRAATGEN_RULES_FULL.md`: the core (`MASTER_PROMPT_CORE_v17_0_0.md`) and the six `RULES_*.md` files. Edit these, then rebuild with `tools/build_rules_full.py` and `build/build_plugin.py`. Master Prompt content version: 18.1.16. |
| `pkb/` | The reference files, the built rules files `PRAATGEN_RULES_FULL.md` and `PRAATGEN_RULES_CODEBLOCK.md` and the linter zip `TOOL_PRAATGEN_LINT.zip`: the sources the plugin copies. |
| `tools/` | The rules-file, linter and registry builders, the linter source, and the maintenance checks. |
| `build/` | `build_plugin.py` builds `plugin/`, `praatgen.plugin` and the marketplace file. `phrases.py` holds every user-facing phrase. |
| `tests/` | Tests for the built plugin and the usage log. |
| `usage_log/` | A token-usage logger for the maintainer. It isn't in the released plugin. |
| `PROJECT_INSTRUCTIONS.txt` | The start of the skill's `SKILL.md`, to which `build/build_plugin.py` adds how PraatGen starts, its commands and the off rule. It tells PraatGen to read `PRAATGEN_RULES_FULL.md` in full at the start of every turn, except on scaffold discussion turns and in codeblock mode, which reads `PRAATGEN_RULES_CODEBLOCK.md` instead. |
| `brand/` | The PraatGen wordmark files this page shows, and the plugin's icon. |
| `README.md` | This file. |
| `RELEASE_NOTES_3.0.0.md` | What changed in this release and the upgrade notes. Read the upgrade notes before replacing an existing installation. Also published as the body of the v3.0.0 GitHub Release. |
| `MAINTENANCE.md` | Checks for the maintainer, not for a generating session. |
| `UPSTREAM_CORRECTIONS.md` | EML library corrections found from PraatGen, for reconciliation against the live plugin. Maintainer-only. |
| `LICENSE` | GPL-3.0-or-later. |

### Project Knowledge Base (PKB)

The `pkb/` folder contains the verified reference files. These are PraatGen's source of truth — Claude checks commands and functions against these files rather than relying on its training data, which is unreliable for Praat syntax.

**Command references** — Verified syntax for every command PraatGen generates:

| File | Coverage |
|------|----------|
| `COMMANDS_Sound.txt` | Sound creation, queries, modification, conversion, drawing |
| `COMMANDS_TextGrid.txt` | TextGrid creation, queries, modification, drawing |
| `COMMANDS_Pitch.txt` | Pitch analysis and queries |
| `COMMANDS_Formant.txt` | Formant analysis and queries (Formant, FormantPath, FormantModeler) |
| `COMMANDS_Intensity.txt` | Intensity analysis and queries |
| `COMMANDS_Spectrum.txt` | Spectrum analysis |
| `COMMANDS_Spectrogram.txt` | Spectrogram analysis and painting |
| `COMMANDS_Harmonicity.txt` | Harmonicity (HNR) analysis |
| `COMMANDS_PointProcess.txt` | PointProcess, jitter, shimmer |
| `COMMANDS_PowerCepstrogram.txt` | Cepstral analysis and CPPS |
| `COMMANDS_Table.txt` | Table creation and manipulation |
| `COMMANDS_Strings.txt` | Strings objects and file lists |
| `COMMANDS_Manipulation.txt` | Pitch/duration resynthesis |
| `COMMANDS_PitchTier.txt` | PitchTier objects |
| `COMMANDS_IntensityTier.txt` | IntensityTier objects |
| `COMMANDS_DurationTier.txt` | DurationTier objects |
| `COMMANDS_AmplitudeTier.txt` | AmplitudeTier objects |
| `COMMANDS_FormantGrid.txt` | FormantGrid objects |
| `COMMANDS_Ltas.txt` | Long-term average spectrum |
| `COMMANDS_Matrix.txt` | Matrix commands verified in the sandbox |
| `COMMANDS_LongSound.txt` | LongSound objects |
| `COMMANDS_Electroglottogram.txt` | EGG analysis |
| `COMMANDS_SpeechRecognizer.txt` | Whisper ASR and speech recognition |
| `COMMANDS_SpeechSynthesizer.txt` | eSpeak synthesis, forced alignment, IPA transcription, KlattGrid |
| `COMMANDS_Editor.txt` | Editor scripting: `editor:`/`endeditor`, mute channels, display/analysis configuration, cursor and selection queries |
| `COMMANDS_DemoWindow.txt` | Demo window interactive applications |
| `COMMANDS_PictureWindow.txt` | Picture window drawing commands |
| `COMMANDS_Universal.txt` | Commands common to all object types |

**Appendices** — Specialized references:

| File | Purpose |
|------|---------|
| `APPENDIX_B_FUNCTIONS.txt` | All Praat scripting functions — rebuilt from the official Praat Functions manual page + `Formula.cpp` source verification |
| `APPENDIX_C_GUI.txt` | Form and dialog syntax (`form`/`endform`, `beginPause`/`endPause`) |
| `APPENDIX_D_CLINICAL_DEFAULTS.txt` | Clinically validated parameter sets for voice analysis |
| `APPENDIX_E_SPECIAL_CHARACTERS.txt` | Special-character encoding for Picture/Demo window text, and how Praat writes and reads text in CSV files, encoding included |
| `APPENDIX_F_UX_STANDARDS.txt` | UX standards for script dialogs, file output, and batch processing |

**Verification and capability references:**

| File | Purpose |
|------|---------|
| `PRAAT_VERSION_FLOOR.txt` | The Praat 6.6.30 version floor and what older builds do differently |
| `PRAAT_DEFINITIVE_CATALOGUE_PART1.txt`, `PRAAT_DEFINITIVE_CATALOGUE_PART2.txt` | The catalogue, in two parts so each reads in full in the Claude app. Complete Praat capability inventory — 136 object types, 3,300+ registered commands (2,536 single-class + 405 cross-class + 364 menu), 365 Formula engine functions — extracted from v6.4.62 source code. The capabilities check: whether Praat can do something and which command does it. The last fallback for verification, never the source for arguments; carries a staleness banner and known-gap list. |
| `WHITELIST_CURRENT.txt` | Recently verified commands not yet merged into the primary references |

**Drawing and methodology references:**

| File | Purpose |
|------|---------|
| `BEST_PRACTICES_DRAWING.txt` | Mandatory drawing patterns: Sound+TextGrid, viewport-before-save, stereo guard, text-label safety, spectrum/Ltas/PowerCepstrum axis alignment, accessible color palette (Okabe-Ito exact RGB) |
| `BEST_PRACTICES_CONFIDENCE_FIGURES.txt` | Guidelines for publication-quality statistical figures |
| `BEST_PRACTICES_DEMO_WINDOW.md` | Demo window layout, font-state, viewport, and animation best practices |
| `BEST_PRACTICES_EGG_CONTACT_QUOTIENT.md` | Contact quotient from EGG: the three CQ methods and when each is valid, EGG signal-to-noise measurement, method selection by phonation task, and the mandatory segfault guard. Co-loads with `COMMANDS_Electroglottogram.txt` |
| `BEST_PRACTICES_AUTO_TEXTGRID_ANNOTATION.md` | Automatic TextGrid annotation, VAD-based segmentation, speech-to-text pipelines |
| `BEST_PRACTICES_PLUGIN_ARCHITECTURE.txt` | Plugin setup, menu/action registration, include-path resolution, conflict guards, naming registers, packaging and the install folder name |
| `EML_PROCEDURE_GUIDE.md` | Methodology rules, test-selection logic, graph-type routing, script-generation/flattening model |
| `EML_PROCEDURE_REGISTRY.md` | Master index of the EML library procedures and which source file contains each |
| `EML_PROCEDURE_INDEX.md` | The name of every procedure in the EML library |

**EML procedure source files** — Verified implementations that PraatGen reads as algorithmic templates. PraatGen emits flat, self-contained scripts inspired by these procedures — no `include` directives, no companion files:

| File | Coverage |
|------|----------|
| `eml-graph-procedures.txt` | Drawing core: adaptive theming, color palette, axes, gridlines, violin/box primitives, stereo handling |
| `eml-draw-procedures.txt` | Draw orchestrators: F0 contour, waveform, spectrum, LTAS, time series, bar, violin, box, scatter, histogram |
| `eml-annotation-procedures.txt` | Stats-to-graph bridge, brackets, comparison matrix |
| `eml-core-utilities.txt` | Vector operations: ranking, sorting, subsetting, z-scores, binning |
| `eml-core-descriptive.txt` | Descriptive statistics: mean, median, SD, quartiles, skewness, kurtosis, CI, Shapiro-Wilk |
| `eml-extract.txt` | Table and acoustic-object data extraction; column-role inference |
| `eml-output.txt` | Formatted reporting: APA style, p-value formatting, CSV export, dialog wrappers, plain-language explanations |
| `eml-inferential.txt` | Inferential tests: t-tests, correlations, MWU, Wilcoxon, ANOVA, KW, post-hoc, p-adjustment, OLS and Theil-Sen regression |
| `eml-analysis.txt` | High-level `@emlRun*Analysis` dispatchers — the layer the menu wrappers call |
| `eml-graphs.txt` | Graphs entry point (loads the form system and draw layers) |
| `eml-graphs-form.txt` | Form system, guided statistical workflow, config persistence |
| `eml-vibrato-procedures.txt` | Vibrato detection, cycle analysis, summary statistics, 8-panel publication figure |
| `eml-batch-process.txt` | Batch infrastructure: file stamps, stop sentinel, unique-path generation |
| `eml-egg-procedures.txt` | EGG support: mandatory cycle guard (segfault protection) |
| `eml-record.txt` | Record workflow: buffer, phrases, renderer |
| `eml-result-writer.txt` | broom-style result writer |
| `eml-report.txt` | Info-window report writers |
| `eml-studentized-range.txt` | studentized range distribution |
| `eml-wilcoxon-interval.txt` | Wilcoxon (Hodges-Lehmann) confidence-interval approximation branch |
| `eml-anova-kernel.txt` | two-way ANOVA kernel |
| `eml-categorical.txt` | categorical data |
| `eml-psychometrics.txt` | Cronbach's alpha (`@emlCronbachAlpha`) and alpha-if-item-deleted (`@emlAlphaInfluence`) |

These are flattened `.txt` copies of the plugin tree's `.praat` sources; the
`include ../graphs/….praat` lines and the registry's `**File:**` paths refer to
the plugin layout, not to the flat PKB. For the full procedure catalogue and signatures, see `EML_PROCEDURE_REGISTRY.md` (645 procedures across 22 files).

Each PKB source carries the **plugin's** version number verbatim. If a PKB file's version differs from the plugin file it was copied from, the PKB has drifted and should be re-synced.

**Workflow support:**

| File | Purpose |
|------|---------|
| `PRAATGEN_RULES_FULL.md` | The whole prompt, read in full at the start of every turn: the core (the workflow, its checkpoints, the pre-flight, the model rules and the rule index), then six sections holding the rest of the 37 rules. `RULES_RETRIEVAL` says which reference file to load for which task; `RULES_PLANNING` covers planning, command verification and the complexity gate; `RULES_CODE` is the Praat correctness contract; `RULES_AUDIT` holds output compression and the SELF-AUDIT templates; `RULES_MODES` covers `/scaffold`, `/auto`, `/debugging` and modification requests; `RULES_SANDBOX` covers SANDBOX mode and sandbox verification |
| `PRAATGEN_RULES_CODEBLOCK.md` | The short rules file codeblock mode reads at the start of each of its turns, in place of the full file: the codeblock mode rules, then the parts of the code and planning rules that apply to code written in codeblock mode. |
| `TOOL_PRAATGEN_LINT.zip` | A zipped Python 3 linter PraatGen runs on every script before delivery: commands against the reference files, functions against `APPENDIX_B_FUNCTIONS.txt`, copied library procedures against their source, the script against its plan, and the mechanical audit checks. It also supplies the EML library procedures a script copies. The plugin carries it unzipped as `TOOL_PRAATGEN_LINT.py`. |
| `HANDOFF_TEMPLATE.md` | Template for session handoff documents during long sessions and debugging |
| `DEVELOPER_MODE_ADDON.md` | Developer-mode extensions for EML Tools contributors |
| `praatgen_references_complete.md` | Full bibliographic reference list for all works cited across the prompt, appendices, and procedure libraries |

---

## Versioning

PraatGen tracks three version numbers:

| Component | Current | What it tracks |
|-----------|---------|----------------|
| **Release** | 3.1.29 | The combined package (prompt + PKB). This is the version that matters to users. Tracked separately from the Master Prompt version. |
| **Master Prompt** | 18.1.28 | The system instructions. Bumped when rules, workflow, or protocols change. Shipped in release 3.1.29. |
| **PKB Snapshot** | 2026-12-17 | The reference file set. Date-stamped when files are added or revised. |

**Release versioning** follows semver conventions:
- **x.y.z** — Major.Minor.Patch. Major = breaking workflow changes. Minor = new capabilities or reference files. Patch = corrections.
- The **Release** number and the **Master Prompt** number are independent tracks. The release covers the whole package; the Master Prompt number covers the instruction set inside it. Both are stated on every release so a bug report is unambiguous.
- **3.1.29 (17 December 2026)** is the current stable release. It ships Master Prompt 18.1.28. A procedure's prefix says what it is: `emlPG` for a library procedure copied unchanged, `emlAltPG` for a library procedure changed for the script, and `emlNewPG` for a procedure written for the script. `PRAATGEN_CHANGELOG.md` lists every change.
- **3.1.28 (17 December 2026)** shipped Master Prompt 18.1.27. PraatGen checks your saved memories and preferences against its rules before acting on them, tells you when it follows one, and labels anything it saves to memory as PraatGen-only. The independent reviewer reads the script and changes nothing; PraatGen fixes every finding without rewriting code no finding names, stops to ask when it thinks a finding is wrong or a fix would change the plan, and has a second Opus check confirm the fixes. Outside `/sandbox` it asks before running Praat, it sends every file in the chat even when a folder is connected, and it doesn't use your browser or computer unless you ask. Every procedure PraatGen writes starts with `emlPG`, in scripts, code blocks, and plugins, and a changed library procedure takes an `emlPG` name of its own with a "Changed from" comment line naming the original. `PRAATGEN_CHANGELOG.md` lists every change.
- **3.1.25 (17 December 2026)** shipped Master Prompt 18.1.24. The independent review and every subagent that touches script content run on the same Opus model and version as your session, never a model above Opus, and the SELF-AUDIT names the model each review ran on. In `/debugging`, PraatGen rebuilds a script only when you explicitly ask for it. `/standard`, `/fix`, `/handoff`, `/continue`, and `/testdata` join the / menu, and PraatGen names each one when it applies. Any change to an existing script, whoever wrote it, follows the modification workflow, and the linter's `--plan-table` option writes its command plan. A new rule covers measuring part of a Sound: no fade for frame-by-frame analyses, an offered 5 ms fade for a spectrum or an Ltas, and a warning for an interval too short to analyze. The intensity pitch floor follows a voice below 100 Hz, and PraatGen asks whether a sound level describes the voice or the whole recording. The batch-processing library does the same with its intensity floor and reports an energy-averaged mean intensity. `PRAATGEN_CHANGELOG.md` lists every change.
- **3.1.20 (15 December 2026)** shipped Master Prompt 18.1.19. In `/sandbox`, PraatGen runs each script in Praat through its real dialogs before delivery, without writing a test list that covers every menu option, checkbox, button, warning, and threshold path. `PRAATGEN_CHANGELOG.md` lists every change.
- **3.1.19 (9 December 2026)** shipped Master Prompt 18.1.18. PraatGen writes its other commands in slash form too: `/off` turns it off, `/verify` checks its state against its saved files, and `/praatgen` starts it. Typing `PRAATGEN OFF` or `VERIFY YOUR STATE` still works. `PRAATGEN_CHANGELOG.md` lists every change.
- **3.1.18 (9 December 2026)** shipped Master Prompt 18.1.17. The introduction opens with what PraatGen is, then how to turn it off. The modes list puts `/codeblock` after `/scaffold`, and `/verbose` and `/sparse` last. PraatGen names each mode by its command in code font, such as `/sandbox`, and accepts a mode typed that way anywhere in a message. `PRAATGEN_CHANGELOG.md` lists every change.
- **3.1.17 (9 December 2026)** shipped Master Prompt 18.1.16. `/codeblock`, an experimental mode, handles a task of limited scope without the plan, audit and review of the full workflow, and checks its code against the command files and with the linter. It works on any objects you have open or selected, such as a Sound and its TextGrid, guards the Sound it analyzes and removes no object. A task that needs batch processing, procedures, files or drawing goes to the full workflow. The reply to a first message that is a question offers `/codeblock` alongside building a script and scaffold. `PRAATGEN_CHANGELOG.md` lists every change.
- **3.1.16 (9 December 2026)** shipped Master Prompt 18.1.15 and added `/codeblock`. `PRAATGEN_CHANGELOG.md` lists every change.
- **3.1.13 (7 December 2026)** shipped Master Prompt 18.1.12. A script doesn't run on a Praat older than 6.6.30, or older than the version anything in its list needs. The dialog shows what your version lacks and one button, Quit. The version check points to https://www.praat.org. `PRAATGEN_CHANGELOG.md` lists every change.
- **3.1.12 (5 December 2026)** shipped Master Prompt 18.1.11. Scripts are written for Praat 6.6.30 or later and don't run on an older Praat. Each reported number comes from the pitch method that suits it, and every jitter and shimmer script checks that each file is a sustained tone. The intensity reference explains the three averaging methods, with energy as the default for voice research, and says what to report with a level. PraatGen gives its first reply at once, sends the audit file with the script, and offers to test a script in its own copy of Praat. The linter checks more: the SELF-AUDIT against its template, the plan's features against the script, dialog line lengths, and the pitch tracks a script builds. `PRAATGEN_CHANGELOG.md` lists every change.
- **3.0.2 (28 November 2026)** shipped Master Prompt 18.0.1. The linter checks copied library procedures against the library files in the plugin, and its report names what it checked.
- **3.0.1 (28 November 2026)** shipped Master Prompt 18.0.1. It corrected one sentence of the review rule: a fix that would change what the plan says the script does comes to you as a question before delivery. Plausibility warnings again use `@emlCheckPlausibility` from the EML library.
- **3.0.0 (28 November 2026)** shipped Master Prompt 18.0.0. PraatGen is a plugin for the Claude app, and each mode is a command in the / menu. The EML library files are synced with the EML Stats & Graphs plugin and hold 632 procedures across 22 files.
- **2.2.7 (27 November 2026)** is the final 2.x release, for projects in the older Claude project format. It ships Master Prompt 17.1.7. Scripts write the Info window in one house style, with a bordered header, titled sections, aligned label and value lines, progress bars for batches, and marks for passes, failures and warnings. To find the EGG channel in a stereo file, PraatGen compares the HNR of each channel's derivative, names the test that way, and adds no calibration step.
- **2.2.6 (26 November 2026)** kept Master Prompt 17.1.6. The lint blocks functions Praat lists but refuses when run, such as `inner##`, and names the working alternative.
- **2.2.5 (26 November 2026)** ships Master Prompt 17.1.6. When a question about your data has no command that answers it, PraatGen offers to find an answer from the signals, and when a file's channels carry different kinds of signal it offers to identify them from the signals. The sandbox installs the pinned Praat from GitHub and never asks you to change network settings. A requested jitter or shimmer measure is never left out because another measure determines it. Opus 5.5 is supported.
- **2.2.4 (17 November 2026)** kept Master Prompt 17.1.4 and corrected the command reference: argument lists, object types for commands that need several objects selected, and editor command names, each run in Praat 6.6.30 and 6.4.39.
- **2.2.3 (1 November 2026)** shipped Master Prompt 17.1.4. The Matrix reference covers formulas, and sessions load it for any script that uses a Matrix. Unvoiced pitch frames test true for `= undefined`, and older Praat builds download from GitHub's release download path.
- **2.2.2 (22 October 2026)** shipped Master Prompt 17.1.3. Subagents get the files their task needs in their prompt, and the review proves it read them. Files inside a plugin lint cleanly under the plugin's register. Undefined values follow the file's reader, settings files follow the script's scope, and older Praat builds come from GitHub.
- **2.2.1 (15 October 2026)** shipped Master Prompt 17.1.2, unchanged from 2.2.0. For maintainers, the linter check compares the text inside the linter zip, so a zip uploaded through GitHub's web page passes.
- **2.2.0 (15 October 2026)** shipped Master Prompt 17.1.2. `/scaffold` discussion turns skip the per-turn reread of the prompt, and the rules are read again before anything procedural. Stereo dialogs list Left, Right, Mix with Left as the default. EGG polarity follows the stronger derivative peak. The reference files say what object each command creates, and add Eigen (complex) and SVD. Copied library procedures read each other's results under their renamed names. PraatGen doesn't praise or grade what you say.
- **2.1.0 (10 October 2026)** shipped Master Prompt 17.0.0: the whole prompt is read again at the start of every turn, because the Claude app doesn't re-send project instructions. It also carries the 16.1.0 to 16.5.0 changes: canonical pitch limits unless signal would be lost, the plan quoting your task, library procedures supplied by the linter, the independent review on by default with `/noreview` to skip it, American spelling, and Opus 5 as the recommended model.
- **2.0.0 (9 October 2026)** shipped Master Prompt 16.0.0, restructured for sessions that work through tools: a short core prompt, six rules files read in full at the step that needs them, a file for each workflow step, a linter run on every script, and a fresh Opus review before delivery.
- **1.2.1 (8 October 2026)** kept Master Prompt 15.0.0 and fixes `@emlDrawLTAS`, which left its curve, poles and speckles blank on a reversed frequency or level axis.
- **1.2.0 (8 October 2026)** shipped Master Prompt 15.0.0, which adapts PraatGen to the Claude app now that chat and Cowork are one environment: PraatGen tries the Praat download instead of reading a settings list, `/sandbox` means every script is tested before delivery, commands use the working folder the shell reports, the install commands apply the 6.6.30 pin, files count as delivered only when sent, test results name their platform, re-checks of a rule read the whole file, the pre-flight report ends the turn, and subagents may take bounded tasks under an Opus session. The Table `Formula:` entry now takes the column name first.
- **1.1.1 (29 September 2026)** shipped Master Prompt 14.21.0, unchanged from 1.1.0. It was a correction release: the reversed-axis circle rule now applies to the x-axis only, since a reversed y-axis does not affect these commands; `Paint circle (mm):` and `Draw circle (mm):` gain verified reference entries, with the change from a world radius to a millimeter diameter stated at every call site; `Down to Table (optimal interval)` is verified at 14 arguments; the library's scatter plot, tick and gridline procedures draw on reversed axes; and `lowerCase$` is documented beside `upperCase$`.
- **1.1.0 (23 September 2026)** shipped Master Prompt 14.21.0. FormantPath analysis reads the selected candidate by querying Get optimal ceiling and applying it with a fresh To Formant (burg); Extract Formant on a FormantPath returned the middle-ceiling candidate rather than the optimal one, and generated scripts no longer call it. Circle drawing on a chart with a reversed axis uses Paint circle (mm): / Draw circle (mm):, since the world-coordinate forms render nothing and raise no error there. (1.1.1 narrows that to the x-axis only.) The function reference entry for upperCase$ (string$) states its real boundary: absent on Praat 6.4.39 and earlier, available from 6.4.46.
- **1.0.6 (21 September 2026)** shipped Master Prompt 14.20.0. Library procedures copied into a generated script are renamed to the `emlPG` prefix so they cannot collide with the plugin; the sandbox Praat version is pinned to 6.6.30; the function reference gains the matrix division and comparison forms; the plugin reference gains naming registers, packaging rules and corrected install paths.
- **1.0.5 (5 August 2026)** shipped Master Prompt 14.17.0. The Praat version floor moved to 6.4.39; the version check emitted into a script names the specific calls that will stop it or return different numbers on the user's build; spectrum, Ltas and PowerCepstrum patterns place ticks with the nice-number procedures.
- **1.0.4 (31 July 2026)** shipped Master Prompt 14.12.0, folded in the 30 July benchmark dry-run fixes, and added the Praat 6.4.15 version floor with a non-blocking update prompt. The PKB was reconciled against the EML plugin source, the procedure registry updated from that source, and every library file syntax-checked against Praat 6.6.30.
- Changes landing on `main` after a release are described in `PRAATGEN_CHANGELOG.md` at the repository root, which doesn't ship with the plugin; the release notes describe cut releases only.

---

## Known Limitations

**Reference coverage gaps.** The `COMMANDS_*.txt` files cover the most commonly used object types thoroughly but are not exhaustive for every parameter variant. The Definitive Catalogue (`PRAAT_DEFINITIVE_CATALOGUE_PART1.txt` and `_PART2.txt`) provides fallback coverage for all object types but with less contextual annotation. Gaps are filled as they're discovered — report them.

**EML Tools integration.** PraatGen generates **self-contained** scripts. Where it uses an EML library procedure, the procedure body is copied into the delivered script (or into a folder shipped alongside it) — generated code never `include`s the plugin, and you are never assumed to have it installed. The EML Stats & Graphs plugin itself is distributed separately. A validation paper for EML Stats & Graphs is in process.

**Model dependency.** PraatGen runs on Opus; on Sonnet or Haiku it stops and asks you to switch. Opus 5 is the current recommendation, and Opus 5.5 works if you watch for over-agentic behavior; Opus 4.8 down to 4.6 with Extended Thinking works if you want to conserve tokens. Note that 4.7 is more agentic by default — strong for large-scale refactors with `/auto` and `/sandbox`, but worth watching in close collaborative work. The model is a variable; keep the one you're using in mind.

**Sandbox prerequisites.** Sandbox Mode downloads the pinned Praat 6.6.30 from Praat's GitHub releases (`github.com/praat/praat/releases`). On Team and Enterprise plans the organization owner controls which domains are allowed. PraatGen never asks you to change network or environment settings. If the download is refused, it offers a manual-upload fallback.

**Where it runs.** PraatGen can't start without file tools, such as in an incognito chat. Working with your own folders needs the Claude desktop app and a linked conversation.

**Context use.** PraatGen reads its whole prompt, about 256 KB, at the start of every turn. That keeps every rule in front of the model, but each turn uses more of your usage and the context fills sooner, so long sessions compact earlier than in 2.0. `/scaffold` discussion turns skip the reread; use `/scaffold` for long conversations.

**Context window limits.** Very long debugging sessions can exhaust the context window. PraatGen monitors this and offers handoff documents at the 3rd and 5th debugging iterations, but prevention (careful testing, exact error messages) is better than cure.

**Edge cases.** PraatGen is not infallible. It follows a rigorous verification protocol, but novel edge cases can still produce errors.

**No access to your Praat installation.** PraatGen runs Praat only in its own workspace, never in your installation. It writes to your computer only into a folder you have connected to the session. All scripts should be tested on representative data before use in research.

---

## Reporting Issues

Report issues to Ian Howell at the Embodied Music Lab (www.embodiedmusiclab.com):

- **Script errors:** Include the task description, the generated script, and the exact Praat error message with line number.
- **Reference gaps:** If PraatGen can't find a command it should know about, note the object type and command name.
- **Workflow friction:** If the structured workflow feels cumbersome for your use case, describe what you'd prefer.

---

## Attribution

If PraatGen contributes to published research, please cite:

> Howell, I. (2026). EML PraatGen [Computer software]. Embodied Music Lab. www.embodiedmusiclab.com

And disclose AI use per your target journal's policy. Suggested language:

> "Praat scripts were developed using EML PraatGen (Howell, Embodied Music Lab) with code generation by Claude (Anthropic). All scripts were reviewed, tested, and validated by [your name]."

---

## License

Part of EML PraatGen GPL-3.0-or-later — Ian Howell, Embodied Music Lab
