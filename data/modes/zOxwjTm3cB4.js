/* Chess, But [REDACTED] = SCP-2521 (video zOxwjTm3cB4, 6:16, 2026-12-06), by iwantcheckmate.
   Sources, both primary: the creator's own playable page iwantcheckmate.com/challenges/scp-2521/ (game.js + noname.png read
   2026-12-06; rules reimplemented here, no code copied) and the video's transcript + YouTube stills
   (research/modes/zOxwjTm3cB4.json). The page's title is redacted too ("Chess, But ████████ ██████ ██ ██████ ██"); it is
   matched to this video by its rules (a neutral figure on e4 that wipes out whatever stands next to it: the narration
   dreads the centre of the board, the king "automatically eliminated in one turn", "an accidental disappearance of the pawn").
   What the video does: one game, White vs Stockfish (3600), a neutral black silhouette with a red heart ("Noname") on e4.
   Rules, each with its source:
   - Noname starts on e4 (site: noname = {f:4, r:4}; video thumbnail and 0:19 "pieces into the middle of the board")
   - it is a solid obstacle: nothing can land on it, capture it or pass through it (site pseudo(): never a target; sliders stop)
   - after EVERY move, either side's, every piece on the 8 squares around it vanishes (site resolveAura(), 300 ms shrink to
     nothing: pieces of both colours, pawns, kings too). It does not matter who moved there
   - after each Black move a hidden counter, 2 to 5 Black moves (site randomInterval()), runs down; when it reaches 0 Noname
     steps to a random EMPTY square next to it (one king step; it never takes anything), then the aura erases whatever is now
     around it, and a new counter of 2 to 5 starts (site roam(); with no empty neighbour it stays and the counter restarts)
   - a king that vanishes loses the game; if both kings vanish at once it is a draw (site finish type 'removed' / 'draw')
   - the site has NO check rule: a king may be left in check or moved into it, and capturing the king wins (site pseudo():
     pseudo-legal moves, "the engine takes the king when it can"; the video 5:16 "my king is currently in check ... never
     mind, I'll take you first"). Here rules.check is 'none', which does the same. No legal move left is a draw (site)
   - normal chess otherwise: castling (squares between empty, no attack test), en passant, promotion Q/R/B/N, 50-move draw
   The engine in the site is Fairy-Stockfish for 1 s that scores each candidate over Noname's possible steps; here the
   built-in search plays and its candidates are re-scored for what the aura erases (never walks its king into it).
   INFERRED: only the staging. The pink squares are the video's own explainer colour for the 3x3 zone (still maxres1); the
   site's game page does not draw them, they are kept here faint so a phone player can see which squares are deadly. The
   sounds (CC0, nobody has listened) are ours.
   Art: assets/modes/zOxwjTm3cB4/noname.png is the creator's own silhouette (iwantcheckmate.com/challenges/scp-2521/noname.png,
   2000 px RGBA, downscaled to 512, nothing else changed; the same drawing as the thumbnail and the stills); pieces Staunty, the
   set the site and the video use; board #e8d3b4 / #af8464 sampled from the video still maxres2. source.notes, LICENSES.md. */
(function () {
  var DIR = 'assets/modes/zOxwjTm3cB4/';
  var IMG = DIR + 'noname.png';
  var AURA = 'background:rgba(232,112,190,.30);box-shadow:inset 0 0 0 1px rgba(205,80,160,.35)';

  function find(st) { for (var i = 0; i < st.b.length; i++) if (st.b[i] && st.b[i].t === 'S25') return i; return -1; }
  function left(ctx) { var x = ctx.state.x && ctx.state.x.s25; return x ? x.n : 0; }
  function setLeft(ctx, n) { ctx.setX('s25', { n: n }); }
  function round(ctx) { return 2 + ctx.random(4); }   /* the site: 2 + floor(random * 4) = 2..5 Black moves */
  function ringOf(ctx, s) { return CM.abilityFx.ring(ctx, s); }
  function victims(ctx, s) { return ringOf(ctx, s).filter(function (j) { var q = ctx.at(j); return q && q.t !== 'S25'; }); }

  /* every piece around Noname shrinks away at once; kings that go lose */
  function aura(ctx) {
    var s = find(ctx.state); if (s < 0 || ctx.over) return Promise.resolve();
    var vic = victims(ctx, s); if (!vic.length) return Promise.resolve();
    var V = ctx.V, lost = {}, imgs = vic.map(function (j) { var p = ctx.at(j); if (V.def(p.t).royal) lost[p.c] = true; return CM.settings.pieceUrl(p.c, p.t); });
    vic.forEach(function (j) { ctx.remove(j); });
    if (ctx.state.half != null) ctx.state.half = 0;
    if (ctx.state.ep != null && ctx.state.ep >= 0) { ctx.state.ep = -1; ctx.state.epv = -1; }
    ctx.sound('nn_vanish');
    var fx = vic.map(function (j, k) { return ctx.fx({ type: 'vanish', at: j, piece: imgs[k], duration_ms: 300 }); });
    var both = lost.w && lost.b, one = lost.w || lost.b;
    if (both) ctx.game.over = { w: 'd', why: 'SCP-2521 erased both kings' };
    else if (one) ctx.game.over = { w: lost.w ? 'b' : 'w', why: 'SCP-2521 erased the ' + (lost.w ? 'white' : 'black') + ' king' };
    ctx.refresh({ instant: true });
    return Promise.all(fx);
  }

  /* one king step to a random empty neighbour (a slide), then the aura works again */
  function roam(ctx) {
    var s = find(ctx.state); if (s < 0 || ctx.over) return Promise.resolve();
    var AF = CM.abilityFx, free = ringOf(ctx, s).filter(function (j) { return !ctx.at(j); });
    if (!free.length) return Promise.resolve();
    var to = ctx.pick(free);
    return AF.wait(ctx, 250).then(function () {
      if (ctx.over) return;
      ctx.sound('nn_step');
      ctx.move(s, to); ctx.refresh();
      return AF.wait(ctx, 330);
    }).then(function () { if (!ctx.over) return aura(ctx); });
  }

  function afterMove(ctx, m, info) {
    if (ctx.over || find(ctx.state) < 0) return null;
    return aura(ctx).then(function () {
      if (ctx.over || info.side !== 'b') return;
      var n = left(ctx) - 1;
      if (n > 0) { setLeft(ctx, n); return; }
      setLeft(ctx, round(ctx));
      return roam(ctx);
    }).then(function () { if (!ctx.over) ctx.refresh(); });
  }

  /* Black's choice: the search's ranking, re-scored for what the aura erases after the move (its own king never
     walks into it, it takes the white king when it can, it prefers to see White's pieces vanish and keep its own) */
  function botPick(ctx, ranked) {
    if (!ranked.length) return null;
    var V = ctx.V, s = find(ctx.state); if (s < 0) return ranked[0];
    var g = ctx.geo, best = null, bv = -Infinity;
    ranked.slice(0, 24).forEach(function (r) {
      var b = r.m.n && r.m.n.b; if (!b) return;
      if (r.m.cap && V.def(r.m.cap.t).royal) { r.v += 1e6; }
      var add = 0, ns = s;
      for (var j = 0; j < b.length; j++) if (b[j] && b[j].t === 'S25') ns = j;
      CM.abilityFx.ring({ geo: g }, ns).forEach(function (j) {
        var q = b[j]; if (!q || q.t === 'S25') return;
        var val = V.def(q.t).royal ? 1e5 : (V.def(q.t).value || 100);
        add += q.c === ctx.human ? val : -val;
      });
      var v = r.v + add;
      if (v > bv) { bv = v; best = r; }
    });
    return best || ranked[0];
  }

  CM.mode({
    id: 'zOxwjTm3cB4',
    title: 'Chess, But [REDACTED]',
    name: 'SCP-2521',
    category: 'Horror Chess',
    description: 'A black silhouette with a red heart stands on e4 and cannot be captured. After every move, every piece on the eight squares around it vanishes, kings included. Every few of Stockfish\'s moves it steps to a new square.',
    how_to_win: 'Capture Stockfish\'s king, or let SCP-2521 erase it. There is no check here: a king can be taken at any time, so keep yours out of reach, and out of the pink squares.',
    player_side: 'white',
    player: { name: 'You', rating: null, avatar: 'assets/modes/uUXev8TPVak/iwantcheckmate.png' },   /* purple king avatar (YouTube still maxres2) */
    opponent: { name: 'Stockfish', rating: 3600, avatar: 'assets/modes/inm7KvllVu0/stockfish.png',   /* "Stockfish (3600)" with the trout avatar (maxres2) */
      tagline: 'Refers to everything by its name.' },
    board: { files: 8, ranks: 8 },
    theme: { light: '#e8d3b4', dark: '#af8464', pieces: 'staunty' },
    pieces: { S25: { name: 'SCP-2521', moves: '', value: 0, blocker: true, capturable: false, img: IMG, neutralGlow: false } },
    setup: { fen: 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR', place: [{ type: 'S25', color: 'n', at: 'e4' }] },
    rules: { check: 'none' },
    bot: { engine: 'search', style: 'best', depth: 4, time_ms: 700 },
    sounds: { 'nn_step': DIR + 'nn_step.mp3', 'nn_vanish': DIR + 'nn_vanish.mp3', 'game-start': 'assets/modes/zOxwjTm3cB4/nn_start.mp3', 'move-self': 'assets/modes/zOxwjTm3cB4/nn_move.mp3', 'move-opponent': 'assets/modes/zOxwjTm3cB4/nn_move_opp.mp3', 'capture': 'assets/modes/zOxwjTm3cB4/nn_capture.mp3', 'move-check': 'assets/modes/zOxwjTm3cB4/nn_check.mp3', 'castle': 'assets/modes/zOxwjTm3cB4/nn_castle.mp3', 'promote': 'assets/modes/zOxwjTm3cB4/nn_promote.mp3', 'victory': 'assets/modes/zOxwjTm3cB4/nn_victory.mp3', 'defeat': 'assets/modes/zOxwjTm3cB4/nn_defeat.mp3', 'draw': 'assets/modes/zOxwjTm3cB4/nn_draw.mp3', 'cine-hit': 'assets/modes/zOxwjTm3cB4/nn_cinehit.mp3', 'jumpscare': 'assets/modes/zOxwjTm3cB4/nn_scare.mp3' },
    hooks: {
      setup: function (ctx) { setLeft(ctx, round(ctx)); },
      afterMove: afterMove,
      botPick: botPick,
      decorate: function (ctx, sq, p) {
        if (p) return null;
        var s = find(ctx.state); if (s < 0) return null;
        return ringOf(ctx, s).indexOf(sq) >= 0 ? { html: '<span class="sq-tint" style="' + AURA + '"></span>' } : null;
      },
      status: function (ctx) {
        var s = find(ctx.state); if (s < 0) return '';
        return 'SCP-2521 is on ' + ctx.name(s) + '. Pieces next to it vanish.';
      }
    },
    source: { research: 'research/modes/zOxwjTm3cB4.json', confidence: 'high', notes: 'Rules from the creator\'s own page iwantcheckmate.com/challenges/scp-2521/ (read 2026-12-06), checked against the video transcript and stills. Only the faint pink zone and the sounds are ours.' }
  });
})();
