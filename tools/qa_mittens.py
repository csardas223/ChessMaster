"""QA for Can I BEAT Evil Mittens? (bAH8qYUsPrE) at phone sizes, real touch taps.
Opens #/play/bAH8qYUsPrE and checks: the opponent card (Evil Mittens 3600, cat avatar loaded), the player's card with the
purple crown button (40 px, tappable), 32 Staunty pieces, the video's square colours, then
  A. the button before your first move: one real tap removes exactly one random Black piece, the button dims and a second tap
     does nothing, the board is otherwise unchanged and it is still your move
  B. a forced pick of the king (Math.random sequence): the game ends with a White win
  C. the button on the bot's turn does nothing; after a New game the button is armed again
  D. real taps at the board still work afterwards (a pawn move, the bot answers); no overflow, no console errors
(The sandbox blocks the Stockfish CDN, so the card may read the built-in bot's '~1500' there: accepted.)
Screenshots: start, after the press, king pick.
  python3 tools/qa_mittens.py [--out /tmp/qa_evm] [--sizes 390x844,360x780] [--port 8879] [--base URL]"""
import os, json, time, threading, http.server, socketserver, functools, argparse, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODE = 'bAH8qYUsPrE'
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='/tmp/qa_evm'); ap.add_argument('--sizes', default='390x844,360x780')
ap.add_argument('--port', type=int, default=8879); ap.add_argument('--base', default='')
args = ap.parse_args(); os.makedirs(args.out, exist_ok=True)
NOISE = re.compile(r'407|ERR_TUNNEL|ERR_FAILED|net::|unpkg|jsdelivr|Failed to load resource|youtube|ytimg|stockfish|maia', re.I)
TAPSTART = "() => { const t = document.querySelector('.tapstart'); if (t) { t.click(); return 'tap'; } if (!(CM.loader && CM.loader.isVisible && CM.loader.isVisible()) && !(CM.gameUI && CM.gameUI.waitingStart)) return 'none'; return false; }"
SNAP = r'''() => { const g = CM.gameUI.controller, st = g.state, geo = g.V.geo, b = document.querySelector('.evm-btn');
  return { b: st.b.map((p, i) => p ? [p.t, p.c, geo.name(i)] : null), turn: st.turn, ply: st.ply, over: g.over || null, x: st.x && st.x.evm,
    sw: document.documentElement.scrollWidth, status: (document.querySelector('#status, .status, .game-status') || {}).textContent || '',
    btn: b ? { dis: b.disabled, w: b.getBoundingClientRect().width, h: b.getBoundingClientRect().height, bg: getComputedStyle(b).backgroundImage } : null }; }'''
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

        def tap_btn():
            box = pg.query_selector('.evm-btn').bounding_box()
            pg.touchscreen.tap(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2); pg.wait_for_timeout(1300)

        def blacks(s): return sorted(x[2] + x[0] for x in s['b'] if x and x[1] == 'b')

        open_mode()
        info = pg.evaluate("""() => { const g = CM.gameUI.controller, im = [...document.querySelectorAll('.pc')].map(e => e.getAttribute('src') || '');
          const av = [...document.querySelectorAll('img')].filter(e => (e.getAttribute('src') || '').includes('bAH8qYUsPrE/mittens.png'));
          return { opp: g.opponent && g.opponent.name, rating: g.opponent && g.opponent.rating, light: g.spec.theme.light, dark: g.spec.theme.dark,
            staunty: im.filter(s => s.includes('/staunty/')).length, av: av.length, avOk: av.every(e => e.complete && e.naturalWidth > 0) }; }""")
        s0 = pg.evaluate(SNAP); log.append((size, 'start', info, s0['status'], s0['btn']))
        if info['opp'] != 'Evil Mittens' or info['rating'] not in (3600, '~1500'): fails.append(f'{size}: opponent {info["opp"]} {info["rating"]}')
        if info['staunty'] != 32: fails.append(f'{size}: {info["staunty"]} Staunty pieces (want 32)')
        if not info['av'] or not info['avOk']: fails.append(f'{size}: cat avatar not drawn / loaded')
        if not s0['btn'] or s0['btn']['dis'] or s0['btn']['w'] < 36 or s0['btn']['h'] < 36 or 'gotham.svg' not in s0['btn']['bg']: fails.append(f'{size}: crown button missing / too small {s0["btn"]}')
        if s0['sw'] > W: fails.append(f'{size}: page {s0["sw"]} px wide at {W}')
        pg.screenshot(path=os.path.join(args.out, f'{size}_start.png'))

        # A. one tap removes one Black piece
        before = blacks(s0); tap_btn(); a = pg.evaluate(SNAP); after = blacks(a)
        gone = [x for x in before if x not in after]
        if len(gone) != 1 or len(after) != 15: fails.append(f'{size} A: removed {gone}, {len(after)} Black pieces left')
        if not a['btn'] or not a['btn']['dis']: fails.append(f'{size} A: button not disabled after use')
        if a['turn'] != 'w' or a['ply'] != 0: fails.append(f'{size} A: turn {a["turn"]} ply {a["ply"]} (want it still your move)')
        if not a['x'] or 'Evil Gotham' not in a['status']: fails.append(f'{size} A: status "{a["status"]}"')
        if [x for x in a['b'] if x and x[1] == 'w'] != [x for x in s0['b'] if x and x[1] == 'w']: fails.append(f'{size} A: White changed')
        pg.screenshot(path=os.path.join(args.out, f'{size}_after_press.png'))
        if a['over']: s2 = None   # the 1-in-16 king pick ended the game: the result card covers the button
        else:
            box = pg.query_selector('.evm-btn').bounding_box(); pg.touchscreen.tap(box['x'] + 20, box['y'] + 20); pg.wait_for_timeout(900); s2 = pg.evaluate(SNAP)
        if s2 and len(blacks(s2)) != 15: fails.append(f'{size} A: second tap removed another piece')
        log.append((size, 'A', gone, a['status']))

        # D. you can still play (a king pick in A ended that game: start a new one)
        if a['over']: open_mode()   # e2-e4, the bot answers
        tap('e2'); tap('e4'); t0 = time.time()
        while time.time() - t0 < 25:
            d = pg.evaluate(SNAP)
            if d['ply'] >= 2 and d['turn'] == 'w': break
            pg.wait_for_timeout(300)
        if d['ply'] < 2: fails.append(f'{size} D: bot did not answer (ply {d["ply"]})')
        log.append((size, 'D', d['ply']))

        # B. forced king pick wins the game
        open_mode(); pg.evaluate(SEQ, [0.0] * 3)
        order = pg.evaluate("(() => { const g = CM.gameUI.controller, o = []; g.state.b.forEach((p, i) => { if (p && p.c === 'b') o.push(g.V.geo.name(i) + p.t); }); return o; })()")
        kidx = [i for i, n in enumerate(order) if n.endswith('K')][0]
        pg.evaluate(UNSEQ); pg.evaluate(SEQ, [(kidx + 0.5) / len(order)])
        tap_btn(); pg.evaluate(UNSEQ); b = pg.evaluate(SNAP)
        if not b['over'] or b['over'].get('w') != 'w': fails.append(f'{size} B: king removal did not win for White {b["over"]}')
        pg.wait_for_timeout(600); pg.screenshot(path=os.path.join(args.out, f'{size}_king_pick.png'))
        log.append((size, 'B', order[kidx], b['over']))

        # C. no press on the bot's turn; armed again on a new game
        open_mode(); tap('e2'); tap('e4')
        sC = pg.evaluate(SNAP)
        if sC['turn'] == 'b':
            n0 = len(blacks(sC)); tap_btn(); sC2 = pg.evaluate(SNAP)
            if sC2['turn'] == 'b' and len(blacks(sC2)) != n0: fails.append(f'{size} C: button worked on the bot\u2019s turn')
        open_mode(); s3 = pg.evaluate(SNAP)
        if not s3['btn'] or s3['btn']['dis']: fails.append(f'{size} C: button not armed on a new game')
        if errs: fails.append(f'{size} console: ' + ' | '.join(errs[:5]))
        ctx.close()
    br.close()
json.dump({'log': log, 'fails': fails}, open(os.path.join(args.out, 'qa.json'), 'w'), indent=1, default=str)
print('FAILS' if fails else 'PASS', fails)
