"""QA for the Tricky Move Hunt (P5shB13fkR8, "Chess.com Made a NEW Move Type...") at phone sizes, touch. Every move below is
a real tap on the board; resign, the picker and New Game are real taps too.
  A. start: Game 1, you are Black vs V-chess11 (2120, Egypt flag; offline the card relabels to the built-in bot), 3:00
     clocks, Chess.com Brown + Neo, the mode's own start sound requested, the "!?" disc (#trk-card) plays once and is gone
     by ~3.2 s, the bot opens 1.e4 from its book; no overflow
  B. real taps 1...e5: the bot answers 2.Nf3 (book), the pawn SLID, your move is graded but NOTHING is shown during play
  C. a Tricky: the Traxler position after 5.Nxf7 (CM.tricky.qaFen), tap c5, f2 (...Bxf2+): graded Tricky (Best, a bishop
     sacrifice in a worse position, so not Brilliant); nothing shown; resign (two taps): result marks, then the result
     card with the Game Review panel (11 rows in the video's order, Tricky 1, an accuracy figure) and the line
     "Tricky: 5. Bxf2+!?", trk_reveal requested
  D. Game 2 from the picker (real tap): you are White vs h1tman44 (2101, Nigeria flag), the bot answers 1.d4 with ...d5 (book);
     a quiet game over by resignation shows "No Tricky move this game."
  E. New Game clears the card and every mark; console clean, no horizontal overflow
--sf-dir serves local copies of the npm packages stockfish@18.0.8 / @19.0.1 for the unpkg URLs (the sandbox cannot reach
the CDN), so the grading runs on the same engine as the live site; without it C may grade differently (it reports so).
--base runs against a deployed site via the sandbox proxy.
  python3 tools/qa_tricky.py [--out /tmp/qa_tricky] [--sizes 390x844,360x780] [--port 8878] [--sf-dir DIR] [--base URL]"""
import os, json, time, threading, http.server, socketserver, functools, argparse, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODE = 'P5shB13fkR8'
VIDEO_FEN = 'r1bqk2r/pppp1Npp/2n2n2/2b1p3/2B1P3/8/PPPP1PPP/RNBQK2R b KQkq - 0 5'   # Traxler, after 5.Nxf7: Black to play ...Bxf2+
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='/tmp/qa_tricky'); ap.add_argument('--sizes', default='390x844,360x780')
ap.add_argument('--port', type=int, default=8878); ap.add_argument('--sf-dir', default=''); ap.add_argument('--base', default='')
args = ap.parse_args(); os.makedirs(args.out, exist_ok=True)
NOISE = re.compile(r'407|ERR_TUNNEL|ERR_FAILED|net::|unpkg|jsdelivr|Failed to load resource|youtube|ytimg|stockfish|maia', re.I)
TAPSTART = "() => { const t = document.querySelector('.tapstart'); if (t) { t.click(); return 'tap'; } if (!(CM.loader && CM.loader.isVisible && CM.loader.isVisible()) && !(CM.gameUI && CM.gameUI.waitingStart)) return 'none'; return false; }"
SNAP = r'''() => { const g = CM.gameUI.controller, st = g.state, geo = g.V.geo, h = g._trk || {};
  const at = {}; st.b.forEach((p, i) => { if (p) at[geo.name(i)] = p.c + p.t; });
  const ovl = document.getElementById('board-ovl');
  const marks = [...document.querySelectorAll('.trk-mark')].map(m => [m.dataset.trkMark, (m.querySelector('.trk-mark__pill') || {}).textContent || '']);
  const tints = [...document.querySelectorAll('.board .sq .trk-tint')].map(t => geo.name(+t.closest('.sq').dataset.i));
  const rows = [...document.querySelectorAll('#trk-review [data-trk-row]')].map(c => [c.dataset.trkRow, c.querySelector('b').textContent]);
  const which = document.querySelector('#trk-review [data-trk-which]'), acc = document.querySelector('#trk-review [data-trk-acc]');
  return { at, turn: st.turn, ply: st.ply, human: g.human, over: g.over || null, busy: !!g.busy, opp: document.getElementById('botname').textContent,
    oppR: document.getElementById('botrating').textContent, flag: g.opponent.flag,
    flagSvg: !!document.querySelector('.ava-flag rect[fill="#ce1126"], .ava-flag rect[fill="#008751"]'),
    clocks: [...document.querySelectorAll('.clock')].map(c => c.textContent),
    light: getComputedStyle(document.querySelector('.board') || document.documentElement).getPropertyValue('--sq-light').trim(), dark: getComputedStyle(document.querySelector('.board') || document.documentElement).getPropertyValue('--sq-dark').trim(),
    piece: (document.querySelector('.board .pc img, .board img.pc') || {}).src || '',
    grades: Object.assign({}, h.grades || {}), pending: h.pending || 0, status: document.getElementById('status').textContent,
    sans: (g.sans || []).map(s => s.san), ovl: ovl ? ovl.innerHTML.length : 0, marks, tints, rows, which: which ? which.textContent : null, acc: acc ? acc.textContent : null,
    over_open: document.getElementById('gover').classList.contains('is-open'), gowhy: document.getElementById('gowhy').textContent, gotitle: document.getElementById('gotitle').textContent,
    card: !!document.getElementById('trk-card'), picker: [...document.querySelectorAll('[data-trk-game]')].map(b => b.textContent + (b.getAttribute('aria-pressed') === 'true' ? '*' : '')),
    hash: location.hash, sw: document.documentElement.scrollWidth }; }'''
SETTLED = "(() => { const g = CM.gameUI.controller; return g.over || (g.state.turn === g.human && !g.busy); })()"
from playwright.sync_api import sync_playwright


def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a, **k): pass
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer(('127.0.0.1', args.port), functools.partial(Q, directory=ROOT)) as s: s.serve_forever()


if not args.base:
    threading.Thread(target=serve, daemon=True).start(); time.sleep(0.4)
base = args.base or f'http://127.0.0.1:{args.port}/index.html'


class _Log(list):
    def append(self, x): print(x, flush=True); super().append(x)


fails, log = [], _Log()


def expect(size, label, cond, detail=''):
    log.append(('ok   ' if cond else 'FAIL ') + f'{size} {label}' + (f' :: {detail}' if not cond and detail else ''))
    if not cond: fails.append(f'{size} {label} {detail}')


def sf_file(u):
    m = re.search(r'unpkg\.com/stockfish@([\d.]+)/(.+?)(\?|$)', u)
    if not (args.sf_dir and m): return None
    f = os.path.join(args.sf_dir, 'stockfish-' + m.group(1), 'package', m.group(2))
    return f if os.path.exists(f) else None


with sync_playwright() as p:
    launch = {'args': ['--disable-gpu', '--autoplay-policy=no-user-gesture-required']}
    px = os.environ.get('HTTPS_PROXY') if args.base else None
    if px:
        from urllib.parse import urlparse
        u = urlparse(px if '://' in px else 'http://' + px)
        launch['proxy'] = {'server': f'{u.scheme}://{u.hostname}:{u.port}', **({'username': u.username, 'password': u.password or ''} if u.username else {})}
    b = p.chromium.launch(**launch)
    site = re.escape(re.sub(r'^https?://', '', re.match(r'https?://[^/]+', base).group(0)))
    for si, size in enumerate(args.sizes.split(',')):
        w, h = map(int, size.split('x'))
        ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2.6, has_touch=True, is_mobile=True, ignore_https_errors=bool(px))
        reqs = []

        def route(r):
            f = sf_file(r.request.url)
            if f: return r.fulfill(path=f, headers={'Access-Control-Allow-Origin': '*', 'Content-Type': 'application/wasm' if f.endswith('.wasm') else 'text/javascript'})
            return r.abort()
        ctx.route(re.compile(r'https?://(?!' + site + r').*'), route)
        pg = ctx.new_page(); errs = []
        pg.on('console', lambda m: m.type == 'error' and not NOISE.search(m.text) and errs.append(m.text[:200]))
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
        pg.on('request', lambda r: reqs.append(r.url))
        root = base.split('#')[0]
        pg.goto(root, timeout=30000); pg.evaluate("localStorage.removeItem('cm.trk.hunt'); localStorage.removeItem('cm.trk.game')")

        def snap(): return pg.evaluate(SNAP)

        def tap(name):
            i = pg.evaluate(f'CM.gameUI.controller.V.geo.parse("{name}")')
            el = pg.query_selector(f'.board .sq[data-i="{i}"]'); el.scroll_into_view_if_needed(); bb = el.bounding_box()
            pg.touchscreen.tap(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2); pg.wait_for_timeout(220)

        def tap_el(sel):
            el = pg.query_selector(sel); el.scroll_into_view_if_needed(); bb = el.bounding_box()
            pg.touchscreen.tap(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2)

        def settle(t=60000):
            pg.wait_for_function(SETTLED, timeout=t); pg.wait_for_timeout(400)

        def start_tap():
            try: pg.wait_for_function(TAPSTART, timeout=30000)
            except Exception: pass

        def graded(n, t=120000):
            try: pg.wait_for_function('(() => { const h = CM.gameUI.controller._trk; return h && !h.pending && Object.keys(h.grades).length >= %d; })()' % n, timeout=t)
            except Exception: pass

        def new_game(fen=None, ply=0):
            pg.evaluate('CM.tricky.qaFen = %s; CM.tricky.qaPly = %d' % (json.dumps(fen), ply))
            pg.evaluate('CM.gameUI.controller.newGame()'); pg.wait_for_timeout(1200); start_tap()
            pg.evaluate('window.scrollTo(0, 0)'); pg.wait_for_timeout(500)

        def wrap_snd():
            pg.evaluate('''(() => { if (window.__snd) return; window.__snd = []; const S = CM.sound, P0 = S.play.bind(S); S.play = function (n) { window.__snd.push(String(n)); return P0.apply(null, arguments); };
              const X = CM.gameUI.vfx, X0 = X.sound.bind(X); X.sound = function (n) { window.__snd.push(String(n)); return X0.apply(null, arguments); }; })()''')

        def snd(): return pg.evaluate('window.__snd') or []

        def slid():
            pg.evaluate('''(() => { window.__mid = 0; const t0 = performance.now(); const loop = () => {
              document.querySelectorAll('.board .pc').forEach(e => { const tf = getComputedStyle(e).transform; if (tf && tf !== 'none' && !/^matrix\\(1, 0, 0, 1, 0, 0\\)$/.test(tf)) window.__mid++; });
              if (performance.now() - t0 < 1500) requestAnimationFrame(loop); }; loop(); })()''')

        # ---------- A. start + the intro disc ----------
        pg.goto(root + '#/play/' + MODE, timeout=30000)
        pg.wait_for_function('window.CM && CM.gameUI && CM.gameUI.controller && CM.gameUI.controller.state && CM.gameUI.controller.spec.id === "' + MODE + '"', timeout=30000)
        pg.evaluate('''(() => { window.__card = 0; window.__cardT = 0; const mo = new MutationObserver(() => { const c = document.getElementById('trk-card');
            if (c && !window.__card) { window.__card = 1; window.__cardT = performance.now(); } if (!c && window.__card === 1) { window.__card = 2; window.__cardOut = performance.now() - window.__cardT; } });
          mo.observe(document.body, { childList: true, subtree: true }); })()''')
        try: pg.wait_for_selector('.tapstart', timeout=2500)
        except Exception: pass
        start_tap()
        wrap_snd()
        pg.wait_for_timeout(1500)
        s = snap()
        expect(size, 'A intro disc played after the start', s['card'] or pg.evaluate('window.__card') >= 1)
        pg.screenshot(path=os.path.join(args.out, f'{size}_A_card.png'))
        expect(size, 'A the disc is the "!?" badge', pg.evaluate("(() => { const c = document.getElementById('trk-card'); return !c || !!c.querySelector('img[src$=\"tricky.svg\"]'); })()"))
        pg.wait_for_timeout(2400); s = snap()
        out = pg.evaluate('window.__cardOut || null')
        expect(size, 'A disc gone after ~3.2 s (one-shot)', not s['card'] and out is not None and 2800 < out < 3800, str(out))
        settle(); s = snap()
        expect(size, 'A you are Black', s['human'] == 'b', s['human'])
        expect(size, 'A opponent V-chess11, Egyptian flag drawn', s['opp'] == 'V-chess11' and s['flag'] == 'eg' and s['flagSvg'], f"{s['opp']} {s['flag']} {s['flagSvg']}")
        expect(size, 'A rating 2120 (or the offline built-in relabel)', '2120' in s['oppR'] or '~' in s['oppR'], s['oppR'])
        expect(size, 'A bot opened 1.e4 (book)', s['at'].get('e4') == 'wP' and s['ply'] == 1, str(s['sans']))
        expect(size, 'A clocks about 3:00', all(c.startswith('3:00') or c.startswith('2:5') for c in s['clocks']) and len(s['clocks']) == 2, str(s['clocks']))
        expect(size, 'A Chess.com Brown squares', s['light'].lower() == '#edd6b0' and s['dark'].lower() == '#b88762', f"{s['light']} {s['dark']}")
        expect(size, 'A Neo pieces', '/neo/' in s['piece'], s['piece'][-60:])
        expect(size, 'A own start sound requested', any(u.endswith('/trk_start.mp3') for u in reqs))
        expect(size, 'A the picker lists both games, Game 1 pressed', s['picker'] == ['Game 1 · Black*', 'Game 2 · White'], str(s['picker']))
        expect(size, 'A no overflow', s['sw'] <= w, str(s['sw']))
        pg.screenshot(path=os.path.join(args.out, f'{size}_A_start.png'))

        # ---------- B. real taps, the book, hidden grading ----------
        slid(); tap('e7'); tap('e5'); pg.wait_for_timeout(400)
        moved = pg.evaluate('window.__mid'); expect(size, 'B your pawn slid (not teleported)', moved > 0, str(moved))
        settle(); s = snap()
        expect(size, 'B bot answers 2.Nf3 (book, video 1:31)', s['at'].get('f3') == 'wN' and len(s['sans']) == 3, str(s['sans']))
        graded(1); s = snap()
        expect(size, 'B your move graded in the background', len(s['grades']) >= 1, json.dumps(s['grades']))
        expect(size, 'B nothing shown during play (no badge, mark, tint, panel)', s['ovl'] == 0 and not s['marks'] and not s['tints'] and not s['rows'] and not pg.query_selector('.mq-badge'), f"ovl {s['ovl']} marks {s['marks']}")
        expect(size, 'B own move sounds requested', any(u.endswith('/trk_move.mp3') for u in reqs) and any(u.endswith('/trk_move_opp.mp3') for u in reqs))
        pg.screenshot(path=os.path.join(args.out, f'{size}_B_play.png'))

        # ---------- C. a Tricky: ...Bxf2+ in the Traxler ----------
        new_game(VIDEO_FEN, 8); s = snap()
        expect(size, 'C Traxler position: bishop c5, knight f7, Black to move', s['at'].get('c5') == 'bB' and s['at'].get('f7') == 'wN' and s['turn'] == 'b', str([s['at'].get('c5'), s['at'].get('f7'), s['turn']]))
        tap('c5'); tap('f2'); pg.wait_for_timeout(300)
        graded(1, 150000); s = snap()
        g = list(s['grades'].values())
        sf = any('stockfish' in u for u in reqs)
        expect(size, 'C ...Bxf2+ graded Tricky' + ('' if sf else ' [no Stockfish: built-in review]'), bool(g) and g[0].get('k') == 'tricky' and g[0].get('san').startswith('Bxf2'), json.dumps(g))
        expect(size, 'C nothing shown yet', s['ovl'] == 0 and not s['rows'], f"ovl {s['ovl']}")
        try: settle(60000)
        except Exception: pass
        tap_el('#resign'); pg.wait_for_timeout(300); tap_el('#resign'); pg.wait_for_timeout(350)
        s = snap(); pg.screenshot(path=os.path.join(args.out, f'{size}_C_resign.png'))
        mk = {m[0]: m[1] for m in s['marks']}
        expect(size, 'C two result marks: "Resign" and "Winner"', sorted(mk.values()) == ['Resign', 'Winner'], str(s['marks']))
        try: pg.wait_for_function("document.querySelector('#trk-review [data-trk-which]')", timeout=60000)
        except Exception: pass
        s = snap(); pg.screenshot(path=os.path.join(args.out, f'{size}_C_card.png'))
        rows = {c[0]: c[1] for c in s['rows']}
        expect(size, 'C result card open with the 11 review rows in the video\'s order', s['over_open'] and [c[0] for c in s['rows']] == ['brilliant', 'great', 'tricky', 'book', 'best', 'excellent', 'good', 'inaccuracy', 'mistake', 'miss', 'blunder'], str(s['rows']))
        expect(size, 'C Tricky row counts 1', rows.get('tricky') == '1', str(s['rows']))
        expect(size, 'C accuracy shown as a number', bool(re.match(r'^\d+\.\d$', s['acc'] or '')), str(s['acc']))
        expect(size, 'C the card names it: Tricky: 5. Bxf2+!?', (s['which'] or '').strip() == 'Tricky: 5. Bxf2+!?', str(s['which']))
        expect(size, 'C trk_reveal played', 'trk_reveal' in snd() and any(u.endswith('/trk_reveal.mp3') for u in reqs))
        expect(size, 'C status names it', 'Tricky: 5. Bxf2+!?' in s['status'], s['status'])
        expect(size, 'C no overflow', s['sw'] <= w, str(s['sw']))
        pg.evaluate("document.getElementById('goclose').click()")

        # ---------- D. Game 2 from the picker ----------
        pg.evaluate('CM.tricky.qaFen = null; CM.tricky.qaPly = 0')
        tap_el('[data-trk-game="1"]'); pg.wait_for_timeout(1500); start_tap(); pg.wait_for_timeout(800)
        pg.evaluate('window.scrollTo(0, 0)'); s = snap()
        expect(size, 'D Game 2: you are White vs h1tman44 2101, Nigerian flag', s['human'] == 'w' and s['opp'] == 'h1tman44' and s['flag'] == 'ng' and s['flagSvg'] and ('2101' in s['oppR'] or '~' in s['oppR']), f"{s['human']} {s['opp']} {s['flag']} {s['oppR']}")
        expect(size, 'D picker shows Game 2 pressed', s['picker'] == ['Game 1 · Black', 'Game 2 · White*'], str(s['picker']))
        tap('d2'); tap('d4'); settle(); s = snap()
        expect(size, 'D bot answers 1...d5 (book, video 5:47)', s['at'].get('d5') == 'bP' and len(s['sans']) == 2, str(s['sans']))
        graded(1); tap_el('#resign'); pg.wait_for_timeout(300); tap_el('#resign')
        try: pg.wait_for_function("document.querySelector('#trk-review [data-trk-which]')", timeout=60000)
        except Exception: pass
        pg.wait_for_timeout(300); s = snap(); pg.screenshot(path=os.path.join(args.out, f'{size}_D_card.png'))
        expect(size, 'D "No Tricky move this game."', (s['which'] or '').strip() == 'No Tricky move this game.' and dict((c[0], c[1]) for c in s['rows']).get('tricky') == '0', f"{s['which']} {s['rows']}")
        pg.evaluate("document.getElementById('goclose').click()")
        pg.evaluate("CM.store.set('trk.game', 0)")

        # ---------- E. New Game clears it all ----------
        tap_el('#gonew') if pg.evaluate("document.getElementById('gover').classList.contains('is-open')") else pg.evaluate('CM.gameUI.controller.newGame()')
        pg.wait_for_timeout(1200); start_tap(); pg.wait_for_timeout(600); s = snap()
        expect(size, 'E New Game: no panel, no marks, no tints, one move (the bot\'s 1.e4)', not s['rows'] and not s['marks'] and not s['tints'] and len(s['sans']) <= 1, f"{s['rows']} {s['marks']}")
        expect(size, 'E no overflow', s['sw'] <= w, str(s['sw']))
        pg.evaluate('CM.tricky.qaFen = null; CM.tricky.qaPly = 0')
        expect(size, 'E console clean', not errs, ' | '.join(errs[:5]))
        ctx.close()
    b.close()
json.dump({'log': log, 'fails': fails}, open(os.path.join(args.out, 'qa.json'), 'w'), indent=1, default=str)
print('FAILS' if fails else 'PASS', len([l for l in log if l.startswith('ok')]), 'ok', fails)
