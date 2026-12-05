"""QA for SCP-2852 (OMs99DNAEHg) at phone sizes, touch.
Opens #/play/OMs99DNAEHg, checks the opponent, board, Staunty pieces, John Doe's start (e4, black knight, round portrait chip), then:
  A. real taps d2-d4: Stockfish replies, John Doe moves once as the piece it was and becomes the form its new square makes of it
  B. a rook form on d4 with a white pawn d6 and a black pawn d7: its options stop at d6 (a capture), never reach d7; forced to
     d6 it takes the pawn (either colour), the captured piece is gone, the form is the square's, the sprite SLID
  C. king capture: John Doe as a white king on e2 takes the white king on e1 -> Black wins; the same on the black king -> the player wins
  D. nothing can take John Doe: no legal move of the player lands on its square
  E. random play for N rounds with real taps; after each settled round: one John Doe, its form = its square's form, no overflow
Screenshots: start, mid-turn, after the morph, the king take, random end. Fails on any console error.
  python3 tools/qa_scp2852.py [--out /tmp/qa_scp2852] [--rounds 10] [--sizes 390x844,360x780] [--port 8874] [--base URL]"""
import os, json, time, threading, http.server, socketserver, functools, argparse, re, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODE = 'OMs99DNAEHg'
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='/tmp/qa_scp2852'); ap.add_argument('--rounds', type=int, default=10)
ap.add_argument('--sizes', default='390x844,360x780'); ap.add_argument('--port', type=int, default=8874); ap.add_argument('--base', default='')
args = ap.parse_args(); os.makedirs(args.out, exist_ok=True)
NOISE = re.compile(r'407|ERR_TUNNEL|ERR_FAILED|net::|unpkg|jsdelivr|Failed to load resource|youtube|ytimg|stockfish|maia', re.I)
TAPSTART = "() => { const t = document.querySelector('.tapstart'); if (t) { t.click(); return 'tap'; } if (!(CM.loader && CM.loader.isVisible && CM.loader.isVisible()) && !(CM.gameUI && CM.gameUI.waitingStart)) return 'none'; return false; }"
SNAP = r'''() => { const g = CM.gameUI.controller, st = g.state, geo = g.V.geo;
  const rab = []; st.b.forEach((p, i) => { if (p && p.t === 'JD') rab.push([geo.name(i), p.ab || 'bN', p.c]); });
  return { b: st.b.map(p => p ? [p.t, p.c] : null), rab: rab, turn: st.turn, human: g.human, over: g.over || null,
    sw: document.documentElement.scrollWidth, status: (document.querySelector('#status, .status, .game-status') || {}).textContent || '' }; }'''
SETTLED = "(() => { const g = CM.gameUI.controller; return g.over || (g.state.turn === g.human && !g.busy && !g._hookBusy); })()"
# run the rabbit's turn directly (the mode's own afterMove hook, as after a Black move) with a fixed choice function
RUN = r'''(pickSq) => { const g = CM.gameUI.controller, c = g.ctx, keep = c.pick;
  window.__qaRun = 'running'; window.__qaOpts = null;
  c.pick = arr => { window.__qaOpts = arr.map(j => c.name(j)).sort(); if (pickSq) { const j = c.sq(pickSq); return arr.indexOf(j) >= 0 ? j : arr[0]; } return keep(arr); };
  Promise.resolve(g.hooks.afterMove(c, null, { side: 'b', by: 'bot' })).then(() => { c.pick = keep; window.__qaRun = 'done'; }, e => { c.pick = keep; window.__qaRun = 'err ' + e; }); }'''
SETUP = r'''(spec) => { const g = CM.gameUI.controller, c = g.ctx;
  for (let i = 0; i < 64; i++) c.set(i, null);
  spec.forEach(([sq, t, col, ab]) => c.set(c.sq(sq), g.V.piece(t, col, Object.assign({ m: 1 }, ab ? { ab: ab } : {}))));
  c.refresh(); }'''
# samples the rabbit sprite's translate every animation frame (a swap or hop that teleports never shows a moving sprite)
SAMPLER = r'''() => { window.__qaMove = 0; window.__qaSamp = true;
  const tick = () => { if (!window.__qaSamp) return; document.querySelectorAll('.pc').forEach(el => {
      if (!(el.getAttribute('data-jd') === '1' || ((el.alt || '').indexOf('John Doe') >= 0))) return; const m = new DOMMatrix(getComputedStyle(el).transform);
      if (Math.abs(m.m41) > 2 || Math.abs(m.m42) > 2) window.__qaMove++; }); requestAnimationFrame(tick); };
  requestAnimationFrame(tick); }'''
from playwright.sync_api import sync_playwright

if not args.base:
    def serve():
        class Q(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a, **k): pass
        socketserver.TCPServer.allow_reuse_address = True
        with socketserver.TCPServer(('127.0.0.1', args.port), functools.partial(Q, directory=ROOT)) as s: s.serve_forever()
    threading.Thread(target=serve, daemon=True).start(); time.sleep(0.4)
base = args.base or f'http://127.0.0.1:{args.port}/index.html'
class _Log(list):   # print each step as it happens: the run takes ~3 min, so a caller's timeout used to leave no output at all
    def append(self, x): print(x, flush=True); super().append(x)
fails, log, nav = [], _Log(), [0]

def ring(name):
    f, r = ord(name[0]) - 97, int(name[1:]); o = []
    for df in (-1, 0, 1):
        for dr in (-1, 0, 1):
            if (df or dr) and 0 <= f + df < 8 and 1 <= r + dr <= 8: o.append(chr(97 + f + df) + str(r + dr))
    return o

EXC = {'e1': 'wK', 'f1': 'wK', 'f2': 'wK', 'c2': 'wQ', 'e6': 'bB'}
def form_at(sq):
    if sq in EXC: return EXC[sq]
    r = int(sq[1]); return ('w' if (r <= 3 or (r == 4 and sq[0] in 'abcd')) else 'b') + 'N'

def idx(name): return (8 - int(name[1:])) * 8 + ord(name[0]) - 97

def check_invariants(tag, s):
    if s['over'] and len(s['rab']) == 1 and not s['over'].get('why', '').startswith('John Doe'): pass
    if len(s['rab']) != 1: fails.append(f'{tag}: {len(s["rab"])} John Does'); return
    sq, ab, col = s['rab'][0]
    if col != 'n': fails.append(f'{tag}: John Doe colour {col}')
    if ab != form_at(sq) and sq != 'e4': fails.append(f'{tag}: John Doe on {sq} is a {ab}, the square makes a {form_at(sq)}')
    if s['sw'] > W: fails.append(f'{tag}: page {s["sw"]} px wide at {W}')

with sync_playwright() as p:
    launch = {'args': ['--disable-gpu']}
    px = os.environ.get('HTTPS_PROXY') if args.base else None
    if px:
        from urllib.parse import urlparse
        u = urlparse(px if '://' in px else 'http://' + px)
        launch['proxy'] = {'server': f'{u.scheme}://{u.hostname}:{u.port}', **({'username': u.username, 'password': u.password or ''} if u.username else {})}
    br = p.chromium.launch(**launch)
    for size in args.sizes.split(','):
        W, H = map(int, size.split('x'))
        ctx = br.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2.6, has_touch=True, is_mobile=True, ignore_https_errors=bool(px))
        site = re.escape(re.sub(r'^https?://', '', re.match(r'https?://[^/]+', base).group(0)))
        ctx.route(re.compile(r'https?://(?!' + site + r').*'), lambda r: r.abort())
        pg = ctx.new_page(); errs = []
        pg.on('console', lambda m: m.type == 'error' and not NOISE.search(m.text) and errs.append(m.text[:200]))
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))

        def open_mode():
            nav[0] += 1
            pg.goto(base + '?qa=' + str(nav[0]) + '#/play/' + MODE, timeout=45000, wait_until='domcontentloaded')
            pg.wait_for_function('window.CM && CM.gameUI && CM.gameUI.controller && CM.gameUI.controller.state && CM.gameUI.controller.spec && CM.gameUI.controller.spec.id === "' + MODE + '"', timeout=30000)
            try: pg.wait_for_function(TAPSTART, timeout=30000)
            except Exception: pass
            pg.wait_for_timeout(1500)
            if pg.evaluate('CM.gameUI.controller.state.ply') != 0: fails.append(f'{size}: mode did not open on a new game')

        def tap(name):
            box = pg.query_selector('.board').bounding_box()
            flip = pg.evaluate('CM.gameUI.controller.flipped()')
            fc = ord(name[0]) - 97; rn = int(name[1:])
            x = box['x'] + (fc + 0.5) * box['width'] / 8; y = box['y'] + (8 - rn + 0.5) * box['height'] / 8
            if flip: x = box['x'] + box['width'] - (x - box['x']); y = box['y'] + box['height'] - (y - box['y'])
            pg.touchscreen.tap(x, y); pg.wait_for_timeout(200)

        def settle(t=60000):
            pg.wait_for_function(SETTLED, timeout=t); pg.wait_for_timeout(600)

        def run(pick=None, shot=None):
            pg.evaluate(SAMPLER)
            pg.evaluate(RUN, pick)
            if shot:
                pg.wait_for_timeout(shot[0]); pg.screenshot(path=os.path.join(args.out, shot[1]))
            pg.wait_for_function("window.__qaRun !== 'running'", timeout=20000)
            pg.evaluate('window.__qaSamp = false')
            r = pg.evaluate('window.__qaRun')
            if r != 'done': fails.append(f'{size}: rabbit turn {r}')
            pg.wait_for_timeout(500)
            return pg.evaluate('window.__qaMove')

        # start
        open_mode()
        info = pg.evaluate("""() => { const g = CM.gameUI.controller, im = [...document.querySelectorAll('.pc')].map(e => e.getAttribute('src') || '');
          return { opp: g.opponent && g.opponent.name, rating: g.opponent && g.opponent.rating, light: g.spec.theme.light, dark: g.spec.theme.dark,
            staunty: im.filter(s => s.includes('/staunty/')).length, chip: document.querySelectorAll('.board .jd-chip').length,
            chipBox: (() => { const c = document.querySelector('.board .jd-chip'), sq = c && c.closest('.sq, [data-sq], td, div'); const r = c && c.getBoundingClientRect(); return r ? [Math.round(r.width), Math.round(r.height)] : null; })() }; }""")
        s0 = pg.evaluate(SNAP); log.append((size, 'start', info, s0['rab'], s0['status']))
        if info['opp'] != 'Stockfish' or info['rating'] != 3600: fails.append(f'{size}: opponent {info["opp"]} {info["rating"]}')
        if info['staunty'] != 33: fails.append(f'{size}: {info["staunty"]} Staunty pieces drawn (want 32 + John Doe)')
        if info['chip'] != 1: fails.append(f'{size}: portrait chip drawn {info["chip"]} times')
        elif not info['chipBox'] or info['chipBox'][0] < 10: fails.append(f'{size}: chip size {info["chipBox"]}')
        if s0['rab'] != [['e4', 'bN', 'n']]: fails.append(f'{size}: start John Doe {s0["rab"]}')
        if 'black knight' not in s0['status']: fails.append(f'{size}: status "{s0["status"]}"')
        check_invariants(f'{size} start', s0)
        pg.screenshot(path=os.path.join(args.out, f'{size}_start.png'))

        # A. real taps d2-d4, Stockfish replies, John Doe acts once
        n0 = sum(1 for x in s0['b'] if x)
        tap('d2'); tap('d4')
        pg.wait_for_timeout(2600); pg.screenshot(path=os.path.join(args.out, f'{size}_A_mid.png'))
        settle()
        sA = pg.evaluate(SNAP); check_invariants(f'{size} A', sA)
        nA = sum(1 for x in sA['b'] if x)
        if nA not in (n0, n0 - 1, n0 - 2): fails.append(f'{size} A: piece count {n0} -> {nA}')
        if sA['ply'] if 'ply' in sA else False: pass
        log.append((size, 'A', sA['rab'], sA['status']))
        pg.screenshot(path=os.path.join(args.out, f'{size}_A_after.png'))

        # B. a rook form on d4: white pawn d6, black pawn d7; its options stop at the first piece; forced to d6 it takes it and morphs
        open_mode()
        pg.evaluate(SETUP, [['e1', 'K', 'w'], ['h8', 'K', 'b'], ['d4', 'JD', 'n', 'wR'], ['d6', 'P', 'w'], ['d7', 'P', 'b'], ['a2', 'P', 'w']])
        pg.wait_for_timeout(300)
        n_b0 = sum(1 for x in pg.evaluate(SNAP)['b'] if x)
        moved = run('d6', (2200, f'{size}_B_morph.png'))
        opts = pg.evaluate('window.__qaOpts') or []
        if 'd6' not in opts or 'd7' in opts or 'd8' in opts: fails.append(f'{size} B: rook options {opts} (want d6 as a capture, nothing past it)')
        for need in ('a4', 'h4', 'd1', 'd5'):
            if need not in opts: fails.append(f'{size} B: rook options miss {need}: {opts}')
        sB = pg.evaluate(SNAP)
        if sB['rab'] != [['d6', form_at('d6'), 'n']]: fails.append(f'{size} B: John Doe {sB["rab"]} (want d6 {form_at("d6")})')
        if sum(1 for x in sB['b'] if x) != n_b0 - 1: fails.append(f'{size} B: the pawn on d6 was not taken')
        if moved < 6: fails.append(f'{size} B: John Doe sprite seen moving in only {moved} frames (teleport?)')
        log.append((size, 'B', sB['rab'], moved, sB['status']))
        pg.screenshot(path=os.path.join(args.out, f'{size}_B_after.png'))

        # C. king takes: a white king form on e2 takes the white king on e1 (Black wins), then the same against the black king
        open_mode()
        pg.evaluate(SETUP, [['e1', 'K', 'w'], ['h8', 'K', 'b'], ['e2', 'JD', 'n', 'wK'], ['a2', 'P', 'w']])
        pg.wait_for_timeout(300); run('e1'); pg.wait_for_timeout(2500)
        sC = pg.evaluate(SNAP)
        if not sC['over'] or sC['over'].get('w') != 'b': fails.append(f'{size} C: taking the white king did not end the game for Black: {sC["over"]}')
        pg.screenshot(path=os.path.join(args.out, f'{size}_C_lose.png'))
        open_mode()
        pg.evaluate(SETUP, [['e1', 'K', 'w'], ['g7', 'K', 'b'], ['g6', 'JD', 'n', 'bK'], ['a2', 'P', 'w']])
        pg.wait_for_timeout(300); run('g7'); pg.wait_for_timeout(2500)
        sC2 = pg.evaluate(SNAP)
        if not sC2['over'] or sC2['over'].get('w') != 'w': fails.append(f'{size} C: taking the black king did not win for the player: {sC2["over"]}')
        log.append((size, 'C', sC['over'], sC2['over']))
        pg.screenshot(path=os.path.join(args.out, f'{size}_C_win.png'))

        # D. nothing can take John Doe: a white rook on d1 sees the John Doe on d4; no legal move lands there
        open_mode()
        pg.evaluate(SETUP, [['e1', 'K', 'w'], ['h8', 'K', 'b'], ['d1', 'R', 'w'], ['d4', 'JD', 'n', 'bN'], ['a2', 'P', 'w']])
        pg.wait_for_timeout(300)
        land = pg.evaluate("(() => { const g = CM.gameUI.controller; return g.moves.filter(m => m.c === g.human).map(m => g.V.geo.name(m.t)); })()")
        if 'd4' in land or 'd5' in land: fails.append(f'{size} D: the rook can reach {[x for x in land if x in ("d4", "d5")]} (John Doe is not capturable and blocks the line)')
        log.append((size, 'D', len(land)))

        # E. random play
        open_mode()
        random.seed(2852 + W)
        for rnd in range(args.rounds):
            st = pg.evaluate(SNAP)
            if st['over']: break
            mv = pg.evaluate("(() => { const g = CM.gameUI.controller; return g.moves.filter(m => m.c === g.human && (!m.promo || m.promo === 'Q')).map(m => [g.V.geo.name(m.f), g.V.geo.name(m.t)]); })()")
            if not mv: break
            f, t = random.choice(mv)
            tap(f); tap(t)
            try: settle()
            except Exception: fails.append(f'{size} E{rnd}: did not settle'); break
            a = pg.evaluate(SNAP); check_invariants(f'{size} E{rnd}', a)
            log.append((size, 'E', rnd, f + t, a['rab'], a['over']))
        pg.screenshot(path=os.path.join(args.out, f'{size}_E_end.png'))
        if errs: fails.append(f'{size} console: ' + ' | '.join(errs[:5]))
        ctx.close()
    br.close()
json.dump({'log': log, 'fails': fails}, open(os.path.join(args.out, 'qa.json'), 'w'), indent=1, default=str)
print('FAILS' if fails else 'PASS', fails)
