"""QA for SCP-1875 (3YnsJ9oG6Ds) at phone sizes, touch.
Opens #/play/3YnsJ9oG6Ds and checks the opponent card (SCP-1875 ???, avatar loads), 32 Staunty pieces, then:
  A. real taps d2-d4: the bot answers with a legal move, status names an Elo, no overflow
  B. the over-4000 move (forced: Math.random pinned low, ply 2, White rooks on a1/h1): a Black piece ends on a rook square, that
     rook is gone, the sprite SLID (sampled transforms), the toast shows, White can then move with a real tap
  C. a normal roll (Math.random pinned high) never jumps: Black's reply is an ordinary legal move
  D. random play for N rounds with real taps: after each settled round the position is sane (two kings, no overflow)
Screenshots: start, mid-glitch, after the glitch, random end. Fails on any console error.
  python3 tools/qa_scp1875.py [--out /tmp/qa_scp1875] [--rounds 8] [--sizes 390x844,360x780] [--port 8875] [--base URL]"""

import os, json, time, threading, http.server, socketserver, functools, argparse, re, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODE = '3YnsJ9oG6Ds'
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='/tmp/qa_scp1875'); ap.add_argument('--rounds', type=int, default=8)
ap.add_argument('--sizes', default='390x844,360x780'); ap.add_argument('--port', type=int, default=8875); ap.add_argument('--base', default='')
args = ap.parse_args(); os.makedirs(args.out, exist_ok=True)
NOISE = re.compile(r'407|ERR_TUNNEL|ERR_FAILED|net::|unpkg|jsdelivr|Failed to load resource|youtube|ytimg|stockfish|maia', re.I)
TAPSTART = "() => { const t = document.querySelector('.tapstart'); if (t) { t.click(); return 'tap'; } if (!(CM.loader && CM.loader.isVisible && CM.loader.isVisible()) && !(CM.gameUI && CM.gameUI.waitingStart)) return 'none'; return false; }"
SNAP = r'''() => { const g = CM.gameUI.controller, st = g.state, geo = g.V.geo;
  return { b: st.b.map((p, i) => p ? [p.t, p.c, geo.name(i)] : null), turn: st.turn, ply: st.ply, human: g.human, over: g.over || null, nmoves: g.moves.length,
    sw: document.documentElement.scrollWidth, status: (document.querySelector('#status, .status, .game-status') || {}).textContent || '' }; }'''
SETTLED = "(() => { const g = CM.gameUI.controller; return g.over || (g.state.turn === g.human && !g.busy && !g._hookBusy); })()"
SETUP = r'''(spec) => { const g = CM.gameUI.controller, c = g.ctx;
  for (let i = 0; i < 64; i++) c.set(i, null);
  spec.forEach(([sq, t, col]) => c.set(c.sq(sq), g.V.piece(t, col, { m: 1 })));
  c.state.ply = 2; c.refresh(); }'''
SAMPLER = r'''() => { window.__qaMove = 0; window.__qaSamp = true;
  const tick = () => { if (!window.__qaSamp) return; document.querySelectorAll('.pc').forEach(el => { const m = new DOMMatrix(getComputedStyle(el).transform);
      if (Math.abs(m.m41) > 6 || Math.abs(m.m42) > 6) window.__qaMove++; }); requestAnimationFrame(tick); };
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

        def sane(tag, s):
            ks = [x for x in s['b'] if x and x[0] == 'K']
            if not s['over'] and len(ks) != 2: fails.append(f'{tag}: {len(ks)} kings')
            if s['sw'] > W: fails.append(f'{tag}: page {s["sw"]} px wide at {W}')

        # start
        open_mode()
        info = pg.evaluate("""() => { const g = CM.gameUI.controller, im = [...document.querySelectorAll('.pc')].map(e => e.getAttribute('src') || '');
          const av = [...document.querySelectorAll('img')].filter(e => (e.getAttribute('src') || '').includes('scp1875.png'));
          return { opp: g.opponent && g.opponent.name, rating: g.opponent && g.opponent.rating, light: g.spec.theme.light, dark: g.spec.theme.dark,
            staunty: im.filter(s => s.includes('/staunty/')).length, av: av.length, avOk: av.every(e => e.complete && e.naturalWidth > 0) }; }""")
        s0 = pg.evaluate(SNAP); log.append((size, 'start', info, s0['status']))
        if info['opp'] != 'SCP-1875' or info['rating'] != '???': fails.append(f'{size}: opponent {info["opp"]} {info["rating"]}')
        if info['staunty'] != 32: fails.append(f'{size}: {info["staunty"]} Staunty pieces drawn (want 32)')
        if not info['av'] or not info['avOk']: fails.append(f'{size}: opponent avatar not drawn / not loaded {info["av"]} {info["avOk"]}')
        sane(f'{size} start', s0)
        pg.screenshot(path=os.path.join(args.out, f'{size}_start.png'))

        # A. real taps d2-d4
        tap('d2'); tap('d4'); settle()
        sA = pg.evaluate(SNAP); sane(f'{size} A', sA)
        if sA['ply'] != 2: fails.append(f'{size} A: ply {sA["ply"]} after one move each')
        if 'Elo' not in sA['status']: fails.append(f'{size} A: status "{sA["status"]}" names no Elo')
        log.append((size, 'A', sA['ply'], sA['status']))
        pg.screenshot(path=os.path.join(args.out, f'{size}_A_after.png'))

        # B. the over-4000 move, forced
        open_mode()
        pg.evaluate("window.__rnd = Math.random; Math.random = () => 0.01")
        pg.evaluate(SETUP, [['e1', 'K', 'w'], ['a1', 'R', 'w'], ['h1', 'R', 'w'], ['a2', 'P', 'w'], ['e8', 'K', 'b'], ['d8', 'Q', 'b'], ['a7', 'P', 'b'], ['b7', 'P', 'b']])
        pg.wait_for_timeout(400)
        wr0 = sum(1 for x in pg.evaluate(SNAP)['b'] if x and x[0] == 'R' and x[1] == 'w')
        pg.evaluate(SAMPLER)
        tap('a2'); tap('a3')
        pg.wait_for_timeout(2300); pg.screenshot(path=os.path.join(args.out, f'{size}_B_mid.png'))
        settle()
        pg.evaluate('window.__qaSamp = false; Math.random = window.__rnd')
        moved = pg.evaluate('window.__qaMove')
        sB = pg.evaluate(SNAP); sane(f'{size} B', sB)
        wr1 = sum(1 for x in sB['b'] if x and x[0] == 'R' and x[1] == 'w')
        on = [x for x in sB['b'] if x and x[2] in ('a1', 'h1') and x[1] == 'b']
        if wr1 != wr0 - 1: fails.append(f'{size} B: white rooks {wr0} -> {wr1} (the jump should take one)')
        if not on: fails.append(f'{size} B: no black piece on a1/h1: {[x for x in sB["b"] if x and x[2] in ("a1", "h1")]}')
        if moved < 6: fails.append(f'{size} B: sprites seen moving in only {moved} frames (teleport?)')
        if sB['turn'] != 'w' or sB['nmoves'] == 0: fails.append(f'{size} B: not the player turn after the jump: {sB["turn"]} {sB["nmoves"]}')
        if 'over 4000' not in sB['status'].lower(): fails.append(f'{size} B: status "{sB["status"]}"')
        log.append((size, 'B', on, moved, sB['status']))
        pg.screenshot(path=os.path.join(args.out, f'{size}_B_after.png'))
        mv = pg.evaluate("(() => { const g = CM.gameUI.controller; return g.moves.filter(m => m.c === g.human).map(m => [g.V.geo.name(m.f), g.V.geo.name(m.t)]); })()")
        if mv:
            f, t = mv[0]; tap(f); tap(t); pg.wait_for_timeout(800)
            if pg.evaluate('CM.gameUI.controller.state.ply') < sB['ply'] + 1: fails.append(f'{size} B: the player next move {f}{t} was not played')

        # C. a normal roll never jumps
        open_mode()
        pg.evaluate("window.__rnd = Math.random; Math.random = () => 0.9")
        pg.evaluate(SETUP, [['e1', 'K', 'w'], ['a1', 'R', 'w'], ['h1', 'R', 'w'], ['a2', 'P', 'w'], ['e8', 'K', 'b'], ['d8', 'Q', 'b'], ['a7', 'P', 'b'], ['b7', 'P', 'b']])
        pg.wait_for_timeout(300)
        tap('a2'); tap('a3'); settle()
        pg.evaluate('Math.random = window.__rnd')
        sC = pg.evaluate(SNAP)
        wrC = sum(1 for x in sC['b'] if x and x[0] == 'R' and x[1] == 'w')
        if wrC != 2: fails.append(f'{size} C: a normal roll took a rook ({wrC} left)')
        if 'over 4000' in sC['status'].lower(): fails.append(f'{size} C: status "{sC["status"]}"')
        log.append((size, 'C', wrC, sC['status']))

        # D. random play
        open_mode()
        random.seed(1875 + W)
        for rnd in range(args.rounds):
            st = pg.evaluate(SNAP)
            if st['over']: break
            mv = pg.evaluate("(() => { const g = CM.gameUI.controller; return g.moves.filter(m => m.c === g.human && (!m.promo || m.promo === 'Q')).map(m => [g.V.geo.name(m.f), g.V.geo.name(m.t)]); })()")
            if not mv: break
            f, t = random.choice(mv)
            tap(f); tap(t)
            try: settle()
            except Exception: fails.append(f'{size} D{rnd}: did not settle'); break
            a = pg.evaluate(SNAP); sane(f'{size} D{rnd}', a)
            log.append((size, 'D', rnd, f + t, a['status'], a['over']))
        pg.screenshot(path=os.path.join(args.out, f'{size}_D_end.png'))
        if errs: fails.append(f'{size} console: ' + ' | '.join(errs[:5]))
        ctx.close()
    br.close()
json.dump({'log': log, 'fails': fails}, open(os.path.join(args.out, 'qa.json'), 'w'), indent=1, default=str)
print('FAILS' if fails else 'PASS', fails)
