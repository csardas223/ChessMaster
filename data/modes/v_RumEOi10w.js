/* Stockfish, But It Loses 100 ELO For Every 1 Point of Material I Lose (video v_RumEOi10w, 10:33, 2026-12-09), by iwantcheckmate.
   Sources: the video's full transcript and YouTube stills (research/modes/v_RumEOi10w.json). iwantcheckmate.com had no page for it
   on 2026-12-09 (the video is played on Chess.com against Fairy Stockfish with a rating limit), so the rules are the narration's.
   What the video does: normal chess, the player is White against Stockfish (3600 Elo, the trout avatar, US flag) and the
   engine's rating drops with every piece the player loses. Rules, each with its source:
   - 0:02-0:24 "for every one point of material I sacrifice, Stockfish loses 100 of its 3600 ELO"; a sacrifice is "an unfavorable trade"
   - 1:27 / 2:09 a rook lost to a bishop drops it 500 (3600 -> 3100 -> 2600 after the second rook); 6:02 Nxd5 recaptured: -300,
     Bxh6 recaptured: -300, the rook taking the bishop: -300; 7:03 a queen for a rook: -900. So the drop is the value of the piece
     the engine takes (P1 N3 B3 R5 Q9), whatever the player took first.
   - 0:34-0:41 a queen for a pawn and a queen for a rook both cost it 900 ELO
   - an even trade is not a sacrifice (1:38 "I only lost two points", the recapture of the bishop is not counted again)
   - the thumbnail's table: d3 pawn 3500 ... bishop -300 3200, rook -500 2700, queen -900 1800
   - 7:22-8:44 at 800 and 600 Elo the engine hangs a queen, a rook and a knight and lets a pawn promote
   INFERRED (flagged): an unfavourable trade is "Black takes a White piece worth more than the piece White just took with the move
   before" (a capture that wins or equals what was lost is not a sacrifice), a king is never counted, a promoted pawn counts as
   the piece it is now, the floor is 100 Elo, and Stockfish is the site's Stockfish 19 at UCI_Elo (1320-3190, full strength above) with the
   Maia nets below 1320 (the video plays Fairy Stockfish; strengths below ~1300 are approximate). The rating shown on the opponent
   card is the live one (the video shows it the same way, "Stockfish (2000)").
   Art: the Stockfish trout avatar is the video's (assets/avatars/stockfish.png), pieces Staunty and the board #f0d8b4 / #b58763
   are the video's (stills maxres2/3). Sources: assets/modes/v_RumEOi10w/source.notes, LICENSES.md. */
(function () {
  var DIR = 'assets/modes/v_RumEOi10w/';
  var START = 3600, FLOOR = 100, lastW = 0, drops = 0, lastDrop = 0;

  function val(V, p) { var d = V.def(p.t); return d.royal ? 0 : Math.round((d.value || 0) / 100); }

  CM.mode({
    id: 'v_RumEOi10w',
    title: 'Stockfish, But It Loses 100 ELO For Every 1 Point of Material I Lose',
    name: 'Stockfish -100',
    category: 'Challenges & Odds',
    description: 'Normal chess against Stockfish at 3600 Elo. Every point of material you give away costs it 100 Elo: lose a rook and it drops 500. Throw enough away and it plays like a beginner.',
    how_to_win: 'Checkmate Stockfish. Lose material in the cheapest way you can, fast, before it punishes you, then win with what is left.',
    player_side: 'white',
    player: { name: 'You', rating: null, avatar: 'assets/modes/uUXev8TPVak/iwantcheckmate.png' },
    opponent: { name: 'Stockfish', rating: START, elo: START, flag: 'us', avatar: 'assets/avatars/stockfish.png',
      tagline: '3600 Elo. It loses 100 for every point of material you give up.' },
    board: { files: 8, ranks: 8 },
    theme: { light: '#f0d8b4', dark: '#b58763', pieces: 'staunty' },
    setup: { fen: 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR' },
    rules: {},
    bot: { engine: 'auto', style: 'elo', time_ms: 600 },
    sounds: { 'sfe_drop': DIR + 'sfe_drop.mp3', 'game-start': 'assets/modes/v_RumEOi10w/sfe_start.mp3', 'move-self': 'assets/modes/v_RumEOi10w/sfe_move.mp3', 'move-opponent': 'assets/modes/v_RumEOi10w/sfe_move_opp.mp3', 'capture': 'assets/modes/v_RumEOi10w/sfe_capture.mp3', 'move-check': 'assets/modes/v_RumEOi10w/sfe_check.mp3', 'castle': 'assets/modes/v_RumEOi10w/sfe_castle.mp3', 'promote': 'assets/modes/v_RumEOi10w/sfe_promote.mp3', 'victory': 'assets/modes/v_RumEOi10w/sfe_victory.mp3', 'defeat': 'assets/modes/v_RumEOi10w/sfe_defeat.mp3', 'draw': 'assets/modes/v_RumEOi10w/sfe_draw.mp3' },   /* v9 per-mode sound set (tools/sfx/modes_v9.py, wire_v9.py) */
    hooks: {
      setup: function (ctx) { lastW = 0; drops = 0; lastDrop = 0; if (ctx && ctx.setOpponent) ctx.setOpponent({ rating: START, elo: START }); },
      afterMove: function (ctx, m, info) {
        var V = ctx.V, v;
        if (info.side === 'w') { lastW = m.cap ? val(V, m.cap) : 0; return null; }
        if (info.side !== 'b' || !m.cap || m.cap.c !== 'w') return null;
        v = val(V, m.cap);
        if (!v || lastW >= v) return null;                        /* an even or winning trade is not a sacrifice */
        var cur = ctx.opponent.elo != null ? ctx.opponent.elo : START, next = Math.max(FLOOR, cur - v * 100);
        if (next === cur) return null;
        lastDrop = cur - next; drops += lastDrop;
        ctx.setOpponent({ rating: next, elo: next });
        ctx.sound('sfe_drop');
        ctx.fx({ type: 'pulse', at: m.t, color: '#e0a458', peak: 0.55, duration_ms: 520 });
        ctx.toast('Stockfish loses ' + lastDrop + ' Elo: now ' + next + '.', 2600);
        return CM.abilityFx.wait(ctx, 380);
      },
      status: function (ctx) {
        var e = ctx && ctx.opponent && ctx.opponent.elo != null ? ctx.opponent.elo : START;
        return drops ? 'Stockfish plays at ' + e + ' Elo (down ' + drops + ').' : 'Stockfish plays at 3600 Elo. Give up material to bring it down.';
      }
    },
    source: { research: 'research/modes/v_RumEOi10w.json', confidence: 'medium', notes: 'Rules from the transcript; the creator has no page for it, so the exact definition of an unfavourable trade and the strength below 1320 are inferred (research JSON).' }
  });
})();
