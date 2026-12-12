"""Phone QA for the Blorne Move Challenge (Rx3xiYu9mTI, 'Can YOU Get a Blorne Move?' Short), touch, real taps.
Opens #/play/Rx3xiYu9mTI and checks the Short's look and the creator's six puzzles (lewylessons.com):
  intro  the challenge card (Gotham Chess 2500 vs iwantcheckmate 2401), the modal, a real tap on Join Challenge
  every puzzle: the position is the page's, one wrong move gets the page's scolding line and slides back (taken piece
         returned), the answer gets Lewy's line, the Blorne badge where the page has one, the counter counts up,
         pieces slide (an animation runs, never a jump), the next board slides in
  P3 the loose tile goes under h1 and the king walks onto it; P4 the knights fuse into a knightrider and take a8;
  P5 h2-h8 promotes to a queen; P6 (the Short's position) the scripted line to Rxh8#, checkmate + victory badges,
  the closing lines, the QR code to lewylessons.com, the game-over card
  plus: no console errors, no sideways scroll, the mode's own sound files load (start, move, capture), and with
  --idle the Short's own 'You are walking when you should be running.' line on the unplayed position.
Long (real timings): run one part at a time.
  python3 tools/qa_blorne_short.py --part a|b [--sizes 390x844,360x780] [--idle] [--base https://csardas223.github.io/ChessMaster/]"""
import os, json, time, threading, http.server, socketserver, functools, argparse, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODE = 'Rx3xiYu9mTI'
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='/tmp/qa_blorne_short'); ap.add_argument('--part', default='a')
ap.add_argument('--sizes', default='390x844,360x780'); ap.add_argument('--port', type=int, default=8871); ap.add_argument('--base', default='')
ap.add_argument('--idle', action='store_true')
args = ap.parse_args(); os.makedirs(args.out, exist_ok=True)
NOISE = re.compile(r'407|ERR_TUNNEL|ERR_FAILED|net::|unpkg|jsdelivr|Failed to load resource|youtube|ytimg', re.I)
TAPSTART = "() => { const t = document.querySelector('.tapstart'); if (t) { t.click(); return 'tap'; } if (!(CM.loader && CM.loader.isVisible && CM.loader.isVisible()) && !(CM.gameUI && CM.gameUI.waitingStart)) return 'none'; return false; }"
QA = 'CM.gameUI.controller.mod._qa()'
from playwright.sync_api import sync_playwright


def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a, **k): pass
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(('127.0.0.1', args.port), functools.partial(Q, directory=ROOT)) as s: s.serve_forever()


if not args.base:
    threading.Thread(target=serve, daemon=True).start(); time.sleep(0.4)
base = (args.base.rstrip('/') + '/index.html') if args.base else f'http://127.0.0.1:{args.port}/index.html'
HOST = re.escape(args.base.split('/')[2]) if args.base else r'127\.0\.0\.1'
fails, log = [], []

# the answer(s) and one wrong move per puzzle (the wrong one is played first), from lewylessons.com game.js
PLAN = [
    {'wrong': ('a2', 'a3'), 'right': [('a2', 'a1')], 'badge': False},
    {'wrong': ('e2', 'd3'), 'right': [('c3', 'c4')], 'badge': True},
    {'wrong': ('h1', 'g2'), 'right': [('a1', 'h-1'), ('h1', 'h-1')], 'badge': True},
    {'wrong': ('d2', 'f3'), 'right': [('e4', 'd2'), ('d2', 'a8')], 'badge': False},
    {'wrong': ('d3', 'b5'), 'right': [('h2', 'h8')], 'badge': True},
    {'wrong': ('b5', 'd7'), 'right': [('e5', 'f7'), ('c2', 'g6'), ('h5', 'h6'), ('h6', 'g7'), ('h1', 'h7'), ('d1', 'h1'), ('h7', 'h8'), ('h1', 'h8')], 'badge': True},
]

with sync_playwright() as p:
    b = p.chromium.launch(args=['--disable-gpu', '--autoplay-policy=no-user-gesture-required'])
    for size in args.sizes.split(','):
        w, h = map(int, size.split('x'))
        ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2.6, has_touch=True, is_mobile=True)
        ctx.route(re.compile(r'https?://(?!' + HOST + r').*'), lambda r: r.abort())
        pg = ctx.new_page(); errs = []; heard = set()
        pg.on('console', lambda m: m.type == 'error' and not NOISE.search(m.text) and errs.append(m.text[:200]))
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
        pg.on('request', lambda r: '/assets/modes/' + MODE + '/blq_' in r.url and heard.add(r.url.split('/')[-1].split('?')[0]))
        pg.goto(base + '#/play/' + MODE, timeout=60000, wait_until='domcontentloaded')
        pg.wait_for_function('window.CM && CM.gameUI && CM.gameUI.controller && CM.gameUI.controller.mod && CM.gameUI.controller.mod._qa', timeout=40000)
        try: pg.wait_for_function(TAPSTART, timeout=30000)
        except Exception: pass

        def qa(): return pg.evaluate(QA)
        def ready(t=20000): pg.wait_for_function(QA + ".phase === 'ready' || " + QA + ".phase === 'done'", timeout=t)
        def center(sq):
            return pg.evaluate("(s) => { const bs = [...document.querySelectorAll('.blq-board')]; const B = bs[bs.length - 1]; const e = [...B.querySelectorAll('.blq-sq')].find(x => x.dataset.sq === s); if (!e) return null; const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2, r.width]; }", sq)
        def tap(sq):
            c = center(sq)
            if not c: fails.append(f'{size}: no square {sq}'); return
            pg.touchscreen.tap(c[0], c[1]); pg.wait_for_timeout(110)
        def move(f, t, label):
            tap(f); tap(t)
            moving = pg.evaluate("[...document.querySelectorAll('.blq-pc, .blq-tile')].some(e => e.getAnimations().length > 0)")
            if not moving and not pg.evaluate('CM.settings.reducedMotion()'): fails.append(f'{size} {label}: {f}-{t} did not slide (no animation running)')

        pg.wait_for_timeout(300)
        if args.part == 'a':
            # ---- intro: the Short's 0:00-0:07
            top = pg.evaluate("[document.getElementById('botname').textContent, document.getElementById('botrating').textContent, document.getElementById('youname').textContent, document.getElementById('yourating').textContent]")
            if top != ['Gotham Chess', '(2500)', 'iwantcheckmate', '(2401)']: fails.append(f'{size}: player bars {top}')
            try: pg.wait_for_selector('#blq-intro .blq-join', timeout=6000)
            except Exception: fails.append(f'{size}: challenge modal did not open')
            txt = pg.evaluate("(document.querySelector('#blq-intro') || {}).innerText || ''")
            for s in ('Blorne Move Challenge', 'Lewy challenges you to play a Blorne move.', 'Join Challenge'):
                if s not in txt: fails.append(f'{size}: modal text missing {s!r}')
            pg.screenshot(path=os.path.join(args.out, f'{size}_a_modal.png'))
            bb = pg.query_selector('#blq-intro .blq-join').bounding_box()
            pg.touchscreen.tap(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2)
            ready(); start, todo = 0, range(0, 3)
        else:
            pg.wait_for_timeout(1200)
            pg.evaluate('CM.gameUI.controller.mod._goto(3)'); ready(); start, todo = 3, range(3, 6)
        puz = pg.evaluate('CM.gameUI.controller.mod._puz')
        for i in todo:
            ready(); st = qa(); P = PLAN[i]
            if st['idx'] != i: fails.append(f'{size}: expected puzzle {i + 1}, at {st["idx"] + 1}')
            if st['pieces'] != puz[i]['pieces']: fails.append(f'{size} P{i + 1}: position differs from lewylessons.com')
            cnt = pg.evaluate("document.getElementById('blq-count').textContent")
            if cnt != f'{i}/6 puzzles solved': fails.append(f'{size} P{i + 1}: counter {cnt!r}')
            if i == 5 and args.idle:
                pg.wait_for_timeout(14800); s2 = qa()
                if s2['say'] != 'You are walking when you should be running.' or not s2['sayOn']: fails.append(f'{size} P6: the Short\'s idle line did not show ({s2["say"]!r})')
                pg.screenshot(path=os.path.join(args.out, f'{size}_p6_walking.png')); ready(); pg.wait_for_timeout(3500)
            pg.screenshot(path=os.path.join(args.out, f'{size}_p{i + 1}.png'))
            # walking: scolded, slides back
            f, t = P['wrong']; before = qa()['pieces']
            move(f, t, f'P{i + 1} wrong'); pg.wait_for_timeout(600)
            s1 = qa()
            want = re.sub('<[^>]+>', '', puz[i]['t'][0])
            if s1['say'] != want: fails.append(f'{size} P{i + 1}: wrong move said {s1["say"]!r}, want {want!r}')
            pg.screenshot(path=os.path.join(args.out, f'{size}_p{i + 1}_wrong.png'))
            ready()
            if qa()['pieces'] != before: fails.append(f'{size} P{i + 1}: the wrong move did not slide back / restore')
            # running: the answer
            for j, (f, t) in enumerate(P['right']):
                ready(); move(f, t, f'P{i + 1} answer {j + 1}'); pg.wait_for_timeout(450)
                s3 = qa()
                if i == 2 and j == 0 and s3['tileAt'] != 'h-1': fails.append(f'{size} P3: tile not under h1')
                if i == 3 and j == 0 and (s3['pieces'].get('d2') != 'wNR' or 'blorne' not in s3['badges']): fails.append(f'{size} P4: knights did not fuse into a knightrider with the Blorne badge')
                if i == 4 and s3['pieces'].get('h8') != 'wQ': fails.append(f'{size} P5: h-pawn did not promote on h8')
                last = j == len(P['right']) - 1
                if last and i < 5 and P['badge'] and 'blorne' not in s3['badges']: fails.append(f'{size} P{i + 1}: no Blorne badge on the answer')
                if i == 5 and j == 0 and 'blorne' not in s3['badges']: fails.append(f'{size} P6: no Blorne badge on Nxf7')
                if i == 5 and j < 7:
                    want = puz[5]['o'][j]['victory']
                    if s3['say'] != want: fails.append(f'{size} P6 step {j + 1}: said {s3["say"]!r}')
                if j == 0: pg.screenshot(path=os.path.join(args.out, f'{size}_p{i + 1}_answer.png'))
            if i < 5:
                pg.wait_for_function(QA + f'.idx === {i + 1} && ' + QA + ".phase === 'ready'", timeout=20000)
                log.append(f'{size} P{i + 1} solved')
        if args.part == 'b':
            s4 = qa()
            if s4['phase'] != 'done' or s4['badges'] != ['checkmate', 'victory'] or s4['solved'] != 6: fails.append(f'{size}: finale {s4}')
            pg.screenshot(path=os.path.join(args.out, f'{size}_mate.png'))
            try: pg.wait_for_function(QA + '.qr', timeout=40000)
            except Exception: fails.append(f'{size}: no QR code after the closing lines')
            href = pg.evaluate("(document.querySelector('.blq-qr') || {}).href || ''")
            if href != 'https://lewylessons.com/': fails.append(f'{size}: QR links to {href!r}')
            pg.wait_for_timeout(400); pg.screenshot(path=os.path.join(args.out, f'{size}_qr.png'))
            try: pg.wait_for_function('!!CM.gameUI.controller.over', timeout=8000)
            except Exception: fails.append(f'{size}: no game-over card')
            pg.wait_for_timeout(900); pg.screenshot(path=os.path.join(args.out, f'{size}_over.png'))
            log.append(f'{size} P4-P6 solved, mate, QR, over')
        sw = pg.evaluate('document.documentElement.scrollWidth')
        if sw > w: fails.append(f'{size}: page scrolls sideways ({sw} > {w})')
        need = {'blq_move.mp3', 'blq_capture.mp3'} | ({'blq_start.mp3'} if args.part == 'a' else set())
        if not need <= heard: fails.append(f'{size}: mode sounds not loaded: {sorted(need - heard)} (heard {sorted(heard)})')
        if errs: fails.append(f'{size}: console errors {errs[:3]}')
        ctx.close()
    b.close()

print('\n'.join(log))
print(json.dumps({'part': args.part, 'base': base, 'fails': fails}, indent=1))
print('PASS' if not fails else 'FAIL')
raise SystemExit(1 if fails else 0)
