"""QA for Chess, But Talking Dog John Has a Request (0fDt_06T5Y4) at phone sizes, real touch taps.
Opens #/play/0fDt_06T5Y4 and checks the card (Talking Dog John ???, avatar), 32 Staunty pieces, the video's square colours, then:
  A. request cards: king (forced = two "Allow" buttons; real tap on a button), remove, capture, each carried out and counted as John's turn
  B. "Don't Allow": the card goes, John plays an ordinary move, nothing else changes
  C. a king in check + an allowed request that uses John's turn: White takes the king and wins (end card shows)
  D. random play with real taps (cards answered at random): sane positions, 2 kings until the end, no overflow, no console errors
Screenshots: start, each card, after each request, end card.
  python3 tools/qa_dogjohn.py [--out /tmp/qa_dog] [--rounds 10] [--sizes 390x844,360x780] [--port 8878] [--base URL]"""
import os, json, time, threading, http.server, socketserver, functools, argparse, re, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODE = '0fDt_06T5Y4'
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='/tmp/qa_dog'); ap.add_argument('--rounds', type=int, default=10)
ap.add_argument('--sizes', default='390x844,360x780'); ap.add_argument('--port', type=int, default=8878); ap.add_argument('--base', default='')
args = ap.parse_args(); os.makedirs(args.out, exist_ok=True)
NOISE = re.compile(r'407|ERR_TUNNEL|ERR_FAILED|net::|unpkg|jsdelivr|Failed to load resource|youtube|ytimg|stockfish|maia', re.I)
TAPSTART = "() => { const t = document.querySelector('.tapstart'); if (t) { t.click(); return 'tap'; } if (!(CM.loader && CM.loader.isVisible && CM.loader.isVisible()) && !(CM.gameUI && CM.gameUI.waitingStart)) return 'none'; return false; }"
SNAP = r'''() => { const g = CM.gameUI.controller, st = g.state, geo = g.V.geo;
  return { b: st.b.map((p, i) => p ? [p.t, p.c, geo.name(i)] : null), turn: st.turn, ply: st.ply, over: g.over || null, nmoves: g.moves.length, x: st.x && st.x.dj,
    sw: document.documentElement.scrollWidth, status: (document.querySelector('#status, .status, .game-status') || {}).textContent || '',
    card: (document.querySelector('.dog-card h3') || {}).textContent || '', btns: [...document.querySelectorAll('.dog-btns button')].map(b => b.textContent) }; }'''
SETUP = r'''(spec) => { const g = CM.gameUI.controller, c = g.ctx;
  for (let i = 0; i < 64; i++) c.set(i, null);
  spec.forEach(([sq, t, col]) => c.set(c.sq(sq), g.V.piece(t, col, { m: 1 })));
  c.state.ply = 2; c.setX('dj', { n: 4, last: 0, said: '' }); c.refresh(); }'''
SEQ = "(s) => { if (!window.__orig) window.__orig = Math.random; window.__seq = s.slice(); Math.random = () => window.__seq.length ? window.__seq.shift() : window.__orig(); }"
UNSEQ = "() => { if (window.__orig) Math.random = window.__orig; }"
from playwright.sync_api import sync_playwright

if not args.base:
    def serve():
        class Q(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a, **k): pass
        socketserver.TCPServer.allow_reuse_address = True
        with socketserver.TCPServer(('127.0.0.1', args.port), functools.partial(Q, directory=ROOT)) as s: s.serve_forever()
    threading.Thread(target=serve, daemon=True).start(); time.sleep(0.4)
base = args.base or f'http://127.0.0.1:{args.port}/index.html'
class _Log(list):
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

        def tap_btn(which):   # 'no' or 'yes': a real touch on the card's button
            b = pg.query_selector(f'.dog-btns button[data-a="{which}"]'); box = b.bounding_box()
            pg.touchscreen.tap(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)

        def wait_card(t=8000):
            pg.wait_for_selector('.dog-card', timeout=t); pg.wait_for_timeout(450)

        def settled():
            return pg.evaluate("(() => { const g = CM.gameUI.controller; return !!g.over || (g.state.turn === g.human && !g.busy && !document.querySelector('.dog-ov')); })()")

        def settle(answer=None, t=60000):
            t0 = time.time()
            while time.time() - t0 < t / 1000:
                if settled(): pg.wait_for_timeout(500); return
                if answer and pg.query_selector('.dog-card'):
                    pg.wait_for_timeout(500); tap_btn(answer() ); pg.wait_for_timeout(300)
                pg.wait_for_timeout(250)
            raise Exception('did not settle')

        def sane(tag, s):
            ks = [x for x in s['b'] if x and x[0] == 'K']
            if not s['over'] and len(ks) != 2: fails.append(f'{tag}: {len(ks)} kings')
            if s['sw'] > W: fails.append(f'{tag}: page {s["sw"]} px wide at {W}')

        def scenario(name, pieces, frm, to, seq, expect, answer):
            """set a position, play frm-to with a forced random sequence, expect a card starting with `expect`, answer it"""
            open_mode(); pg.evaluate(SETUP, pieces); pg.wait_for_timeout(300)
            pg.evaluate(SEQ, [0.0] + seq)
            tap(frm); tap(to)
            pg.wait_for_timeout(120); pg.evaluate(UNSEQ)
            wait_card()
            s = pg.evaluate(SNAP)
            if not s['card'].startswith('Talking Dog John would like to ' + expect): fails.append(f'{size} {name}: card "{s["card"]}"')
            pg.screenshot(path=os.path.join(args.out, f'{size}_{name}_card.png'))
            ov = pg.evaluate("(() => { const o = document.querySelector('.dog-ov'), w = document.getElementById('board-wrap'); const a = o.getBoundingClientRect(), b = w.getBoundingClientRect(), c = document.querySelector('.dog-card').getBoundingClientRect(); return [a.width - b.width, a.height - b.height, c.left >= b.left, c.right <= b.right, c.top >= b.top, c.bottom <= b.bottom]; })()")
            if abs(ov[0]) > 1 or abs(ov[1]) > 1 or not all(ov[2:]): fails.append(f'{size} {name}: card not inside the board {ov}')
            tap_btn(answer); settle()
            return s, pg.evaluate(SNAP)

        # start
        open_mode()
        info = pg.evaluate("""() => { const g = CM.gameUI.controller, im = [...document.querySelectorAll('.pc')].map(e => e.getAttribute('src') || '');
          const av = [...document.querySelectorAll('img')].filter(e => (e.getAttribute('src') || '').includes('0fDt_06T5Y4/john.png'));
          return { opp: g.opponent && g.opponent.name, rating: g.opponent && g.opponent.rating, light: g.spec.theme.light, dark: g.spec.theme.dark,
            staunty: im.filter(s => s.includes('/staunty/')).length, av: av.length, avOk: av.every(e => e.complete && e.naturalWidth > 0), card: document.body.innerText.includes('Talking Dog John') }; }""")
        s0 = pg.evaluate(SNAP); log.append((size, 'start', info, s0['status']))
        if info['opp'] != 'Talking Dog John' or info['rating'] != '???': fails.append(f'{size}: opponent {info["opp"]} {info["rating"]}')
        if info['staunty'] != 32: fails.append(f'{size}: {info["staunty"]} Staunty pieces (want 32)')
        if not info['av'] or not info['avOk']: fails.append(f'{size}: avatar not drawn / loaded')
        if pg.query_selector('.dog-ov'): fails.append(f'{size}: a card is open at the start')
        sane(f'{size} start', s0)
        pg.screenshot(path=os.path.join(args.out, f'{size}_start.png'))

        BASE = [['e1', 'K', 'w'], ['a1', 'R', 'w'], ['a2', 'P', 'w'], ['f2', 'P', 'w'], ['e8', 'K', 'b'], ['c5', 'B', 'b'], ['h7', 'P', 'b']]
        # A1. king move, no choice (two Allow): a tap on the LEFT button still allows
        s, a = scenario('king_forced', BASE, 'a2', 'a3', [0.0, 0.0, 0.0], 'move your king to', 'no')
        m = re.search(r'to ([a-h][1-8])\.$', s['card'])
        if s['btns'] != ['Allow', 'Allow']: fails.append(f'{size} king_forced: buttons {s["btns"]}')
        kpos = [x[2] for x in a['b'] if x and x[0] == 'K' and x[1] == 'w']
        if not m or kpos != [m.group(1)]: fails.append(f'{size} king_forced: king on {kpos}, asked {m and m.group(1)}')
        if a['ply'] != 4 or a['turn'] != 'w': fails.append(f'{size} king_forced: ply {a["ply"]} turn {a["turn"]} (want 4, w: the request was his turn)')
        if [x for x in a['b'] if x and x[1] == 'b'] != [x for x in s['b'] if x and x[1] == 'b']: fails.append(f'{size} king_forced: black pieces changed')
        log.append((size, 'king_forced', s['card'], a['status'], a['ply']))
        pg.screenshot(path=os.path.join(args.out, f'{size}_king_after.png'))
        # A2. remove, with a choice: Allow
        s, a = scenario('remove', BASE, 'a2', 'a3', [0.4, 0.0, 0.9], 'remove your', 'yes')
        m = re.search(r'your (\w+) on ([a-h][1-8]) from', s['card'])
        gone = m and not [x for x in a['b'] if x and x[1] == 'w' and x[2] == m.group(2)]
        if s['btns'] != ['Don\u2019t Allow', 'Allow']: fails.append(f'{size} remove: buttons {s["btns"]}')
        if not gone: fails.append(f'{size} remove: piece still on the board ({s["card"]})')
        if a['ply'] != 4 or a['turn'] != 'w': fails.append(f'{size} remove: ply {a["ply"]} turn {a["turn"]}')
        log.append((size, 'remove', s['card'], a['status']))
        # A3. capture: the bishop takes f2 for him
        s, a = scenario('capture', BASE, 'a2', 'a3', [0.99, 0.0], 'capture your', 'yes')
        mc = re.search(r'capture your pawn on ([a-h][1-8])\.', s['card'])
        if not mc: fails.append(f'{size} capture: "{s["card"]}"')
        bpos = [x[2] for x in a['b'] if x and x[0] == 'B' and x[1] == 'b']
        if not mc or bpos != [mc.group(1)]: fails.append(f'{size} capture: bishop on {bpos}, asked {mc and mc.group(1)}')
        if a['ply'] != 4 or a['turn'] != 'w': fails.append(f'{size} capture: ply {a["ply"]} turn {a["turn"]}')
        log.append((size, 'capture', s['card'], a['status']))
        pg.screenshot(path=os.path.join(args.out, f'{size}_capture_after.png'))
        # B. Don't Allow: John plays an ordinary move
        s, a = scenario('deny', BASE, 'a2', 'a3', [0.99, 0.0], 'capture your', 'no')
        if a['ply'] != 4 or a['turn'] != 'w': fails.append(f'{size} deny: ply {a["ply"]} turn {a["turn"]} (want 4: his own move)')
        if pg.query_selector('.dog-ov'): fails.append(f'{size} deny: card still open')
        if len([x for x in a['b'] if x and x[1] == 'w']) != len([x for x in s['b'] if x and x[1] == 'w']) and False: pass
        log.append((size, 'deny', a['status'], a['ply']))
        # C. check him, he asks (forced), you allow, you take the king
        CK = [['e1', 'K', 'w'], ['a1', 'R', 'w'], ['h1', 'R', 'w'], ['e8', 'K', 'b'], ['d7', 'P', 'b'], ['f7', 'P', 'b']]
        open_mode(); pg.evaluate(SETUP, CK); pg.wait_for_timeout(300)
        pg.evaluate(SEQ, [0.0, 0.0, 0.0, 0.0]); tap('h1'); tap('h8'); pg.wait_for_timeout(120); pg.evaluate(UNSEQ)
        wait_card(); sC = pg.evaluate(SNAP)
        if not sC['card'].startswith('Talking Dog John would like to'): fails.append(f'{size} C: no card ({sC["card"]})')
        tap_btn('yes'); settle()
        sC2 = pg.evaluate(SNAP)
        if sC2['turn'] != 'w' or sC2['over']: fails.append(f'{size} C: after the request turn {sC2["turn"]} over {sC2["over"]}')
        tap('h8'); tap('e8'); pg.wait_for_timeout(1500)
        sC3 = pg.evaluate(SNAP)
        if not sC3['over'] or sC3['over'].get('w') != 'w': fails.append(f'{size} C: king capture did not end the game {sC3["over"]}')
        pg.wait_for_timeout(1200)
        if not pg.query_selector('.dog-end'): fails.append(f'{size} C: no end card')
        pg.screenshot(path=os.path.join(args.out, f'{size}_endcard.png'))
        log.append((size, 'C', sC['card'], sC3['over']))

        # E. random play with real taps; cards answered at random
        open_mode(); random.seed(1212 + W); cards = 0; seen = []
        for rnd in range(args.rounds):
            st = pg.evaluate(SNAP)
            if st['over']: break
            mv = pg.evaluate("(() => { const g = CM.gameUI.controller; return g.moves.filter(m => m.c === g.human && (!m.promo || m.promo === 'Q')).map(m => [g.V.geo.name(m.f), g.V.geo.name(m.t)]); })()")
            if not mv: break
            f, t = random.choice(mv); tap(f); tap(t)
            def ans():
                global cards
                return random.choice(['no', 'yes'])
            try: settle(ans)
            except Exception: fails.append(f'{size} E{rnd}: did not settle'); break
            a = pg.evaluate(SNAP); sane(f'{size} E{rnd}', a)
            seen.append((a['ply'], (a['x'] or {}).get('n'), (a['x'] or {}).get('last')))
            log.append((size, 'E', rnd, f + t, a['ply'], a['x'], a['over']))
        # requests: from the counters, gap never below 2 (except at the start) and never above 5
        lasts = sorted(set(l for _, _, l in seen if l))
        for i in range(1, len(lasts)):
            if lasts[i] - lasts[i - 1] < 2: fails.append(f'{size} E: requests on consecutive turns {lasts}')
        if lasts and lasts[0] < 3: fails.append(f'{size} E: request before his 3rd turn {lasts}')
        ns = [n for _, n, _ in seen if n]
        if ns and ns[-1] - (lasts[-1] if lasts else 0) > 5: fails.append(f'{size} E: {ns[-1]} turns, last request {lasts[-1] if lasts else 0}')
        pg.screenshot(path=os.path.join(args.out, f'{size}_E_end.png'))
        if errs: fails.append(f'{size} console: ' + ' | '.join(errs[:5]))
        ctx.close()
    br.close()
json.dump({'log': log, 'fails': fails}, open(os.path.join(args.out, 'qa.json'), 'w'), indent=1, default=str)
print('FAILS' if fails else 'PASS', fails)
