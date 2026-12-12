/* Chess, But I Try to Get a Blorne Move (video Wxicoona1IY, 4:04, 2026-12-10), by iwantcheckmate.
   Sources: research/modes/Wxicoona1IY.json (every fact with its transcript time or frame, observed vs inferred),
   research/ref/Wxicoona1IY/ (transcript, 1080p60 frames, storyboard, thumbnails).
   What the video does: one normal 3 | 0 Chess.com game as White against AlexSleptsov04 (1972, Swiss flag), hunting a move
   classification that does not exist on Chess.com: "Blorne", a magenta badge (0:01-0:06 title card). A Blorne sits between
   a Brilliant and a Blunder (0:18-0:41): an attacking sacrifice that looks sound but is not 100 % sound, and is not just
   lost material. No grades are shown during play; the opponent resigns (3:20: red "Resign" / green "Winner" pills, white
   confetti) and the post-game card shows "1 Blorne, 10 Best, 1 Brilliant" (3:22-3:32). "Let's have a look at which one it
   was" - cut to black, panting, a night parking lot, a phone ringing: Lewy is calling (3:32-3:50).
   The mode: that game. Every move you play is graded in the background with the site's Chess.com-style review
   (CM.mirrorReview, js/modes/g2_fish.js, used unchanged); the Blorne test is ours (INFERRED, below). The grades stay
   hidden until the game ends, then the result card shows the video's three chips. With a Blorne, Lewy calls.
   INFERRED (research file "inferred"): the Blorne test = a piece sacrifice by the review's own Brilliant test
   (isSacrifice) that is NOT sound enough for Brilliant: expected-points loss > 0.02 and <= 0.20 (Good .. Mistake, never a
   Blunder, never Book); the bot is the site's Stockfish at 1972 with the video's opening as its book; it resigns after two
   White moves in a row at +5 material or more from move 15; the call screen and its buttons; no rating / trophies on the card.
   Art: assets/modes/Wxicoona1IY/ (source.notes, LICENSES.md rows). Sounds: tools/sfx/modes_bln.py set 'bln'. */
(function () {
  var DIR = 'assets/modes/Wxicoona1IY/', ID = 'Wxicoona1IY', SHORT = 'Rx3xiYu9mTI', HUNT = 'bln.hunt';
  /* the review's grades worth a chip on the card, left to right as at 3:28 */
  var CHIPS = [
    { k: 'blorne', label: 'Blorne', color: '#c302f8', icon: DIR + 'blorne.png' },
    { k: 'best', label: 'Best', color: '#81b64c', icon: 'assets/ui/move-quality/best.svg' },
    { k: 'brilliant', label: 'Brilliant', color: '#26c2a3', icon: 'assets/ui/move-quality/brilliant.svg' }
  ];
  /* square tints and pills of the result (frame 3:20 + 6: red (228,90,84) over a light square, Chess.com green) */
  var RED = 'rgba(226,68,67,.86)', GREEN = 'rgba(129,182,76,.86)', TINT_MS = 1600;
  var hasDoc = typeof document !== 'undefined';
  var cardShown = false;   /* the title card plays once per page visit */
  function store() { return CM.store || { get: function (k, d) { return d; }, set: function () {} }; }
  var reviewReady = null;
  function review() {
    if (CM.mirrorReview) return Promise.resolve(CM.mirrorReview);
    if (!reviewReady) reviewReady = CM.util.loadScript('js/modes/g2_fish.js').then(function () { return CM.mirrorReview; });
    return reviewReady;
  }
  function H(ctx) { var G = ctx.game; return G._bln || (G._bln = { grades: {}, pending: 0, lead: [], result: null, endT: 0, chips: false, called: false }); }
  function redraw(ctx) { var G = ctx.game; if (G && CM.gameUI && CM.gameUI.controller === G && !G.busy) G.render(); else if (G) G._dirty = true; }
  function esc(s) { return CM.util && CM.util.esc ? CM.util.esc(s) : String(s); }

  /* ---------- the Blorne test (INFERRED, see the header) ---------- */
  function isBlorne(R, V, st, m, r) {
    if (!r || r.k === 'book' || r.k === 'blunder') return false;
    if (!(r.loss > 0.02 && r.loss <= 0.20)) return false;   /* not sound enough for Brilliant, not a Blunder */
    try { return !!R.isSacrifice(V, st, m); } catch (e) { return false; }
  }
  function counts(h) {
    var c = { blorne: 0, best: 0, brilliant: 0 };
    Object.keys(h.grades).forEach(function (p) { var k = h.grades[p].k; if (c[k] != null) c[k]++; });
    return c;
  }
  function firstBlorne(h) {
    var b = null; Object.keys(h.grades).forEach(function (p) { var g = h.grades[p]; if (g.k === 'blorne' && (!b || +p < b.ply)) b = { ply: +p, san: g.san, n: g.n, sq: g.sq }; });
    return b;
  }

  /* grade your move m (played from st) in the background; nothing is shown until the game ends (as the video) */
  function grade(ctx, st, m, prevMove, plyAfter, sanIdx) {
    var G = ctx.game, gid = G.gid, h = H(ctx), V = ctx.V;
    var startSt = G.history.length ? G.history[0].state : ctx.state;
    h.pending++;
    var R0 = null;
    return review().then(function (R) {
      R0 = R; if (!R) return null;
      return R.review(V, st, m, startSt, prevMove, null);
    }).then(function (r) {
      if (gid !== G.gid) return;
      h.pending = Math.max(0, h.pending - 1);
      if (r) {
        var san = (G.sans[sanIdx] && G.sans[sanIdx].san) || (V.geo.name(m.f) + V.geo.name(m.t));
        var k = isBlorne(R0, V, st, m, r) ? 'blorne' : r.k;
        h.grades[plyAfter] = { k: k, raw: r.k, loss: r.loss, san: san, n: Math.floor((st.ply || 0) / 2) + 1, sq: m.t };
      }
      if (G.over) fillChips(ctx);
    }).catch(function (e) { if (gid === G.gid) { h.pending = Math.max(0, h.pending - 1); if (G.over) fillChips(ctx); } console.warn('Blorne review', e); });
  }

  /* ---------- the opponent resigns (INFERRED stand-in for a 1972 human) ---------- */
  function lead(V, st, me) {
    var d = 0; st.b.forEach(function (p) { if (!p) return; var df = V.def(p.t) || {}; if (df.royal) return; d += (p.c === me ? 1 : -1) * (df.value || 0); });
    return d;
  }
  function shouldResign(ctx) {
    var h = H(ctx), st = ctx.state; h.lead.push(lead(ctx.V, st, ctx.human));
    var n = h.lead.length;
    return st.ply >= 29 && n >= 2 && h.lead[n - 1] >= 500 && h.lead[n - 2] >= 500;
  }

  /* ---------- css ---------- */
  function css() {
    if (!hasDoc || document.getElementById('bln-css')) return;
    var s = document.createElement('style'); s.id = 'bln-css';
    s.textContent =
      /* the title card (frame 0:05): the screen blurs and darkens, the disc grows in, the word arrives letter by letter */
      '.bln-card{position:fixed;inset:0;z-index:250;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:clamp(10px,3vh,28px);' +
        'background:rgba(16,15,14,.42);-webkit-backdrop-filter:blur(14px) brightness(.62);backdrop-filter:blur(14px) brightness(.62);animation:bln-in 150ms linear both;cursor:pointer}' +
      '.bln-card__disc{width:min(52vw,46vh,300px);aspect-ratio:1;animation:bln-disc 900ms cubic-bezier(.2,.9,.3,1.15) both}' +
      '.bln-card__disc img{width:100%;height:100%;display:block;animation:bln-wob 3.2s ease-in-out 900ms infinite alternate}' +
      '.bln-card__word{display:flex;gap:.5em;color:#c302f8;font:400 clamp(38px,11.5vw,76px)/1 var(--font);letter-spacing:0}' +
      '.bln-card__word span{opacity:0;animation:bln-letter 220ms linear both}' +
      '@keyframes bln-in{from{opacity:0}to{opacity:1}}' +
      '@keyframes bln-disc{0%{transform:translateY(6%) scale(.35);opacity:.18}70%{transform:translateY(0) scale(1.04);opacity:1}100%{transform:scale(1);opacity:1}}' +
      '@keyframes bln-wob{from{transform:perspective(600px) rotateY(-9deg) rotateX(3deg)}to{transform:perspective(600px) rotateY(9deg) rotateX(-2deg)}}' +
      '@keyframes bln-letter{from{opacity:0}to{opacity:1}}' +
      '.reduce-motion .bln-card__disc,.reduce-motion .bln-card__disc img{animation:none}' +
      '@media (prefers-reduced-motion: reduce){.bln-card__disc,.bln-card__disc img{animation:none}}' +
      /* result marks on the board (frame 3:20 + 6 / 3:28): corner disc + pill on each king */
      '.bln-mark{position:absolute;pointer-events:none}' +
      '.bln-mark__disc{position:absolute;width:44%;aspect-ratio:1;right:-18%;top:-18%;filter:drop-shadow(0 1px 1px rgba(0,0,0,.3))}' +
      '.bln-mark.is-r .bln-mark__disc{right:2%}.bln-mark.is-t .bln-mark__disc{top:2%}' +
      '.bln-mark__disc.is-big{animation:bln-disc-in 1600ms cubic-bezier(.5,0,.3,1) both}' +
      '@keyframes bln-disc-in{0%{transform:translate(-62%,62%) scale(1.75);opacity:0}6%{opacity:1}72%{transform:translate(-62%,62%) scale(1.75)}100%{transform:none}}' +
      '.reduce-motion .bln-mark__disc.is-big{animation:none}@media (prefers-reduced-motion: reduce){.bln-mark__disc.is-big{animation:none}}' +
      '.bln-mark__pill{position:absolute;left:84%;top:-2%;transform:translate(-50%,-50%);padding:.28em .62em;border-radius:999px;background:#fff;' +
        'font:800 clamp(10px,3.2cqw,17px)/1.15 var(--font);white-space:nowrap;box-shadow:0 2px 4px rgba(0,0,0,.25);animation:bln-pill 1600ms linear both}' +
      '.bln-mark.is-t .bln-mark__pill{top:auto;bottom:-4%;transform:translate(-50%,50%)}.bln-mark.is-r .bln-mark__pill{left:30%}' +
      '@keyframes bln-pill{0%{opacity:0}6%{opacity:1}82%{opacity:1}100%{opacity:0}}' +
      '.bln-mark__pill.is-lose{color:#e42d32}.bln-mark__pill.is-win{color:#5d9a2f}.bln-mark__pill.is-draw{color:#666}' +
      '.bln-tint{position:absolute;inset:0;pointer-events:none;animation:bln-tint 1600ms linear both}' +
      '@keyframes bln-tint{0%,80%{opacity:1}100%{opacity:0}}' +
      /* the review chips on the result card (frame 3:28) */
      '.bln-chips{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin:10px 0 4px}' +
      '.bln-chip{display:flex;flex-direction:column;align-items:center;gap:3px;padding:8px 4px 7px;border-radius:var(--r-sm);background:#3c3a37;box-shadow:0 2px 0 rgba(0,0,0,.3)}' +
      '.bln-chip__top{display:flex;align-items:center;gap:6px;font:800 17px/1 var(--font)}' +
      '.bln-chip__top img{width:22px;height:22px}' +
      '.bln-chip__l{font:800 12px/1.1 var(--font)}' +
      '.bln-chip.is-wait .bln-chip__top b{opacity:.35}' +
      '.bln-chip.is-pop{animation:bln-chippop 520ms cubic-bezier(.3,1.5,.5,1) both}' +
      '@keyframes bln-chippop{0%{transform:scale(.86)}60%{transform:scale(1.06)}100%{transform:scale(1)}}' +
      '.bln-which{margin:2px 0 0;color:#c9c6c2;font:600 13px/1.3 var(--font);text-align:center}' +
      '.bln-which b{color:#d77bf7}' +
      /* the ending (3:32-3:50): black, breathing, then Lewy calls */
      '.bln-end{position:fixed;inset:0;z-index:300;background:#000;opacity:0;transition:opacity 900ms ease-in;display:flex;align-items:center;justify-content:center}' +
      '.bln-end.is-on{opacity:1}' +
      '.bln-end__bg{position:absolute;inset:0;background:#000 center/cover no-repeat;opacity:0;transition:opacity 700ms ease-out;filter:brightness(.55) saturate(.9)}' +
      '.bln-end.is-call .bln-end__bg{opacity:1}' +
      '.bln-call{position:relative;display:flex;flex-direction:column;width:min(70vw,38vh,280px);aspect-ratio:9/17;padding:22px 16px 18px;border-radius:var(--r-lg);background:#b8281f;' +
        'box-shadow:0 18px 50px rgba(0,0,0,.6);color:#fff;text-align:center;opacity:0;transform:translateY(24px) scale(.96);transition:opacity 420ms ease-out,transform 520ms cubic-bezier(.2,.9,.3,1.1)}' +
      '.bln-end.is-call .bln-call{opacity:1;transform:none}' +
      '.bln-call.is-buzz{animation:bln-buzz 620ms linear 2}' +
      '@keyframes bln-buzz{0%,100%{translate:0 0}10%{translate:-2px 0}20%{translate:2px 0}30%{translate:-2px 1px}40%{translate:2px 0}50%{translate:-1px 0}60%{translate:2px -1px}70%{translate:-2px 0}80%{translate:1px 0}90%{translate:-1px 0}}' +
      '.bln-call__n{margin:0 0 10px;font:800 26px/1.1 var(--font)}' +
      '.bln-call__p{display:block;flex:1;min-height:0;width:100%;margin:0 auto 14px;object-fit:contain;object-position:50% 100%}' +
      '.bln-call__b{display:grid;grid-template-columns:1fr 1fr;gap:10px}' +
      '.bln-call .btn{width:100%}' +
      '.bln-call .bln-decline{--bd:#5c1013;background:#d8343a !important}' +
      '.reduce-motion .bln-call.is-buzz{animation:none}@media (prefers-reduced-motion: reduce){.bln-call.is-buzz{animation:none}}';
    document.head.appendChild(s);
  }

  /* ---------- the title card (0:01.5-0:06) ---------- */
  function titleCard(ctx) {
    if (!hasDoc || cardShown) return;
        var t0 = performance.now();
    var wait = function () {
      var intro = document.getElementById('intro');
      var blocked = document.querySelector('.tapstart') || (intro && intro.classList.contains('is-open')) || (CM.loader && CM.loader.isVisible && CM.loader.isVisible()) || (CM.gameUI && CM.gameUI.waitingStart);
      if (blocked || performance.now() - t0 < 250) { if (performance.now() - t0 < 60000) setTimeout(wait, 120); return; }
      if (cardShown || !CM.gameUI || CM.gameUI.controller !== ctx.game) return;
      cardShown = true;
      var el = document.createElement('div'); el.id = 'bln-card'; el.className = 'bln-card'; el.setAttribute('role', 'img'); el.setAttribute('aria-label', 'Blorne');
      el.innerHTML = '<div class="bln-card__disc"><img src="' + DIR + 'blorne-card.png" alt="" draggable="false"></div><div class="bln-card__word" aria-hidden="true">' +
        'Blorne'.split('').map(function (c, i) { return '<span style="animation-delay:' + (1550 + i * 90) + 'ms">' + c + '</span>'; }).join('') + '</div>';
      document.body.appendChild(el);
      var gone = function () { if (el.parentNode) el.remove(); };
      el.addEventListener('click', gone);
      setTimeout(gone, 4300);   /* the video's card holds 4.4 s, then a hard cut */
    };
    wait();
  }

  /* ---------- result marks on the board (3:20) ---------- */
  function kingSq(ctx, c) { var b = ctx.state.b; for (var i = 0; i < b.length; i++) { var p = b[i]; if (p && p.c === c && (ctx.V.def(p.t) || {}).royal) return i; } return -1; }
  function resultOf(ctx, over) {
    var why = String(over.why || '').toLowerCase(), w = over.w, me = ctx.human, bot = ctx.bot;
    if (w === 'd' || !w) return { draw: true, a: kingSq(ctx, me), b: kingSq(ctx, bot), t: performance.now() };
    var lose = w === me ? bot : me, kind = /resign/.test(why) ? 'Resign' : /time/.test(why) ? 'Timeout' : /mate/.test(why) ? 'Checkmate' : 'Resign';
    return { win: kingSq(ctx, w), lose: kingSq(ctx, lose), kind: kind, t: performance.now() };
  }
  function markHTML(ctx, o, sq, disc, pill, cls, big) {
    if (sq == null || sq < 0) return '';
    var g = ctx.geo, flip = o.flip, dr = flip ? g.ranks - 1 - g.row(sq) : g.row(sq), dc = flip ? g.files - 1 - g.col(sq) : g.col(sq);
    var edge = (dc === g.files - 1 ? ' is-r' : '') + (dr === 0 ? ' is-t' : '');
    return '<div class="bln-mark' + edge + '" data-bln-mark="' + esc(g.name(sq)) + '" style="left:' + (dc / g.files * 100) + '%;top:' + (dr / g.ranks * 100) + '%;width:' + (100 / g.files) + '%;height:' + (100 / g.ranks) + '%">' +
      (disc ? '<img class="bln-mark__disc' + (big ? ' is-big' : '') + '" src="' + disc + '" alt="" draggable="false">' : '') +
      (pill ? '<span class="bln-mark__pill ' + cls + '">' + esc(pill) + '</span>' : '') + '</div>';
  }

  /* ---------- the review chips on the result card (3:22-3:32) ---------- */
  function chipsHTML(h, ready) {
    var c = counts(h);
    return CHIPS.map(function (x) {
      return '<div class="bln-chip' + (ready ? '' : ' is-wait') + '" data-bln-chip="' + x.k + '" style="color:' + x.color + '">' +
        '<span class="bln-chip__top"><img src="' + x.icon + '" alt=""><b>' + (ready ? c[x.k] : '0') + '</b></span><span class="bln-chip__l">' + x.label + '</span></div>';
    }).join('');
  }
  function placeChips(ctx) {
    if (!hasDoc) return null;
    var card = document.querySelector('#gover .modal__card'), head = card && card.querySelector('.modal__head'); if (!card || !head) return null;
    var box = document.getElementById('bln-review');
    if (!box) { box = document.createElement('div'); box.id = 'bln-review'; head.parentNode.insertBefore(box, head.nextSibling); }
    /* the card's key art band is this mode's thumbnail, whose own chips would sit over the real ones: Chess.com's card
       at 3:28 has none, so it is hidden while this card is up (showOver sets it again for the next result) */
    var key = card.querySelector('.modal__key'); if (key) { key.hidden = true; card.classList.remove('has-key'); }
    return box;
  }
  function fillChips(ctx) {
    var G = ctx.game, h = H(ctx); if (!G.over || !h.chips) return;
    var box = placeChips(ctx); if (!box) return;
    var ready = !h.pending, b = ready ? firstBlorne(h) : null;
    box.innerHTML = '<div class="bln-chips" aria-label="Move review">' + chipsHTML(h, ready) + '</div>' +
      (ready ? '<p class="bln-which" data-bln-which>' + (b ? 'Blorne: <b>' + b.n + '. ' + esc(b.san) + '</b>' : 'No Blorne this game.') + '</p>' : '');
    if (!ready || h.revealed) return;
    h.revealed = true;
    var all = store().get(HUNT, null) || { found: 0, games: 0 }; all.games = (all.games || 0) + 1;
    if (b) {
      all.found = (all.found || 0) + 1; all.last = { san: b.san, at: new Date().toISOString().slice(0, 10) };
      var chip = box.querySelector('[data-bln-chip="blorne"]'); if (chip) chip.classList.add('is-pop');
      ctx.sound('bln_reveal');
      var gid = G.gid; setTimeout(function () { if (gid === G.gid && G.over) ending(ctx); }, 2600);
    }
    store().set(HUNT, all);
    redraw(ctx);
  }

  /* ---------- the ending (3:32-3:50, only with a Blorne) ---------- */
  function ending(ctx) {
    var G = ctx.game, h = H(ctx); if (!hasDoc || h.called || document.getElementById('bln-end')) return;
    if (!CM.gameUI || CM.gameUI.controller !== G) return;
    h.called = true;
    var el = document.createElement('div'); el.id = 'bln-end'; el.className = 'bln-end'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-label', 'Incoming call');
    el.innerHTML = '<div class="bln-end__bg" style="background-image:url(' + DIR + 'call-bg.jpg)"></div>' +
      '<div class="bln-call"><p class="bln-call__n">Lewy</p><img class="bln-call__p" src="' + DIR + 'lewy.png" alt="" draggable="false">' +
      '<div class="bln-call__b"><button type="button" class="btn bln-decline" data-bln-call="decline">Decline</button><button type="button" class="btn btn--primary" data-bln-call="accept">Accept</button></div></div>';
    document.body.appendChild(el);
    var gid = G.gid, alive = function () { return gid === G.gid && el.parentNode; };
    requestAnimationFrame(function () { el.classList.add('is-on'); });
    setTimeout(function () { if (alive()) ctx.sound('bln_breath'); }, 900);
    setTimeout(function () {
      if (!alive()) return;
      el.classList.add('is-call');
      var call = el.querySelector('.bln-call');
      setTimeout(function () { if (!alive()) return; call.classList.add('is-buzz'); ctx.sound('bln_buzz'); }, 500);
      var b = el.querySelector('[data-bln-call="accept"]'); if (b) setTimeout(function () { b.focus({ preventScroll: true }); }, 60);
    }, 900 + 2600);
    el.addEventListener('click', function (e) {
      var t = e.target.closest('[data-bln-call]'); if (!t) return;
      el.remove();
      if (t.dataset.blnCall === 'accept') location.hash = '#/play/' + SHORT;
    });
  }
  function clearDom() {
    if (!hasDoc) return;
    ['bln-card', 'bln-end', 'bln-review'].forEach(function (id) { var e = document.getElementById(id); if (e) e.remove(); });
  }

  /* QA only (tools/qa_blorne.py): CM.blorne.qaFen = '<FEN>' starts the next game from that position (qaPly: its ply count) */
  if (typeof CM !== 'undefined') CM.blorne = CM.blorne || { qaFen: null, qaPly: 0, isBlorne: isBlorne };

  CM.mode({
    id: ID,
    title: 'Chess, But I Try to Get a Blorne Move',
    name: 'Blorne Move Hunt',
    category: 'Challenges & Odds',
    description: 'One 3 | 0 game as White against a 1972, the way the video plays it, hunting a move grade Chess.com does not have: the Blorne. It sits between a Brilliant and a Blunder: an attacking sacrifice that looks sound but is not quite, and does not just lose the material. Your moves are graded in secret; the review comes when the game ends.',
    how_to_win: 'Play a Blorne move: a sacrifice that is not sound enough for Brilliant and not bad enough for a Blunder. The review card counts it after the game.',
    player_side: 'white',
    player: { name: 'You', rating: null, avatar: 'assets/modes/uUXev8TPVak/iwantcheckmate.png' },   /* his magenta crown avatar (frame 3:28) */
    opponent: { name: 'AlexSleptsov04', rating: 1972, elo: 1972, flag: 'ch', avatar: null, tagline: 'Plays ...d6, ...g6 and castles short, as in the video.' },   /* 0:09 + frame 3:28; his webcam photo is not used */
    board: { files: 8, ranks: 8 },
    theme: { light: '#edd6b0', dark: '#b88762', hl: 'rgba(255,255,51,.45)', pieces: 'neo' },   /* Chess.com Brown + Neo; last move yellow (frames 0:30, 1:59, 3:28) */
    setup: { fen: 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR' },
    rules: {},
    bot: { engine: 'stockfish', elo: 1972, time_ms: 600, book: ['d7d6', 'g7g6', 'f8g7', 'g8f6', 'e8g8', 'c8g4', 'e7e5', 'b8c6'] },   /* the video's opening for Black, 0:09-0:50 */
    sounds: { 'game-start': DIR + 'bln_start.mp3', 'move-self': DIR + 'bln_move.mp3', 'move-opponent': DIR + 'bln_move_opp.mp3', 'capture': DIR + 'bln_capture.mp3',
      'move-check': DIR + 'bln_check.mp3', 'castle': DIR + 'bln_castle.mp3', 'promote': DIR + 'bln_promote.mp3', 'victory': DIR + 'bln_victory.mp3',
      'defeat': DIR + 'bln_defeat.mp3', 'draw': DIR + 'bln_draw.mp3', 'bln_reveal': DIR + 'bln_reveal.mp3', 'bln_breath': DIR + 'bln_breath.mp3', 'bln_buzz': DIR + 'bln_buzz.mp3' },
    clock: { w: 180, b: 180, inc: 0 },   /* 0:00: 3:00 on both clocks */
    messages: {},
    hooks: {
      init: function () { if (!hasDoc) return; css(); review(); if (CM.stockfish && CM.stockfish.warm) CM.stockfish.warm('18'); },
      setup: function (ctx) {
        var G = ctx.game; G._bln = null; clearDom();
        var fen = CM.blorne && CM.blorne.qaFen;
        if (fen) {
          var parts = String(fen).split(' ');
          G.state = CM.spec.initialState(ctx.V, Object.assign({}, ctx.spec, { setup: { fen: parts[0], turn: parts[1] || 'w' } }));
          if (CM.blorne.qaPly) G.state.ply = CM.blorne.qaPly;
        }
      },
      onStart: function (ctx) { css(); titleCard(ctx); },
      afterMove: function (ctx, m, info) {
        if (info.by !== 'player') return null;
        var G = ctx.game, hl = G.history.length, last = hl ? G.history[hl - 1] : null; if (!last) return null;
        grade(ctx, last.state, m, last.last, ctx.state.ply, last.sans);
        if (!ctx.over && shouldResign(ctx)) {
          return new Promise(function (res) { setTimeout(function () { ctx.endGame('player', 'resignation'); res(); }, 650); });
        }
        return null;
      },
      onUndo: function (ctx) {
        var h = H(ctx), ply = ctx.state.ply;
        Object.keys(h.grades).forEach(function (p) { if (+p > ply) delete h.grades[p]; });
        h.lead = h.lead.slice(0, Math.max(0, Math.floor(ply / 2))); h.result = null; h.chips = false; h.revealed = false; h.called = false; clearDom();
      },
      onGameOver: function (ctx, over) {
        var G = ctx.game, h = H(ctx), res = resultOf(ctx, over);
        h.result = res; redraw(ctx);
        var gid = G.gid;
        setTimeout(function () { if (gid === G.gid) redraw(ctx); }, TINT_MS + 40);   /* the tints are gone: drop them from the squares */
        if (res.win != null && res.win >= 0 && res.win === kingSq(ctx, ctx.human)) ctx.fx({ type: 'resultburst', at: res.lose >= 0 ? res.lose : res.win });
        /* the result card comes ~1.5 s after the result, as at 3:20 -> 3:22, with the review chips */
        var UI = CM.gameUI, w = over.w, r = w === 'd' ? 'draw' : w === ctx.human ? 'win' : 'loss', opp = G.opponent || {};
        setTimeout(function () {
          if (gid !== G.gid || !G.over) return;
          UI.showOver({ result: r, why: over.why, you: Object.assign({}, ctx.spec.player), opp: { name: opp.name, avatar: opp.avatar, flag: opp.flag }, delay: 0 });
          h.chips = true; fillChips(ctx);
        }, 1500);
        return true;
      },
      onExit: function () { clearDom(); },
      decorate: function (ctx, sq) {
        var h = ctx.game._bln, r = h && h.result; if (!r || performance.now() - r.t > TINT_MS) return null;
        var col = r.draw ? null : sq === r.lose ? RED : sq === r.win ? GREEN : null;
        return col ? { html: '<span class="sq-tint bln-tint" style="background:' + col + '"></span>', follow: false } : null;
      },
      boardOverlay: function (ctx, o) {
        var h = ctx.game._bln, r = h && h.result; if (!r) return null;
        var fresh = performance.now() - r.t <= TINT_MS, html;
        if (r.draw) html = markHTML(ctx, o, r.a, null, fresh ? 'Draw' : null, 'is-draw') + markHTML(ctx, o, r.b, null, fresh ? 'Draw' : null, 'is-draw');
        else {
          var disc = r.kind === 'Checkmate' ? DIR + 'checkmate.svg' : DIR + 'resign.svg';
          html = markHTML(ctx, o, r.lose, disc, fresh ? r.kind : null, 'is-lose', fresh) + markHTML(ctx, o, r.win, DIR + 'victory.svg', fresh ? 'Winner' : null, 'is-win');
        }
        return { key: ['bln', r.t, fresh ? 1 : 0, o.flip ? 1 : 0].join('|'), html: html };
      },
      status: function (ctx) {
        var h = ctx.game._bln;
        if (ctx.over && h && !h.pending && h.chips) { var b = firstBlorne(h); return b ? 'Blorne: ' + b.n + '. ' + b.san + '. The hunt is won.' : 'No Blorne this game. Sacrifice, but not quite soundly.'; }
        return 'Get one Blorne move. The review comes after the game.';
      }
    },
    source: { research: 'research/modes/Wxicoona1IY.json', confidence: 'medium',
      notes: 'Normal chess, 3 | 0, Chess.com Brown + Neo, the video\'s opponent card (name, 1972, Swiss flag) and opening; title card, result pills + confetti, review chips and the Lewy call as the 1080p60 frames show them. INFERRED: what makes a move Blorne (the video never says; ours: a sacrifice by the review\'s Brilliant test with an expected-points loss in (0.02, 0.20]); the bot is Stockfish at 1972, not a human; its resignation rule; the call screen\'s buttons; the live-action night clip is not reproduced.' }
  });
})();
