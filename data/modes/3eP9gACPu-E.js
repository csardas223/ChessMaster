/* Chess, But It's BIG NEWS (video 3eP9gACPu-E, 8:41, 2026-12-01), by iwantcheckmate.
   Sources: research/modes/3eP9gACPu-E.json (every fact with its transcript time or still), research/ref/3eP9gACPu-E/
   (transcript, YouTube stills maxresdefault + maxres1-3).
   What the video does: regular chess on Chess.com, 3 | 0 blitz (still maxres1: both clocks 3:00). He celebrates 250K
   subscribers, his 22nd birthday and a merch drop (0:02-0:13) and plays "super duper aggressively" to land one
   Brilliant move (!!) "to top it all off" (0:19, 0:34). Game 1: Black vs a London with the bishop retracted (0:32-0:40),
   mate on b2 (2:54), no brilliant in the review (3:12). Game 2: White, his London vs ASBEL27 (2079, Venezuela flag;
   still maxres2) who answers ...c5, ...Qb6, ...Nc6, ...d6/...e5 (3:31-4:09); he wins on time (7:32), still no brilliant
   (7:33). The !! disc pops over the board at the start (still maxres1).
   The mode: normal chess against the site's Stockfish bot. Every move you play is graded live with the MirrorFish
   review (CM.mirrorReview from js/modes/g2_fish.js: chess.com Classification V2, Stockfish 18 at depth 16; its logic
   is not changed here). The first move that grades Brilliant fires a one-shot celebration (the video's !! disc,
   a confetti burst from the square, the mode's Brilliant sting) and is recorded as a win of the hunt (CM.store 'bmh.hunt').
   The HUD under your bar shows moves played and the best grade so far.
   INFERRED (also in source.notes and the research file): game 1's opponent (name and rating are not shown; Chess.com's
   "Opponent" placeholder from still maxres1, about 2000) and its exact London move order; the bots are Stockfish at the
   opponents' ratings, not humans; the celebration timing; badges show on your moves only.
   Art: assets/modes/3eP9gACPu-E/ (source.notes there, LICENSES.md rows). Sounds: tools/sfx/modes_v9.py 'bmh' set. */
(function () {
  var DIR = 'assets/modes/3eP9gACPu-E/', ID = '3eP9gACPu-E', KEY = 'bmh.game', HUNT = 'bmh.hunt';
  var GAMES = [
    /* 0:32 "We get the black pieces"; 0:40 "a London with the bishop uh retracted"; opponent card not shown (INFERRED) */
    { side: 'b', label: 'Game 1 · Black', opp: { name: 'Opponent', rating: null, elo: 2000, avatar: null, flag: false },
      book: ['d2d4', 'g1f3', 'e2e3', 'f1d3', 'b2b3', 'c1b2'] },
    /* still maxres2: ASBEL27 (2079), Venezuela flag, his London (d4 Bf4 e3 Nf3 b3); 3:31 "C5 right off the bat",
       3:42 "queen comes out to B6", 3:51 "knight to C6", 3:57 "d6", 4:09 "pawn to e5" (and ...g6 / ...Bg7 in the still) */
    { side: 'w', label: 'Game 2 · White', opp: { name: 'ASBEL27', rating: 2079, elo: 2079, avatar: null, flag: 've' },
      book: ['c7c5', 'd8b6', 'b8c6', 'd7d6', 'e7e5', 'g7g6', 'f8g7'] }
  ];
  /* best-first order for "best so far" (Book is the least interesting good move) */
  var ORDER = ['brilliant', 'great', 'best', 'excellent', 'good', 'book', 'inaccuracy', 'mistake', 'miss', 'blunder'];
  var LABEL = { brilliant: 'Brilliant', great: 'Great move', best: 'Best move', excellent: 'Excellent', good: 'Good', book: 'Book move',
    inaccuracy: 'Inaccuracy', mistake: 'Mistake', miss: 'Miss', blunder: 'Blunder' };
  var opp = function (c) { return c === 'w' ? 'b' : 'w'; };
  var hasDoc = typeof document !== 'undefined';
  function store() { return CM.store || { get: function (k, d) { return d; }, set: function () {} }; }
  function gameIndex() { return store().get(KEY, 0) === 1 ? 1 : 0; }
  function hunt() { var h = store().get(HUNT, null); return h && typeof h === 'object' ? h : { found: 0, last: [] }; }
  /* CM.mirrorReview lives in the MirrorFish hooks lib (js/modes/g2_fish.js); load it once, use it as it is */
  var reviewReady = null;
  function review() {
    if (CM.mirrorReview) return Promise.resolve(CM.mirrorReview);
    if (!reviewReady) reviewReady = CM.util.loadScript('js/modes/g2_fish.js').then(function () { return CM.mirrorReview; });
    return reviewReady;
  }
  function H(ctx) { var G = ctx.game; return G._bmh || (G._bmh = { grades: {}, loss: {}, pending: 0, found: null, badge: null }); }
  function bestSoFar(h) {
    var b = null; Object.keys(h.grades).forEach(function (p) { var k = h.grades[p].k; if (b == null || ORDER.indexOf(k) < ORDER.indexOf(b)) b = k; });
    return b;
  }
  function playerMoves(ctx) { var n = 0, G = ctx.game; (G.sans || []).forEach(function (s) { if (s.c === ctx.human) n++; }); return n; }
  function redraw(ctx) { var G = ctx.game; if (G && CM.gameUI && CM.gameUI.controller === G && !G.busy) G.render(); else if (G) G._dirty = true; }

  function css() {
    if (!hasDoc || document.getElementById('bmh-css')) return;
    var s = document.createElement('style'); s.id = 'bmh-css';
    s.textContent =
      '.bmh-hud .cm-stat img{width:20px;height:20px}' +
      '.bmh-hud .bmh-wait{color:var(--muted);font:600 12px/1 var(--font)}' +
      '.bmh-hud .bmh-found{color:#26c2a3}' +
      /* the !! disc over the board centre, as in still maxres1: pops once, holds, fades; then it is removed */
      '.bmh-pop{position:absolute;inset:0;z-index:30;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;pointer-events:none}' +
      '.bmh-pop__disc{width:46%;max-width:240px;aspect-ratio:1;filter:drop-shadow(0 6px 0 rgba(0,0,0,.28));animation:bmh-pop 2600ms cubic-bezier(.34,1.56,.64,1) both}' +
      '.bmh-pop__cap{display:flex;align-items:baseline;gap:8px;padding:8px 14px;border-radius:var(--r-md);background:#262421;box-shadow:0 4px 0 #1b1a18;color:#fff;font:800 16px/1.1 var(--font);animation:bmh-cap 2600ms ease-out both}' +
      '.bmh-pop__cap b{color:#26c2a3;font-weight:800}' +
      '@keyframes bmh-pop{0%{transform:scale(0);opacity:0}12%{transform:scale(1.06);opacity:1}20%{transform:scale(1)}85%{transform:scale(1);opacity:1}100%{transform:scale(.96);opacity:0}}' +
      '@keyframes bmh-cap{0%,10%{transform:translateY(8px);opacity:0}22%{transform:none;opacity:1}85%{opacity:1}100%{opacity:0}}' +
      '.reduce-motion .bmh-pop__disc,.reduce-motion .bmh-pop__cap{animation:bmh-fade 2600ms linear both}' +
      '@media (prefers-reduced-motion: reduce){.bmh-pop__disc,.bmh-pop__cap{animation:bmh-fade 2600ms linear both}}' +
      '@keyframes bmh-fade{0%{opacity:1}85%{opacity:1}100%{opacity:0}}';
    document.head.appendChild(s);
  }

  /* ---------- HUD (shared .cm-hud / .cm-stat classes, css/hud.css) ---------- */
  function hud(ctx) {
    if (!hasDoc) return;
    var col = document.getElementById('board-col'); if (!col) return;
    var el = document.getElementById('bmh-hud');
    if (!el) {
      el = document.createElement('div'); el.id = 'bmh-hud'; el.className = 'cm-hud bmh-hud'; el.setAttribute('aria-label', 'Brilliant hunt');
      var bottom = document.getElementById('card-bottom'); col.insertBefore(el, bottom && bottom.parentNode === col ? bottom.nextSibling : null);
      CM.gameUI.layout();
    }
    var h = H(ctx), b = bestSoFar(h), all = hunt(), out = '';
    var n = playerMoves(ctx), f = all.found || 0;
    out += '<span class="cm-stat" data-bmh="moves">' + n + ' <small>' + (n === 1 ? 'move' : 'moves') + '</small></span>';
    if (b) out += '<span class="cm-stat" data-bmh="best" title="Your best move so far"><img src="assets/ui/move-quality/' + b + '.svg" alt="">' + LABEL[b] + '</span>';
    out += '<span class="cm-hud__grow"></span>';
    if (h.pending) out += '<span class="bmh-wait" data-bmh="wait">Reviewing</span>';
    out += h.found ? '<span class="cm-stat bmh-found" data-bmh="found"><img src="assets/ui/move-quality/brilliant.svg" alt="">' + CM.util.esc(h.found.san) + '!!</span>'
      : '<span class="cm-stat" data-bmh="found">' + f + ' <small>' + (f === 1 ? 'brilliant' : 'brilliants') + '</small></span>';
    if (el._h !== out) { el.innerHTML = out; el._h = out; }
  }
  function drawPicker(ctx) {
    if (!hasDoc) return;
    var pane = document.getElementById('pane-info'); if (!pane) return;
    var box = pane.querySelector('.gpicker.bmh-games');
    if (!box) {
      var hd = document.createElement('h2'); hd.className = 'info__h bmh-games-h'; hd.textContent = 'Game';
      box = document.createElement('div'); box.className = 'gpicker bmh-games'; box.setAttribute('role', 'group'); box.setAttribute('aria-label', 'Game');
      box.style.padding = '8px 0 4px';
      var info = pane.querySelector('.info') || pane; info.appendChild(hd); info.appendChild(box);
    }
    var on = gameIndex();
    box.innerHTML = GAMES.map(function (g, i) { return '<button type="button" data-bmh-game="' + i + '" aria-pressed="' + (i === on) + '">' + g.label + '</button>'; }).join('');
    box.onclick = function (e) {
      var t = e.target.closest('[data-bmh-game]'); if (!t) return;
      store().set(KEY, +t.dataset.bmhGame); if (ctx.game && ctx.game.newGame) ctx.game.newGame();
    };
  }

  /* ---------- review badge (same look as MirrorFish: css/board.css .mq-badge / .mq-q-*) ---------- */
  function setBadge(ctx, sq, kind, t0, f) {
    var ms = (CM.settings && CM.settings.animMs && CM.settings.animMs()) || 0;
    H(ctx).badge = kind ? { sq: sq, f: f, k: kind, at: Math.max(performance.now(), t0 + ms + (ms ? 60 : 0)) } : null;
  }
  function badgeOverlay(ctx, o) {
    var b = H(ctx).badge; if (!b || b.gone) return null;
    var g = ctx.geo, flip = o.flip, dr = flip ? g.ranks - 1 - g.row(b.sq) : g.row(b.sq), dc = flip ? g.files - 1 - g.col(b.sq) : g.col(b.sq);
    var delay = Math.round(b.at - performance.now());
    var html = '<img class="mq-badge" src="assets/ui/move-quality/' + b.k + '.svg" alt="' + LABEL[b.k] + '" title="' + LABEL[b.k] + '" draggable="false" data-sq="' + b.sq +
      '" style="left:' + ((dc + 1) / g.files * 100) + '%;top:' + (dr / g.ranks * 100) + '%;--mq-files:' + g.files + ';--mq-d:' + delay + 'ms">';
    return { key: [b.sq, b.k, b.at, flip ? 1 : 0].join('|'), html: html };
  }

  /* ---------- the hunt ---------- */
  function celebrate(ctx, sq, san) {
    var h = H(ctx), all = hunt();
    all.found = (all.found || 0) + 1;
    all.last = [{ san: san, game: gameIndex() + 1, at: new Date().toISOString().slice(0, 10) }].concat(all.last || []).slice(0, 10);
    store().set(HUNT, all);
    ctx.sound('brilliant');
    if (CM.haptics && CM.haptics.result) CM.haptics.result('win');
    ctx.fx({ type: 'confetti', at: sq, color: '#26c2a3', colors: ['#26c2a3', '#ffffff', '#8b3fd0'], count: 18, radius: 2.6, duration_ms: 1100 });
    if (!hasDoc) return;
    var wrap = document.getElementById('board-wrap'); if (!wrap) return;
    var old = document.getElementById('bmh-pop'); if (old) old.remove();
    var el = document.createElement('div'); el.id = 'bmh-pop'; el.className = 'bmh-pop'; el.setAttribute('role', 'status');
    el.innerHTML = '<img class="bmh-pop__disc" src="' + DIR + 'brilliant-big.svg" alt="Brilliant move">' +
      '<span class="bmh-pop__cap">Brilliant move <b>' + CM.util.esc(san) + '!!</b></span>';
    wrap.appendChild(el);
    var gid = ctx.game.gid; setTimeout(function () { if (el.parentNode) el.remove(); void gid; }, 2700);
    void h;
  }
  /* grade move m (played from st) in the background; it never holds up the bot or the clock */
  function grade(ctx, st, m, prevMove, plyAfter, sanIdx, mine) {
    var G = ctx.game, gid = G.gid, h = H(ctx), t0 = performance.now(), V = ctx.V;
    var startSt = G.history.length ? G.history[0].state : ctx.state;
    if (mine) { h.pending++; setBadge(ctx, -1, null, t0); hud(ctx); }
    var oppLoss = h.loss[st.ply] != null ? h.loss[st.ply] : null;
    return review().then(function (R) {
      if (!R) return null;
      return R.review(V, st, m, startSt, prevMove, oppLoss);
    }).then(function (r) {
      if (gid !== G.gid) return;
      if (mine) h.pending = Math.max(0, h.pending - 1);
      if (!r) { if (mine) hud(ctx); return; }
      h.loss[plyAfter] = r.loss;
      if (!mine) return;
      var san = (G.sans[sanIdx] && G.sans[sanIdx].san) || (V.geo.name(m.f) + V.geo.name(m.t));
      h.grades[plyAfter] = { k: r.k, san: san };
      if (ctx.state.ply === plyAfter && (!CM.settings || CM.settings.get('mqBadges') !== false)) setBadge(ctx, m.t, r.k, t0, m.f);
      if (r.k === 'brilliant' && !h.found) { h.found = { san: san, ply: plyAfter }; celebrate(ctx, m.t, san); }
      hud(ctx); redraw(ctx);
    }).catch(function (e) { if (gid === G.gid && mine) { h.pending = Math.max(0, h.pending - 1); hud(ctx); } console.warn('Brilliant hunt review', e); });
  }

  /* QA only (tools/qa_bmh.py): CM.bmh.qaFen = '<FEN>' before a new game starts the game from that position */
  if (typeof CM !== 'undefined') CM.bmh = CM.bmh || { qaFen: null };

  CM.mode({
    id: ID,
    title: 'Chess, But It\'s BIG NEWS',
    name: 'Brilliant Move Hunt',
    category: 'Challenges & Odds',
    description: 'Regular 3 | 0 chess against Stockfish, the way the video plays it: 250K subscribers, a birthday and a merch drop, topped off with one Brilliant move. Every move you play is graded live like a Chess.com review (Best, Great, Inaccuracy ...). Play aggressively and find a Brilliant (!!): a sound sacrifice that is also the best move.',
    how_to_win: 'Play a move that grades Brilliant (!!). Winning the game is a bonus.',
    player_side: 'black',
    player: { name: 'You', rating: null, avatar: 'assets/modes/uUXev8TPVak/iwantcheckmate.png' },   /* iwantcheckmate's purple king (stills maxres1/2) */
    opponent: { name: 'Opponent', rating: null, flag: false, tagline: 'Game 1 in the video: a London with the bishop retracted.' },   /* Game 1 (default); setup sets the picked game's opponent */
    board: { files: 8, ranks: 8, light: '#ebecd0', dark: '#739552' },   /* Chess.com Green (stills maxres1/2) */
    setup: { fen: 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR' },
    rules: {},
    bot: { engine: 'stockfish', elo: 2000, time_ms: 600 },
    sounds: { 'game-start': 'assets/modes/3eP9gACPu-E/bmh_start.mp3', 'move-self': 'assets/modes/3eP9gACPu-E/bmh_move.mp3', 'move-opponent': 'assets/modes/3eP9gACPu-E/bmh_move_opp.mp3', 'capture': 'assets/modes/3eP9gACPu-E/bmh_capture.mp3', 'move-check': 'assets/modes/3eP9gACPu-E/bmh_check.mp3', 'castle': 'assets/modes/3eP9gACPu-E/bmh_castle.mp3', 'promote': 'assets/modes/3eP9gACPu-E/bmh_promote.mp3', 'victory': 'assets/modes/3eP9gACPu-E/bmh_victory.mp3', 'defeat': 'assets/modes/3eP9gACPu-E/bmh_defeat.mp3', 'draw': 'assets/modes/3eP9gACPu-E/bmh_draw.mp3', 'brilliant': 'assets/modes/3eP9gACPu-E/bmh_brilliant.mp3' },   /* v9 per-mode sound set (tools/sfx/modes_v9.py, wire_v9.py) */
    clock: { w: 180, b: 180, inc: 0 },   /* still maxres1: 3:00 on both clocks; 6:32 "down to 30 seconds" */
    messages: {},
    hooks: {
      init: function () { if (!hasDoc) return; css(); review(); if (CM.stockfish && CM.stockfish.warm) CM.stockfish.warm('18'); },
      setup: function (ctx) {
        var g = GAMES[gameIndex()], G = ctx.game;
        G.human = g.side; G.botColor = opp(g.side);
        ctx.spec.player_side = g.side === 'w' ? 'white' : 'black';
        ctx.spec.bot = Object.assign({}, ctx.spec.bot, { elo: g.opp.elo, book: g.book });
        ctx.spec.messages = {};
        ctx.setOpponent({ name: g.opp.name, rating: g.opp.rating, elo: g.opp.elo, avatar: g.opp.avatar, flag: g.opp.flag,
          tagline: g.side === 'b' ? 'Game 1 in the video: a London with the bishop retracted.' : 'Game 2 in the video: answers your London with ...c5 and ...Qb6.' });
        G._bmh = null; G.boardGutter = 14;   /* room for the half of an h-file badge that overhangs the board (as MirrorFish) */
        var fen = CM.bmh && CM.bmh.qaFen;
        if (fen) {
          var parts = String(fen).split(' ');
          G.state = CM.spec.initialState(ctx.V, Object.assign({}, ctx.spec, { setup: { fen: parts[0], turn: parts[1] || 'w' } }));
        }
        if (CM.gameUI && CM.gameUI.layout && CM.gameUI.controller === G) CM.gameUI.layout();
      },
      onStart: function (ctx) { css(); drawPicker(ctx); hud(ctx); },
      afterMove: function (ctx, m, info) {
        var G = ctx.game, hl = G.history.length, last = hl ? G.history[hl - 1] : null; if (!last) return null;
        grade(ctx, last.state, m, last.last, ctx.state.ply, last.sans, info.by === 'player');
        if (info.by === 'player') hud(ctx);
        return null;
      },
      onTick: function (ctx, now) {
        var b = ctx.game._bmh && ctx.game._bmh.badge;
        if (b && !b.gone && now > b.at + 280 + 1000 + 320) { b.gone = true; redraw(ctx); }
      },
      onUndo: function (ctx) {
        var h = H(ctx), ply = ctx.state.ply;
        Object.keys(h.grades).forEach(function (p) { if (+p > ply) delete h.grades[p]; });
        if (h.found && h.found.ply > ply) h.found = null;
        h.badge = null; hud(ctx);
      },
      onGameOver: function (ctx) {
        var h = H(ctx);
        if (h.found) ctx.spec.messages = { win_title: 'Brilliant found!', loss_title: 'Brilliant found', draw_title: 'Brilliant found' };
        hud(ctx);
      },
      onExit: function () {
        if (!hasDoc) return;
        ['bmh-hud', 'bmh-pop'].forEach(function (id) { var el = document.getElementById(id); if (el) el.remove(); });
      },
      /* your last move's squares take its review colour (chess.com; css/board.css .mq-q-*) */
      decorate: function (ctx, sq) {
        var l = ctx.last, h = ctx.game._bmh; if (!l || (l.f !== sq && l.t !== sq) || !h) return null;
        if (CM.settings && CM.settings.get('mqBadges') === false) return null;
        var gr = h.grades[ctx.state.ply];
        if (gr) return { cls: 'mq-q mq-q-' + gr.k };
        return null;
      },
      boardOverlay: function (ctx, o) { return CM.settings && CM.settings.get('mqBadges') === false ? null : badgeOverlay(ctx, o); },
      status: function (ctx) {
        var h = ctx.game._bmh;
        if (h && h.found) return 'Brilliant found: ' + h.found.san + '!! The hunt is won. Finish the game for the bonus.';
        return 'Find a Brilliant move (!!): a sound sacrifice that is also the best move.';
      }
    },
    source: { research: 'research/modes/3eP9gACPu-E.json', confidence: 'high',
      notes: 'Normal chess, 3 | 0, Chess.com Green + Neo, games as in the video (still maxres1/2, transcript). The grading is MirrorFish\'s chess.com Classification V2 review (Stockfish 18, depth 16; js/modes/g2_fish.js) used unchanged. INFERRED: game 1 opponent (name/rating not shown, Chess.com placeholder "Opponent", ~2000) and its London move order; bots are Stockfish at the opponents\' ratings; celebration timing; badges on your moves only.' }
  });
})();
