"""QA for Sergeant Chess (q5YUvZH0_60) at phone sizes, touch. Copy to tools/qa_<short>.py and fill the TODOs.
Opens #/play/<id>, checks the opponent and board match the video, plays real taps for a few rounds, checks the
mode's own rule after every round (TODO), takes screenshots, and fails on any console error.
  python3 tools/qa_sergeant.py [--out /tmp/qa_sergeant] [--rounds 6] [--sizes 390x844,360x780] [--port 8877]"""
import os, json, time, threading, http.server, socketserver, functools, argparse, re, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODE = 'q5YUvZH0_60'
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='/tmp/qa_' + MODE); ap.add_argument('--rounds', type=int, default=6)
ap.add_argument('--sizes', default='390x844,360x780'); ap.add_argument('--port', type=int, default=8877); ap.add_argument('--base', default='')   # --base https://csardas223.github.io/ChessMaster/ tests the live site
args = ap.parse_args(); os.makedirs(args.out, exist_ok=True)
NOISE = re.compile(r'407|ERR_TUNNEL|ERR_FAILED|net::|unpkg|jsdelivr|Failed to load resource|youtube|ytimg', re.I)
TAPSTART = "() => { const t = document.querySelector('.tapstart'); if (t) { t.click(); return 'tap'; } if (!(CM.loader && CM.loader.isVisible && CM.loader.isVisible()) && !(CM.gameUI && CM.gameUI.waitingStart)) return 'none'; return false; }"
SNAP = r'''() => { const g = CM.gameUI.controller, st = g.state;
  return { b: st.b.map(p => p ? [p.t, p.c] : null), turn: st.turn, human: g.human, over: g.over || null, busy: !!g.busy,
    sw: document.documentElement.scrollWidth }; }'''
from playwright.sync_api import sync_playwright
def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a, **k): pass
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(('127.0.0.1', args.port), functools.partial(Q, directory=ROOT)) as s: s.serve_forever()
threading.Thread(target=serve, daemon=True).start(); time.sleep(0.4)
base = (args.base.rstrip('/') + '/index.html') if args.base else f'http://127.0.0.1:{args.port}/index.html'
HOST = re.escape(args.base.split('/')[2]) if args.base else r'127\.0\.0\.1'
fails, log = [], []

SER0 = {}
def check_round(size, rnd, before, after):
    """sergeants only ever disappear (captured) or promote: the count per side never grows except by nothing."""
    n = lambda snap, c: sum(1 for p in snap['b'] if p and p[0] == 'P' and p[1] == c)
    for c in 'wb':
        if n(after, c) > n(before, c): fails.append(f'{size} round {rnd}: {c} sergeant count grew')

with sync_playwright() as p:
    b = p.chromium.launch(args=['--disable-gpu'])
    for size in args.sizes.split(','):
        w, h = map(int, size.split('x'))
        ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2.6, has_touch=True, is_mobile=True)
        ctx.route(re.compile(r'https?://(?!' + HOST + r').*'), lambda r: r.abort())
        pg = ctx.new_page(); errs = []
        pg.on('console', lambda m: m.type == 'error' and not NOISE.search(m.text) and errs.append(m.text[:200]))
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
        pg.goto(base + '#/play/' + MODE, timeout=60000, wait_until='domcontentloaded')
        pg.wait_for_function('window.CM && CM.gameUI && CM.gameUI.controller && CM.gameUI.controller.state', timeout=30000)
        try: pg.wait_for_function(TAPSTART, timeout=30000)
        except Exception: pass
        pg.wait_for_timeout(1200)
        st0 = pg.evaluate(SNAP)
        if len(st0['b']) != 64 or sum(1 for p in st0['b'] if p and p[0] == 'P') != 16: fails.append(f'{size}: start is not 8x8 with sixteen sergeants')
        ims = pg.evaluate("[...document.querySelectorAll('.board img')].map(i => i.getAttribute('src') || '')")
        if sum(1 for u in ims if 'sergeant_w' in u) < 8 or sum(1 for u in ims if 'sergeant_b' in u) < 8: fails.append(f'{size}: sergeant art not on the board')
        lm = pg.evaluate("(() => { const g = CM.gameUI.controller; return g.moves.filter(m => g.V.geo.name(m.f) === 'e2').map(m => g.V.geo.name(m.t)).sort(); })()")
        if lm != ['d3', 'e3', 'e4', 'f3']: fails.append(f'{size}: e2 sergeant moves at start are {lm} (want d3 e3 e4 f3)')
        rules = pg.evaluate("""(() => { const g = CM.gameUI.controller, c = g.ctx, out = {}; const nm = (m) => g.V.geo.name(m.t);
          const setup = (list) => { for (let i = 0; i < 64; i++) c.set(i, null); list.forEach(([sq, t, col, m]) => c.set(c.sq(sq), g.V.piece(t, col, { m: m == null ? 1 : m }))); g.moves = g.V.legal(g.state); };
          const from = (sq) => g.moves.filter(m => g.V.geo.name(m.f) === sq);
          setup([['e1', 'K', 'w'], ['a8', 'K', 'b'], ['d4', 'P', 'w'], ['d5', 'P', 'b'], ['c5', 'N', 'b'], ['e5', 'P', 'b']]);
          out.cap = from('d4').map(m => nm(m) + (m.cap ? 'x' : '')).sort();
          setup([['e1', 'K', 'w'], ['a8', 'K', 'b'], ['d4', 'P', 'w']]);
          out.free = from('d4').map(nm).sort();
          setup([['e1', 'K', 'w'], ['a8', 'K', 'b'], ['d7', 'P', 'w'], ['d8', 'R', 'b']]);
          out.promo = [...new Set(from('d7').filter(m => nm(m) === 'd8').map(m => m.promo))].sort();
          out.promoCap = from('d7').filter(m => nm(m) === 'd8').every(m => !!m.cap);
          return out; })()""")
        if rules['cap'] != ['c5x', 'd5x', 'e5x']: fails.append(f'{size}: sergeant on d4 against c5/d5/e5 -> {rules["cap"]} (it captures forward and both diagonals)')
        if rules['free'] != ['c5', 'd5', 'e5']: fails.append(f'{size}: lone sergeant on d4 moves {rules["free"]} (no double step after its first move)')
        if rules['promo'] != ['B', 'N', 'Q', 'R'] or not rules['promoCap']: fails.append(f'{size}: capturing straight onto the last rank -> {rules["promo"]} capture={rules["promoCap"]}')
        pg.reload()
        pg.wait_for_function('window.CM && CM.gameUI && CM.gameUI.controller && CM.gameUI.controller.state', timeout=30000)
        try: pg.wait_for_function(TAPSTART, timeout=30000)
        except Exception: pass
        pg.wait_for_timeout(1200)
        st0 = pg.evaluate(SNAP)
        info = pg.evaluate("() => ({ imgs: [...document.querySelectorAll('img')].map(i => i.getAttribute('src') || '') })")
        pg.screenshot(path=os.path.join(args.out, f'{size}_start.png'))
        box = pg.query_selector('.board').bounding_box()
        files = pg.evaluate('CM.gameUI.controller.V.geo.files'); ranks = pg.evaluate('CM.gameUI.controller.V.geo.ranks')
        def tap(i):
            name = pg.evaluate(f'CM.gameUI.controller.V.geo.name({i})'); flip = pg.evaluate('CM.gameUI.controller.flipped()')
            fc = ord(name[0]) - 97; rn = int(name[1:])
            x = box['x'] + (fc + 0.5) * box['width'] / files; y = box['y'] + (ranks - rn + 0.5) * box['height'] / ranks
            if flip: x = box['x'] + box['width'] - (x - box['x']); y = box['y'] + box['height'] - (y - box['y'])
            pg.touchscreen.tap(x, y); pg.wait_for_timeout(180)
        random.seed(1)
        for rnd in range(args.rounds):
            st = pg.evaluate(SNAP)
            if st['over']: break
            mv = pg.evaluate("(() => CM.gameUI.controller.moves.filter(m => !m.promo || m.promo === 'Q').map(m => [m.f, m.t]))()")
            if not mv: break
            f, t = random.choice(mv); tap(f); tap(t)
            try: pg.wait_for_function("(() => { const g = CM.gameUI.controller; return g.over || (g.state.turn === g.human && !g.busy); })()", timeout=40000)
            except Exception: fails.append(f'{size} round {rnd}: bot did not answer'); break
            pg.wait_for_timeout(800)   # TODO the mode's own animation time
            a = pg.evaluate(SNAP)
            if a['sw'] > w: fails.append(f'{size} round {rnd}: page {a["sw"]} px wide')
            check_round(size, rnd, st, a); log.append((size, rnd, a['over']))
        pg.screenshot(path=os.path.join(args.out, f'{size}_end.png'))
        if errs: fails.append(f'{size} console: ' + ' | '.join(errs[:5]))
        ctx.close()
    b.close()
json.dump({'log': log, 'fails': fails}, open(os.path.join(args.out, 'qa.json'), 'w'), indent=1, default=str)
print('FAILS' if fails else 'PASS', fails)
