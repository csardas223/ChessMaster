"""QA for Alfil Chess (q7wjyqzIcSA) at phone sizes, touch. Copy to tools/qa_<short>.py and fill the TODOs.
Opens #/play/<id>, checks the opponent and board match the video, plays real taps for a few rounds, checks the
mode's own rule after every round (TODO), takes screenshots, and fails on any console error.
  python3 tools/qa_alfil.py [--out /tmp/qa_alfil] [--rounds 6] [--sizes 390x844,360x780] [--port 8876]"""
import os, json, time, threading, http.server, socketserver, functools, argparse, re, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODE = 'q7wjyqzIcSA'
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='/tmp/qa_' + MODE); ap.add_argument('--rounds', type=int, default=6)
ap.add_argument('--sizes', default='390x844,360x780'); ap.add_argument('--port', type=int, default=8876); ap.add_argument('--base', default='')   # --base https://csardas223.github.io/ChessMaster/ tests the live site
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

CAM0 = {}
def camel_par(snap):
    out = {}
    for i, p in enumerate(snap['b']):
        if p and p[0] == 'V':
            k = (p[1], i % 8 % 2, i // 8 % 2); out[k] = out.get(k, 0) + 1
    return out

def check_round(size, rnd, before, after):
    """an alfil leaps (2,2): it keeps its file and rank parity, so per side and parity class the alfil count never grows."""
    c0 = CAM0.setdefault(size, camel_par(before))
    for k, n in camel_par(after).items():
        if n > c0.get(k, 0): fails.append(f'{size} round {rnd}: alfil count on {k} grew to {n} (an alfil changed file/rank parity?)')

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
        if len(st0['b']) != 64 or sum(1 for p in st0['b'] if p and p[0] == 'V') != 4: fails.append(f'{size}: start is not 8x8 with four alfils')
        ims = pg.evaluate("[...document.querySelectorAll('.board img')].map(i => i.getAttribute('src') || '')")
        if not any('alfil_w' in u for u in ims) or not any('alfil_b' in u for u in ims): fails.append(f'{size}: alfil art not on the board')
        lm = pg.evaluate("(() => { const g = CM.gameUI.controller; return g.moves.filter(m => ['c1', 'f1'].includes(g.V.geo.name(m.f))).map(m => g.V.geo.name(m.f) + g.V.geo.name(m.t)).sort(); })()")
        if lm != ['c1a3', 'c1e3', 'f1d3', 'f1h3']: fails.append(f'{size}: alfil moves at start (jumping over the pawns) are {lm}')
        promo = pg.evaluate("""(() => { const g = CM.gameUI.controller, c = g.ctx; for (let i = 0; i < 64; i++) c.set(i, null);
          c.set(c.sq('e1'), g.V.piece('K', 'w', { m: 1 })); c.set(c.sq('a8'), g.V.piece('K', 'b', { m: 1 })); c.set(c.sq('h7'), g.V.piece('P', 'w', { m: 1 }));
          g.moves = g.V.legal(g.state); return [...new Set(g.moves.filter(m => g.V.geo.name(m.f) === 'h7' && g.V.geo.name(m.t) === 'h8').map(m => m.promo))].sort(); })()""")
        if promo != ['N', 'Q', 'R', 'V']: fails.append(f'{size}: promotion choices {promo}')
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
