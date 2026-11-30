"""Headless check that each mode plays ITS OWN sound files (network log + HTMLMediaElement.play log).
Usage (repo root): python3 tools/sfx/qa_mode_sounds.py [id,id,...] [--port 8877] [--width 390]
Default ids: the v9 modes (tools/sfx/modes_v9.WIRE). For each mode: open #/play/<id> at 390x844 touch, tap the
"Tap to start" plate, play e2-e4 with real taps (or the first legal move of the human's), wait for the reply, then
stage a capture (a bot pawn put diagonally in front of one of the human's pawns, legal moves recomputed) and tap it.
Pass when the start, the human's move and the capture each PLAY the file the mode's sounds map names for that event
(not a shared assets/sounds/* file), every played file was fetched with HTTP 200, and there are 0 console errors.
The staged capture only places a piece; the capture itself goes through the game's normal move path and sound call."""
import os, sys, json, threading, http.server, socketserver, functools, argparse
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modes_v9 import WIRE

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ap = argparse.ArgumentParser(); ap.add_argument('ids', nargs='?', default=''); ap.add_argument('--port', type=int, default=8877)
ap.add_argument('--width', type=int, default=390)
args = ap.parse_args()
IDS = args.ids.split(',') if args.ids else list(WIRE)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(('127.0.0.1', args.port), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/index.html' % args.port
HOOK = """(() => { window.__plays = []; const P = HTMLMediaElement.prototype.play;
 HTMLMediaElement.prototype.play = function () { window.__plays.push(this.src); const r = P.call(this); if (r && r.catch) r.catch(() => {}); return r; }; })();"""


def ignorable(t):
    t = t.lower(); return 'maia' in t or 'unpkg.com' in t or 'jsdelivr' in t or ('@ http' in t and '@ http://127.0.0.1' not in t)


rel = lambda u: u.split('127.0.0.1:%d/' % args.port)[-1].split('?')[0]
report, ok_all = {}, True
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    for mid in IDS:
        ctx = b.new_context(viewport={'width': args.width, 'height': 844}, has_touch=True, is_mobile=True, device_scale_factor=2)
        pg = ctx.new_page(); pg.add_init_script(HOOK)
        errs, net = [], {}
        pg.on('console', lambda m: m.type == 'error' and not ignorable(m.text + ' @ ' + (m.location or {}).get('url', '')) and errs.append(m.text))
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.on('response', lambda r: (r.url.split('?')[0].endswith(('.mp3', '.wav'))) and net.__setitem__(rel(r.url), r.status))
        r = {'events': {}, 'errors': errs}
        try:
            pg.goto(BASE + '#/play/' + mid)
            pg.wait_for_function('CM.gameUI && CM.gameUI.controller && CM.gameUI.controller.state', timeout=25000)
            want = pg.evaluate("(() => { const s = CM.gameUI.controller.spec.sounds || {}; return s; })()")
            pg.wait_for_timeout(600)
            try:
                pg.wait_for_selector('.tapstart', timeout=8000); pg.locator('.tapstart').first.tap()
            except Exception:
                pass
            pg.wait_for_timeout(1800)
            r['events']['game-start'] = [rel(u) for u in pg.evaluate('window.__plays')]
            pg.evaluate('window.__plays.length = 0')
            # the human's move: e2-e4 if legal, else the first legal non-capture
            mv = pg.evaluate("""(() => { const c = CM.gameUI.controller, g = c.V.geo, h = c.human;
                const ms = c.moves.filter(m => !m.drop && c.state.b[m.f] && c.state.b[m.f].c === h && !c.state.b[m.t]);
                const e = ms.find(m => g.name(m.f) === (h === 'w' ? 'e2' : 'e7') && g.name(m.t) === (h === 'w' ? 'e4' : 'e5')) || ms[0];
                return e ? [g.name(e.f), g.name(e.t)] : null; })()""")
            if pg.evaluate('CM.gameUI.controller.state.turn !== CM.gameUI.controller.human'):
                pg.wait_for_function('CM.gameUI.controller.state.turn === CM.gameUI.controller.human && !CM.gameUI.controller.busy', timeout=20000)
                mv = pg.evaluate("""(() => { const c = CM.gameUI.controller, g = c.V.geo, h = c.human;
                    const ms = c.moves.filter(m => !m.drop && c.state.b[m.f] && c.state.b[m.f].c === h && !c.state.b[m.t]);
                    return ms[0] ? [g.name(ms[0].f), g.name(ms[0].t)] : null; })()""")
                pg.evaluate('window.__plays.length = 0')

            def tap(n):
                xy = pg.evaluate("(n) => { const c = CM.gameUI.controller, r = CM.gameUI.board.rectOf(c.V.geo.parse(n)); return [r.left + r.width / 2, r.top + r.height / 2]; }", n)
                pg.touchscreen.tap(*xy); pg.wait_for_timeout(250)
            tap(mv[0]); tap(mv[1]); pg.wait_for_timeout(500)
            r['move'] = mv
            if not pg.evaluate('window.__plays.length'):   # very large boards (Jupiter 45x23): a tap can miss; use the tap handler's own path
                pg.evaluate("(mv) => { const c = CM.gameUI.controller, g = c.V.geo; c.tryMove(g.parse(mv[0]), g.parse(mv[1])); }", mv); pg.wait_for_timeout(500)
                r['move_via'] = 'tryMove'
            r['events']['move-self'] = [rel(u) for u in pg.evaluate('window.__plays')]
            pg.wait_for_function('CM.gameUI.controller.over || (CM.gameUI.controller.state.turn === CM.gameUI.controller.human && !CM.gameUI.controller.busy)', timeout=30000)
            pg.wait_for_timeout(1200)
            # staged capture: a bot pawn diagonally in front of one of the human's pawns
            cap = pg.evaluate("""(() => { const c = CM.gameUI.controller, V = c.V, g = V.geo, h = c.human, bot = h === 'w' ? 'b' : 'w';
                const st = c.state, dir = h === 'w' ? 1 : -1;
                for (let i = 0; i < st.b.length; i++) { const p = st.b[i]; if (!p || p.c !== h || p.t !== 'P') continue;
                  const n = g.name(i), f = n.charCodeAt(0), rk = +n.slice(1);
                  for (const df of [1, -1]) { const t = String.fromCharCode(f + df) + (rk + dir), ti = g.parse(t);
                    if (ti == null || ti < 0 || st.b[ti]) continue;
                    st.b[ti] = { t: 'P', c: bot }; c.moves = V.legal(st);
                    if (c.moves.some(m => m.f === i && m.t === ti)) { c.render && c.render({ instant: true }); return [n, t]; }
                    st.b[ti] = null; c.moves = V.legal(st); } }
                return null; })()""")
            pg.wait_for_timeout(400)
            pg.evaluate('window.__plays.length = 0')
            if cap:
                tap(cap[0]); tap(cap[1]); pg.wait_for_timeout(600)
                if not pg.evaluate('window.__plays.length'):
                    pg.evaluate("(mv) => { const c = CM.gameUI.controller, g = c.V.geo; c.tryMove(g.parse(mv[0]), g.parse(mv[1])); }", cap); pg.wait_for_timeout(600)
                    r['capture_via'] = 'tryMove'
            r['capture_move'] = cap
            r['events']['capture'] = [rel(u) for u in pg.evaluate('window.__plays')]
            r['want'] = {k: want.get(k) for k in ('game-start', 'move-self', 'capture')}
            r['net'] = net
            fails = []
            for ev in ('game-start', 'move-self', 'capture'):
                w = want.get(ev)
                if not w:
                    fails.append(ev + ': mode has no own file'); continue
                if w not in r['events'][ev]:
                    fails.append('%s: expected %s, played %s' % (ev, w, r['events'][ev]))
                if net.get(w) not in (200, 206, 304):   # media elements fetch with Range: 206 Partial Content is a success
                    fails.append('%s: %s fetched with %s' % (ev, w, net.get(w)))
                shared = [u for u in r['events'][ev] if u.startswith('assets/sounds/') and not u.endswith(('tick.wav', 'notify.mp3', 'explosion.wav'))]
                if shared:
                    fails.append('%s: also played shared %s' % (ev, shared))
            if errs:
                fails.append('console errors: %s' % errs[:3])
            r['fails'] = fails
        except Exception as e:
            r['fails'] = ['exception: ' + str(e)[:300]]
        ok_all = ok_all and not r['fails']
        print(('ok  ' if not r['fails'] else 'FAIL') + ' ' + mid + ' ' + json.dumps({k: r['events'].get(k) for k in ('game-start', 'move-self', 'capture')})
              + ' ' + json.dumps({k: r.get(k) for k in ('move', 'move_via', 'capture_move', 'capture_via') if r.get(k)}) + ' ' + json.dumps(r['fails']), flush=True)
        report[mid] = r
        ctx.close()
    b.close()
print(json.dumps({'pass': ok_all, 'modes': {k: v['fails'] for k, v in report.items()}}, indent=1))
srv.shutdown()
sys.exit(0 if ok_all else 1)
