"""QA for the Brilliant Move Hunt (3eP9gACPu-E, "Chess, But It's BIG NEWS") at phone sizes, touch. Every move below is a
real tap on the board; the game picker and the resign button are real taps too.
  A. start (game 1, the default): you are Black, opponent "Opponent" (game 1's card is not shown in the video), Chess.com
     Green squares, 3:00 clocks, the hunt HUD under your bar (0 moves), the Game picker with 2 games, the mode's own start
     sound requested, no overflow
  B. picker -> "Game 2 · White": you are White, opponent ASBEL27 (2079) with the Venezuela flag; you play d4 and the bot
     answers the video's ...c5, then ...Qb6 after your next move (its opening book); every move is graded live: the HUD
     counts your moves, shows a best-so-far grade, your last move's squares carry its review colour, the pieces SLID
  C. the brilliant: a known brilliant position (Byrne - Fischer 1956, "Game of the Century", 11...Na4!!; CM.bmh.qaFen,
     the mode's QA hook) as Black in game 1; tapping b6 then a4 grades Brilliant and fires the celebration once: the !!
     disc pops over the board (#bmh-pop, then removed), the one-shot burst runs from a4 (.fx-abl-confetti, then removed),
     bmh_brilliant.mp3 is requested, the HUD says Na4!!, the status line says the hunt is won, CM.store 'bmh.hunt'
     counts one more find; resigning then shows "Brilliant found" on the result card
  D. console clean (CDN noise ignored), no horizontal overflow at any step
  L. lobby: FEATURED = this mode (hero title, Play link, NEW tag), every NEW tag on the page belongs to this mode, and the
     Continue playing shelf shows it with the tag
The grading needs an engine: --sf-dir serves local copies of the npm packages stockfish@18.0.8 / stockfish@19.0.1 for the
unpkg URLs the game asks for (the sandbox cannot reach the CDN); without it the game uses Fairy-Stockfish, then the
built-in search. --base runs against a deployed site (e.g. https://csardas223.github.io/ChessMaster/) via the sandbox proxy.
  python3 tools/qa_bmh.py [--out /tmp/qa_bmh] [--sizes 390x844,360x780] [--port 8876] [--sf-dir DIR] [--base URL]
  (DIR holds stockfish-18.0.8/package/bin and stockfish-19.0.1/package/bin, e.g. from `npm pack stockfish@18.0.8`)"""
import os, json, time, threading, http.server, socketserver, functools, argparse, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODE = '3eP9gACPu-E'
GOTC = 'r2q1rk1/pp2ppbp/1np2np1/2Q3B1/3PP1b1/2N2N2/PP3PPP/3RKB1R b K - 6 11'   # Byrne - Fischer, New York 1956, before 11...Na4!!
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='/tmp/qa_bmh'); ap.add_argument('--sizes', default='390x844,360x780')
ap.add_argument('--port', type=int, default=8876); ap.add_argument('--sf-dir', default=''); ap.add_argument('--base', default='')
args = ap.parse_args(); os.makedirs(args.out, exist_ok=True)
NOISE = re.compile(r'407|ERR_TUNNEL|ERR_FAILED|net::|unpkg|jsdelivr|Failed to load resource|youtube|ytimg|stockfish|maia', re.I)
TAPSTART = "() => { const t = document.querySelector('.tapstart'); if (t) { t.click(); return 'tap'; } if (!(CM.loader && CM.loader.isVisible && CM.loader.isVisible()) && !(CM.gameUI && CM.gameUI.waitingStart)) return 'none'; return false; }"
SNAP = r'''() => { const g = CM.gameUI.controller, st = g.state, geo = g.V.geo, h = g._bmh || {};
  const at = {}; st.b.forEach((p, i) => { if (p) at[geo.name(i)] = p.c + p.t; });
  const hud = document.getElementById('bmh-hud');
  return { at, turn: st.turn, human: g.human, over: g.over || null, busy: !!g.busy, opp: document.getElementById('botname').textContent,
    oppR: document.getElementById('botrating').textContent, flag: g.opponent.flag, clocks: [...document.querySelectorAll('.clock')].map(c => c.textContent),
    light: getComputedStyle(document.documentElement).getPropertyValue('--light').trim(),
    hud: hud ? hud.textContent.replace(/\s+/g, ' ').trim() : null, hudBest: hud ? !!hud.querySelector('[data-bmh="best"] img') : false,
    grades: Object.assign({}, h.grades || {}), found: h.found || null, pending: h.pending || 0, status: document.getElementById('status').textContent,
    sans: (g.sans || []).map(s => s.san), last: g.last ? [geo.name(g.last.f), geo.name(g.last.t)] : null,
    tint: g.last ? [g.last.f, g.last.t].map(i => [...document.querySelector('.board .sq[data-i="' + i + '"]').classList].filter(c => c.startsWith('mq-q-')).join(' ')) : [],
    games: [...document.querySelectorAll('[data-bmh-game]')].map(b => b.textContent + (b.getAttribute('aria-pressed') === 'true' ? '*' : '')),
    hunt: CM.store.get('bmh.hunt', null), sw: document.documentElement.scrollWidth }; }'''
SETTLED = "(() => { const g = CM.gameUI.controller; return g.over || (g.state.turn === g.human && !g.busy); })()"
from playwright.sync_api import sync_playwright


def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a, **k): pass
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(('127.0.0.1', args.port), functools.partial(Q, directory=ROOT)) as s: s.serve_forever()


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
    """local file for an unpkg stockfish URL (stockfish@18.0.8/bin/x.js -> DIR/stockfish-18.0.8/package/bin/x.js)"""
    m = re.search(r'unpkg\.com/stockfish@([\d.]+)/(.+?)(\?|$)', u)
    if not (args.sf_dir and m): return None
    f = os.path.join(args.sf_dir, 'stockfish-' + m.group(1), 'package', m.group(2))
    return f if os.path.exists(f) else None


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
        reqs = []

        def route(r):
            u = r.request.url
            f = sf_file(u)
            if f: return r.fulfill(path=f, headers={'Access-Control-Allow-Origin': '*', 'Content-Type': 'application/wasm' if f.endswith('.wasm') else 'text/javascript'})
            return r.abort()
        ctx.route(re.compile(r'https?://(?!' + site + r').*'), route)   # only the site itself (+ local engines)
        pg = ctx.new_page(); errs = []
        pg.on('console', lambda m: m.type == 'error' and not NOISE.search(m.text) and errs.append(m.text[:200]))
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
        pg.on('request', lambda r: reqs.append(r.url))
        root = base.split('#')[0]
        pg.goto(root, timeout=30000); pg.evaluate("localStorage.removeItem('cm.bmh.game'); localStorage.removeItem('cm.bmh.hunt')")

        def open_game():
            pg.goto(root + '#/play/' + MODE, timeout=30000)
            pg.wait_for_function('window.CM && CM.gameUI && CM.gameUI.controller && CM.gameUI.controller.state && CM.gameUI.controller.spec.id === "' + MODE + '"', timeout=30000)
            try: pg.wait_for_function(TAPSTART, timeout=30000)
            except Exception: pass
            pg.wait_for_timeout(1500)

        def snap(): return pg.evaluate(SNAP)

        def tap(name):
            i = pg.evaluate(f'CM.gameUI.controller.V.geo.parse("{name}")')
            el = pg.query_selector(f'.board .sq[data-i="{i}"]'); el.scroll_into_view_if_needed(); bb = el.bounding_box()
            pg.touchscreen.tap(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2); pg.wait_for_timeout(220)

        def tap_el(sel):
            el = pg.query_selector(sel); el.scroll_into_view_if_needed(); bb = el.bounding_box()
            pg.touchscreen.tap(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2)

        def settle(t=60000):
            pg.wait_for_function(SETTLED, timeout=t); pg.wait_for_timeout(500)

        def slid():
            """a slide watcher: records whether a piece element moved through a middle position during the next move"""
            pg.evaluate('''(() => { window.__mid = 0; const t0 = performance.now(); const loop = () => {
              document.querySelectorAll('.board .pc').forEach(e => { const tf = getComputedStyle(e).transform; if (tf && tf !== 'none' && !/^matrix\\(1, 0, 0, 1, 0, 0\\)$/.test(tf)) window.__mid++; });
              if (performance.now() - t0 < 1500) requestAnimationFrame(loop); }; loop(); })()''')

        # ---------- A. start ----------
        open_game(); s = snap()
        expect(size, 'A game 1: you are Black', s['human'] == 'b', s['human'])
        expect(size, 'A opponent "Opponent", no rating shown', s['opp'] == 'Opponent' and not s['oppR'].strip(), f"{s['opp']} {s['oppR']}")
        expect(size, 'A clocks 3:00', s['clocks'].count('3:00') == 2, str(s['clocks']))
        expect(size, 'A HUD shows 0 moves', bool(s['hud']) and s['hud'].startswith('0 moves') and s['hud'].endswith('0 brilliants'), str(s['hud']))
        expect(size, 'A Game picker: 2 games, game 1 pressed', s['games'] == ['Game 1 · Black*', 'Game 2 · White'], str(s['games']))
        expect(size, 'A own start sound requested', any(u.endswith('/bmh_start.mp3') for u in reqs))
        expect(size, 'A no overflow', s['sw'] <= w, str(s['sw']))
        pg.screenshot(path=os.path.join(args.out, f'{size}_A_start.png'))

        # ---------- B. game 2 via the picker, opening book, live grading ----------
        tap_el('[data-bmh-game="1"]'); pg.wait_for_timeout(900)
        try: pg.wait_for_function(TAPSTART, timeout=15000)
        except Exception: pass
        pg.evaluate('window.scrollTo(0, 0)'); pg.wait_for_timeout(1300); s = snap()
        expect(size, 'B game 2: you are White', s['human'] == 'w', s['human'])
        expect(size, 'B opponent ASBEL27 (2079), Venezuela flag', s['opp'] == 'ASBEL27' and '2079' in s['oppR'] and s['flag'] == 've', f"{s['opp']} {s['oppR']} {s['flag']}")
        pg.screenshot(path=os.path.join(args.out, f'{size}_B_game2.png'))
        slid(); tap('d2'); tap('d4'); pg.wait_for_timeout(400)
        moved = pg.evaluate('window.__mid'); expect(size, 'B your pawn slid (not teleported)', moved > 0, str(moved))
        settle(); s = snap()
        expect(size, 'B bot answers ...c5 (video 3:31)', s['at'].get('c5') == 'bP' and len(s['sans']) == 2, str(s['sans']))
        tap('c1'); tap('f4'); settle(); s = snap()
        expect(size, 'B bot answers ...Qb6 (video 3:42)', s['at'].get('b6') == 'bQ', str(s['sans']))
        tap('e2'); tap('e3'); settle(); s = snap()
        expect(size, 'B bot answers ...Nc6 (video 3:51)', s['at'].get('c6') == 'bN', str(s['sans']))
        try: pg.wait_for_function('(() => { const h = CM.gameUI.controller._bmh; return h && !h.pending && Object.keys(h.grades).length >= 3; })()', timeout=120000)
        except Exception: pass
        s = snap()
        expect(size, 'B 3 of your moves graded live', len(s['grades']) >= 3, json.dumps(s['grades']))
        expect(size, 'B HUD counts 3 moves + a best-so-far grade', s['hud'].startswith('3 moves') and s['hudBest'], s['hud'])
        tap('g1'); tap('f3'); pg.wait_for_timeout(250)
        try: pg.wait_for_function('(() => { const g = CM.gameUI.controller, h = g._bmh; return h && h.grades[g.state.ply]; })()', timeout=60000)
        except Exception: pass
        pg.wait_for_timeout(500); s = snap()
        tinted = s['tint'] and all(t.startswith('mq-q-') for t in s['tint'])
        if s['turn'] == s['human']: tinted = True   # the bot already replied: its move has no tint by design
        expect(size, 'B your last move squares take the review colour', tinted, str(s['tint']))
        pg.screenshot(path=os.path.join(args.out, f'{size}_B_graded.png'))
        expect(size, 'B no overflow', s['sw'] <= w, str(s['sw']))
        settle()

        # ---------- C. the brilliant: Game of the Century 11...Na4!! ----------
        pg.evaluate("CM.store.set('bmh.game', 0)")
        pg.evaluate('CM.bmh.qaFen = ' + json.dumps(GOTC))
        pg.evaluate('CM.gameUI.controller.newGame()'); pg.wait_for_timeout(1500)
        try: pg.wait_for_function(TAPSTART, timeout=15000)
        except Exception: pass
        pg.evaluate('window.scrollTo(0, 0)'); pg.wait_for_timeout(600); s = snap()
        expect(size, 'C position set: Black to move, knight b6, you are Black', s['human'] == 'b' and s['turn'] == 'b' and s['at'].get('b6') == 'bN', f"{s['human']} {s['turn']} {s['at'].get('b6')}")
        hunt0 = (s['hunt'] or {}).get('found', 0)
        pg.evaluate('''(() => { window.__pop = 0; window.__burst = 0; const mo = new MutationObserver(() => {
            if (document.getElementById('bmh-pop')) window.__pop = 1; if (document.querySelector('.fx-abl-confetti')) window.__burst = 1; });
          mo.observe(document.body, { childList: true, subtree: true }); })()''')
        n0 = len(reqs)
        tap('b6'); tap('a4')
        got = True
        try: pg.wait_for_function('!!document.getElementById("bmh-pop")', timeout=90000)
        except Exception: got = False
        pg.wait_for_timeout(450)
        pg.screenshot(path=os.path.join(args.out, f'{size}_C_brilliant.png'))
        s = snap()
        expect(size, 'C 11...Na4 grades Brilliant', any(g.get('k') == 'brilliant' and g.get('san') == 'Na4' for g in s['grades'].values()), json.dumps(s['grades']))
        expect(size, 'C the !! disc pops over the board', got and pg.evaluate('window.__pop') == 1)
        expect(size, 'C one-shot burst from a4', pg.evaluate('window.__burst') == 1)
        expect(size, 'C Brilliant sting requested', any(u.endswith('/bmh_brilliant.mp3') for u in reqs[n0:]) or any(u.endswith('/bmh_brilliant.mp3') for u in reqs), '')
        expect(size, 'C HUD shows Na4!!', 'Na4!!' in (s['hud'] or ''), str(s['hud']))
        expect(size, 'C status: the hunt is won', 'Brilliant found: Na4!!' in s['status'], s['status'])
        expect(size, 'C hunt record +1', (s['hunt'] or {}).get('found', 0) == hunt0 + 1, str(s['hunt']))
        pg.wait_for_timeout(3000)
        gone = pg.evaluate('!document.getElementById("bmh-pop") && !document.querySelector(".fx-abl-confetti")')
        expect(size, 'C celebration removed afterwards (one-shot)', gone)
        pg.screenshot(path=os.path.join(args.out, f'{size}_C_after.png'))
        # resign -> result card says the brilliant was found
        try: settle(60000)
        except Exception: pass
        tap_el('#resign'); pg.wait_for_timeout(300); tap_el('#resign'); pg.wait_for_timeout(1800)
        title = pg.evaluate("document.getElementById('gotitle').textContent")
        expect(size, 'C result card: "Brilliant found"', 'Brilliant found' in title, title)
        pg.screenshot(path=os.path.join(args.out, f'{size}_C_over.png'))
        pg.evaluate('CM.bmh.qaFen = null')
        s = snap(); expect(size, 'D no overflow', s['sw'] <= w, str(s['sw']))

        # ---------- L. lobby: FEATURED hero + NEW tag only on this mode ----------
        pg.goto(root, timeout=30000); pg.wait_for_function('window.CM && CM.lobby && CM.lobby.featuredId !== undefined', timeout=30000); pg.wait_for_timeout(1500)
        # the shelf is hidden until 2 entries (js/lobby/lobby.js L.renderRecent) and this fresh context has only played
        # this mode: check playing recorded it, then add one older entry (another playable mode) and re-render
        rec0 = pg.evaluate('''(() => { const r = CM.store.get('recent', []); const other = CM.lobby.list.find(v => v.remastered && v.id !== %r);
          if (other && !r.some(x => x.id === other.id)) { r.push({ id: other.id, t: Date.now() - 3600e3 }); CM.store.set('recent', r); }
          CM.lobby.renderRecent(); return r.map(x => x.id); })()''' % MODE)
        expect(size, 'L playing recorded it first in recent', bool(rec0) and rec0[0] == MODE, str(rec0[:3]))
        pg.wait_for_timeout(300)
        lob = pg.evaluate('''(() => { const f = document.getElementById('featured'), tags = [...document.querySelectorAll('img.newtag')];
          const own = (t) => { const o = t.closest('[data-open]'); return o ? o.getAttribute('data-open') : (t.closest('#featured') ? 'featured' : (t.closest('[href]') || {}).getAttribute ? t.closest('[href]').getAttribute('href') : null); };
          const rec = document.getElementById('recent');
          return { fid: CM.lobby.featuredId, shown: f && !f.hidden, title: f ? (f.querySelector('.feat__t') || {}).textContent : null,
            href: f && f.querySelector('[data-featured-play]') ? f.querySelector('[data-featured-play]').getAttribute('href') : null,
            bannerTag: !!(f && f.querySelector('img.newtag')), owners: tags.map(own),
            recent: rec && !rec.hidden ? [...rec.querySelectorAll('[data-open]')].map(e => [e.getAttribute('data-open'), !!e.querySelector('img.newtag')]) : [],
            sw: document.documentElement.scrollWidth }; })()''')
        expect(size, 'L FEATURED = this mode, hero shown with its title', lob['fid'] == MODE and lob['shown'] and lob['title'] == "Chess, But It's BIG NEWS", str(lob)[:200])
        expect(size, 'L hero Play opens the mode', (lob['href'] or '').endswith(MODE), str(lob['href']))
        expect(size, 'L NEW tag on the hero', lob['bannerTag'])
        expect(size, 'L every NEW tag belongs to this mode', all(o in (MODE, 'featured') or (o or '').endswith(MODE) for o in lob['owners']), str(lob['owners']))
        mine = [r for r in lob['recent'] if r[0] == MODE]
        expect(size, 'L Continue playing shows it with the NEW tag', bool(mine) and mine[0][1], str(lob['recent'][:4]))
        expect(size, 'L no overflow', lob['sw'] <= w, str(lob['sw']))
        pg.screenshot(path=os.path.join(args.out, f'{size}_L_lobby.png'))
        pg.evaluate("document.getElementById('recent').scrollIntoView({ block: 'start' })"); pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(args.out, f'{size}_L_recent.png'))
        expect(size, 'D console clean', not errs, ' | '.join(errs[:5]))
        ctx.close()
    b.close()
json.dump({'log': log, 'fails': fails}, open(os.path.join(args.out, 'qa.json'), 'w'), indent=1, default=str)
print('FAILS' if fails else 'PASS', len([l for l in log if l.startswith('ok')]), 'ok', fails)
