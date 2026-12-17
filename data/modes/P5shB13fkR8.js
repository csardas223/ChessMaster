/* Chess.com Made a NEW Move Type... (video P5shB13fkR8, 13:08, 2026-12-16), by iwantcheckmate.
   Sources: research/modes/P5shB13fkR8.json (every fact with its transcript time or frame, observed vs inferred),
   research/ref/P5shB13fkR8/ (thumbnail + auto-thumbnails; 1080p player stills were read in the browser, notes in the JSON).
   What the video does: Chess.com has just added a move classification, "Tricky" (a violet disc with a white "!?"). He plays
   three 3 | 0 games trying to get one: game 1 as Black vs V-chess11 (2120, Egypt flag), a wild h5 / h4 / g5 / ...Ne4 attack
   that loses; game 2 as White (his London) vs h1tman44 (2101, Nigeria flag), a draw by insufficient material; a third game
   is not played out (its review shows 0 Tricky again). The Game Review panel lists Brilliant, Great, Tricky, Book, Best,
   Excellent, Good, Inaccuracy, ... with the counts of both players and an Accuracy row on top (4:49, 11:20). No grades are
   shown during play; the intro (0:04) is the big "!?" disc over the blurred board.
   The mode: those games. Every move you play is graded in the background with the site's Chess.com-style review
   (CM.mirrorReview, js/modes/g2_fish.js, used unchanged); the Tricky test is ours (INFERRED, below). Grades stay hidden until
   the game ends, then the result card shows the Game Review panel (your column) and says which move was Tricky.
   INFERRED (research file "inferred"): Chess.com says a Tricky move is a good move or an inaccuracy that puts the opponent
   in a hard spot, or a sacrifice / tactical threat most players at your rating would not play. We use: your move grades
   Best, Excellent, Good or Inaccuracy (expected-points loss <= 0.10) and is a piece sacrifice by the review's own Brilliant
   test that was not sound enough for Brilliant. Tactical threats are not tested. Accuracy uses Chess.com's published
   win-percentage formula on your moves only. The opponents are the site's Stockfish at their ratings (not humans).
   Art: assets/modes/P5shB13fkR8/ + assets/ui/move-quality/tricky.svg (source.notes, LICENSES.md rows). Sounds: tools/sfx/modes_trk.py set 'trk'. */
(function () {
  var DIR = 'assets/modes/P5shB13fkR8/', ID = 'P5shB13fkR8', KEY = 'trk.game', HUNT = 'trk.hunt';
  var GAMES = [
    /* 0:34 game 1: he is Black, White opens e4; 1:31 White has Nc3, Nf3, Be2; later castles and plays Bg4, Qe2 */
    { side: 'b', label: 'Game 1 · Black', opp: { name: 'V-chess11', rating: 2120, elo: 2120, avatar: null, flag: 'eg' },
      book: ['e2e4', 'g1f3', 'b1c3', 'f1e2'], tag: 'Game 1 in the video: you are Black, he opens 1.e4.' },
    /* 5:39 game 2: he is White (London), h1tman44 answers 1...d5 (5:47) and ...Nd7 (6:31) */
    { side: 'w', label: 'Game 2 · White', opp: { name: 'h1tman44', rating: 2101, elo: 2101, avatar: null, flag: 'ng' },
      book: ['d7d5', 'b8d7'], tag: 'Game 2 in the video: your London against ...d5.' }
  ];
  /* the Game Review panel (4:49, 11:20), top to bottom, with its colours */
  var ROWS = [
    { k: 'brilliant', label: 'Brilliant', color: '#26c2a3' }, { k: 'great', label: 'Great', color: '#7195c8' },
    { k: 'tricky', label: 'Tricky', color: '#7c6cf5', icon: 'assets/ui/move-quality/tricky.svg' }, { k: 'book', label: 'Book', color: '#b78a66' },
    { k: 'best', label: 'Best', color: '#7b9e4b' }, { k: 'excellent', label: 'Excellent', color: '#7b9e4b' }, { k: 'good', label: 'Good', color: '#95b776' },
    { k: 'inaccuracy', label: 'Inaccuracy', color: '#e0b22a' }, { k: 'mistake', label: 'Mistake', color: '#ffa726' },
    { k: 'miss', label: 'Miss', color: '#fa412d' }, { k: 'blunder', label: 'Blunder', color: '#fa412d' }
  ];
  var opp = function (c) { return c === 'w' ? 'b' : 'w'; };
  var RED = 'rgba(226,68,67,.86)', GREEN = 'rgba(129,182,76,.86)', TINT_MS = 1600;
  var hasDoc = typeof document !== 'undefined';
  var cardShown = false;   /* the intro disc plays once per page visit */
  function store() { return CM.store || { get: function (k, d) { return d; }, set: function () {} }; }
  function gameIndex() { return store().get(KEY, 0) === 1 ? 1 : 0; }
  var reviewReady = null;
  function review() {
    if (CM.mirrorReview) return Promise.resolve(CM.mirrorReview);
    if (!reviewReady) reviewReady = CM.util.loadScript('js/modes/g2_fish.js').then(function () { return CM.mirrorReview; });
    return reviewReady;
  }
  function H(ctx) { var G = ctx.game; return G._trk || (G._trk = { grades: {}, pending: 0, result: null, chips: false }); }
  function redraw(ctx) { var G = ctx.game; if (G && CM.gameUI && CM.gameUI.controller === G && !G.busy) G.render(); else if (G) G._dirty = true; }
  function esc(s) { return CM.util && CM.util.esc ? CM.util.esc(s) : String(s); }

  /* ---------- the Tricky test (INFERRED, see the header) ---------- */
  function isTricky(R, V, st, m, r) {
    if (!r || ['best', 'excellent', 'good', 'inaccuracy'].indexOf(r.k) < 0) return false;   /* not Brilliant / Great / Book / a mistake */
    if (!(r.loss <= 0.10)) return false;
    try { return !!R.isSacrifice(V, st, m); } catch (e) { return false; }
  }
  function counts(h) {
    var c = {}; ROWS.forEach(function (x) { c[x.k] = 0; });
    Object.keys(h.grades).forEach(function (p) { var k = h.grades[p].k; if (c[k] != null) c[k]++; });
    return c;
  }
  /* Chess.com's accuracy: per move 103.1668 * e^(-0.04354 * win% lost) - 3.1669, averaged over your moves */
  function accuracy(h) {
    var ps = Object.keys(h.grades); if (!ps.length) return null;
    var s = 0; ps.forEach(function (p) { var d = Math.max(0, h.grades[p].loss || 0) * 100; s += Math.max(0, Math.min(100, 103.1668 * Math.exp(-0.04354 * d) - 3.1669)); });
    return s / ps.length;
  }
  function firstTricky(h) {
    var b = null; Object.keys(h.grades).forEach(function (p) { var g = h.grades[p]; if (g.k === 'tricky' && (!b || +p < b.ply)) b = { ply: +p, san: g.san, n: g.n, sq: g.sq }; });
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
        var k = isTricky(R0, V, st, m, r) ? 'tricky' : r.k;
        h.grades[plyAfter] = { k: k, raw: r.k, loss: r.loss, san: san, n: Math.floor((st.ply || 0) / 2) + 1, sq: m.t };
      }
      if (G.over) fillChips(ctx);
    }).catch(function (e) { if (gid === G.gid) { h.pending = Math.max(0, h.pending - 1); if (G.over) fillChips(ctx); } console.warn('Tricky review', e); });
  }
  /* ---------- css ---------- */
  function css() {
    if (!hasDoc || document.getElementById('trk-css')) return;
    var s = document.createElement('style'); s.id = 'trk-css';
    s.textContent =
      /* the title card (frame 0:05): the screen blurs and darkens, the disc grows in, the word arrives letter by letter */
      '.trk-card{position:fixed;inset:0;z-index:250;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:clamp(10px,3vh,28px);' +
        'background:rgba(16,15,14,.42);-webkit-backdrop-filter:blur(14px) brightness(.62);backdrop-filter:blur(14px) brightness(.62);animation:trk-in 150ms linear both;cursor:pointer}' +
      '.trk-card__disc{width:min(52vw,46vh,300px);aspect-ratio:1;animation:trk-disc 900ms cubic-bezier(.2,.9,.3,1.15) both}' +
      '.trk-card__disc img{width:100%;height:100%;display:block;animation:trk-wob 3.2s ease-in-out 900ms infinite alternate}' +
      '@keyframes trk-in{from{opacity:0}to{opacity:1}}' +
      '@keyframes trk-disc{0%{transform:translateY(6%) scale(.35);opacity:.18}70%{transform:translateY(0) scale(1.04);opacity:1}100%{transform:scale(1);opacity:1}}' +
      '@keyframes trk-wob{from{transform:perspective(600px) rotateY(-9deg) rotateX(3deg)}to{transform:perspective(600px) rotateY(9deg) rotateX(-2deg)}}' +
      '.reduce-motion .trk-card__disc,.reduce-motion .trk-card__disc img{animation:none}' +
      '@media (prefers-reduced-motion: reduce){.trk-card__disc,.trk-card__disc img{animation:none}}' +
      /* result marks on the board (frame 3:20 + 6 / 3:28): corner disc + pill on each king */
      '.trk-mark{position:absolute;pointer-events:none}' +
      '.trk-mark__disc{position:absolute;width:44%;aspect-ratio:1;right:-18%;top:-18%;filter:drop-shadow(0 1px 1px rgba(0,0,0,.3))}' +
      '.trk-mark.is-r .trk-mark__disc{right:2%}.trk-mark.is-t .trk-mark__disc{top:2%}' +
      '.trk-mark__disc.is-big{animation:trk-disc-in 1600ms cubic-bezier(.5,0,.3,1) both}' +
      '@keyframes trk-disc-in{0%{transform:translate(-62%,62%) scale(1.75);opacity:0}6%{opacity:1}72%{transform:translate(-62%,62%) scale(1.75)}100%{transform:none}}' +
      '.reduce-motion .trk-mark__disc.is-big{animation:none}@media (prefers-reduced-motion: reduce){.trk-mark__disc.is-big{animation:none}}' +
      '.trk-mark__pill{position:absolute;left:84%;top:-2%;transform:translate(-50%,-50%);padding:.28em .62em;border-radius:999px;background:#fff;' +
        'font:800 clamp(10px,3.2cqw,17px)/1.15 var(--font);white-space:nowrap;box-shadow:0 2px 4px rgba(0,0,0,.25);animation:trk-pill 1600ms linear both}' +
      '.trk-mark.is-t .trk-mark__pill{top:auto;bottom:-4%;transform:translate(-50%,50%)}.trk-mark.is-r .trk-mark__pill{left:30%}' +
      '@keyframes trk-pill{0%{opacity:0}6%{opacity:1}82%{opacity:1}100%{opacity:0}}' +
      '.trk-mark__pill.is-lose{color:#e42d32}.trk-mark__pill.is-win{color:#5d9a2f}.trk-mark__pill.is-draw{color:#666}' +
      '.trk-tint{position:absolute;inset:0;pointer-events:none;animation:trk-tint 1600ms linear both}' +
      '@keyframes trk-tint{0%,80%{opacity:1}100%{opacity:0}}' +
      /* the Game Review panel on the result card (frames 4:49, 11:20): dark rows, label, count, badge; counts in the badge colour */
      '.trk-rev{margin:10px 0 4px;padding:10px 12px 6px;border-radius:var(--r-md);background:#2b2930;box-shadow:0 2px 0 rgba(0,0,0,.3)}' +
      '.trk-rev__acc{display:flex;align-items:center;justify-content:space-between;padding:0 0 9px;margin:0 0 4px;border-bottom:1px solid rgba(255,255,255,.1);font:800 15px/1 var(--font);color:#fff}' +
      '.trk-rev__acc b{padding:6px 10px;border-radius:var(--r-sm);background:#fff;color:#262421;font:800 15px/1 var(--font)}' +
      '.trk-row{display:grid;grid-template-columns:1fr auto 22px;align-items:center;gap:10px;padding:3px 0;font:700 14px/1.2 var(--font);color:#fff}' +
      '.trk-row b{font:800 16px/1 var(--font);min-width:1.4em;text-align:right}' +
      '.trk-row img{width:22px;height:22px;display:block}' +
      '.trk-row.is-zero{opacity:.55}' +
      '.trk-rev.is-wait b{opacity:.35}' +
      '.trk-row.is-pop{animation:trk-pop 520ms cubic-bezier(.3,1.5,.5,1) both}' +
      '@keyframes trk-pop{0%{transform:scale(.94)}60%{transform:scale(1.03)}100%{transform:scale(1)}}' +
      '.trk-which{margin:2px 0 0;color:#c9c6c2;font:600 13px/1.3 var(--font);text-align:center}' +
      '.trk-which b{color:#a99cf8}';
    document.head.appendChild(s);
  }


  /* ---------- the intro disc (0:03-0:06, still maxres1): the screen blurs and darkens, the big "!?" disc grows in ---------- */
  function titleCard(ctx) {
    if (!hasDoc || cardShown) return;
    var t0 = performance.now();
    var wait = function () {
      var intro = document.getElementById('intro');
      var blocked = document.querySelector('.tapstart') || (intro && intro.classList.contains('is-open')) || (CM.loader && CM.loader.isVisible && CM.loader.isVisible()) || (CM.gameUI && CM.gameUI.waitingStart);
      if (blocked || performance.now() - t0 < 250) { if (performance.now() - t0 < 60000) setTimeout(wait, 120); return; }
      if (cardShown || !CM.gameUI || CM.gameUI.controller !== ctx.game) return;
      cardShown = true;
      var el = document.createElement('div'); el.id = 'trk-card'; el.className = 'trk-card'; el.setAttribute('role', 'img'); el.setAttribute('aria-label', 'Tricky');
      el.innerHTML = '<div class="trk-card__disc"><img src="assets/ui/move-quality/tricky.svg" alt="" draggable="false"></div>';
      document.body.appendChild(el);
      var gone = function () { if (el.parentNode) el.remove(); };
      el.addEventListener('click', gone);
      setTimeout(gone, 3200);
    };
    wait();
  }

  /* ---------- result marks on the board (as the Blorne hunt: Chess.com's resign / winner pills) ---------- */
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
    return '<div class="trk-mark' + edge + '" data-trk-mark="' + esc(g.name(sq)) + '" style="left:' + (dc / g.files * 100) + '%;top:' + (dr / g.ranks * 100) + '%;width:' + (100 / g.files) + '%;height:' + (100 / g.ranks) + '%">' +
      (disc ? '<img class="trk-mark__disc' + (big ? ' is-big' : '') + '" src="' + disc + '" alt="" draggable="false">' : '') +
      (pill ? '<span class="trk-mark__pill ' + cls + '">' + esc(pill) + '</span>' : '') + '</div>';
  }

  /* ---------- the Game Review panel on the result card ---------- */
  function panelHTML(h, ready) {
    var c = counts(h), a = accuracy(h);
    var rows = ROWS.map(function (x) {
      var n = ready ? c[x.k] : 0;
      return '<div class="trk-row' + (ready && !n ? ' is-zero' : '') + '" data-trk-row="' + x.k + '" style="color:' + x.color + '"><span style="color:#fff">' + x.label + '</span><b>' + n + '</b>' +
        '<img src="' + (x.icon || 'assets/ui/move-quality/' + x.k + '.svg') + '" alt=""></div>';
    }).join('');
    return '<div class="trk-rev' + (ready ? '' : ' is-wait') + '" aria-label="Game review"><div class="trk-rev__acc"><span>Accuracy</span><b data-trk-acc>' + (ready && a != null ? a.toFixed(1) : '–') + '</b></div>' + rows + '</div>';
  }
  function placeChips(ctx) {
    if (!hasDoc) return null;
    var card = document.querySelector('#gover .modal__card'), head = card && card.querySelector('.modal__head'); if (!card || !head) return null;
    var box = document.getElementById('trk-review');
    if (!box) { box = document.createElement('div'); box.id = 'trk-review'; head.parentNode.insertBefore(box, head.nextSibling); }
    /* the card's key art band is this mode's thumbnail (its own chips would sit over the real ones) */
    var key = card.querySelector('.modal__key'); if (key) { key.hidden = true; card.classList.remove('has-key'); }
    return box;
  }
  function fillChips(ctx) {
    var G = ctx.game, h = H(ctx); if (!G.over || !h.chips) return;
    var box = placeChips(ctx); if (!box) return;
    var ready = !h.pending, b = ready ? firstTricky(h) : null;
    box.innerHTML = panelHTML(h, ready) + (ready ? '<p class="trk-which" data-trk-which>' + (b ? 'Tricky: <b>' + b.n + '. ' + esc(b.san) + '!?</b>' : 'No Tricky move this game.') + '</p>' : '');
    if (!ready || h.revealed) return;
    h.revealed = true;
    var all = store().get(HUNT, null) || { found: 0, games: 0 }; all.games = (all.games || 0) + 1;
    if (b) {
      all.found = (all.found || 0) + 1; all.last = { san: b.san, at: new Date().toISOString().slice(0, 10) };
      var row = box.querySelector('[data-trk-row="tricky"]'); if (row) row.classList.add('is-pop');
      ctx.sound('trk_reveal');
    }
    store().set(HUNT, all);
    redraw(ctx);
  }
  function clearDom() {
    if (!hasDoc) return;
    ['trk-card', 'trk-review'].forEach(function (id) { var e = document.getElementById(id); if (e) e.remove(); });
  }
  function drawPicker(ctx) {
    if (!hasDoc) return;
    var pane = document.getElementById('pane-info'); if (!pane) return;
    var box = pane.querySelector('.gpicker.trk-games');
    if (!box) {
      var hd = document.createElement('h2'); hd.className = 'info__h trk-games-h'; hd.textContent = 'Game';
      box = document.createElement('div'); box.className = 'gpicker trk-games'; box.setAttribute('role', 'group'); box.setAttribute('aria-label', 'Game');
      box.style.padding = '8px 0 4px';
      var info = pane.querySelector('.info') || pane; info.appendChild(hd); info.appendChild(box);
    }
    var on = gameIndex();
    box.innerHTML = GAMES.map(function (g, i) { return '<button type="button" data-trk-game="' + i + '" aria-pressed="' + (i === on) + '">' + g.label + '</button>'; }).join('');
    box.onclick = function (e) {
      var t = e.target.closest('[data-trk-game]'); if (!t) return;
      store().set(KEY, +t.dataset.trkGame); if (ctx.game && ctx.game.newGame) ctx.game.newGame();
    };
  }

  /* QA only (tools/qa_tricky.py): CM.tricky.qaFen = '<FEN>' starts the next game from that position (qaPly: its ply count) */
  if (typeof CM !== 'undefined') CM.tricky = CM.tricky || { qaFen: null, qaPly: 0, isTricky: isTricky };

  CM.mode({
    id: ID,
    title: 'Chess.com Made a NEW Move Type...',
    name: 'Tricky Move Hunt',
    category: 'Challenges & Odds',
    description: 'Chess.com just added a new move grade, the Tricky move (!?). Play the video\'s 3 | 0 games, as Black against V-chess11 and as White against h1tman44, and try to land one. A Tricky move is a good move or an inaccuracy that puts the opponent in a hard spot. Your moves are graded in secret; the Game Review comes when the game ends.',
    how_to_win: 'Play a Tricky move (!?): a good move or an inaccuracy that sacrifices material and sets the opponent a problem. The Game Review counts it after the game.',
    player_side: 'black',
    player: { name: 'You', rating: null, avatar: 'assets/modes/uUXev8TPVak/iwantcheckmate.png' },   /* his purple crown avatar (4:49, 5:39) */
    opponent: { name: 'V-chess11', rating: 2120, elo: 2120, flag: 'eg', avatar: null, tagline: GAMES[0].tag },   /* game 1 (default); setup sets the picked game's opponent */
    board: { files: 8, ranks: 8 },
    theme: { light: '#edd6b0', dark: '#b88762', hl: 'rgba(255,255,51,.45)', pieces: 'neo' },   /* Chess.com Brown + yellow last move (0:34, 1:31, 5:39) */
    setup: { fen: 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR' },
    rules: {},
    bot: { engine: 'stockfish', elo: 2120, time_ms: 600 },
    sounds: { 'game-start': DIR + 'trk_start.mp3', 'move-self': DIR + 'trk_move.mp3', 'move-opponent': DIR + 'trk_move_opp.mp3', 'capture': DIR + 'trk_capture.mp3',
      'move-check': DIR + 'trk_check.mp3', 'castle': DIR + 'trk_castle.mp3', 'promote': DIR + 'trk_promote.mp3', 'victory': DIR + 'trk_victory.mp3',
      'defeat': DIR + 'trk_defeat.mp3', 'draw': DIR + 'trk_draw.mp3', 'trk_reveal': DIR + 'trk_reveal.mp3' },
    clock: { w: 180, b: 180, inc: 0 },   /* 0:00: 3:00 on both clocks */
    messages: {},
    hooks: {
      init: function () { if (!hasDoc) return; css(); review(); if (CM.stockfish && CM.stockfish.warm) CM.stockfish.warm('18'); },
      setup: function (ctx) {
        var g = GAMES[gameIndex()], G = ctx.game;
        G.human = g.side; G.botColor = opp(g.side);
        ctx.spec.player_side = g.side === 'w' ? 'white' : 'black';
        ctx.spec.bot = Object.assign({}, ctx.spec.bot, { elo: g.opp.elo, book: g.book });
        ctx.setOpponent({ name: g.opp.name, rating: g.opp.rating, elo: g.opp.elo, avatar: g.opp.avatar, flag: g.opp.flag, tagline: g.tag });
        G._trk = null; clearDom();
        var fen = CM.tricky && CM.tricky.qaFen;
        if (fen) {
          var parts = String(fen).split(' ');
          G.state = CM.spec.initialState(ctx.V, Object.assign({}, ctx.spec, { setup: { fen: parts[0], turn: parts[1] || 'w' } }));
          if (CM.tricky.qaPly) G.state.ply = CM.tricky.qaPly;
        }
        if (CM.gameUI && CM.gameUI.layout && CM.gameUI.controller === G) CM.gameUI.layout();
      },
      onStart: function (ctx) { css(); drawPicker(ctx); titleCard(ctx); },
      afterMove: function (ctx, m, info) {
        if (info.by !== 'player') return null;
        var G = ctx.game, hl = G.history.length, last = hl ? G.history[hl - 1] : null; if (!last) return null;
        grade(ctx, last.state, m, last.last, ctx.state.ply, last.sans);
        return null;
      },
      onUndo: function (ctx) {
        var h = H(ctx), ply = ctx.state.ply;
        Object.keys(h.grades).forEach(function (p) { if (+p > ply) delete h.grades[p]; });
        h.result = null; h.chips = false; h.revealed = false; clearDom();
      },
      onGameOver: function (ctx, over) {
        var G = ctx.game, h = H(ctx), res = resultOf(ctx, over);
        h.result = res; redraw(ctx);
        var gid = G.gid;
        setTimeout(function () { if (gid === G.gid) redraw(ctx); }, TINT_MS + 40);   /* the tints are gone: drop them from the squares */
        if (res.win != null && res.win >= 0 && res.win === kingSq(ctx, ctx.human)) ctx.fx({ type: 'resultburst', at: res.lose >= 0 ? res.lose : res.win });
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
        var h = ctx.game._trk, r = h && h.result; if (!r || performance.now() - r.t > TINT_MS) return null;
        var col = r.draw ? null : sq === r.lose ? RED : sq === r.win ? GREEN : null;
        return col ? { html: '<span class="sq-tint trk-tint" style="background:' + col + '"></span>', follow: false } : null;
      },
      boardOverlay: function (ctx, o) {
        var h = ctx.game._trk, r = h && h.result; if (!r) return null;
        var fresh = performance.now() - r.t <= TINT_MS, html;
        if (r.draw) html = markHTML(ctx, o, r.a, null, fresh ? 'Draw' : null, 'is-draw') + markHTML(ctx, o, r.b, null, fresh ? 'Draw' : null, 'is-draw');
        else {
          var disc = r.kind === 'Checkmate' ? DIR + 'checkmate.svg' : DIR + 'resign.svg';
          html = markHTML(ctx, o, r.lose, disc, fresh ? r.kind : null, 'is-lose', fresh) + markHTML(ctx, o, r.win, DIR + 'victory.svg', fresh ? 'Winner' : null, 'is-win');
        }
        return { key: ['trk', r.t, fresh ? 1 : 0, o.flip ? 1 : 0].join('|'), html: html };
      },
      status: function (ctx) {
        var h = ctx.game._trk;
        if (ctx.over && h && !h.pending && h.chips) { var b = firstTricky(h); return b ? 'Tricky: ' + b.n + '. ' + b.san + '!? The hunt is won.' : 'No Tricky move this game. Sacrifice something, soundly enough.'; }
        return 'Get one Tricky move (!?). The Game Review comes after the game.';
      }
    },
    source: { research: 'research/modes/P5shB13fkR8.json', confidence: 'medium',
      notes: 'Normal chess, 3 | 0, Chess.com Brown + Neo, games and opponents as in the video (V-chess11 2120 Egypt, h1tman44 2101 Nigeria), the "!?" disc and the Game Review rows as the stills show them. INFERRED: what makes a move Tricky (Chess.com only describes it: ours = a sacrifice by the review\'s Brilliant test that grades Best..Inaccuracy); the bots are Stockfish at the opponents\' ratings, not humans; their book moves; accuracy counts your moves only.' }
  });
})();
