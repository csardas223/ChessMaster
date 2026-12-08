/* Chess, But the Man Is Dreaming About Your Death (SCP-990, video pZMbnxzzCus, 9:59, 2026-12-08), by iwantcheckmate.
   Sources: the video's full transcript and YouTube stills (research/modes/pZMbnxzzCus.json). The creator's own playable page was
   NOT published when this was built (iwantcheckmate.com lists no SCP-990 challenge on 2026-12-08), so the rules come from the
   narration and the staging is partly inferred (see INFERRED). Re-check the site daily.
   What the video does: normal chess vs Stockfish (White vs the fish), with one neutral piece, "the dream man" (SCP-990), on e4
   (0:14-0:20). One game is shown and won (the fish's king is taken at 9:15).
   Rules, each with its source:
   - 0:02-0:08 "SCP-990 predicts how any adjacent piece will be captured, and it always comes true": a piece next to the dream
     man gets a vision of the piece that will capture it
   - 0:20-0:30 "were I to place one of my pieces adjacent to him, and assuming he's still next to it on the next turn, he will
     have a vision": a piece must still be standing next to him on the following turn to be foreseen
   - 0:28-0:37 "one of black's rooks will end up on that d4 pawn": the vision names a TYPE of the other colour ("one of black's
     rooks") and the SQUARE; on the dream man's next turn a piece of that type lands on that square and captures what stands
     there; it is guaranteed (0:49-0:54 "guaranteed to get captured on the next turn by a black rook")
   - 1:06-1:21 "allow one of my own knights to capture my own pawn": the square is what is foreseen, not the piece: whatever
     stands there when the time comes is taken, even the foreseer's own piece; 7:54 "I'm just going to sack the rook"
   - 1:20-1:30, 1:48 "now it would be the dream man's turn": the dream man takes a turn after each full round (Black's move)
   - 0:31-0:40 a piece that arrives by a vision, next to the dream man, is foreseen again at once (the rook that took d4 is
     "captured by one of my white knights")
   - 1:50-2:10 "that kings can be captured basically as a fallback so that if anything weird happens with the mechanic of the dream
     man, you can ultimately capture a king": kings can be taken, but a move that leaves your king in check is still illegal
     ("it wouldn't actually allow me to play bishop takes f7 because my king would still be in check")
   - 4:40-5:00 the fish treats the dream man "the way Fairy-Stockfish would treat a brick": an immovable, uncapturable piece in
     the way, and each position is a new position to it (it does not foresee visions: the built-in search plays Black)
   - 3:35, 6:20 a piece on the board when a vision resolves is the one that moves, sliding in from wherever it stands
   - normal chess otherwise: castling, en passant, promotion Q/R/B/N, check, mate, stalemate and draws
   INFERRED (flagged, not in the video): (1) which piece type is foreseen: uniformly random over the types the other colour still
   has (the video shows a rook, a knight, the king, a pawn, a queen, a bishop); (2) when the vision appears: at the dream man's
   turn after Black's move, for a piece that stood next to him at the previous dream turn too (or just landed by a vision);
   (3) several of the video's visions name squares that are NOT next to e4 (for example the king landing on f6 at 1:25): how those
   are chosen is not explained, so only squares next to the dream man are foreseen here; (4) a pawn that lands on its last rank
   queens. The creator's real page (when it is up) will replace the inferred parts.
   Visions are drawn the way the video's stills (maxres1/2) draw them: the foreseen square in pink and every piece of the foreseen
   kind in a lighter pink (both black rooks, still maxres1), plus a ghost of the foreseen piece in the corner of its square. The landing slides across the board (pieces
   never teleport on this site) with its own sound and a pulse on both squares.
   Art: assets/modes/pZMbnxzzCus/dreamman-chip.png (the piece) and dreamman.png (scare) are cut from the video's own thumbnail
   (maxresdefault: the dream man's face; tile colours keyed out, largest shape kept, edge softened; the chip is a round crop of
   the face); pieces Staunty and the board #f0d8b4 / #b58763 are the video's (thumbnail tile colours measured).
   Sources: assets/modes/pZMbnxzzCus/source.notes, LICENSES.md. */
(function () {
  var DIR = 'assets/modes/pZMbnxzzCus/';
  var NAMES = { K: 'king', Q: 'queen', R: 'rook', B: 'bishop', N: 'knight', P: 'pawn' };
  var GHOST = 'position:absolute;right:1%;top:1%;width:54%;height:54%;opacity:.9;z-index:3;pointer-events:none;filter:drop-shadow(0 0 3px rgba(190,235,222,.9)) drop-shadow(0 0 1px #0a1a18)';
  var TINT = 'background:rgba(226,74,196,.50);box-shadow:inset 0 0 0 2px rgba(255,150,230,.55)';      /* the video's pink: the square that is foreseen */
  var HOLD = 'background:rgba(226,74,196,.34)';                                                         /* the video also pinks every piece that could be the one (both rooks, 0:28) */
  var CHIP = 'position:absolute;inset:6% 6%;border-radius:50%;box-shadow:0 0 0 2px #cfe4dc,0 0 12px rgba(160,220,205,.45);pointer-events:none;z-index:0';

  function find(st) { for (var i = 0; i < st.b.length; i++) if (st.b[i] && st.b[i].t === 'DM') return i; return -1; }
  function dm(ctx) { var x = ctx.state.x && ctx.state.x.dm; return x || { v: [], seen: [] }; }
  function ringOf(ctx, s) { return CM.abilityFx.ring(ctx, s); }
  function key(ctx, j) { var p = ctx.at(j); return p ? ctx.name(j) + p.c + p.t : ''; }
  function other(c) { return c === 'w' ? 'b' : 'w'; }
  function label(c, t) { return (c === 'w' ? 'white ' : 'black ') + NAMES[t]; }

  /* squares of every piece of colour c and type t (the dream man is neutral and never counts) */
  function holders(ctx, c, t) { var o = []; ctx.state.b.forEach(function (p, i) { if (p && p.c === c && p.t === t) o.push(i); }); return o; }
  function types(ctx, c) { var seen = {}, o = []; ctx.state.b.forEach(function (p) { if (p && p.c === c && !seen[p.t]) { seen[p.t] = 1; o.push(p.t); } }); return o; }

  /* the vision lands: a piece of that type, of that colour, slides to the square and takes what is there */
  function land(ctx, vis) {
    var AF = CM.abilityFx, V = ctx.V, g = ctx.geo, sq = ctx.sq(vis.sq);
    var from = holders(ctx, vis.c, vis.t).filter(function (j) { return j !== sq; });
    if (!from.length) return Promise.resolve(false);
    var f = ctx.pick(from), victim = ctx.at(sq);
    if (victim && victim.t === 'DM') return Promise.resolve(false);
    return AF.wait(ctx, 240).then(function () {
      ctx.fx({ type: 'pulse', at: sq, color: '#bfe6dc', peak: 0.55, duration_ms: 520 });
      return AF.wait(ctx, 380);
    }).then(function () {
      if (ctx.over) return false;
      ctx.sound('dm_strike');
      if (victim) {
        var got = victim.c === 'w' ? 'b' : 'w';
        (ctx.game.cap[got] = ctx.game.cap[got] || []).push({ t: victim.t, c: victim.c });
        ctx.state.half = 0;
      }
      ctx.move(f, sq);
      var q = ctx.at(sq);
      if (q && q.t === 'P' && g.rank(sq) === (q.c === 'w' ? g.ranks : 1)) ctx.set(sq, Object.assign({}, q, { t: 'Q' }));
      var st = ctx.state;
      if (st.ep != null && st.ep >= 0) { st.ep = -1; st.epv = -1; }
      ctx.refresh();
      return AF.wait(ctx, 380).then(function () {
        ctx.fx({ type: 'pulse', at: f, color: '#bfe6dc', peak: 0.35, duration_ms: 420 });
        if (victim && V.def(victim.t).royal) {
          ctx.endGame(victim.c === 'w' ? 'b' : 'w', 'The dream man foresaw the ' + (victim.c === 'w' ? 'white' : 'black') + ' king taken');
          return false;
        }
        return true;
      });
    });
  }

  /* the dream man's turn: every vision from earlier turns comes true, then the pieces beside him are foreseen */
  function dreamTurn(ctx, info) {
    var AF = CM.abilityFx, s = find(ctx.state); if (s < 0 || ctx.over) return null;
    var cur = dm(ctx), due = cur.v.slice(), chain = Promise.resolve(), arrived = {};
    due.forEach(function (vis) {
      chain = chain.then(function () {
        if (ctx.over) return;
        return land(ctx, vis).then(function (ok) { if (ok) arrived[vis.sq] = 1; });
      });
    });
    return chain.then(function () {
      if (ctx.over) return;
      var left = [], seen = [], added = [], b = ctx.state.b;
      ringOf(ctx, s).forEach(function (j) {
        var p = ctx.at(j); if (!p || p.t === 'DM') return;
        var nm = ctx.name(j), k = key(ctx, j); seen.push(k);
        if (cur.seen.indexOf(k) < 0 && !arrived[nm]) return;                     /* it must have stood there at the last turn too, or just landed */
        var ts = types(ctx, other(p.c)); if (!ts.length) return;
        var t = ctx.pick(ts); added.push({ sq: nm, c: other(p.c), t: t });
      });
      ctx.setX('dm', { v: added, seen: seen });
      if (!added.length) return;
      ctx.sound('dm_vision');
      ctx.refresh({ instant: true });
      added.forEach(function (a) { ctx.fx({ type: 'pulse', at: ctx.sq(a.sq), color: '#bfe6dc', peak: 0.5, duration_ms: 700 }); });
      ctx.toast('The dream man has a vision: a ' + added.map(function (a) { return label(a.c, a.t) + ' lands on ' + a.sq; }).join(', a ') + '.', 3200);
      return AF.wait(ctx, 650);
    }).then(function () {
      if (ctx.over) return;
      var foe = ctx.V.opp(ctx.state.turn);
      if (ctx.state.turn === ctx.human && ctx.V.inCheck(ctx.state, foe)) ctx.toast('A vision opened a line: the Stockfish king is in check. Take it!', 2600);
      ctx.refresh();
    });
  }

  CM.mode({
    id: 'pZMbnxzzCus',
    title: 'Chess, But the Man Is Dreaming About Your Death',
    name: 'SCP-990',
    category: 'Horror Chess',
    description: 'A neutral dream man stands on e4 and cannot be captured. Any piece that stays next to him is foreseen being captured, and after Black\'s next move the vision comes true: a piece of the foreseen kind lands on that square and takes whatever is there.',
    how_to_win: 'Checkmate Stockfish, or take its king. Watch the ghost pieces in the corners of squares: move away, or put the piece you want taken there. Visions never ask whose piece it is.',
    player_side: 'white',
    player: { name: 'You', rating: null, avatar: 'assets/modes/uUXev8TPVak/iwantcheckmate.png' },   /* purple king avatar (YouTube still) */
    opponent: { name: 'Stockfish', rating: 3600, avatar: 'assets/modes/inm7KvllVu0/stockfish.png',
      tagline: 'Treats the dream man like a brick.' },
    board: { files: 8, ranks: 8 },
    theme: { light: '#f0d8b4', dark: '#b58763', pieces: 'staunty' },
    pieces: { DM: { name: 'The dream man', moves: '', value: 0, blocker: true, capturable: false, img: DIR + 'dreamman-chip.png', neutralGlow: false } },
    setup: { fen: 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR', place: [{ type: 'DM', color: 'n', at: 'e4' }] },
    rules: {},
    bot: { engine: 'search', style: 'best', depth: 4, time_ms: 700 },
    sounds: { 'dm_vision': DIR + 'dm_vision.mp3', 'dm_strike': DIR + 'dm_strike.mp3', 'game-start': 'assets/modes/pZMbnxzzCus/dm_start.mp3', 'move-self': 'assets/modes/pZMbnxzzCus/dm_move.mp3', 'move-opponent': 'assets/modes/pZMbnxzzCus/dm_move_opp.mp3', 'capture': 'assets/modes/pZMbnxzzCus/dm_capture.mp3', 'move-check': 'assets/modes/pZMbnxzzCus/dm_check.mp3', 'castle': 'assets/modes/pZMbnxzzCus/dm_castle.mp3', 'promote': 'assets/modes/pZMbnxzzCus/dm_promote.mp3', 'victory': 'assets/modes/pZMbnxzzCus/dm_victory.mp3', 'defeat': 'assets/modes/pZMbnxzzCus/dm_defeat.mp3', 'draw': 'assets/modes/pZMbnxzzCus/dm_draw.mp3', 'cine-hit': 'assets/modes/pZMbnxzzCus/dm_cinehit.mp3', 'jumpscare': 'assets/modes/pZMbnxzzCus/dm_scare.mp3' },
    hooks: {
      setup: function (ctx) { ctx.setX('dm', { v: [], seen: [] }); },
      afterMove: function (ctx, m, info) { if (info.side !== 'b' || ctx.over) return null; return dreamTurn(ctx, info); },
      decorate: function (ctx, sq, p) {
        var cur = dm(ctx), name = ctx.name(sq), hit = null, cand = false;
        cur.v.forEach(function (a) { if (a.sq === name) hit = a; if (p && p.c === a.c && p.t === a.t) cand = true; });
        var s = find(ctx.state);
        var html = '';
        if (s === sq) html += '<span class="dm-ring" style="' + CHIP + '"></span>';
        if (cand && !hit) html += '<span class="sq-tint" style="' + HOLD + '"></span>';
        if (hit) html += '<span class="sq-tint" style="' + TINT + '"></span><img class="dm-ghost" alt="" draggable="false" src="' + CM.settings.pieceUrl(hit.c, hit.t) + '" style="' + GHOST + '">';
        return html ? { html: html } : null;
      },
      status: function (ctx) {
        var cur = dm(ctx), s = find(ctx.state);
        if (s < 0) return '';
        if (!cur.v.length) return 'The dream man is on ' + ctx.name(s) + '. Stay beside him and he will foresee you.';
        return 'Foreseen: ' + cur.v.map(function (a) { return label(a.c, a.t) + ' on ' + a.sq; }).join(', ') + '.';
      }
    },
    source: { research: 'research/modes/pZMbnxzzCus.json', confidence: 'medium', notes: 'Rules from the transcript; the creator\'s page was not up on 2026-12-08, so the vision timing and which type is foreseen are inferred (research JSON).' }
  });
})();
