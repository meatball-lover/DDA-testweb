"""Character creation: mnemonic letters instead of symbol keys, same letter on every tab.

usage: chargen.py <repo>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kbedit import Keybindings, keys  # noqa: E402

kb = Keybindings(sys.argv[1])
TABS = ['NEW_CHAR_POINTS', 'NEW_CHAR_SCENARIOS', 'NEW_CHAR_PROFESSIONS', 'NEW_CHAR_STATS',
        'NEW_CHAR_TRAITS', 'NEW_CHAR_SKILLS', 'NEW_CHAR_DESCRIPTION']

LETTERS = {
    'RANDOMIZE': 'r',                         # randomize this tab's picks (was *)
    'RANDOMIZE_CHAR_DESCRIPTION': 'r',        # same idea on the description tab (was *)
    'RANDOMIZE_CHAR_NAME': 'n',
    'REROLL_CHARACTER': 'R',                  # reroll everything except scenario (was %)
    'REROLL_CHARACTER_WITH_SCENARIO': 'A',    # reroll All, scenario too (was ^)
    'SAVE_TEMPLATE': 't',                     # (was !)
    'CHOOSE_CITY': 'c',                       # (was C)
    'CHOOSE_LOCATION': 'l',                   # (was /, which is search everywhere else)
    'CHANGE_START_OF_GAME': 'd',              # start date (was &)
    'CHANGE_START_OF_CATACLYSM': 'D',         # cataclysm date (was #)
    'RESET_CALENDAR': 'u',                    # undo date changes (was ~)
    'SORT': 's',
}
for tab in TABS:
    for o in kb.objs:
        if o.get('category') == tab and o['id'] in LETTERS:
            kb.set(tab, o['id'], keys(LETTERS[o['id']]))
print('changed %d, added %d' % kb.save())
