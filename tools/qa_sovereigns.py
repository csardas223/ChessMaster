"""QA for Sovereigns (Qkj02_53ZBk, Chess.com's variant from "Chinese Chess vs Regular Chess... on Chess.com?") at phone sizes,
touch. Every move below is a real tap on the board (or the bank button), never a direct engine call.
  A. game 1 start: the FEN4 setup, White to move, the royal marker + "7" on e1/e8 only, opponent boing1234 (1738) with no
     flag, Black's bank chip (1 Wazir) in the opponent's card, the 5:00 clocks
  B. the game picker (real tap on "Game 2 · Black"): you are Black, the board flips, the bot (White) moves first
  C. each piece's moves (you are Black): Wazir d4 -> c4 d3 d5 e4; Alibaba d4 jumps a full ring of pawns to the 8
     two-square targets; Dabbaba-rider d2 over d3 to d4 and d6 (captures the pawn there, stops), b2 f2 h2; Xiangqi horse
     d4 blocked on its d3 leg (no c2/e2) and free elsewhere; non-royal king d4 -> 8 squares. A tapped horse move must SLIDE
  D. drop: tap the Wazir in your bank: targets only on ranks 5-8; a tap on rank 4 does nothing; tap h6 drops it there
     (as in the video, 2:18) and the bank empties; a captured piece never enters a bank
  E. checks: you are White; Ra1-a8+ takes Black's royal king from 7 to 6 lives (marker shows 6); with six checks given,
     Ra1-a8+ is the seventh and wins ("7 checks")
  F. stalemate: you are White; g5-g6 leaves Black's lone royal king on h8 without a move: you win ("stalemate")
  G. promotion: you are White; a6-a7 opens the picker with exactly N, R, B; tapping the rook gives a rook on a7
  H. random play with real taps for N rounds as White: no overflow, lives badges consistent with state.checks
Fails on any console error. Screenshots in --out.
  python3 tools/qa_sovereigns.py [--out /tmp/qa_sovereigns] [--rounds 8] [--sizes 390x844,360x780] [--port 8874] [--base URL]"""
import os, json, time, threading, http.server, socketserver, functools, argparse, re, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODE = 'Qkj02_53ZBk'
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='/tmp/qa_sovereigns'); ap.add_argument('--rounds', type=int, default=8)
ap.add_argument('--sizes', default='390x844,360x780'); ap.add_argument('--port', type=int, default=8874); ap.add_argument('--base', default='')
args = ap.parse_args(); os.makedirs(args.out, exist_ok=True)
NOISE = re.compile(r'407|ERR_TUNNEL|ERR_FAILED|net::|unpkg|jsdelivr|Failed to load resource|youtube|ytimg|stockfish|maia', re.I)
TAPSTART = "() => { const t = document.querySelector('.tapstart'); if (t) { t.click(); return 'tap'; } if (!(CM.loader && CM.loader.isVisible && CM.loader.isVisible()) && !(CM.gameUI && CM.gameUI.waitingStart)) return 'none'; return false; }"
SNAP = r'''() => { const g = CM.gameUI.controller, st = g.state, geo = g.V.geo;
  const at = {}; st.b.forEach((p, i) => { if (p) at[geo.name(i)] = p.c + p.t; });
  const badges = [...document.querySelectorAll('.sq')].filter(q => q.querySelector('.sov-lives')).map(q => [geo.name(+q.dataset.i), q.querySelector('.sov-lives').textContent, !!q.querySelector('.sov-royal')]);
  const bank = document.querySelector('[data-hand-of] [data-drop="W"]'), hand = document.querySelector('#hand [data-drop="W"]');
  return { at: at, turn: st.turn, human: g.human, flip: g.flipped(), over: g.over || null, busy: !!g.busy, checks: Object.assign({}, st.checks),
    hands: { w: [...st.hands.w], b: [...st.hands.b] }, badges: badges, bank: !!bank, hand: !!hand,
    opp: document.getElementById('botname').textContent, oppR: document.getElementById('botrating').textContent,
    flag: !!document.querySelector('#botava .ava-flag'), clocks: [...document.querySelectorAll('.clock')].map(c => c.hidden ? '' : c.textContent.trim()),
    status: (document.getElementById('status') || {}).textContent || '', sw: document.documentElement.scrollWidth }; }'''
TARGETS = "() => [...document.querySelectorAll('.sq.is-target, .sq.is-target-cap')].map(q => CM.gameUI.controller.V.geo.name(+q.dataset.i)).sort()"
SETTLED = "(() => { const g = CM.gameUI.controller; return !!g.over || (g.state.turn === g.human && !g.busy); })()"
# test position: clear the board, place pieces [sq, type, colour], the human to move, hands and checks as given
SETUP = r'''([spec, hands, checks]) => { const g = CM.gameUI.controller, c = g.ctx;
  for (let i = 0; i < 64; i++) c.set(i, null);
  spec.forEach(([sq, t, col]) => c.set(c.sq(sq), g.V.piece(t, col, { m: 1 })));
  g.state.turn = g.human; g.state.hands = hands; g.state.checks = checks; g.over = null; g.last = null; g.sel = -1; g.hand = null;
  c.refresh(); }'''
SAMPLER = r'''(src) => { window.__qaMove = 0; window.__qaSamp = true;
  const tick = () => { if (!window.__qaSamp) return; document.querySelectorAll('.pc').forEach(el => {
      if (!(el.getAttribute('src') || '').includes(src)) return; const m = new DOMMatrix(getComputedStyle(el).transform);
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
class _Log(list):
    def append(self, x): print(x, flush=True); super().append(x)
fails, log = [], _Log()
def expect(size, label, cond, detail=''):
    log.append(('ok   ' if cond else 'FAIL ') + f'{size} {label}' + (f' :: {detail}' if not cond and detail else ''))
    if not cond: fails.append(f'{size} {label} {detail}')

with sync_playwright() as p:
    launch = {'args': ['--disable-gpu']}
    px = os.environ.get('HTTPS_PROXY') if args.base else None   # --base (live site): go through the sandbox proxy, if any
    if px:
        from urllib.parse import urlparse
        u = urlparse(px if '://' in px else 'http://' + px)
        launch['proxy'] = {'server': f'{u.scheme}://{u.hostname}:{u.port}', **({'username': u.username, 'password': u.password or ''} if u.username else {})}
    b = p.chromium.launch(**launch)
    site = re.escape(re.sub(r'^https?://', '', re.match(r'https?://[^/]+', base).group(0)))
    for size in args.sizes.split(','):
        w, h = map(int, size.split('x'))
        ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2.6, has_touch=True, is_mobile=True, ignore_https_errors=bool(px))
        ctx.route(re.compile(r'https?://(?!' + site + r').*'), lambda r: r.abort())   # only the site itself (CDN engines, thumbnails off)
        pg = ctx.new_page(); errs = []
        pg.on('console', lambda m: m.type == 'error' and not NOISE.search(m.text) and errs.append(m.text[:200]))
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
        root = base.split('#')[0]
        pg.goto(root, timeout=30000); pg.evaluate("localStorage.removeItem('cm.sov.side')")
        def open_game():
            pg.goto(root + '#/play/' + MODE, timeout=30000)
            pg.wait_for_function('window.CM && CM.gameUI && CM.gameUI.controller && CM.gameUI.controller.state && CM.gameUI.controller.spec.id === "' + MODE + '"', timeout=30000)
            try: pg.wait_for_function(TAPSTART, timeout=30000)
            except Exception: pass
            pg.wait_for_timeout(1500)
        def snap(): return pg.evaluate(SNAP)
        def tap(name):
            i = pg.evaluate(f'CM.gameUI.controller.V.geo.parse("{name}")')
            bb = pg.query_selector(f'.sq[data-i="{i}"]').bounding_box()
            pg.touchscreen.tap(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2); pg.wait_for_timeout(220)
        def settle(t=45000):
            pg.wait_for_function(SETTLED, timeout=t); pg.wait_for_timeout(700)
        def setup(spec, hands=None, checks=None):
            pg.evaluate(SETUP, [spec, hands or {'w': [], 'b': []}, checks or {'w': 0, 'b': 0}]); pg.wait_for_timeout(300)
        def targets_of(sq):
            tap(sq); t = pg.evaluate(TARGETS); tap(sq); return t

        # ---------- A. game 1 start ----------
        open_game(); s = snap()
        start = {'a1': 'wR', 'b1': 'wN', 'c1': 'wB', 'd1': 'wU', 'e1': 'wK', 'f1': 'wB', 'g1': 'wN', 'h1': 'wR',
                 'a8': 'bR', 'b8': 'bH', 'c8': 'bY', 'd8': 'bU', 'e8': 'bK', 'f8': 'bY', 'g8': 'bH', 'h8': 'bR',
                 'b6': 'bT', 'g6': 'bT', 'b5': 'bW', 'c5': 'bW', 'f5': 'bW', 'g5': 'bW'}
        start.update({f + '2': 'wP' for f in 'abcdefgh'})
        expect(size, 'A setup = FEN4', s['at'] == start, str(s['at']))
        expect(size, 'A you are White, White to move', s['human'] == 'w' and s['turn'] == 'w' and not s['flip'])
        expect(size, 'A royal marker + 7 on e1/e8 only', sorted(s['badges']) == [['e1', '7', True], ['e8', '7', True]], str(s['badges']))
        expect(size, 'A opponent boing1234 (1738), no flag', s['opp'] == 'boing1234' and s['oppR'] == '(1738)' and not s['flag'], f"{s['opp']} {s['oppR']} flag={s['flag']}")
        expect(size, 'A Black bank chip shown (1 Wazir)', s['bank'] and s['hands']['b'] == ['W'])
        expect(size, 'A clocks 5:00', s['clocks'].count('5:00') == 2, str(s['clocks']))
        expect(size, 'A no overflow', s['sw'] <= w, str(s['sw']))
        pg.screenshot(path=os.path.join(args.out, f'{size}_A_start.png'))

        # ---------- B. picker: Game 2 as Black ----------
        btn = pg.query_selector('[data-sov-game="1"]')
        expect(size, 'B game picker present', btn is not None)
        if btn:
            btn.scroll_into_view_if_needed(); bb = btn.bounding_box(); pg.touchscreen.tap(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2)
            pg.wait_for_timeout(800)
            try: pg.wait_for_function(TAPSTART, timeout=15000)
            except Exception: pass
            pg.evaluate('window.scrollTo(0, 0)')
            settle(); s = snap()
            expect(size, 'B you are Black, board flipped, bot moved first', s['human'] == 'b' and s['flip'] and s['turn'] == 'b' and sum(1 for k, v in s['at'].items() if v == 'wP' and k[1] == '2') == 7, str(s['at']))
            expect(size, 'B opponent 1759 in game 2', s['oppR'] == '(1759)', s['oppR'])
            pg.screenshot(path=os.path.join(args.out, f'{size}_B_game2.png'))

        # ---------- C. piece moves (you are Black) ----------
        kings = [['e8', 'K', 'b'], ['a1', 'K', 'w']]
        setup(kings + [['d4', 'W', 'b']]); t = targets_of('d4')
        expect(size, 'C Wazir d4', t == ['c4', 'd3', 'd5', 'e4'], str(t))
        ring = [[f + r, 'P', 'w'] for f in 'cde' for r in '345' if f + r != 'd4']
        setup(kings + [['d4', 'Y', 'b']] + ring); t = targets_of('d4')
        expect(size, 'C Alibaba d4 jumps a full ring', t == ['b2', 'b4', 'b6', 'd2', 'd6', 'f2', 'f4', 'f6'], str(t))
        setup(kings + [['d2', 'T', 'b'], ['d3', 'P', 'w'], ['d6', 'P', 'w']]); t = targets_of('d2')
        expect(size, 'C Dabbaba-rider d2: over d3, d4, captures d6 and stops; b2 f2 h2', t == ['b2', 'd4', 'd6', 'f2', 'h2'], str(t))
        setup(kings + [['d4', 'H', 'b'], ['d3', 'W', 'b']]); t = targets_of('d4')
        expect(size, 'C Xiangqi horse d4 blocked on its d3 leg', t == ['b3', 'b5', 'c6', 'e6', 'f3', 'f5'], str(t))
        setup(kings + [['d4', 'U', 'b']]); t = targets_of('d4')
        expect(size, 'C non-royal king d4: 8 squares', len(t) == 8, str(t))
        setup(kings + [['d4', 'H', 'b'], ['d3', 'W', 'b']])
        pg.evaluate(SAMPLER, 'xiangqihorse'); tap('d4'); tap('f5'); pg.wait_for_timeout(450)
        moved = pg.evaluate('window.__qaMove'); pg.evaluate('window.__qaSamp = false')
        s = snap(); expect(size, 'C horse d4-f5 by taps, slides', s['at'].get('f5') == 'bH' and moved > 0, f"moved frames={moved}")
        settle()

        # ---------- D. drop ----------
        setup(kings + [['a2', 'R', 'w']], {'w': [], 'b': ['W']})
        hb = pg.query_selector('#hand [data-drop="W"]')
        expect(size, 'D your bank button shows the Wazir', hb is not None)
        if hb:
            bb = hb.bounding_box(); pg.touchscreen.tap(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2); pg.wait_for_timeout(250)
            t = pg.evaluate(TARGETS)
            expect(size, 'D drop targets only on ranks 5-8', len(t) > 0 and all(int(x[1:]) >= 5 for x in t) and 'h6' in t, str(t))
            pg.screenshot(path=os.path.join(args.out, f'{size}_D_drop_targets.png'))
            tap('d4'); s = snap()
            expect(size, 'D tap on rank 4 drops nothing', 'd4' not in s['at'] and s['hands']['b'] == ['W'])
            hb = pg.query_selector('#hand [data-drop="W"]'); bb = hb.bounding_box(); pg.touchscreen.tap(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2); pg.wait_for_timeout(250)
            tap('h6'); pg.wait_for_timeout(300); s = snap()
            expect(size, 'D Wazir dropped on h6, bank empty', s['at'].get('h6') == 'bW' and s['hands']['b'] == [], str(s['hands']))
            settle(); s = snap()
            expect(size, 'D no capture ever enters a bank', s['hands'] == {'w': [], 'b': []}, str(s['hands']))

        # ---------- E/F/G as White: back to game 1 ----------
        btn = pg.query_selector('[data-sov-game="0"]'); btn.scroll_into_view_if_needed(); bb = btn.bounding_box()
        pg.touchscreen.tap(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2); pg.wait_for_timeout(800)
        try: pg.wait_for_function(TAPSTART, timeout=15000)
        except Exception: pass
        pg.evaluate('window.scrollTo(0, 0)'); settle(); s = snap()
        expect(size, 'E back to game 1 as White', s['human'] == 'w' and not s['flip'])
        setup([['e1', 'K', 'w'], ['a1', 'R', 'w'], ['e8', 'K', 'b'], ['h7', 'W', 'b']])
        tap('a1'); tap('a8'); pg.wait_for_timeout(300); s = snap()
        bk = [x for x in s['badges'] if x[0] == 'e8']
        expect(size, 'E check: Black royal king 7 -> 6 lives', s['checks']['w'] == 1 and bk and bk[0][1] == '6', str(s['badges']))
        pg.screenshot(path=os.path.join(args.out, f'{size}_E_check.png'))
        settle()
        setup([['e1', 'K', 'w'], ['a1', 'R', 'w'], ['e8', 'K', 'b'], ['h7', 'W', 'b']], None, {'w': 6, 'b': 0})
        s = snap(); bk = [x for x in s['badges'] if x[0] == 'e8']
        expect(size, 'E six checks given: badge shows 1', bk and bk[0][1] == '1', str(s['badges']))
        tap('a1'); tap('a8'); pg.wait_for_timeout(1500); s = snap()
        expect(size, 'E seventh check wins', s['over'] and s['over'].get('w') == 'w' and '7 checks' in s['over'].get('why', ''), str(s['over']))
        expect(size, 'E game-over card: boing1234 without a flag', not pg.query_selector('#go-opp .ava-flag'))
        pg.screenshot(path=os.path.join(args.out, f'{size}_E_seven_checks.png'))
        pg.evaluate('CM.gameUI.controller.over = null; CM.gameUI.hideOver && CM.gameUI.hideOver()')
        setup([['f7', 'K', 'w'], ['g5', 'P', 'w'], ['h8', 'K', 'b']])
        tap('g5'); tap('g6'); pg.wait_for_timeout(1500); s = snap()
        expect(size, 'F stalemated Black loses', s['over'] and s['over'].get('w') == 'w' and s['over'].get('why') == 'stalemate', str(s['over']))
        pg.screenshot(path=os.path.join(args.out, f'{size}_F_stalemate.png'))
        pg.evaluate('CM.gameUI.controller.over = null; CM.gameUI.hideOver && CM.gameUI.hideOver()')
        setup([['e1', 'K', 'w'], ['a6', 'P', 'w'], ['h8', 'K', 'b'], ['h6', 'W', 'b']])
        tap('a6'); tap('a7'); pg.wait_for_timeout(400)
        opts = pg.evaluate("[...document.querySelectorAll('#promo [data-t]')].map(b => b.dataset.t)")
        expect(size, 'G promotion on rank 7 offers N R B', opts == ['N', 'R', 'B'], str(opts))
        pg.screenshot(path=os.path.join(args.out, f'{size}_G_promo.png'))
        rb = pg.query_selector('#promo [data-t="R"]')
        if rb: bb = rb.bounding_box(); pg.touchscreen.tap(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2); pg.wait_for_timeout(500)
        s = snap(); expect(size, 'G picked a rook on a7', s['at'].get('a7') == 'wR', str(s['at'].get('a7')))
        try: settle()
        except Exception: pass

        # ---------- H. random play from a fresh game 1 ----------
        pg.evaluate('CM.gameUI.controller.newGame()'); pg.wait_for_timeout(800)
        try: pg.wait_for_function(TAPSTART, timeout=10000)
        except Exception: pass
        settle(); random.seed(7)
        for rnd in range(args.rounds):
            s = snap()
            if s['over']: break
            mv = pg.evaluate("CM.gameUI.controller.moves.filter(m => !m.drop && (!m.promo || m.promo === 'N')).map(m => [CM.gameUI.controller.V.geo.name(m.f), CM.gameUI.controller.V.geo.name(m.t)])")
            if not mv: break
            f, t = random.choice(mv); tap(f); tap(t)
            if pg.query_selector('#promo [data-t="N"]'):
                bb = pg.query_selector('#promo [data-t="N"]').bounding_box(); pg.touchscreen.tap(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2)
            try: settle()
            except Exception: fails.append(f'{size} H round {rnd}: bot did not answer'); break
            a = snap()
            if a['sw'] > w: fails.append(f'{size} H round {rnd}: page {a["sw"]} px wide')
            want = sorted([[sq, str(7 - a['checks']['b' if v == 'wK' else 'w']), True] for sq, v in a['at'].items() if v in ('wK', 'bK')])
            if sorted(a['badges']) != want: fails.append(f'{size} H round {rnd}: badges {a["badges"]} != {want}')
        log.append(f'{size} H random play: {rnd + 1} rounds, over={snap()["over"]}')
        pg.screenshot(path=os.path.join(args.out, f'{size}_H_end.png'))
        if errs: fails.append(f'{size} console: ' + ' | '.join(errs[:5]))
        else: log.append(f'ok   {size} no console errors')
        ctx.close()
    b.close()
json.dump({'log': log, 'fails': fails}, open(os.path.join(args.out, 'qa.json'), 'w'), indent=1, default=str)
print('FAILS' if fails else 'PASS', fails)
