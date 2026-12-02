"""Audit every input context (screen) in DDA against the fork's house rules.

usage: audit.py <repo> [--screen NAME ...] [--quiet]

For each context created in src/*.cpp it works out which actions the screen
registers, resolves their keys (context override, else global "default"), and
reports rule violations:
  CONFLICT  one key bound to two actions on the same screen
  CANCEL    a key other than Esc that closes the screen (QUIT)
  SYMBOL    an action whose keys are all symbols (@ $ # ...), no letter/named key
  VIKEY     hjkl/yubn or number row used for cursor movement
"""
import collections
import glob
import json
import re
import os
import sys

repo = sys.argv[1]
only = set()
quiet = '--quiet' in sys.argv
if '--screen' in sys.argv:
    only = set(sys.argv[sys.argv.index('--screen') + 1:]) - {'--quiet'}

kb = json.load(open(f'{repo}/data/raw/keybindings.json', encoding='utf-8'))
by = collections.defaultdict(dict)
for b in kb:
    by[b.get('category', 'default')][b['id']] = b

HELPERS = {
    'register_directions': ['UP', 'DOWN', 'LEFT', 'RIGHT', 'LEFTUP', 'RIGHTUP', 'LEFTDOWN', 'RIGHTDOWN'],
    'register_updown': ['UP', 'DOWN'],
    'register_leftright': ['LEFT', 'RIGHT'],
    'register_cardinal': ['UP', 'DOWN', 'LEFT', 'RIGHT'],
    'register_navigate_ui_list': ['UP', 'DOWN', 'SCROLL_UP', 'SCROLL_DOWN', 'PAGE_UP', 'PAGE_DOWN', 'HOME', 'END'],
    'set_up_tab_navigation': ['PREV_TAB', 'NEXT_TAB', 'SELECT', 'QUIT'],
}
WORLD = {'DEFAULTMODE', 'LOOK', 'TARGET', 'OVERMAP'}
# Pairs that look like conflicts but are handled by the screen on purpose.
KNOWN_OK = {
    ('STRING_INPUT', frozenset({'QUIT', 'TEXT.QUIT'})),
    ('STRING_INPUT', frozenset({'CONFIRM', 'TEXT.CONFIRM'})),
    ('DEFAULTMODE', frozenset({'QUIT', 'main_menu'})),  # QUIT is only in the direction prompt
}
NAV = {'UP', 'DOWN', 'LEFT', 'RIGHT', 'LEFTUP', 'RIGHTUP', 'LEFTDOWN', 'RIGHTDOWN'}
VI_NUM = set('hjklyubn123456789')
SYMBOLS = set('!@#$%^&*~`|\\;:\'",<>=+-_[]{}()')
SHIFTED = dict(zip('1234567890-=[];\',./`\\', '!@#$%^&*()_+{}:"<>?~|'))
IGNORE_KEYS = {'MOUSE_LEFT', 'MOUSE_RIGHT', 'MOUSE_MOVE', 'MOUSE_LEFT_PRESSED', 'SCROLL_UP', 'SCROLL_DOWN'}


def norm_keys(b):
    """Normalized display form of every keyboard binding of an action."""
    out = set()
    for x in b.get('bindings', []):
        if x.get('input_method') == 'gamepad':
            continue
        k = x.get('key')
        for kk in (k if isinstance(k, list) else [k]):
            mod = x.get('mod', [])
            if mod == ['shift'] and len(kk) == 1:
                kk = kk.upper() if kk.isalpha() else SHIFTED.get(kk, kk)
                mod = []
            if kk in IGNORE_KEYS:
                continue
            out.add(('+'.join(mod) + '+' if mod else '') + kk)
    return out


def screens():
    found = collections.defaultdict(list)
    for f in sorted(glob.glob(f'{repo}/src/*.cpp')):
        text = open(f, encoding='utf-8', errors='replace').read()
        for m in re.finditer(r'input_context(?: \w+)?\(\s*"([A-Za-z_0-9]+)"', text):
            name = m.group(1)
            chunk = text[m.start(): m.start() + 20000]
            e = re.search(r'\n}\n', chunk)
            chunk = chunk[:e.start()] if e else chunk
            acts = re.findall(r'register_action\(\s*"([A-Za-z_0-9.]+)"', chunk)
            for h, hs in HELPERS.items():
                if h + '(' in chunk:
                    acts += hs
            found[name] += acts
        # member-initialised contexts: `ctxt( "NAME", keyboard_mode::... )` in a constructor,
        # actions registered on that member anywhere in the file
        for m in re.finditer(r'[,:]\s*(\w+)\(\s*"([A-Z][A-Z_0-9]+)",\s*keyboard_mode::', text):
            var, name = m.groups()
            acts = re.findall(r'\b%s\.register_action\(\s*"([A-Za-z_0-9.]+)"' % var, text)
            for h, hs in HELPERS.items():
                if f'{var}.{h}(' in text:
                    acts += hs
            found[name] += acts
    text = open(f'{repo}/src/overmap_ui.cpp', encoding='utf-8', errors='replace').read()
    i = text.index('ictxt.register_directions();')
    chunk = text[i: i + 6000]
    found['OVERMAP'] += HELPERS['register_directions'] + re.findall(r'ictxt\.register_action\(\s*"([A-Za-z_0-9.]+)"', chunk)
    return {k: list(dict.fromkeys(v)) for k, v in found.items()}


def effective(name, acts):
    keymap = collections.defaultdict(set)
    per_action = {}
    for a in acts:
        b = by[name].get(a) or by['default'].get(a)
        if not b:
            continue
        ks = norm_keys(b)
        per_action[a] = ks
        for k in ks:
            keymap[k].add(a)
    return keymap, per_action


def problems(name, acts):
    keymap, per_action = effective(name, acts)
    out = []
    for k, a in sorted(keymap.items()):
        if len(a) > 1 and not (name, frozenset(a)) in KNOWN_OK:
            out.append(('CONFLICT', f'{k!r}: {", ".join(sorted(a))}'))
    for a in ('QUIT', 'UILIST.QUIT'):
        extra = sorted(per_action.get(a, set()) - {'ESC'})
        if extra:
            out.append(('CANCEL', f'{a} also on {", ".join(extra)}'))
    for a, ks in per_action.items():
        if ks and all(len(k) == 1 and k in SYMBOLS for k in ks):
            out.append(('SYMBOL', f'{a}: {" ".join(sorted(ks))}'))
        if a in NAV:
            allowed = set('123456789') if name in WORLD else set()
            bad = sorted(k for k in ks if k in VI_NUM - allowed)
            if bad:
                out.append(('VIKEY', f'{a}: {" ".join(bad)}'))
    return out


all_screens = screens()
totals = collections.Counter()
for name in sorted(all_screens):
    if only and name not in only:
        continue
    ps = problems(name, all_screens[name])
    for kind, _ in ps:
        totals[kind] += 1
    if ps and not quiet:
        print(f'== {name} ({len(all_screens[name])} actions)')
        for kind, msg in ps:
            print(f'   {kind:8s} {msg}')
print(f'\nscreens checked: {len(only) or len(all_screens)} | ' +
      ' | '.join(f'{k}: {v}' for k, v in sorted(totals.items())))
