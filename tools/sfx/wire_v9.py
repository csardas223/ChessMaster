"""Wire the v9 per-mode sound sets (tools/sfx/modes_v9.WIRE) into each mode's spec `sounds` map.
Usage (repo root): python3 tools/sfx/wire_v9.py   (idempotent: keys already in a map are left alone)

A mode's `sounds` map is installed by CM.sound.scope(spec.sounds, id) when its game starts (js/core/sound.js) and
overrides any event, core ones included (game-start, move-self, move-opponent, capture, move-check, castle, promote,
victory, defeat, draw), plus 'cine-hit' (the horror intro / key-capture sting in js/fx/horror-cine.js) and
'jumpscare'. A mode with no map gets one inserted after its `bot:` line. EXTRA adds files that are not built by
modes_v9 (a mode's own existing start)."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modes_v9 import WIRE

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
EXTRA = {'BYg7rV53WrM': {'game-start': 'assets/modes/BYg7rV53WrM/dark_start.wav'}}   # v6 start, built for this mode


def entries(m):
    return ', '.join("'%s': '%s'" % (k, v) for k, v in m.items())


def wire(mid, add):
    p = os.path.join(ROOT, 'data', 'modes', mid + '.js')
    src = open(p).read()
    m = re.search(r"^(\s*)sounds: \{(.*?)\},", src, re.M)
    if m:
        have = set(re.findall(r"'([\w-]+)':", m.group(2)))
        new = {k: v for k, v in add.items() if k not in have}
        if not new:
            return 0
        body = m.group(2).rstrip()
        rep = '%ssounds: {%s%s },' % (m.group(1), (body + ', ') if body.strip() else ' ', entries(new))
        src = src[:m.start()] + rep + src[m.end():]
    else:
        b = re.search(r"^(\s*)bot: .*\n", src, re.M)
        assert b, mid + ': no bot: line to insert the sounds map after'
        line = "%ssounds: { %s },   /* v9 per-mode sound set (tools/sfx/modes_v9.py, wire_v9.py) */\n" % (b.group(1), entries(add))
        src = src[:b.end()] + line + src[b.end():]
        new = add
    open(p, 'w').write(src)
    return len(new)


if __name__ == '__main__':
    for mid, m in WIRE.items():
        add = dict(EXTRA.get(mid, {}))
        add.update(m)
        print(mid, wire(mid, add), 'added')
