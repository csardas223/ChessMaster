"""QA for the Blorne Move Hunt (Wxicoona1IY, "Chess, But I Try to Get a Blorne Move") at phone sizes, touch. Every move
below is a real tap on the board; resign, the call buttons and New Game are real taps too.
  A. start: you are White vs AlexSleptsov04 (1972; offline the card relabels to the built-in bot) with the Swiss flag,
     3:00 clocks, Chess.com Brown squares + Neo pieces, the mode's own start sound requested; the title card (#bln-card,
     the magenta disc + the word) plays once and is gone by 4.6 s; no overflow
  B. real taps 1.d4 / 2.Bf4: the bot answers the video's ...d6 then ...g6 (its book); the pawn SLID; your moves are
     graded but NOTHING is shown during play (no badge, no mark, no chip, nothing on #board-ovl)
  C. the video's own Blorne: the 1:54 position (frame 1:59 minus Bxg6, CM.blorne.qaFen) - tap d3, g6: graded Blorne
     (Stockfish 18 depth 16: Mistake, loss 0.114, a bishop sacrifice); nothing shown yet; then resign (two taps): your
     king square red + "Resign" pill, the bot's green + "Winner" pill, corner discs (resign.svg / victory.svg) that stay
     after the tints fade; ~1.5 s later the result card with the three chips Blorne 1 / Best / Brilliant and the line
     "Blorne: 20. Bxg6", bln_reveal requested; ~2.6 s later the ending: #bln-end goes black (bln_breath requested), then
     Lewy calls on the wet-concrete backdrop (bln_buzz requested); 390: Decline closes it (back to the card); 360: Accept
     opens the Short's challenge (#/play/Rx3xiYu9mTI)
  D. the opponent resigns: a +9 position from move 15 (qaFen + qaPly), two quiet White moves by tap -> the bot resigns
     (no move of its own): its king red + "Resign", yours green + "Winner", the one-shot white burst (.fx-abl-resultburst,
     then removed), the card says you won by resignation, chips with "No Blorne this game.", and NO call
  E. New Game clears the card's chips and every mark; console clean (CDN noise ignored), no horizontal overflow
--sf-dir serves local copies of the npm packages stockfish@18.0.8 / @19.0.1 for the unpkg URLs (the sandbox cannot reach
the CDN), so the grading runs on the same engine as the live site; without it C may grade differently (it reports so).
--base runs against a deployed site (e.g. https://csardas223.github.io/ChessMaster/) via the sandbox proxy.
  python3 tools/qa_blorne.py [--out /tmp/qa_blorne] [--sizes 390x844,360x780] [--port 8877] [--sf-dir DIR] [--base URL]"""
import os, json, time, threading, http.server, socketserver, functools, argparse, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODE = 'Wxicoona1IY'
VIDEO_FEN = 'r4rk1/1pp3bp/2n1pqp1/3p4/3P1P2/pPPB1P2/P1QN1P2/2K3RR w - - 0 20'   # 1:54, before Bxg6 (frame 1:59 with the bishop back on d3, the pawn on g6)
UP_FEN = '6k1/5ppp/8/8/8/8/5PPP/3Q2K1 w - - 0 15'   # White a queen up, move 15
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='/tmp/qa_blorne'); ap.add_argument('--sizes', default='390x844,360x780')
ap.add_argument('--port', type=int, default=8877); ap.add_argument('--sf-dir', default=''); ap.add_argument('--base', default='')
args = ap.parse_args(); os.makedirs(args.out, exist_ok=True)
NOISE = re.compile(r'407|ERR_TUNNEL|ERR_FAILED|net::|unpkg|jsdelivr|Failed to load resource|youtube|ytimg|stockfish|maia', re.I)
TAPSTART = "() => { const t = document.querySelector('.tapstart'); if (t) { t.click(); return 'tap'; } if (!(CM.loader && CM.loader.isVisible && CM.loader.isVisible()) && !(CM.gameUI && CM.gameUI.waitingStart)) return 'none'; return false; }"
SNAP = r'''() => { const g = CM.gameUI.controller, st = g.state, geo = g.V.geo, h = g._bln || {};
  const at = {}; st.b.forEach((p, i) => { if (p) at[geo.name(i)] = p.c + p.t; });
  const ovl = document.getElementById('board-ovl'), sq = (n) => document.querySelector('.board .sq[data-i="' + geo.parse(n) + '"]');
  const marks = [...document.querySelectorAll('.bln-mark')].map(m => [m.dataset.blnMark, (m.querySelector('.bln-mark__pill') || {}).textContent || '', ((m.querySelector('.bln-mark__disc') || {}).getAttribute ? m.querySelector('.bln-mark__disc').getAttribute('src').split('/').pop() : '')]);
  const tints = [...document.querySelectorAll('.board .sq .bln-tint')].map(t => [geo.name(+t.closest('.sq').dataset.i), t.style.background]);
  const chips = [...document.querySelectorAll('#bln-review [data-bln-chip]')].map(c => [c.dataset.blnChip, c.querySelector('b').textContent, c.classList.contains('is-wait')]);
  const which = document.querySelector('#bln-review [data-bln-which]');
  return { at, turn: st.turn, ply: st.ply, human: g.human, over: g.over || null, busy: !!g.busy, opp: document.getElementById('botname').textContent,
    oppR: document.getElementById('botrating').textContent, flag: g.opponent.flag, flagSvg: !!document.querySelector('.ava-flag rect[fill="#da291c"]'),
    clocks: [...document.querySelectorAll('.clock')].map(c => c.textContent),
    light: getComputedStyle(document.querySelector('.board') || document.documentElement).getPropertyValue('--sq-light').trim(), dark: getComputedStyle(document.querySelector('.board') || document.documentElement).getPropertyValue('--sq-dark').trim(),
    piece: (document.querySelector('.board .pc img, .board img.pc') || {}).src || '',
    grades: Object.assign({}, h.grades || {}), pending: h.pending || 0, status: document.getElementById('status').textContent,
    sans: (g.sans || []).map(s => s.san), ovl: ovl ? ovl.innerHTML.length : 0, marks, tints, chips, which: which ? which.textContent : null,
    over_open: document.getElementById('gover').classList.contains('is-open'), gowhy: document.getElementById('gowhy').textContent, gotitle: document.getElementById('gotitle').textContent,
    card: !!document.getElementById('bln-card'), end: document.getElementById('bln-end') ? document.getElementById('bln-end').className : null,
    burst: !!document.querySelector('.fx-abl-resultburst'), hash: location.hash, sw: document.documentElement.scrollWidth }; }'''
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
        pg.goto(root, timeout=30000); pg.evaluate("localStorage.removeItem('cm.bln.hunt')")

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
            try: pg.wait_for_function('(() => { const h = CM.gameUI.controller._bln; return h && !h.pending && Object.keys(h.grades).length >= %d; })()' % n, timeout=t)
            except Exception: pass

        def new_game(fen=None, ply=0):
            pg.evaluate('CM.blorne.qaFen = %s; CM.blorne.qaPly = %d' % (json.dumps(fen), ply))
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

        # ---------- A. start + the title card ----------
        pg.goto(root + '#/play/' + MODE, timeout=30000)
        pg.wait_for_function('window.CM && CM.gameUI && CM.gameUI.controller && CM.gameUI.controller.state && CM.gameUI.controller.spec.id === "' + MODE + '"', timeout=30000)
        pg.evaluate('''(() => { window.__card = 0; window.__cardT = 0; const t0 = performance.now(); const mo = new MutationObserver(() => { const c = document.getElementById('bln-card');
            if (c && !window.__card) { window.__card = 1; window.__cardT = performance.now(); } if (!c && window.__card === 1) { window.__card = 2; window.__cardOut = performance.now() - window.__cardT; } });
          mo.observe(document.body, { childList: true, subtree: true }); })()''')
        try: pg.wait_for_selector('.tapstart', timeout=2500)
        except Exception: pass
        start_tap()
        wrap_snd()
        pg.wait_for_timeout(1900)
        s = snap()
        expect(size, 'A title card played after the start', s['card'] or pg.evaluate('window.__card') >= 1)
        pg.screenshot(path=os.path.join(args.out, f'{size}_A_card.png'))
        expect(size, 'A card shows the cut disc + the word', pg.evaluate('''(() => { const c = document.getElementById('bln-card'); return !c || (!!c.querySelector('img[src$="blorne-card.png"]') && c.querySelector('.bln-card__word').textContent === 'Blorne'); })()'''))
        pg.wait_for_timeout(2900); s = snap()
        out = pg.evaluate('window.__cardOut || null')
        expect(size, 'A title card gone after ~4.3 s (one-shot)', not s['card'] and out is not None and 3800 < out < 4800, str(out))
        expect(size, 'A you are White', s['human'] == 'w', s['human'])
        expect(size, 'A opponent AlexSleptsov04, Swiss flag drawn', s['opp'] == 'AlexSleptsov04' and s['flag'] == 'ch' and s['flagSvg'], f"{s['opp']} {s['flag']} {s['flagSvg']}")
        expect(size, 'A rating 1972 (or the offline built-in relabel)', '1972' in s['oppR'] or '~' in s['oppR'], s['oppR'])
        expect(size, 'A clocks 3:00', s['clocks'].count('3:00') == 2, str(s['clocks']))
        expect(size, 'A Chess.com Brown squares', s['light'].lower() == '#edd6b0' and s['dark'].lower() == '#b88762', f"{s['light']} {s['dark']}")
        expect(size, 'A Neo pieces', '/neo/' in s['piece'], s['piece'][-60:])
        expect(size, 'A own start sound requested', any(u.endswith('/bln_start.mp3') for u in reqs))
        expect(size, 'A no overflow', s['sw'] <= w, str(s['sw']))
        pg.screenshot(path=os.path.join(args.out, f'{size}_A_start.png'))

        # ---------- B. real taps, the book, hidden grading ----------
        slid(); tap('d2'); tap('d4'); pg.wait_for_timeout(400)
        moved = pg.evaluate('window.__mid'); expect(size, 'B your pawn slid (not teleported)', moved > 0, str(moved))
        settle(); s = snap()
        expect(size, 'B bot answers ...d6 (video 0:09)', s['at'].get('d6') == 'bP' and len(s['sans']) == 2, str(s['sans']))
        tap('c1'); tap('f4'); settle(); s = snap()
        expect(size, 'B bot answers ...g6 (book, video still 0:19)', s['at'].get('g6') == 'bP', str(s['sans']))
        graded(2); s = snap()
        expect(size, 'B your 2 moves graded in the background', len(s['grades']) >= 2, json.dumps(s['grades']))
        expect(size, 'B nothing shown during play (no badge, mark, tint, chip)', s['ovl'] == 0 and not s['marks'] and not s['tints'] and not s['chips'] and not pg.query_selector('.mq-badge'), f"ovl {s['ovl']} marks {s['marks']}")
        expect(size, 'B own move sounds requested', any(u.endswith('/bln_move.mp3') for u in reqs) and any(u.endswith('/bln_move_opp.mp3') for u in reqs))
        pg.screenshot(path=os.path.join(args.out, f'{size}_B_play.png'))

        # ---------- C. the video's Bxg6, resign, card, ending ----------
        new_game(VIDEO_FEN, 38); s = snap()
        expect(size, 'C the 1:54 position: bishop d3, pawn g6, White to move', s['at'].get('d3') == 'wB' and s['at'].get('g6') == 'bP' and s['turn'] == 'w', str([s['at'].get('d3'), s['at'].get('g6'), s['turn']]))
        n0 = len(reqs)
        tap('d3'); tap('g6'); pg.wait_for_timeout(300)
        graded(1, 150000); s = snap()
        g = list(s['grades'].values())
        sf = any('stockfish' in u for u in reqs)
        expect(size, 'C Bxg6 graded Blorne (the video\'s move)' + ('' if sf else ' [no Stockfish: built-in review]'), bool(g) and g[0].get('k') == 'blorne' and g[0].get('san') == 'Bxg6', json.dumps(g))
        expect(size, 'C nothing shown yet', s['ovl'] == 0 and not s['chips'], f"ovl {s['ovl']}")
        try: settle(60000)
        except Exception: pass
        tap_el('#resign'); pg.wait_for_timeout(300); tap_el('#resign'); pg.wait_for_timeout(350)
        s = snap(); pg.screenshot(path=os.path.join(args.out, f'{size}_C_resign.png'))
        mk = {m[0]: m for m in s['marks']}
        expect(size, 'C your king c1: red tint + "Resign" pill + flag disc', 'c1' in mk and mk['c1'][1] == 'Resign' and mk['c1'][2] == 'resign.svg' and any(t[0] == 'c1' and '226' in t[1] for t in s['tints']), f"{s['marks']} {s['tints']}")
        expect(size, 'C the bot king g8: green tint + "Winner" pill + crown disc', 'g8' in mk and mk['g8'][1] == 'Winner' and mk['g8'][2] == 'victory.svg' and any(t[0] == 'g8' and '129' in t[1] for t in s['tints']), f"{s['marks']} {s['tints']}")
        expect(size, 'C no win burst on your loss', not s['burst'])
        pg.wait_for_timeout(1700); s = snap()
        expect(size, 'C tints and pills fade, the corner discs stay', not s['tints'] and len(s['marks']) == 2 and all(m[1] == '' and m[2] for m in s['marks']), f"{s['tints']} {s['marks']}")
        try: pg.wait_for_function("document.querySelector('#bln-review [data-bln-which]')", timeout=60000)
        except Exception: pass
        s = snap(); pg.screenshot(path=os.path.join(args.out, f'{size}_C_card.png'))
        ch = {c[0]: c for c in s['chips']}
        expect(size, 'C result card open with three chips Blorne / Best / Brilliant', s['over_open'] and [c[0] for c in s['chips']] == ['blorne', 'best', 'brilliant'], str(s['chips']))
        expect(size, 'C Blorne chip counts 1', ch.get('blorne', [0, ''])[1] == '1', str(s['chips']))
        expect(size, 'C the card names it: Blorne: 20. Bxg6', (s['which'] or '').strip() == 'Blorne: 20. Bxg6', str(s['which']))
        expect(size, 'C bln_reveal played', 'bln_reveal' in snd())
        expect(size, 'C status names it', 'Blorne: 20. Bxg6' in s['status'], s['status'])
        try: pg.wait_for_function("document.getElementById('bln-end') && document.getElementById('bln-end').classList.contains('is-on')", timeout=8000)
        except Exception: pass
        pg.wait_for_timeout(1200); s = snap(); pg.screenshot(path=os.path.join(args.out, f'{size}_C_black.png'))
        expect(size, 'C the ending: black screen', bool(s['end']) and 'is-on' in s['end'] and 'is-call' not in s['end'], str(s['end']))
        expect(size, 'C breathing played', 'bln_breath' in snd())
        try: pg.wait_for_function("document.getElementById('bln-end') && document.getElementById('bln-end').classList.contains('is-call')", timeout=8000)
        except Exception: pass
        pg.wait_for_timeout(1300); s = snap(); pg.screenshot(path=os.path.join(args.out, f'{size}_C_call.png'))
        expect(size, 'C Lewy calls (portrait, name, two buttons)', bool(s['end']) and 'is-call' in s['end'] and pg.evaluate("!!document.querySelector('#bln-end img[src$=\"lewy.png\"]') && document.querySelector('.bln-call__n').textContent === 'Lewy' && document.querySelectorAll('[data-bln-call]').length === 2"), str(s['end']))
        expect(size, 'C the phone buzz played', 'bln_buzz' in snd())
        expect(size, 'C no overflow during the call', s['sw'] <= w, str(s['sw']))
        if si == 0:
            tap_el('[data-bln-call="decline"]'); pg.wait_for_timeout(500); s = snap()
            expect(size, 'C Decline closes the call, the card stays', s['end'] is None and s['over_open'], str(s['end']))
        else:
            tap_el('[data-bln-call="accept"]'); pg.wait_for_timeout(1500)
            # the router turns #/play/<id> into the share path once the mode has a slug (Rx3xiYu9mTI -> /play/blorne-move-challenge/)
            hs = pg.evaluate("[location.hash, !!document.getElementById('bln-end'), location.pathname, (window.CM_DATA && CM_DATA.slugs || {})['Rx3xiYu9mTI'] || '']")
            ok_nav = hs[0].endswith('/play/Rx3xiYu9mTI') or (hs[3] and hs[2].rstrip('/').endswith('/play/' + hs[3]))
            expect(size, 'C Accept opens the Short\'s challenge', bool(ok_nav) and not hs[1], str(hs))
            pg.goto(root + '#/play/' + MODE, timeout=30000)
            pg.wait_for_function('window.CM && CM.gameUI && CM.gameUI.controller && CM.gameUI.controller.spec.id === "' + MODE + '"', timeout=30000)
            start_tap(); pg.wait_for_timeout(800); wrap_snd()

        # ---------- D. the opponent resigns ----------
        pg.evaluate("if (document.getElementById('gover').classList.contains('is-open')) document.getElementById('goclose').click()")
        new_game(UP_FEN, 28); s = snap()
        expect(size, 'D +9 position, move 15, White to move', s['at'].get('d1') == 'wQ' and s['turn'] == 'w' and s['ply'] == 28, str([s['at'].get('d1'), s['turn'], s['ply']]))
        n1 = len(reqs)
        pg.evaluate('''(() => { window.__burst = 0; const mo = new MutationObserver(() => { if (document.querySelector('.fx-abl-resultburst')) window.__burst = 1; });
          mo.observe(document.body, { childList: true, subtree: true }); })()''')
        tap('h2'); tap('h3'); settle(); s = snap()
        expect(size, 'D one White move at +9: no resignation yet, the bot moved', not s['over'] and len(s['sans']) == 2, str(s['sans']))
        tap('g2'); tap('g3'); pg.wait_for_timeout(1100); s = snap()
        pg.screenshot(path=os.path.join(args.out, f'{size}_D_resign.png'))
        mk = {m[0]: m for m in s['marks']}
        expect(size, 'D the bot resigned (no move of its own)', bool(s['over']) and s['over'].get('why') == 'resignation' and len(s['sans']) == 3, f"{s['over']} {s['sans']}")
        bk = [k for k, v in s['at'].items() if v == 'bK']; wk = [k for k, v in s['at'].items() if v == 'wK']
        expect(size, 'D its king red + "Resign", yours green + "Winner"', bk and wk and bk[0] in mk and mk[bk[0]][1] == 'Resign' and wk[0] in mk and mk[wk[0]][1] == 'Winner', str(s['marks']))
        expect(size, 'D one-shot white burst', pg.evaluate('window.__burst') == 1)
        try: pg.wait_for_function("document.querySelector('#bln-review [data-bln-which]')", timeout=60000)
        except Exception: pass
        pg.wait_for_timeout(300); s = snap(); pg.screenshot(path=os.path.join(args.out, f'{size}_D_card.png'))
        expect(size, 'D card: You Won! by resignation', s['over_open'] and 'won' in s['gotitle'].lower() and 'resignation' in s['gowhy'].lower(), f"{s['gotitle']} / {s['gowhy']}")
        expect(size, 'D chips + "No Blorne this game."', [c[1] for c in s['chips']][:1] == ['0'] and (s['which'] or '').strip() == 'No Blorne this game.', f"{s['chips']} {s['which']}")
        expect(size, 'D burst removed afterwards', not s['burst'])
        expect(size, 'D victory cue played, own file requested', 'victory' in snd() and any(u.endswith('/bln_victory.mp3') for u in reqs))
        pg.wait_for_timeout(3200); s = snap()
        expect(size, 'D no call without a Blorne', s['end'] is None, str(s['end']))

        # ---------- E. New Game clears it all ----------
        pg.evaluate('CM.blorne.qaFen = null; CM.blorne.qaPly = 0')
        tap_el('#gonew'); pg.wait_for_timeout(1200); start_tap(); pg.wait_for_timeout(600); s = snap()
        expect(size, 'E New Game: no chips, no marks, no tints, start position', not s['chips'] and not s['marks'] and not s['tints'] and s['at'].get('e1') == 'wK' and len(s['sans']) == 0, f"{s['chips']} {s['marks']}")
        expect(size, 'E no overflow', s['sw'] <= w, str(s['sw']))
        pg.evaluate('CM.blorne.qaFen = null; CM.blorne.qaPly = 0')
        expect(size, 'E console clean', not errs, ' | '.join(errs[:5]))
        ctx.close()
    b.close()
json.dump({'log': log, 'fails': fails}, open(os.path.join(args.out, 'qa.json'), 'w'), indent=1, default=str)
print('FAILS' if fails else 'PASS', len([l for l in log if l.startswith('ok')]), 'ok', fails)
