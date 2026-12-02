"""Apply the WASD + QEZC control scheme to data/raw/keybindings.json.

Edits the file in place, touching only the entries it changes and adding
context-specific overrides right after the global entries they shadow.
usage: remap.py <repo>
"""
import json
import os
import sys

path = f'{sys.argv[1]}/data/raw/keybindings.json'
text = open(path, encoding='utf-8').read()


def object_spans(s):
    """Yield (start, end) of each top-level object inside the outer array."""
    depth = 0
    in_str = False
    esc = False
    start = None
    for i, ch in enumerate(s):
        if in_str:
            if esc:
                esc = False
            elif ch == '\\':
                esc = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch == '{':
            depth += 1
            if depth == 1:
                start = i
        elif ch == '}':
            depth -= 1
            if depth == 0:
                yield start, i + 1


def fmt_binding(b):
    parts = [f'"input_method": {json.dumps(b["input_method"])}', f'"key": {json.dumps(b["key"])}']
    if 'mod' in b:
        parts.append('"mod": [ ' + ', '.join(json.dumps(m) for m in b['mod']) + ' ]')
    return '{ ' + ', '.join(parts) + ' }'


def fmt_obj(o):
    lines = ['  {']
    items = list(o.items())
    for n, (k, v) in enumerate(items):
        comma = ',' if n < len(items) - 1 else ''
        if k == 'bindings':
            one = '[ ' + ', '.join(fmt_binding(b) for b in v) + ' ]' if v else '[  ]'
            if len(f'    "bindings": {one}') <= 100:
                lines.append(f'    "bindings": {one}{comma}')
            else:
                lines.append('    "bindings": [')
                for m, b in enumerate(v):
                    lines.append('      ' + fmt_binding(b) + (',' if m < len(v) - 1 else ''))
                lines.append('    ]' + comma)
        else:
            lines.append(f'    {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}{comma}')
    lines.append('  }')
    return '\n'.join(lines)


spans = list(object_spans(text))
objs = [json.loads(text[a:b]) for a, b in spans]


def find(cat, id_):
    for n, o in enumerate(objs):
        if o.get('category') == cat and o['id'] == id_:
            return n
    return None


replacements = {}   # index -> new object text
insert_after = {}   # index -> list of new object texts


def key(k, method='keyboard_any', mod=None):
    b = {'input_method': method, 'key': k}
    if mod:
        b['mod'] = mod
    return b


def without(bindings, *drop):
    return [b for b in bindings if not (b.get('key') in drop and 'mod' not in b)]


def set_bindings(cat, id_, bindings, name=None, comment=None):
    """Override an action's keys in one category (creating the entry if needed)."""
    n = find(cat, id_)
    if n is not None:
        o = dict(objs[n])
        o['bindings'] = bindings
        replacements[n] = fmt_obj(o)
        return
    g = find(None, id_)
    assert g is not None, f'no global entry for {id_}'
    o = {'type': 'keybinding', 'id': id_, 'category': cat,
         'name': name or objs[g]['name']}
    if comment:
        o['//'] = comment
    o['bindings'] = bindings
    insert_after.setdefault(g, []).append(fmt_obj(o))


def glob(id_):
    return objs[find(None, id_)]['bindings']


MOVE = {  # action: (new key, vi key it replaces)
    'UP': ('w', 'k'), 'DOWN': ('s', 'j'), 'LEFT': ('a', 'h'), 'RIGHT': ('d', 'l'),
    'LEFTUP': ('q', 'y'), 'RIGHTUP': ('e', 'u'), 'LEFTDOWN': ('z', 'b'), 'RIGHTDOWN': ('c', 'n'),
}
NUMROW = [str(i) for i in range(1, 10)]
NOTE = 'WASD + QEZC movement scheme (web fork).'

for cat in ('DEFAULTMODE', 'LOOK', 'TARGET'):
    for act, (new, vi) in MOVE.items():
        drop = [vi] + (NUMROW if cat == 'TARGET' else [])
        set_bindings(cat, act, [key(new)] + without(glob(act), *drop), comment=NOTE)
    # 'q' is now a diagonal, so it no longer cancels prompts; Esc / Space / Shift+Q still do.
    set_bindings(cat, 'QUIT', without(glob('QUIT'), 'q'), comment=NOTE)
    # 'z' is now a diagonal; zoom in stays on the gamepad and the keybinding menu.
    set_bindings(cat, 'zoom_in', without(glob('zoom_in'), 'z'), comment=NOTE)

# Main game: actions that lived on the movement keys.
set_bindings('DEFAULTMODE', 'apply', [key('u')])          # Use item
set_bindings('DEFAULTMODE', 'wield', [key('h')])          # Hold
set_bindings('DEFAULTMODE', 'smash', [key('k')])          # Kick
set_bindings('DEFAULTMODE', 'drop', [key('l')])           # Let go
set_bindings('DEFAULTMODE', 'close', [key('j')])
# Space = interact: examine + talk to NPCs + vehicle menu + pick up items, all in one.
set_bindings('DEFAULTMODE', 'examine_and_pickup', [key('SPACE'), key('JOY_2', 'gamepad')])
set_bindings('DEFAULTMODE', 'examine', [])               # folded into Space

# Look around: keep the look-mode letters off the movement keys.
set_bindings('LOOK', 'EXTENDED_DESCRIPTION', [key('E', 'keyboard_char'), key('e', 'keyboard_code', ['shift'])])
set_bindings('LOOK', 'CHANGE_MONSTER_NAME', [key('N', 'keyboard_char'), key('n', 'keyboard_code', ['shift'])])

# Aiming: aim levels on the number row, fire mode on Shift+F.
set_bindings('TARGET', 'AIMED_SHOT', [key('1')])
set_bindings('TARGET', 'CAREFUL_SHOT', [key('2')])
set_bindings('TARGET', 'PRECISE_SHOT', [key('3'), key('p')])
set_bindings('TARGET', 'SWITCH_MODE', without(objs[find('TARGET', 'SWITCH_MODE')]['bindings'], 's'))

out = []
pos = 0
for n, (a, b) in enumerate(spans):
    out.append(text[pos:a])
    out.append(replacements.get(n, text[a:b]).lstrip())
    for extra in insert_after.get(n, []):
        out.append(',\n' + extra)
    pos = b
out.append(text[pos:])
new = ''.join(out)
json.loads(new)  # must still parse
open(path, 'w', encoding='utf-8').write(new)
print(f'replaced {len(replacements)}, added {sum(len(v) for v in insert_after.values())}')
