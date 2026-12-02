"""Main game (DEFAULTMODE): common actions off symbol keys.

Lowercase letters for the most common actions, Shift+letter for related or rarer
ones. Rare actions stay where they are (or lose their key) and are reached through
the action menu on Enter, which lists every action by category.
Symbols kept on purpose: . (wait a turn) , (wait longer) < > (stairs) ? (help) ! (safe mode).

usage: main_game.py <repo>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kbedit import Keybindings, keys  # noqa: E402

kb = Keybindings(sys.argv[1])
G = 'DEFAULTMODE'

LAYOUT = {
    'craft': ('b',),                  # build items (was &)
    'construct': ('H',),              # hammer: build structures (was *)
    'sleep': ('n',),                  # nap (was $)
    'wait': (',',),                   # wait several turns; . still waits one turn (was | and \)
    'haul': ('\\',),                  # keeps its key; it used to share \ with wait
    'player_data': ('P',),            # player / character sheet (was @)
    'messages': ('L',),               # message log (was P)
    'open_movement': ('y',),          # walk / run / crouch / prone menu (was ")
    'zoom_in': ('=',),                # = and - zoom, like a browser (z is a diagonal now)
    'zoom_out': ('-', 'Z'),
    'organize': (),                   # rare: action menu (was =)
    'recraft': (),                    # rare: action menu (was -)
}
for act, ks in LAYOUT.items():
    kb.set(G, act, keys(*ks))
print('changed %d, added %d' % kb.save())
