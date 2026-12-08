"""QA for SCP-990 (pZMbnxzzCus) at phone sizes, touch.
Opens #/play/pZMbnxzzCus and checks the opponent (Stockfish 3600), the dream man on e4 (round face chip loads), 32 Staunty pieces, then:
  A. real taps d2-d4 then a2-a3: the pawn that stood beside the dream man for two turns is foreseen (state + pink/ghost drawn)
  B. a forced vision (black rook on d4 over a white pawn): after Black's move a black rook stands on d4, the pawn is gone, the sprite SLID
  C. the vision names a white knight over a black pawn: the white knight lands (the square is foreseen, not the piece's owner)
  D. a vision over the white king: the king is taken, Black wins
  E. a vision whose piece type no longer exists fizzles without a crash
  F. nothing can take the dream man; random play for N rounds with real taps: one dream man, two kings, no overflow
Screenshots: start, vision, landing, random end. Fails on any console error.
  python3 tools/qa_scp990.py [--out /tmp/qa_scp990] [--rounds 8] [--sizes 390x844,360x780] [--port 8890] [--base URL]"""
import os, json, time, threading, http.server, socketserver, functools, argparse, re, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODE = 'pZMbnxzzCus'
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='/tmp/qa_scp990'); ap.add_argument('--rounds', type=int, default=8)
ap.add_argument('--sizes', default='390x844,360x780'); ap.add_argument('--port', type=int, default=8890); ap.add_argument('--base', default='')
args = ap.parse_args(); os.makedirs(args.out, exist_ok=True)
NOISE = re.compile(r'407|ERR_TUNNEL|ERR_FAILED|net::|unpkg|jsdelivr|Failed to load resource|youtube|ytimg|stockfish|maia', re.I)
TAPSTART = "() => { const t = document.querySelector('.tapstart'); if (t) { t.click(); return 'tap'; } if (!(CM.loader && CM.loader.isVisible && CM.loader.isVisible()) && !(CM.gameUI && CM.gameUI.waitingStart)) return 'none'; return false; }"
SNAP = r'''() => { const g = CM.gameUI.controller, st = g.state, geo = g.V.geo;
  return { dm: st.b.filter(p => p && p.t === 'DM').length, vis: (st.x && st.x.dm && st.x.dm.v) || [], ghost: document.querySelectorAll('.dm-ghost').length,
    b: st.b.map((p, i) => p ? [p.t, p.c, geo.name(i)] : null), turn: st.turn, ply: st.ply, human: g.human, over: g.over || null, nmoves: g.moves.length,
    sw: document.documentElement.scrollWidth, status: (document.querySelector('#status, .status, .game-status') || {}).textContent || '' }; }'''
SETTLED = "(() => { const g = CM.gameUI.controller; return g.over || (g.state.turn === g.human && !g.busy && !g._hookBusy); })()"
SETUP = r'''([spec, vis]) => { const g = CM.gameUI.controller, c = g.ctx;
  for (let i = 0; i < 64; i++) c.set(i, null);
  spec.forEach(([sq, t, col]) => c.set(c.sq(sq), g.V.piece(t, col, { m: 1 })));
  c.set(c.sq('e4'), g.V.piece('DM', 'n', { m: 1 }));
  c.setX('dm', { v: vis, seen: [] }); c.state.ply = 2; c.refresh(); }'''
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
    br = p.chromium.launch(**launch)
    for size in args.sizes.split(','):
        W, H = map(int, size.split('x'))
        ctx = br.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2.6, has_touch=True, is_mobile=True)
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
            if s['dm'] != 1: fails.append(f'{tag}: {s["dm"]} dream men')
            if s['sw'] > W: fails.append(f'{tag}: page {s["sw"]} px wide at {W}')

        def at(s, sq): return next((x for x in s['b'] if x and x[2] == sq), None)

        def force(spec, vis, move):
            open_mode()
            pg.evaluate(SETUP, [spec, vis]); pg.wait_for_timeout(400)
            pg.evaluate(SAMPLER); tap(move[0]); tap(move[1])
            pg.wait_for_timeout(2600)
            return pg.evaluate(SNAP)

        # start
        open_mode()
        info = pg.evaluate("""() => { const g = CM.gameUI.controller, im = [...document.querySelectorAll('.pc')].map(e => e.getAttribute('src') || '');
          return { opp: g.opponent && g.opponent.name, rating: g.opponent && g.opponent.rating,
            staunty: im.filter(s => s.includes('/staunty/')).length, chip: [...document.querySelectorAll('.pc')].filter(e => (e.getAttribute('src') || '').includes('dreamman-chip')).map(e => e.complete && e.naturalWidth > 0) }; }""")
        s0 = pg.evaluate(SNAP); log.append((size, 'start', info, s0['status']))
        if info['opp'] != 'Stockfish' or info['rating'] != 3600: fails.append(f'{size}: opponent {info["opp"]} {info["rating"]}')
        if info['staunty'] != 32: fails.append(f'{size}: {info["staunty"]} Staunty pieces drawn (want 32)')
        if info['chip'] != [True]: fails.append(f'{size}: dream man chip drawn/loaded: {info["chip"]}')
        if at(s0, 'e4') is None or at(s0, 'e4')[0] != 'DM': fails.append(f'{size}: no dream man on e4')
        sane(f'{size} start', s0)
        pg.screenshot(path=os.path.join(args.out, f'{size}_start.png'))

        # A. real taps: d4 stays beside him for two dream turns, then it is foreseen
        tap('d2'); tap('d4'); settle()
        sA1 = pg.evaluate(SNAP); sane(f'{size} A1', sA1)
        if sA1['vis']: fails.append(f'{size} A1: a vision appeared after one turn {sA1["vis"]}')
        tap('a2'); tap('a3'); settle()
        sA = pg.evaluate(SNAP); sane(f'{size} A2', sA)
        log.append((size, 'A', sA['vis'], sA['status']))
        if not (sA['vis'] and sA['vis'][0]['sq'] == 'd4' and sA['vis'][0]['c'] == 'b'): fails.append(f'{size} A2: expected a black vision on d4, got {sA["vis"]}')
        elif sA['ghost'] < 1: fails.append(f'{size} A2: no ghost piece drawn')
        if 'oresee' not in sA['status']: fails.append(f'{size} A2: status "{sA["status"]}"')
        pg.screenshot(path=os.path.join(args.out, f'{size}_A_vision.png'))

        # B. a black rook lands on the d4 pawn
        sB = force([['e1', 'K', 'w'], ['d4', 'P', 'w'], ['a2', 'P', 'w'], ['e8', 'K', 'b'], ['a8', 'R', 'b'], ['h7', 'P', 'b']], [{'sq': 'd4', 'c': 'b', 't': 'R'}], ['a2', 'a3'])
        moved = pg.evaluate('window.__qaMove'); pg.evaluate('window.__qaSamp = false')
        sane(f'{size} B', sB); x = at(sB, 'd4')
        log.append((size, 'B', x, moved))
        if not x or x[0] != 'R' or x[1] != 'b': fails.append(f'{size} B: d4 holds {x}, want a black rook')
        if moved < 6: fails.append(f'{size} B: sprites seen moving in only {moved} frames (teleport?)')
        pg.screenshot(path=os.path.join(args.out, f'{size}_B_after.png'))

        # C. a white knight lands on a black pawn (the square is foreseen, not the colour)
        sC = force([['e1', 'K', 'w'], ['b1', 'N', 'w'], ['a2', 'P', 'w'], ['e8', 'K', 'b'], ['d5', 'P', 'b'], ['h7', 'P', 'b']], [{'sq': 'd5', 'c': 'w', 't': 'N'}], ['a2', 'a3'])
        sane(f'{size} C', sC); x = at(sC, 'd5')
        if not x or x[0] != 'N' or x[1] != 'w': fails.append(f'{size} C: d5 holds {x}, want a white knight')
        log.append((size, 'C', x))

        # D. the white king foreseen: taken, Black wins
        sD = force([['d5', 'K', 'w'], ['a2', 'P', 'w'], ['e8', 'K', 'b'], ['a8', 'R', 'b'], ['h7', 'P', 'b']], [{'sq': 'd5', 'c': 'b', 't': 'R'}], ['a2', 'a3'])
        log.append((size, 'D', sD['over']))
        if not sD['over']: fails.append(f'{size} D: the king was foreseen taken but the game goes on')
        pg.screenshot(path=os.path.join(args.out, f'{size}_D_king.png'))

        # E. no piece of that kind left: the vision fizzles
        sE = force([['e1', 'K', 'w'], ['d4', 'P', 'w'], ['a2', 'P', 'w'], ['e8', 'K', 'b'], ['h7', 'P', 'b']], [{'sq': 'd4', 'c': 'b', 't': 'R'}], ['a2', 'a3'])
        sane(f'{size} E', sE); x = at(sE, 'd4')
        if not x or x[0] != 'P' or x[1] != 'w': fails.append(f'{size} E: d4 holds {x}, the white pawn should stay')
        log.append((size, 'E', x))

        # F. random play
        open_mode()
        random.seed(990 + W)
        for rnd in range(args.rounds):
            st = pg.evaluate(SNAP)
            if st['over']: break
            mv = pg.evaluate("(() => { const g = CM.gameUI.controller; return g.moves.filter(m => m.c === g.human && (!m.promo || m.promo === 'Q')).map(m => [g.V.geo.name(m.f), g.V.geo.name(m.t)]); })()")
            if not mv: break
            if any(m[1] == 'e4' for m in mv): fails.append(f'{size} F{rnd}: a move onto the dream man is offered')
            near = [m for m in mv if m[1] in ('d4', 'd3', 'f3', 'd5', 'f5', 'e5', 'e3', 'f4')]
            f, t = random.choice(near or mv)
            tap(f); tap(t)
            try: settle()
            except Exception: fails.append(f'{size} F{rnd}: did not settle'); break
            a = pg.evaluate(SNAP); sane(f'{size} F{rnd}', a)
            log.append((size, 'F', rnd, f + t, a['status'], a['over']))
        pg.screenshot(path=os.path.join(args.out, f'{size}_F_end.png'))
        if errs: fails.append(f'{size} console: ' + ' | '.join(errs[:5]))
        ctx.close()
    br.close()
json.dump({'log': log, 'fails': fails}, open(os.path.join(args.out, 'qa.json'), 'w'), indent=1, default=str)
print('FAILS' if fails else 'PASS', fails)
