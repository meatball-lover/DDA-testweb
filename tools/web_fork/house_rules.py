"""Global house rules: every screen inherits these unless it overrides them.

usage: house_rules.py <repo>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kbedit import Keybindings, keys  # noqa: E402

kb = Keybindings(sys.argv[1])
D = 'default'

# Esc = back. Nothing else closes a screen (was also q, Q and Space).
kb.set(D, 'QUIT', keys('ESC'))

# Enter = do it. Space too, except on multi-select screens (overridden per screen).
kb.set(D, 'CONFIRM', keys('RETURN', 'KEYPAD_ENTER', 'SPACE'))

# Arrows move the cursor (numpad still works). No vi-keys, no number row in menus.
for act, arrow, pad in [('UP', 'UP', 'KEYPAD_8'), ('DOWN', 'DOWN', 'KEYPAD_2'),
                        ('LEFT', 'LEFT', 'KEYPAD_4'), ('RIGHT', 'RIGHT', 'KEYPAD_6')]:
    kb.set(D, act, keys(arrow, pad))
    kb.set(D, 'UILIST.' + act, keys(arrow, pad))
for act, pad in [('LEFTUP', 'KEYPAD_7'), ('RIGHTUP', 'KEYPAD_9'),
                 ('LEFTDOWN', 'KEYPAD_1'), ('RIGHTDOWN', 'KEYPAD_3')]:
    kb.set(D, act, keys(pad))

# / = search, Backspace clears the search.
kb.set(D, 'FILTER', keys('/', 'KEYPAD_DIVIDE'))
kb.set(D, 'RESET_FILTER', keys('BACKSPACE'))

# Character traits shared by several screens: letters instead of @ and $.
kb.set(D, 'CHANGE_GENDER', keys('g'))
kb.set(D, 'CHANGE_OUTFIT', keys('o'))

print('changed %d, added %d' % kb.save())

# Screens that override "close" with extra keys: Esc only there too.
# (YESNOQUIT keeps q: it's a labelled "(Q)uit" choice in a yes/no/quit prompt.)
kb2 = Keybindings(sys.argv[1])
for o in kb2.objs:
    cat = o.get('category')
    if cat and cat != 'YESNOQUIT' and (o['id'] == 'QUIT' or o['id'].endswith('.QUIT')):
        kb2.set(cat, o['id'], keys('ESC'))
print('screen close keys: changed %d, added %d' % kb2.save())

# Per-screen arrow overrides: drop vi-keys and number row there too (world screens keep numbers).
kb3 = Keybindings(sys.argv[1])
WORLD = {'DEFAULTMODE', 'LOOK', 'TARGET'}
NAV = {'UP', 'DOWN', 'LEFT', 'RIGHT', 'UILIST.UP', 'UILIST.DOWN', 'UILIST.LEFT', 'UILIST.RIGHT'}
for o in kb3.objs:
    cat = o.get('category')
    if cat and cat not in WORLD and o['id'] in NAV:
        b = [x for x in o['bindings'] if x.get('input_method') == 'gamepad' or
             'mod' in x or x['key'] not in list('hjklyubn123456789')]
        if b != o['bindings']:
            kb3.set(cat, o['id'], [x for x in b if x.get('input_method') != 'gamepad'])

# Inventory menus double as multi-select lists: Space ticks, Enter confirms,
# Tab / Shift+Tab switch columns (Left still works).
kb3.set('INVENTORY', 'CONFIRM', keys('RETURN', 'KEYPAD_ENTER'))
kb3.set('INVENTORY', 'TOGGLE_ENTRY', keys('SPACE', 'RIGHT', 'KEYPAD_6'))
kb3.set('INVENTORY', 'NEXT_COLUMN', keys('TAB', 'LEFT', 'KEYPAD_4'))

# Old conflicts: PgUp/PgDn did two things while aiming; Space did two things in the map editor.
kb3.set('TARGET', 'LEVEL_UP', keys('<'))
kb3.set('TARGET', 'LEVEL_DOWN', keys('>'))
kb3.set('OVERMAP_EDITOR', 'CONFIRM', keys('RETURN', 'KEYPAD_ENTER'))
print('screen arrows/inventory: changed %d, added %d' % kb3.save())
