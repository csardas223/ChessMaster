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
   Effects (2026-12-09, owner: "not video accurate"; matched to 1080p60 frames of the video and the site's game.js/CSS):
   - an erased piece first lands (its slide finishes), then shrinks to nothing on its square: scale 1 -> 0, 300 ms, linear,
     no fade, tint or flash (video 2:15.600-2:15.900 = 18 frames; site resolveAura); one-shot fx `vanish`
   - Noname's hop is a quick ~100 ms glide of one square (video: 5-7 frames at 60 fps, three hops measured), and the
     pieces around its new square are gone the frame it arrives, no shrink (video 2:38; the site's roam() shrinks them)
   - no aura drawn on the board: the 8 squares around it are plain in every gameplay frame (the pink 3x3 of still maxres1 is
     the explainer graphic, not the game). Until 2026-12-09 a faint pink zone was drawn here; removed
   - a king under attack sits on a flat red square, both colours (video 5:18, maxres2 g1; site render() .check)
   - the lost king's square turns red and the site's confetti (fx `kingburst`, 28 flecks, 0.8 s) bursts from it (video
     5:48.633-5:49.500, site burstKingConfetti); no caption, slow motion, vignette or jumpscare: the horror cinema layer is
     off for this mode (js/fx/horror-cine.js REG `video: 1`), since the video has none of it (no title card either)
   - last-move olive rgba(198,220,71,.5), selected square rgba(255,70,230,.2) and squares #ecd3b2 / #b58466 solved from the
     frames (theme.hl / theme.sel); legal-move dots 22 % rgba(45,45,45,.48) and the capture ring 8 % in, ~5 % thick, same grey (3:32 frame, the creator's game.css)
   INFERRED: a king captured by a move or erased bursts and turns red the same way. The video's game ends on a back-rank mate
   (rook d1-d8; the king vanishes on a8, the rook stays on d8: the site's old 'mate' finish); the creator's current page has no
   mate and this mode follows it, so the same look is shown on the square where a king is taken or erased.
   The sounds (CC0, nobody has listened) are ours.
   Art: assets/modes/zOxwjTm3cB4/noname.png is the creator's own silhouette (iwantcheckmate.com/challenges/scp-2521/noname.png,
   2000 px RGBA, downscaled to 512, nothing else changed; the same drawing as the thumbnail and the stills); pieces Staunty, the
   set the site and the video use; board colours above. source.notes, LICENSES.md. */
(function () {
  var DIR = 'assets/modes/zOxwjTm3cB4/';
  var IMG = DIR + 'noname.png';
  /* the video's red square under a king that is attacked (both kings at once at 5:18) and under the king that was lost
     (a8 at 5:48): sampled from the 1080p frames, rgba(255,20,40,.5) over #ecd3b2 gives the video's #f8726d */
  var RED = 'background:rgba(255,20,40,.5)';
  /* the capture ring of the video's 3:32 frame (f7 under the g5 knight): a ring inside the square, outer edge 8 % in, about
     5 % of a square thick, the dots' grey (the creator's game.css .cell.capture: inset 8 %, 7 px border, rgba(45,45,45,.48)).
     The board's own ring sits outside the circle its ::after is clipped to, so before 2026-12-09 nothing showed here */
  var CAP = 'radial-gradient(circle closest-side, transparent 74%, rgba(45,45,45,.48) 75%, rgba(45,45,45,.48) 83.5%, transparent 84.5%)';

  function find(st) { for (var i = 0; i < st.b.length; i++) if (st.b[i] && st.b[i].t === 'S25') return i; return -1; }
  function S(ctx) { return (ctx.state.x && ctx.state.x.s25) || { n: 0 }; }
  function left(ctx) { return S(ctx).n || 0; }
  function setLeft(ctx, n) { ctx.setX('s25', Object.assign({}, S(ctx), { n: n })); }
  function round(ctx) { return 2 + ctx.random(4); }   /* the site: 2 + floor(random * 4) = 2..5 Black moves */
  function ringOf(ctx, s) { return CM.abilityFx.ring(ctx, s); }
  function victims(ctx, s) { return ringOf(ctx, s).filter(function (j) { var q = ctx.at(j); return q && q.t !== 'S25'; }); }
  /* how long the board's own slide takes, so an erase starts when the piece has landed (video 2:15: the pawn slides onto
     d4 and only then shrinks; before 2026-12-09 it was removed before its slide and never seemed to arrive) */
  function landed(ctx) { return CM.abilityFx.wait(ctx, (CM.settings.animMs() || 0) + 10); }

  /* the end of a game: the lost king's square turns red and the site's confetti bursts from it (video 5:48: the king is
     gone in one frame, the square is red, the flecks fly for ~0.8 s); the game-over card follows after its usual 0.7 s */
  function kingDown(ctx, squares) {
    ctx.setX('s25', Object.assign({}, S(ctx), { lost: squares.slice() }));
    squares.forEach(function (j) { ctx.fx({ type: 'kingburst', at: j }); });
    ctx.refresh({ instant: true });
  }

  /* every piece around Noname goes at once; kings that go lose. After a move each one shrinks to nothing on its square
     (scale 1 -> 0, 300 ms, linear: site resolveAura(), video 2:15.600-2:15.900 = 18 frames at 60 fps). After Noname's own
     hop they are simply gone the frame it arrives (video 2:38: e4 and e5 full one frame, empty the next), so `quick` skips
     the shrink */
  function aura(ctx, quick) {
    var s = find(ctx.state); if (s < 0 || ctx.over) return Promise.resolve();
    var vic = victims(ctx, s); if (!vic.length) return Promise.resolve();
    var V = ctx.V, lost = {}, kings = [], imgs = vic.map(function (j) { var p = ctx.at(j); if (V.def(p.t).royal) { lost[p.c] = true; kings.push(j); } return CM.settings.pieceUrl(p.c, p.t); });
    vic.forEach(function (j) { ctx.remove(j); });
    if (ctx.state.half != null) ctx.state.half = 0;
    if (ctx.state.ep != null && ctx.state.ep >= 0) { ctx.state.ep = -1; ctx.state.epv = -1; }
    ctx.sound('nn_vanish');
    var fx = quick ? [] : vic.map(function (j, k) { return ctx.fx({ type: 'vanish', at: j, piece: imgs[k], duration_ms: 300 }); });
    /* the result is set now (the board's own check would call it a capture); its red square and burst wait for the shrink */
    if (kings.length) ctx.game.over = lost.w && lost.b ? { w: 'd', why: 'SCP-2521 erased both kings' }
      : { w: lost.w ? 'b' : 'w', why: 'SCP-2521 erased the ' + (lost.w ? 'white' : 'black') + ' king' };
    ctx.refresh({ instant: true });
    return Promise.all(fx).then(function () { if (kings.length) kingDown(ctx, kings); });
  }

  /* one king step to a random empty neighbour (site roam(): straight after Black's move and its erase). The video's hops
     are quick glides: 5, 5 and 7 frames at 60 fps from leaving the square to sitting on the next (2:38 c4 -> d4, 4:41
     d5 -> c5, 5:24), so ~100 ms ease-out here, not the board's 200 ms; then the aura clears the new neighbours at once */
  function roam(ctx) {
    var s = find(ctx.state); if (s < 0 || ctx.over) return Promise.resolve();
    var free = ringOf(ctx, s).filter(function (j) { return !ctx.at(j); });
    if (!free.length) return Promise.resolve();
    var to = ctx.pick(free);
    ctx.sound('nn_step');
    return Promise.resolve(ctx.fx({ type: 'slide', moves: [{ f: s, t: to }], duration_ms: 100, easing: 'cubic-bezier(.22,.61,.36,1)' })).then(function () {
      if (ctx.over) return;
      ctx.move(s, to); ctx.refresh({ instant: true });
      return aura(ctx, true);
    });
  }

  function afterMove(ctx, m, info) {
    if (ctx.over || find(ctx.state) < 0) return null;
    /* a king taken by a move ends the game at once (site commit(): no erase, no hop); its square bursts like the video's */
    if (m && m.cap && ctx.V.def(m.cap.t).royal) return landed(ctx).then(function () { kingDown(ctx, [m.t]); });
    return (m ? landed(ctx) : Promise.resolve()).then(function () { return aura(ctx); }).then(function () {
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

  /* red under a king while it is attacked (the site's render() marks both colours; there is no check rule, so it is only a
     warning) and, once the game is over, under the square the king was lost on */
  function decorate(ctx, sq, p) {
    var st = ctx.state, V = ctx.V, red = false;
    if (ctx.over) red = (S(ctx).lost || []).indexOf(sq) >= 0;
    else if (p && p.c !== 'n' && V.def(p.t).royal) red = V.royalAttacked(st, sq, p.c);
    return red ? { html: '<span class="sq-tint" style="' + RED + '"></span>', follow: false } : null;
  }

  CM.mode({
    id: 'zOxwjTm3cB4',
    title: 'Chess, But [REDACTED]',
    name: 'SCP-2521',
    category: 'Horror Chess',
    description: 'A black silhouette with a red heart stands on e4 and cannot be captured. After every move, every piece on the eight squares around it vanishes, kings included. Every few of Stockfish\'s moves it steps to a new square.',
    how_to_win: 'Capture Stockfish\'s king, or let SCP-2521 erase it. There is no check here: a king can be taken at any time, so keep yours out of reach, and never next to SCP-2521.',
    player_side: 'white',
    player: { name: 'You', rating: null, avatar: 'assets/modes/uUXev8TPVak/iwantcheckmate.png' },   /* purple king avatar (YouTube still maxres2) */
    opponent: { name: 'Stockfish', rating: 3600, avatar: 'assets/modes/inm7KvllVu0/stockfish.png',   /* "Stockfish (3600)" with the trout avatar (maxres2) */
      tagline: 'Refers to everything by its name.' },
    board: { files: 8, ranks: 8 },
    theme: { light: '#ecd3b2', dark: '#b58466', hl: 'rgba(198,220,71,.5)', sel: 'rgba(255,70,230,.2)', dot: 'rgba(45,45,45,.48)', dotSize: '22%', cap: CAP, pieces: 'staunty' },   /* squares, last-move olive and the selected square's magenta wash, solved from light + dark squares of the 1080p60 frames (2:38, 3:32 g5, 5:48 d1); legal dots as the video's 3:32 frame (22 %, #998b79 on light = rgba(45,45,45,.48), the creator's game.css) */
    pieces: { S25: { name: 'SCP-2521', moves: '', value: 0, blocker: true, capturable: false, img: IMG, neutralGlow: false } },
    setup: { fen: 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR', place: [{ type: 'S25', color: 'n', at: 'e4' }] },
    rules: { check: 'none' },
    bot: { engine: 'search', style: 'best', depth: 4, time_ms: 700 },
    sounds: { 'nn_step': DIR + 'nn_step.mp3', 'nn_vanish': DIR + 'nn_vanish.mp3', 'game-start': 'assets/modes/zOxwjTm3cB4/nn_start.mp3', 'move-self': 'assets/modes/zOxwjTm3cB4/nn_move.mp3', 'move-opponent': 'assets/modes/zOxwjTm3cB4/nn_move_opp.mp3', 'capture': 'assets/modes/zOxwjTm3cB4/nn_capture.mp3', 'move-check': 'assets/modes/zOxwjTm3cB4/nn_check.mp3', 'castle': 'assets/modes/zOxwjTm3cB4/nn_castle.mp3', 'promote': 'assets/modes/zOxwjTm3cB4/nn_promote.mp3', 'victory': 'assets/modes/zOxwjTm3cB4/nn_victory.mp3', 'defeat': 'assets/modes/zOxwjTm3cB4/nn_defeat.mp3', 'draw': 'assets/modes/zOxwjTm3cB4/nn_draw.mp3', 'cine-hit': 'assets/modes/zOxwjTm3cB4/nn_cinehit.mp3', 'jumpscare': 'assets/modes/zOxwjTm3cB4/nn_scare.mp3' },
    hooks: {
      setup: function (ctx) { setLeft(ctx, round(ctx)); },
      afterMove: afterMove,
      botPick: botPick,
      decorate: decorate,
      status: function (ctx) {
        var s = find(ctx.state); if (s < 0) return '';
        return 'SCP-2521 is on ' + ctx.name(s) + '. Pieces next to it vanish.';
      }
    },
    source: { research: 'research/modes/zOxwjTm3cB4.json', confidence: 'high', notes: 'Rules from the creator\'s own page iwantcheckmate.com/challenges/scp-2521/ (read 2026-12-06), checked against the video transcript and stills. Effects matched to 1080p60 frames of the video on 2026-12-09 (erase, hop, end). Only the sounds are ours.' }
  });
})();
