"""QA for SCP-2521 (zOxwjTm3cB4) at phone sizes, touch.
Opens #/play/zOxwjTm3cB4 and checks the opponent, the board, Staunty pieces, Noname on e4, no aura drawn on the board and
no horror-cinema layer (the video has neither; 2026-12-09), the video's last-move / selected / dot colours, then:
  A. real taps e2-e3 (into the aura): the pawn slides and lands FIRST, then shrinks (vanish fx); Stockfish replies
  B. the aura after a move erases pieces of BOTH colours, pawns and a rook, and leaves everything outside it
  C. kings: one king in the aura loses for that side (its square turns red, the kingburst confetti plays); both = draw
  D. the hop: with the counter at 1, Black's move makes Noname step to an EMPTY neighbour (a quick glide, never a jump),
     what is around its new square is gone at once (no shrink, video 2:38), and a new counter of 2..5 starts
  E. nothing can take Noname or pass through it
  F. no check rule: a king left in check is taken (the game ends), and the player may leave their king in check; an
     attacked king sits on a red square
  H. the selection look of the video's 3:32 frame: magenta wash, 22 % grey dots, the capture ring inside the square
  G. random play for N rounds with real taps; after each settled round no piece stands next to Noname, one Noname, no overflow
Screenshots: start, the vanish mid-way, the hop, the king loss. Fails on any console error.
  python3 tools/qa_scp2521.py [--out /tmp/qa_scp2521] [--rounds 12] [--sizes 390x844,360x780] [--port 8875] [--base URL]"""
import os, json, time, threading, http.server, socketserver, functools, argparse, re, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODE = 'zOxwjTm3cB4'
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='/tmp/qa_scp2521'); ap.add_argument('--rounds', type=int, default=10)
ap.add_argument('--sizes', default='390x844,360x780'); ap.add_argument('--port', type=int, default=8875); ap.add_argument('--base', default='')
args = ap.parse_args(); os.makedirs(args.out, exist_ok=True)
NOISE = re.compile(r'407|ERR_TUNNEL|ERR_FAILED|net::|unpkg|jsdelivr|Failed to load resource|youtube|ytimg|stockfish|maia', re.I)
TAPSTART = "() => { const t = document.querySelector('.tapstart'); if (t) { t.click(); return 'tap'; } if (!(CM.loader && CM.loader.isVisible && CM.loader.isVisible()) && !(CM.gameUI && CM.gameUI.waitingStart)) return 'none'; return false; }"
SNAP = r'''() => { const g = CM.gameUI.controller, st = g.state, geo = g.V.geo;
  const rab = []; st.b.forEach((p, i) => { if (p && p.t === 'S25') rab.push([geo.name(i), p.c]); });
  return { b: st.b.map(p => p ? [p.t, p.c] : null), rab: rab, at: Object.fromEntries(st.b.map((p, i) => [geo.name(i), p ? p.t + p.c : null])), n: (st.x && st.x.s25 && st.x.s25.n) || 0, ply: st.ply, turn: st.turn, human: g.human, over: g.over || null,
    sw: document.documentElement.scrollWidth, status: (document.querySelector('#status, .status, .game-status') || {}).textContent || '' }; }'''
SETTLED = "(() => { const g = CM.gameUI.controller; return g.over || (g.state.turn === g.human && !g.busy && !g._hookBusy); })()"
# run the mode's own afterMove hook (as after a move by `side`) with a fixed choice for the hop
RUN = r'''([side, pickSq]) => { const g = CM.gameUI.controller, c = g.ctx, keep = c.pick;
  window.__qaRun = 'running'; window.__qaOpts = null;
  c.pick = arr => { window.__qaOpts = arr.map(j => c.name(j)).sort(); if (pickSq) { const j = c.sq(pickSq); return arr.indexOf(j) >= 0 ? j : arr[0]; } return keep(arr); };
  Promise.resolve(g.hooks.afterMove(c, null, { side: side, by: side === 'b' ? 'bot' : 'human' })).then(() => { c.pick = keep; window.__qaRun = 'done'; }, e => { c.pick = keep; window.__qaRun = 'err ' + e; }); }'''
SETUP = r'''(spec) => { const g = CM.gameUI.controller, c = g.ctx;
  for (let i = 0; i < 64; i++) c.set(i, null);
  spec.forEach(([sq, t, col, ab]) => c.set(c.sq(sq), g.V.piece(t, col, { m: 1 })));
  c.refresh(); }'''
# the squares (by name) that carry the mode's red tint (attacked king / lost king)
REDSQ = r'''() => [...document.querySelectorAll('.board .sq-tint')].filter(t => (t.getAttribute('style') || '').includes('255,20,40'))
  .map(t => (t.closest('.sq').getAttribute('aria-label') || '').split(' ')[0]).sort()'''
# samples Noname's sprite translate every animation frame (a hop that teleports never shows a moving sprite) and counts vanish fx
SAMPLER = r'''() => { window.__qaMove = 0; window.__qaVan = 0; window.__qaKb = 0; window.__qaT0 = performance.now(); window.__qaVanAt = -1; window.__qaSamp = true;
  const tick = () => { if (!window.__qaSamp) return;
    if (window.__qaVanAt < 0 && document.querySelector('.fx-abl-vanish')) window.__qaVanAt = performance.now() - window.__qaT0;
    window.__qaKb = Math.max(window.__qaKb, document.querySelectorAll('.fx-abl-kingburst i').length);
    document.querySelectorAll('.pc').forEach(el => { if (!(el.getAttribute('src') || '').includes('noname')) return; const m = new DOMMatrix(getComputedStyle(el).transform);
      if (Math.abs(m.m41) > 2 || Math.abs(m.m42) > 2) window.__qaMove++; });
    window.__qaVan = Math.max(window.__qaVan, document.querySelectorAll('.fx-abl-vanish').length);
    requestAnimationFrame(tick); };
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

def idx(name): return (8 - int(name[1:])) * 8 + ord(name[0]) - 97

def check_invariants(tag, s):
    if len(s['rab']) != 1: fails.append(f'{tag}: {len(s["rab"])} Nonames'); return
    sq, col = s['rab'][0]
    if col != 'n': fails.append(f'{tag}: Noname colour {col}')
    if s['sw'] > W: fails.append(f'{tag}: page {s["sw"]} px wide at {W}')
    if not s['over']:
        near = [n for n in ring(sq) if s['at'].get(n)]
        if near: fails.append(f'{tag}: pieces left next to Noname on {sq}: {near}')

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

        def run(side, pick=None, shot=None):
            pg.evaluate(SAMPLER)
            pg.evaluate(RUN, [side, pick])
            if shot:
                pg.wait_for_timeout(shot[0]); pg.screenshot(path=os.path.join(args.out, shot[1]))
            pg.wait_for_function("window.__qaRun !== 'running'", timeout=20000)
            pg.evaluate('window.__qaSamp = false')
            r = pg.evaluate('window.__qaRun')
            if r != 'done': fails.append(f'{size}: afterMove {r}')
            pg.wait_for_timeout(500)
            return pg.evaluate('[window.__qaMove, window.__qaVan]')

        # start
        open_mode()
        info = pg.evaluate("""() => { const g = CM.gameUI.controller, im = [...document.querySelectorAll('.pc')].map(e => e.getAttribute('src') || '');
          return { opp: g.opponent && g.opponent.name, rating: g.opponent && g.opponent.rating, light: g.spec.theme.light, dark: g.spec.theme.dark,
            staunty: im.filter(s => s.includes('/staunty/')).length, nn: im.filter(s => s.includes('noname')).length,
            tint: document.querySelectorAll('.board .sq-tint').length, check: g.V.rules.check, cine: document.querySelectorAll('.cine').length,
            hl: getComputedStyle(document.documentElement).getPropertyValue('--hl-last').trim(), sel: getComputedStyle(document.documentElement).getPropertyValue('--hl-sel').trim(),
            dot: getComputedStyle(document.documentElement).getPropertyValue('--dot-size').trim() }; }""")
        s0 = pg.evaluate(SNAP); log.append((size, 'start', info, s0['rab'], s0['status'], s0['n']))
        if info['opp'] != 'Stockfish' or info['rating'] != 3600: fails.append(f'{size}: opponent {info["opp"]} {info["rating"]}')
        if info['staunty'] != 32: fails.append(f'{size}: {info["staunty"]} Staunty pieces drawn (want 32)')
        if info['nn'] != 1: fails.append(f'{size}: Noname sprite drawn {info["nn"]} times')
        if info['tint'] != 0: fails.append(f'{size}: {info["tint"]} squares tinted at the start (the video draws no aura)')
        if info['cine']: fails.append(f'{size}: {info["cine"]} horror-cinema elements (the video has no title card / vignette / grain)')
        if info['hl'].replace(' ', '') != 'rgba(198,220,71,.5)' or info['sel'].replace(' ', '') != 'rgba(255,70,230,.2)' or info['dot'] != '22%': fails.append(f'{size}: board colours {info["hl"]} / {info["sel"]} / {info["dot"]}')
        if info['check'] != 'none': fails.append(f'{size}: rules.check {info["check"]}')
        if s0['rab'] != [['e4', 'n']]: fails.append(f'{size}: start Noname {s0["rab"]}')
        if not 2 <= s0['n'] <= 5: fails.append(f'{size}: start counter {s0["n"]}')
        check_invariants(f'{size} start', s0)
        pg.screenshot(path=os.path.join(args.out, f'{size}_start.png'))

        # A. real taps e2-e3: the pawn steps into the aura, slides there, vanishes; Stockfish replies
        tap('e2'); pg.evaluate(SAMPLER); tap('e3')
        pg.wait_for_timeout(700); pg.screenshot(path=os.path.join(args.out, f'{size}_A_vanish.png'))
        pg.wait_for_timeout(900)
        van = pg.evaluate('window.__qaVan'); vanAt = pg.evaluate('window.__qaVanAt'); pg.evaluate('window.__qaSamp = false')
        ams = pg.evaluate('CM.settings.animMs()')
        if van >= 1 and vanAt < ams: fails.append(f'{size} A: the erase started {vanAt:.0f} ms after the tap, before the {ams} ms slide landed')
        settle()
        sA = pg.evaluate(SNAP); check_invariants(f'{size} A', sA)
        if sA['at'].get('e3') or sA['at'].get('e2'): fails.append(f'{size} A: e2/e3 not empty after the pawn went into the aura: {sA["at"].get("e3")} {sA["at"].get("e2")}')
        if sum(1 for x in sA['b'] if x) not in (32, 31): fails.append(f'{size} A: piece count {sum(1 for x in sA["b"] if x)} (32 pieces + Noname - the vanished pawn = 32)')
        if van < 1: fails.append(f'{size} A: no vanish animation seen')
        log.append((size, 'A', sA['rab'], van, round(vanAt), sA['status']))
        pg.screenshot(path=os.path.join(args.out, f'{size}_A_after.png'))

        # B. the aura erases both colours, pawns and rooks, keeps what is outside; kings stay put at a distance
        open_mode()
        pg.evaluate(SETUP, [['e1', 'K', 'w'], ['h8', 'K', 'b'], ['d4', 'S25', 'n'], ['c5', 'P', 'b'], ['d3', 'R', 'w'], ['e3', 'P', 'w'], ['c3', 'N', 'b'], ['b6', 'P', 'b'], ['f2', 'P', 'w'], ['a2', 'P', 'w']])
        pg.wait_for_timeout(300)
        mv, van = run('w', None, (150, f'{size}_B_mid.png'))
        sB = pg.evaluate(SNAP)
        want = {'c5', 'd3', 'e3', 'c3'}
        gone = {n for n in ('c5', 'd3', 'e3', 'c3') if not sB['at'].get(n)}
        if gone != want: fails.append(f'{size} B: erased {sorted(gone)}, want {sorted(want)}')
        for keep in ('b6', 'f2', 'a2', 'e1', 'h8'):
            if not sB['at'].get(keep): fails.append(f'{size} B: {keep} was erased but is outside the aura')
        if van < 4: fails.append(f'{size} B: only {van} vanish fx for 4 pieces')
        if sB['over']: fails.append(f'{size} B: game ended {sB["over"]}')
        log.append((size, 'B', sB['rab'], van))
        pg.screenshot(path=os.path.join(args.out, f'{size}_B_after.png'))

        # C. kings: the white king in the aura loses; the black king loses; both = draw
        for kings, want_w, name in ((['e3'], 'b', 'white king'), (['c5'], 'w', 'black king')):
            open_mode()
            spec = [['d4', 'S25', 'n'], ['a2', 'P', 'w'], ['a7', 'P', 'b']]
            spec += [['e3', 'K', 'w'], ['h8', 'K', 'b']] if want_w == 'b' else [['e1', 'K', 'w'], ['c5', 'K', 'b']]
            pg.evaluate(SETUP, spec); pg.wait_for_timeout(300); run('w'); kb = pg.evaluate('window.__qaKb'); pg.wait_for_timeout(1500)
            sC = pg.evaluate(SNAP)
            if not sC['over'] or sC['over'].get('w') != want_w: fails.append(f'{size} C: {name} erased -> {sC["over"]}')
            if kb < 20: fails.append(f'{size} C: {name}: kingburst had {kb} flecks (want 28)')
            red = pg.evaluate(REDSQ)
            if red != kings: fails.append(f'{size} C: {name}: red squares {red} after the king was lost (want {kings})')
            log.append((size, 'C', name, sC['over']))
            pg.screenshot(path=os.path.join(args.out, f'{size}_C_{name.split()[0]}.png'))
        open_mode()
        pg.evaluate(SETUP, [['d4', 'S25', 'n'], ['e3', 'K', 'w'], ['c5', 'K', 'b'], ['a2', 'P', 'w']]); pg.wait_for_timeout(300); run('w'); kb3 = pg.evaluate('window.__qaKb'); pg.wait_for_timeout(1500)
        sC3 = pg.evaluate(SNAP)
        if not sC3['over'] or sC3['over'].get('w') != 'd': fails.append(f'{size} C: both kings erased -> {sC3["over"]}')
        if kb3 < 40: fails.append(f'{size} C: both kings: {kb3} kingburst flecks (want 2 x 28)')
        if pg.evaluate(REDSQ) != ['c5', 'e3']: fails.append(f'{size} C: both kings: red squares {pg.evaluate(REDSQ)}, want c5 e3')
        log.append((size, 'C', 'both', sC3['over']))

        # D. the hop: counter 1 + a Black move -> Noname steps to an empty neighbour (slides), the aura works there, a new counter 2..5
        open_mode()
        pg.evaluate(SETUP, [['e1', 'K', 'w'], ['h8', 'K', 'b'], ['d4', 'S25', 'n'], ['a2', 'P', 'w'], ['f6', 'P', 'b'], ['g6', 'P', 'w'], ['c2', 'P', 'w']])
        pg.evaluate("() => { CM.gameUI.controller.ctx.setX('s25', { n: 1 }); }"); pg.wait_for_timeout(300)
        mv, van = run('b', 'e5', (900, f'{size}_D_hop.png'))
        opts = pg.evaluate('window.__qaOpts') or []
        want_opts = sorted(n for n in ring('d4') if True)
        if opts != sorted(ring('d4')): fails.append(f'{size} D: hop options {opts}, want all 8 empty neighbours')
        sD = pg.evaluate(SNAP)
        if sD['rab'] != [['e5', 'n']]: fails.append(f'{size} D: Noname {sD["rab"]}, want e5')
        if mv < 2: fails.append(f'{size} D: Noname sprite seen moving in only {mv} frames (teleport?)')
        if van: fails.append(f'{size} D: {van} vanish fx after the hop (the video clears the new neighbours at once)')
        if sD['at'].get('f6'): fails.append(f'{size} D: f6 (next to e5) was not erased')
        if not sD['at'].get('g6') or not sD['at'].get('c2'): fails.append(f'{size} D: a piece outside the aura was erased')
        if not 2 <= sD['n'] <= 5: fails.append(f'{size} D: new counter {sD["n"]}')
        # counter 3 + a Black move: no hop, counter 2
        open_mode(); pg.evaluate(SETUP, [['e1', 'K', 'w'], ['h8', 'K', 'b'], ['d4', 'S25', 'n']]); pg.evaluate("() => { CM.gameUI.controller.ctx.setX('s25', { n: 3 }); }")
        run('b'); sD2 = pg.evaluate(SNAP)
        if sD2['rab'] != [['d4', 'n']] or sD2['n'] != 2: fails.append(f'{size} D: counter 3 -> {sD2["rab"]} counter {sD2["n"]}')
        # a White move never runs the counter down
        pg.evaluate("() => { CM.gameUI.controller.ctx.setX('s25', { n: 1 }); }"); run('w'); sD3 = pg.evaluate(SNAP)
        if sD3['rab'] != [['d4', 'n']] or sD3['n'] != 1: fails.append(f'{size} D: White move changed Noname/counter {sD3["rab"]} {sD3["n"]}')
        # fully boxed in (all 8 neighbours blocked cannot happen: they would be erased), so no empty neighbour is only a board edge case
        log.append((size, 'D', sD['rab'], mv, sD['n']))
        pg.screenshot(path=os.path.join(args.out, f'{size}_D_after.png'))

        # E. nothing can take Noname or pass through it
        open_mode()
        pg.evaluate(SETUP, [['e1', 'K', 'w'], ['h8', 'K', 'b'], ['d1', 'R', 'w'], ['d5', 'S25', 'n'], ['a2', 'P', 'w']])
        pg.wait_for_timeout(300)
        land = pg.evaluate("(() => { const g = CM.gameUI.controller; return g.moves.filter(m => m.c === g.human).map(m => g.V.geo.name(m.t)); })()")
        if 'd5' in land or 'd6' in land: fails.append(f'{size} E: the rook can reach {[x for x in land if x in ("d5", "d6")]} (Noname is not capturable and blocks the line)')
        log.append((size, 'E', len(land)))

        # F. no check rule: Black takes a king that was left in check; the player may leave theirs in check
        open_mode()
        pg.evaluate(SETUP, [['e1', 'K', 'w'], ['e8', 'R', 'b'], ['h7', 'K', 'b'], ['a2', 'P', 'w'], ['h4', 'S25', 'n']])
        pg.wait_for_timeout(300)
        legalF = pg.evaluate("(() => { const g = CM.gameUI.controller; return g.moves.filter(m => m.c === g.human).length; })()")
        redF = pg.evaluate(REDSQ)
        if redF != ['e1']: fails.append(f'{size} F: red squares {redF} with the white king attacked by the e8 rook (want e1)')
        tap('a2'); tap('a3')
        try: pg.wait_for_function('CM.gameUI.controller.over', timeout=30000)
        except Exception: fails.append(f'{size} F: Black did not take the king left in check')
        sF = pg.evaluate(SNAP)
        if not sF['over'] or sF['over'].get('w') != 'b': fails.append(f'{size} F: {sF["over"]}')
        redFe = pg.evaluate(REDSQ)
        if redFe != ['e1']: fails.append(f'{size} F: red squares {redFe} after Black took the king on e1 (want e1)')
        log.append((size, 'F', legalF, sF['over'], redFe))
        pg.screenshot(path=os.path.join(args.out, f'{size}_F_end.png'))

        # H. the video's 3:32 selection look (knight g5 selected): magenta wash, small grey dots, a capture ring on f7 INSIDE
        #    the square (the board's default ring is clipped away), nothing tinted red
        open_mode()
        pg.evaluate(SETUP, [['h1', 'K', 'w'], ['f8', 'K', 'b'], ['e5', 'S25', 'n'], ['g5', 'N', 'w'], ['f7', 'P', 'b'], ['g7', 'P', 'b'], ['e7', 'B', 'b'], ['g3', 'P', 'w'], ['a2', 'P', 'w']])
        pg.wait_for_timeout(300); tap('g5'); pg.wait_for_timeout(400)
        sel = pg.evaluate('''() => { const q = [...document.querySelectorAll('.board .sq')], nm = e => (e.getAttribute('aria-label') || '').split(' ')[0];
          const s = q.find(e => e.classList.contains('is-sel')), c = q.filter(e => e.classList.contains('is-target-cap')), d = q.filter(e => e.classList.contains('is-target'));
          const ca = c[0] && getComputedStyle(c[0], '::after'), da = d[0] && getComputedStyle(d[0], '::after');
          return { sel: s && nm(s), selBg: s && getComputedStyle(s, '::before').backgroundColor, cap: c.map(nm), dots: d.map(nm).sort(),
            capBg: ca ? ca.backgroundImage : '', dotW: da ? parseFloat(da.width) / d[0].getBoundingClientRect().width : 0 }; }''')
        if sel['sel'] != 'g5' or sel['selBg'].replace(' ', '') != 'rgba(255,70,230,0.2)': fails.append(f'{size} H: selected {sel["sel"]} {sel["selBg"]}')
        if sel['cap'] != ['f7'] or 'closest-side' not in sel['capBg']: fails.append(f'{size} H: capture ring {sel["cap"]} {sel["capBg"][:60]}')
        if sel['dots'] != ['e4', 'e6', 'f3', 'h3', 'h7']: fails.append(f'{size} H: dots {sel["dots"]}')
        if not 0.2 <= sel['dotW'] <= 0.24: fails.append(f'{size} H: dot width {sel["dotW"]:.3f} of a square (want 0.22)')
        log.append((size, 'H', sel['sel'], sel['cap'], len(sel['dots']), round(sel['dotW'], 3)))
        pg.evaluate('() => document.activeElement && document.activeElement.blur()')
        pg.screenshot(path=os.path.join(args.out, f'{size}_H_select.png'))

        # G. random play
        open_mode()
        random.seed(2521 + W)
        for rnd in range(args.rounds):
            st = pg.evaluate(SNAP)
            if st['over']: break
            mv = pg.evaluate("(() => { const g = CM.gameUI.controller; return g.moves.filter(m => m.c === g.human && (!m.promo || m.promo === 'Q')).map(m => [g.V.geo.name(m.f), g.V.geo.name(m.t)]); })()")
            if not mv: break
            f, t = random.choice(mv)
            tap(f); tap(t)
            try: settle()
            except Exception: fails.append(f'{size} G{rnd}: did not settle'); break
            a = pg.evaluate(SNAP); check_invariants(f'{size} G{rnd}', a)
            log.append((size, 'G', rnd, f + t, a['rab'], a['over']))
        pg.screenshot(path=os.path.join(args.out, f'{size}_G_end.png'))
        if errs: fails.append(f'{size} console: ' + ' | '.join(errs[:5]))
        ctx.close()
    br.close()
json.dump({'log': log, 'fails': fails}, open(os.path.join(args.out, 'qa.json'), 'w'), indent=1, default=str)
print('FAILS' if fails else 'PASS', fails)
