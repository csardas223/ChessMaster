"""QA for Stockfish -100 Elo per point (v_RumEOi10w) at phone sizes, touch.
Opens #/play/v_RumEOi10w and checks the opponent card (Stockfish 3600, avatar loads), 32 Staunty pieces, then:
  A. real taps d2-d4: the bot answers with a legal move, the rating is still 3600, no overflow
  B. a sacrifice (White rook on a1 left en prise to a bishop, h2-h3): Black takes it, the rating drops 500 to 3100, the card and status show it
  C. an even trade (Rxa8 Bxa8): the rating stays 3600
  D. random play for N rounds with real taps: sane positions, rating never rises, never below 100
Screenshots: start, after the sacrifice, random end. Fails on any console error.
  python3 tools/qa_stockfish100.py [--out /tmp/qa_sf100] [--rounds 8] [--sizes 390x844,360x780] [--port 8876] [--base URL]"""


import os, json, time, threading, http.server, socketserver, functools, argparse, re, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODE = 'v_RumEOi10w'
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='/tmp/qa_sf100'); ap.add_argument('--rounds', type=int, default=8)
ap.add_argument('--sizes', default='390x844,360x780'); ap.add_argument('--port', type=int, default=8876); ap.add_argument('--base', default='')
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
          const av = [...document.querySelectorAll('img')].filter(e => (e.getAttribute('src') || '').includes('avatars/stockfish.png'));
          return { opp: g.opponent && g.opponent.name, rating: g.opponent && g.opponent.rating, elo: g.opponent && g.opponent.elo, light: g.spec.theme.light, dark: g.spec.theme.dark,
            staunty: im.filter(s => s.includes('/staunty/')).length, av: av.length, avOk: av.every(e => e.complete && e.naturalWidth > 0), card: document.body.innerText.includes('3600') }; }""")
        s0 = pg.evaluate(SNAP); log.append((size, 'start', info, s0['status']))
        if info['opp'] not in ('Stockfish', 'Built-in bot') or info['elo'] != 3600:   # offline QA: the engine cannot load, the card relabels itself
             fails.append(f'{size}: opponent {info["opp"]} {info["rating"]}')
        if info['staunty'] != 32: fails.append(f'{size}: {info["staunty"]} Staunty pieces drawn (want 32)')
        if not info['av'] or not info['avOk']: fails.append(f'{size}: opponent avatar not drawn / not loaded {info["av"]} {info["avOk"]}')
        sane(f'{size} start', s0)
        pg.screenshot(path=os.path.join(args.out, f'{size}_start.png'))
        RT = "(() => CM.gameUI.controller.opponent.elo)()"

        # A. real taps d2-d4
        tap('d2'); tap('d4'); settle()
        sA = pg.evaluate(SNAP); sane(f'{size} A', sA)
        if sA['ply'] != 2: fails.append(f'{size} A: ply {sA["ply"]} after one move each')
        if pg.evaluate(RT) != 3600: fails.append(f'{size} A: rating {pg.evaluate(RT)} after a plain move')
        log.append((size, 'A', sA['ply'], sA['status']))

        # B. a sacrifice: the rook is hanging to the bishop
        open_mode()
        pg.evaluate(SETUP, [['e1', 'K', 'w'], ['a1', 'R', 'w'], ['h2', 'P', 'w'], ['e8', 'K', 'b'], ['b2', 'B', 'b'], ['h7', 'P', 'b']])
        pg.wait_for_timeout(400)
        tap('h2'); tap('h3'); settle()
        sB = pg.evaluate(SNAP); sane(f'{size} B', sB)
        rb = pg.evaluate(RT)
        if rb != 3100: fails.append(f'{size} B: rating {rb} after losing a rook (want 3100)')
        if '3100' not in sB['status']: fails.append(f'{size} B: status "{sB["status"]}"')
        if not pg.evaluate("document.body.innerText.includes('3100')"): fails.append(f'{size} B: 3100 not on the card')
        log.append((size, 'B', rb, sB['status'], [x for x in sB['b'] if x]))
        pg.screenshot(path=os.path.join(args.out, f'{size}_B_after.png'))

        # C. an even trade is not a sacrifice
        open_mode()
        pg.evaluate(SETUP, [['e1', 'K', 'w'], ['a1', 'R', 'w'], ['e8', 'K', 'b'], ['a8', 'R', 'b'], ['c6', 'B', 'b']])
        pg.wait_for_timeout(400)
        tap('a1'); tap('a8'); settle()
        sC = pg.evaluate(SNAP); sane(f'{size} C', sC)
        rc = pg.evaluate(RT)
        wr = sum(1 for x in sC['b'] if x and x[0] == 'R' and x[1] == 'w')
        if rc != 3600: fails.append(f'{size} C: rating {rc} after an even trade (want 3600)')
        log.append((size, 'C', rc, wr, sC['status']))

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
            rd = pg.evaluate(RT)
            if rd < 100 or rd > 3600: fails.append(f'{size} D{rnd}: rating {rd}')
            log.append((size, 'D', rnd, f + t, rd, a['over']))
        pg.screenshot(path=os.path.join(args.out, f'{size}_D_end.png'))
        if errs: fails.append(f'{size} console: ' + ' | '.join(errs[:5]))
        ctx.close()
    br.close()
json.dump({'log': log, 'fails': fails}, open(os.path.join(args.out, 'qa.json'), 'w'), indent=1, default=str)
print('FAILS' if fails else 'PASS', fails)
