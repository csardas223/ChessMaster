/* Chess, But SCP-1875 Is a 4000 ELO Engine (video 3YnsJ9oG6Ds, 13:18, 2026-12-07), by iwantcheckmate.
   Sources: the video's full transcript and YouTube stills (research/modes/3YnsJ9oG6Ds.json). The creator's own playable page was
   NOT published when this was built (iwantcheckmate.com lists no SCP-1875 challenge on 2026-12-07), so the rules come from the
   narration and the engine's behaviour is partly inferred (see INFERRED).
   What the video does: normal chess, the player (White, iwantcheckmate) against SCP-1875 as Black, instead of Stockfish
   (0:16 "instead of the fish having the black pieces, we have SCP-1875"). Two games are lost, then game 2 is won by mate.
   Rules, each with its source:
   - 0:01-0:08 "SCP-1875 plays between 800 ELO and 2500 ELO moves, and sometimes they're over 4,000 ELO": every Black move is
     played at a random strength between 800 and 2500, and now and then it is a move no rating could play
   - 11:08-ish / 8:50 "the average ELO that it plays at is what, like 1450 or something": the strength roll leans low
   - 1:04-1:20 and 5:52-6:12 the over-4000 moves are impossible ones: Black's queen lands on White's rook ("my rook is gone ...
     its queen is on the back rank next to my king", 1:07), and later "one black queen where my rooks are supposed to be"
     (5:52) and "targeted by this pawn that has again 4,000 ELO" (6:07) with mate threatened on b2 from a1: a Black piece
     jumps onto a White rook's square, takes it and sits there
   - the pieces and rules are otherwise ordinary: castling, en passant, promotion to Q/R/B/N, check, mate, stalemate and draws
   INFERRED (flagged, not in the video): how often the over-4000 move comes (6% of Black moves from its second move on; two
   of the ~45 Black moves in the video were such moves) and which piece jumps (the Black piece whose jump onto a White rook
   scores best: material, a pawn reaching the last rank queens, check, the jumper not hanging; a jump that would leave
   Black's own king in check is not made). The creator's real page (when it is up) will replace the inferred parts.
   The jump slides across the board (pieces never teleport on this site) with its own sound and a pulse on both squares.
   Art: assets/modes/3YnsJ9oG6Ds/scp1875.png (avatar) and scp1875-scare.png are cut from the video's own thumbnail
   (maxresdefault: the two SCP faces; tile colours keyed out, largest shape kept, edge softened); pieces Staunty and the board
   #f0d8b4 / #b58763 are the video's (stills maxres1/2). Sources: assets/modes/3YnsJ9oG6Ds/source.notes, LICENSES.md. */
(function () {
  var DIR = 'assets/modes/3YnsJ9oG6Ds/';
  var CHANCE = 0.06, last = { elo: null, glitch: false, ply: -9 };

  function eloRoll() { return Math.round((800 + 1700 * Math.pow(Math.random(), 1.5)) / 10) * 10; }

  /* the over-4000 move: a Black piece jumps onto a White rook; picks the jump that scores best (static, one make + attack test) */
  function glitchMove(ctx) {
    var V = ctx.V, st = ctx.state, b = st.b, geo = ctx.geo, cands = [], best = null, bestS = -1e9;
    var rooks = [], mine = [];
    b.forEach(function (p, i) { if (!p) return; if (p.c === 'w' && p.t === 'R') rooks.push(i); else if (p.c === 'b' && p.t !== 'K') mine.push(i); });
    if (!rooks.length || !mine.length) return null;
    rooks.forEach(function (r) { mine.forEach(function (f) {
      var p = b[f], last_rank = geo.rank(r) === 1, m = { f: f, t: r, p: p.t, c: 'b', cap: b[r] };
      if (p.t === 'P' && last_rank) m.promo = 'Q';
      var n; try { n = V.make(st, m); } catch (e) { return; }
      if (V.inCheck(n, 'b')) return;                               /* never leave its own king in check */
      var s = 500 + (m.promo ? 800 - 100 : 0) + (V.attacked(n, r, 'w') ? -(V.def(p.t).value || 100) : 0) + (V.inCheck(n, 'w') ? 150 : 0) + Math.random() * 40;
      cands.push({ m: m, s: s });
    }); });
    cands.forEach(function (c) { if (c.s > bestS) { bestS = c.s; best = c.m; } });
    return best;
  }

  CM.mode({
    id: '3YnsJ9oG6Ds',
    title: 'Chess, But SCP-1875 Is a 4000 ELO Engine',
    name: 'SCP-1875',
    category: 'Horror Chess',
    description: 'SCP-1875 plays Black at a random strength between 800 and 2500 Elo on every move, and now and then a move no rating could play: a piece jumps onto one of your rooks and takes it.',
    how_to_win: 'Checkmate SCP-1875. Keep your pieces defended, keep your rooks tucked away from its jump, and punish the weak rolls when they come.',
    player_side: 'white',
    player: { name: 'You', rating: null, avatar: 'assets/modes/uUXev8TPVak/iwantcheckmate.png' },   /* purple king avatar (YouTube still maxres2) */
    opponent: { name: 'SCP-1875', rating: '???', flag: 'ru', avatar: DIR + 'scp1875.png',   /* "SCP-1875 (???)" with a Russian flag (maxres2) */
      tagline: 'Between 800 and 2500. Sometimes over 4000.' },
    board: { files: 8, ranks: 8 },
    theme: { light: '#f0d8b4', dark: '#b58763', pieces: 'staunty' },
    setup: { fen: 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR' },
    rules: {},
    bot: { engine: 'search', style: 'best', depth: 4, time_ms: 700 },
    sounds: { 'si_glitch': DIR + 'si_glitch.mp3', 'game-start': DIR + 'si_start.mp3', 'move-self': DIR + 'si_move.mp3', 'move-opponent': DIR + 'si_move_opp.mp3', 'capture': DIR + 'si_capture.mp3', 'move-check': DIR + 'si_check.mp3', 'castle': DIR + 'si_castle.mp3', 'promote': DIR + 'si_promote.mp3', 'victory': DIR + 'si_victory.mp3', 'defeat': DIR + 'si_defeat.mp3', 'draw': DIR + 'si_draw.mp3', 'cine-hit': DIR + 'si_cinehit.mp3', 'jumpscare': DIR + 'si_scare.mp3' },   /* v9 per-mode sound set (tools/sfx/modes_v9.py, wire_v9.py) */
    hooks: {
      setup: function () { last = { elo: null, glitch: false, ply: -9 }; },
      botPick: function (ctx, L) {
        var ply = ctx.state.ply;
        if (ctx.state.turn !== 'b') return null;
        /* the king is always taken when it hangs (any strength) */
        var kc = L.filter(function (x) { var m = x.m || x; return m.cap && ctx.V.def(m.cap.t).royal; });
        if (kc.length) { last = { elo: 4000, glitch: false, ply: ply }; return kc[0]; }
        if (ply >= 2 && Math.random() < CHANCE) {
          var g = glitchMove(ctx);
          if (g) { last = { elo: 4000, glitch: true, ply: ply, to: g.t, from: g.f }; return g; }
        }
        var e = eloRoll(); last = { elo: e, glitch: false, ply: ply };
        return CM.bot.pickByStrength(L, CM.bot.eloStrength(e));
      },
      afterMove: function (ctx, m, info) {
        if (info.side !== 'b' || !last.glitch || ctx.over) return null;
        var AF = CM.abilityFx; last.glitch = false;
        ctx.sound('si_glitch');
        ctx.fx({ type: 'pulse', at: m.f, color: '#d9d2c4', peak: 0.5, duration_ms: 520 });
        return AF.wait(ctx, 520).then(function () {
          ctx.fx({ type: 'pulse', at: m.t, color: '#e8dcc4', peak: 0.7, duration_ms: 620 });
          ctx.toast('Over 4000 Elo: SCP-1875 jumped onto your rook.', 2600);
          return AF.wait(ctx, 300);
        });
      },
      status: function () {
        if (last.elo == null) return 'SCP-1875 plays Black between 800 and 2500 Elo.';
        return last.elo >= 4000 ? 'Its last move was over 4000 Elo.' : 'Its last move was played at about ' + last.elo + ' Elo.';
      }
    },
    source: { research: 'research/modes/3YnsJ9oG6Ds.json', confidence: 'medium', notes: 'Rules from the transcript; the creator\'s page was not up on 2026-12-07, so the over-4000 move (how often, which piece) is inferred (research JSON).' }
  });
})();
