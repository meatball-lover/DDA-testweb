"""Small editor for DDA's data/raw/keybindings.json.

Edits only the entries it touches (keeps the rest of the file byte-for-byte),
and adds per-screen overrides right after the global entry they shadow.

    kb = Keybindings(repo)
    kb.set('default', 'QUIT', [key('ESC')])            # global
    kb.set('NEW_CHAR_DESCRIPTION', 'CHANGE_GENDER', [key('g')])
    kb.save()
"""
import json

SHIFTED = dict(zip('!@#$%^&*()_+{}:"<>?~', '1234567890-=[];\',./`'))


def key(k, method='keyboard_any'):
    """Bindings for one key, written the way DDA expects.

    Capital letters and shifted symbols need two entries so they work in both
    character and keycode input modes.
    """
    if len(k) == 1 and (k.isupper() or k in SHIFTED):
        base = k.lower() if k.isalpha() else SHIFTED[k]
        return [{'input_method': 'keyboard_char', 'key': k},
                {'input_method': 'keyboard_code', 'key': base, 'mod': ['shift']}]
    if k.startswith('KEYPAD_'):
        return [{'input_method': 'keyboard_code', 'key': k}]
    if k == 'Shift+TAB':
        return [{'input_method': 'keyboard_char', 'key': 'BACKTAB'},
                {'input_method': 'keyboard_code', 'key': 'TAB', 'mod': ['shift']}]
    return [{'input_method': method, 'key': k}]


def keys(*ks):
    out = []
    for k in ks:
        out += key(k)
    return out


def gamepad(b):
    return [x for x in b if x.get('input_method') == 'gamepad']


def _spans(s):
    depth, in_str, esc, start = 0, False, False, None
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


def _fmt_binding(b):
    parts = [f'"input_method": {json.dumps(b["input_method"])}', f'"key": {json.dumps(b["key"])}']
    if 'mod' in b:
        parts.append('"mod": [ ' + ', '.join(json.dumps(m) for m in b['mod']) + ' ]')
    return '{ ' + ', '.join(parts) + ' }'


def _fmt_obj(o):
    lines = ['  {']
    items = list(o.items())
    for n, (k, v) in enumerate(items):
        comma = ',' if n < len(items) - 1 else ''
        if k == 'bindings':
            one = '[ ' + ', '.join(_fmt_binding(b) for b in v) + ' ]' if v else '[  ]'
            if len(f'    "bindings": {one}') <= 100:
                lines.append(f'    "bindings": {one}{comma}')
            else:
                lines.append('    "bindings": [')
                for m, b in enumerate(v):
                    lines.append('      ' + _fmt_binding(b) + (',' if m < len(v) - 1 else ''))
                lines.append('    ]' + comma)
        else:
            lines.append(f'    {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}{comma}')
    lines.append('  }')
    return '\n'.join(lines)


class Keybindings:
    NOTE = 'House rules (web fork): see doc/WEB_FORK_CONTROLS.md'

    def __init__(self, repo):
        self.path = f'{repo}/data/raw/keybindings.json'
        self.text = open(self.path, encoding='utf-8').read()
        self.spans = list(_spans(self.text))
        self.objs = [json.loads(self.text[a:b]) for a, b in self.spans]
        self.changed = {}
        self.added = {}

    def _find(self, cat, id_):
        want = None if cat == 'default' else cat
        for n, o in enumerate(self.objs):
            if o.get('category') == want and o['id'] == id_:
                return n
        return None

    def get(self, cat, id_):
        """Bindings an action has on a screen (falls back to the global entry)."""
        for c in (cat, 'default'):
            n = self._find(c, id_)
            if n is not None:
                return self.changed.get(n, self.objs[n])['bindings']
            for o in self.added.get(self._find('default', id_), []):
                if o.get('category') == c:
                    return o['bindings']
        raise KeyError(f'{cat}/{id_}')

    def set(self, cat, id_, bindings, keep_gamepad=True):
        n = self._find(cat, id_)
        if n is not None:
            o = dict(self.changed.get(n, self.objs[n]))
            if keep_gamepad:
                bindings = bindings + gamepad(o.get('bindings', []))
            o['bindings'] = bindings
            self.changed[n] = o
            return
        g = self._find('default', id_)
        assert g is not None, f'no global entry for {id_}'
        extra = self.added.setdefault(g, [])
        for o in extra:
            if o['category'] == cat:
                o['bindings'] = bindings + (gamepad(self.objs[g]['bindings']) if keep_gamepad else [])
                return
        o = {'type': 'keybinding', 'id': id_, 'category': cat, 'name': self.objs[g]['name'],
             '//': self.NOTE}
        o['bindings'] = bindings + (gamepad(self.objs[g]['bindings']) if keep_gamepad else [])
        extra.append(o)

    def save(self):
        out, pos = [], 0
        for n, (a, b) in enumerate(self.spans):
            out.append(self.text[pos:a])
            out.append(_fmt_obj(self.changed[n]).lstrip() if n in self.changed else self.text[a:b])
            for o in self.added.get(n, []):
                out.append(',\n' + _fmt_obj(o))
            pos = b
        out.append(self.text[pos:])
        new = ''.join(out)
        json.loads(new)
        open(self.path, 'w', encoding='utf-8').write(new)
        return len(self.changed), sum(len(v) for v in self.added.values())
