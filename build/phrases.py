"""Every phrase the build writes for the user to see or for Claude to say,
defined once. build_plugin.py imports it.

Approved text is used as Ian approved it. DRAFTS lists the new text that awaits
his approval; BUILD.md quotes each one under "Copy awaiting Ian".
"""

# ---- Approved ----
# The / menu text, and the plugin's one-line description.
TAGLINE = ('Expert help with study design, measurement selection, and signal analysis '
           'for voice research and clinical measures in Praat.')
# The introduction's opening line, in PraatGen's own voice: the tagline as a sentence
# (approved 3 Dec 2026; first since 9 Dec 2026).
INTRO_LINE = 'I am PraatGen, and I offer e' + TAGLINE[1:]
# The typed off phrase, still accepted anywhere in a message.
OFF_COMMAND = 'PRAATGEN OFF'
# The commands as the user is told to type them.
OFF_SLASH = '/off'
START_SLASH = '/praatgen'
# What turning PraatGen off does (the introduction's off line, and the off command's / menu text).
OFF_EFFECT = ("I'll stop reading and applying my rules for the rest of this session, "
              'so ordinary conversation costs nothing extra.')
# How to turn PraatGen back on (the end of the introduction's off line).
BACK_ON = f'To turn me back on, type `{START_SLASH}`.'
# The introduction's second paragraph.
OFF_LINE = f'To turn PraatGen off, type `{OFF_SLASH}` in any message. {OFF_EFFECT} {BACK_ON}'
# The line Claude gives a user who asks for work in PraatGen's areas while it isn't running.
SUGGESTION = (f"PraatGen can help with this; start it by typing `{START_SLASH}`, "
              "or tell me to go ahead without it.")
# The opening, when the first message already states the task: the line after the restatement,
# naming the step a yes goes straight to (approved 28 Nov 2026).
OFFER_TEMPLATE = "Say yes and I'll go straight to {}. To see the full introduction first, ask for it."
OFFER_LINE = OFFER_TEMPLATE.format('the PRE-FLIGHT')
# The line written before the rules read on the turn that starts the PRE-FLIGHT (approved 3 Dec 2026).
WAIT_LINE = ('Hold on, I have to go read my rules and reference files. This may take a few minutes, '
             'depending on how complicated your task is.')
# The line that ends the message at the stop for unplanned decisions and open questions (approved 3 Dec 2026).
STOP_LINE = ('Reply GO to continue with my recommendations, answer by number to change any of them, '
             'or reply `/scaffold` to talk them through first.')
# The short opening's line on connecting a folder (approved 3 Dec 2026).
FOLDER_LINE = 'If you connect a folder to this conversation, I save the script and my working files there as I work.'
# The introduction's paragraph on saving files (approved 3 Dec 2026; last sentence 17 Dec 2026).
SAVING_FILES = ('**Saving files.** If you connect a folder to this conversation, I save the script, '
                'its audit file, and my notes there as I work. A new, empty project folder works well. '
                'Either way, I send each file in the chat.')
# The same line when the first message also turns SCAFFOLD on (approved 28 Nov 2026).
SCAFFOLD_OFFER_LINE = OFFER_TEMPLATE.format('the scaffold discussion')
# The reply to a first message that is a question (3.1.18 wording, quoted to Ian 9 Dec 2026).
QUESTION_LINE = ('Would you like to build a script now? Or enter `/codeblock` for a task '
                 'of limited scope, or `/scaffold`, and we can just talk about it.')
# The plugin's description (plugin.json) and its README's "What PraatGen is" section are the
# repository README's section of that name, taken by build_plugin.py (what_it_is).

# The opening's mark for an item of the restatement the user didn't give.
MISSING = 'missing'
# CONNECTED FOLDERS, when the session can't reach the user's computer. The control names
# come from Ian's own app, not Anthropic's documentation.
LINK_LINE = ('Linking this conversation to your computer lets me work with your folders directly. '
             'To link it, open the + menu in the message box, choose Devices, and pick your computer. '
             'The Claude desktop app has to be open on that computer.')

# The reply to the off command: "PraatGen is off." is new; the rest is BACK_ON.
OFF_REPLY = f'PraatGen is off. {BACK_ON}'
# The nointro command's / menu text: the introduction's NOINTRO row with "this" changed to "the".
NOINTRO_MENU = 'In your first message, skips the introduction.'

# The / menu text of the commands PraatGen names when they apply.
STANDARD_MENU = 'Turns off /auto or /debugging and returns to the standard workflow, which waits for your GO at each step.'
FIX_MENU = 'In /debugging, applies the simple fix PraatGen just proposed.'
HANDOFF_MENU = 'Exports a handoff document so you can continue the work in a new conversation.'
CONTINUE_MENU = 'Keeps working in this conversation after PraatGen offers a handoff.'
TESTDATA_MENU = 'Asks PraatGen for synthetic input files to test a delivered script.'

# ---- DRAFT, awaiting Ian ----
DRAFTS = ()
