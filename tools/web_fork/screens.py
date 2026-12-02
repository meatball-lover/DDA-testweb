"""Per-screen fixes on top of the house rules.

usage: screens.py <repo>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kbedit import Keybindings, keys  # noqa: E402

kb = Keybindings(sys.argv[1])

# World map: pan with WASD + QEZC like walking; arrows and numpad still work.
MOVE = {'UP': ('w', 'UP', 'KEYPAD_8'), 'DOWN': ('s', 'DOWN', 'KEYPAD_2'),
        'LEFT': ('a', 'LEFT', 'KEYPAD_4'), 'RIGHT': ('d', 'RIGHT', 'KEYPAD_6'),
        'LEFTUP': ('q', 'KEYPAD_7'), 'RIGHTUP': ('e', 'KEYPAD_9'),
        'LEFTDOWN': ('z', 'KEYPAD_1'), 'RIGHTDOWN': ('c', 'KEYPAD_3')}
for act, ks in MOVE.items():
    kb.set('OVERMAP', act, keys(*ks))
kb.set('OVERMAP', 'TOGGLE_OVERMAP_WEATHER', keys('r'))     # rain (was w)
kb.set('OVERMAP', 'CENTER_ON_DESTINATION', keys('t'))      # target (was c)
# Debug-editor-only map tools move to the number row so they don't sit on WASD.
for act, k in [('PLACE_TERRAIN', '1'), ('PLACE_SPECIAL', '2'), ('SET_SPECIAL_ARGS', '3'),
               ('LONG_TELEPORT', '4'), ('REVEAL_MAP', '5')]:
    kb.set('OVERMAP', act, keys(k))
kb.set('OVERMAP', 'zoom_in', keys('='))                    # same zoom keys as in the world
kb.set('OVERMAP', 'zoom_out', keys('-', 'Z'))

# Construction: show/hide unavailable builds on u instead of ;
kb.set('CONSTRUCTION', 'TOGGLE_UNAVAILABLE_CONSTRUCTIONS', keys('u'))

print('changed %d, added %d' % kb.save())
