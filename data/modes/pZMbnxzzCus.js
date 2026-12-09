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
   Look (re-checked 2026-12-09 against 1080p frames of the video, see research/modes/pZMbnxzzCus.json "look"):
   - the dream man is a photo cutout of the man's head and shoulders filling his square edge to edge, on the square's own
     colour (transparent around the head), greyscale with a cool cast; no ring, chip, outline or glow (0:05, 0:28, 1:01, 9:17)
   - a vision is drawn on the foreseen square itself (0:28, d4): the piece standing there is faded and a see-through ghost
     of the foreseen piece (full piece size) lies over it, darkening it; no coloured square. The pink squares and pink
     arrows in the video are the creator's own annotation pen (same pink as his arrows, also on squares with no vision:
     e4 at 0:20, e8/e1/e5 at 2:06), so they are not drawn here
   - a vision comes true as an ordinary move: the piece slides there and its from/to squares get the last-move highlight
     (1:01: h8 and d4), no extra effect
   Art: assets/modes/pZMbnxzzCus/dreamman-piece.png (the piece) and dreamman.png (scare): the video's own head cutout,
   traced from the thumbnail photo (the same photo, matched to the 1080p board frames), framed exactly like the video's
   square; pieces Staunty and the board #f0d8b4 / #b58763 are the video's (thumbnail tile colours measured).
   Sources: assets/modes/pZMbnxzzCus/source.notes, LICENSES.md. */
(function () {
  var DIR = 'assets/modes/pZMbnxzzCus/';
  var NAMES = { K: 'king', Q: 'queen', R: 'rook', B: 'bishop', N: 'knight', P: 'pawn' };
  /* the vision as the video draws it (0:28, d4): the foreseen piece as a full-size see-through ghost over the faded piece on
     the square. Measured from the 1080p frame: the occupant shows at ~0.58 opacity and the ghost darkens what is under it
     like a multiply at ~0.42 (a black rook ghost over a white pawn on a dark square). A white ghost is drawn as a plain
     ~0.42 see-through piece (no in-game frame shows one: inferred, research JSON). */
  var GHOST = 'position:absolute;inset:0;width:100%;height:100%;z-index:2;pointer-events:none;';
  var GHOST_B = GHOST + 'opacity:.42;mix-blend-mode:multiply';
  var GHOST_W = GHOST + 'opacity:.42';
  function css() {
    if (document.getElementById('dm990-css')) return;
    var s = document.createElement('style'); s.id = 'dm990-css';
    s.textContent = '.sq.dm-seen > .pc { opacity: .58; }';
    document.head.appendChild(s);
  }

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
    return AF.wait(ctx, 620).then(function () {
      if (ctx.over) return false;
      ctx.sound('dm_strike');
      if (victim) {
        var got = victim.c === 'w' ? 'b' : 'w';
        (ctx.game.cap[got] = ctx.game.cap[got] || []).push({ t: victim.t, c: victim.c });
        ctx.state.half = 0;
      }
      ctx.move(f, sq);
      ctx.game.last = { f: f, t: sq };                                             /* 1:01: the landing shows as the last move (h8, d4) */
      var q = ctx.at(sq);
      if (q && q.t === 'P' && g.rank(sq) === (q.c === 'w' ? g.ranks : 1)) ctx.set(sq, Object.assign({}, q, { t: 'Q' }));
      var st = ctx.state;
      if (st.ep != null && st.ep >= 0) { st.ep = -1; st.epv = -1; }
      ctx.refresh();
      return AF.wait(ctx, 380).then(function () {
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
    how_to_win: 'Checkmate Stockfish, or take its king. A faded piece with a see-through ghost over it is foreseen: move it away, or put the piece you want taken there. Visions never ask whose piece it is.',
    player_side: 'white',
    player: { name: 'You', rating: null, avatar: 'assets/modes/uUXev8TPVak/iwantcheckmate.png' },   /* purple king avatar (YouTube still) */
    opponent: { name: 'Stockfish', rating: 3600, avatar: 'assets/modes/inm7KvllVu0/stockfish.png',
      tagline: 'Treats the dream man like a brick.' },
    board: { files: 8, ranks: 8 },
    theme: { light: '#f0d8b4', dark: '#b58763', pieces: 'staunty' },
    pieces: { DM: { name: 'The dream man', moves: '', value: 0, blocker: true, capturable: false, img: DIR + 'dreamman-piece.png', neutralGlow: false } },
    setup: { fen: 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR', place: [{ type: 'DM', color: 'n', at: 'e4' }] },
    rules: {},
    bot: { engine: 'search', style: 'best', depth: 4, time_ms: 700 },
    sounds: { 'dm_vision': DIR + 'dm_vision.mp3', 'dm_strike': DIR + 'dm_strike.mp3', 'game-start': 'assets/modes/pZMbnxzzCus/dm_start.mp3', 'move-self': 'assets/modes/pZMbnxzzCus/dm_move.mp3', 'move-opponent': 'assets/modes/pZMbnxzzCus/dm_move_opp.mp3', 'capture': 'assets/modes/pZMbnxzzCus/dm_capture.mp3', 'move-check': 'assets/modes/pZMbnxzzCus/dm_check.mp3', 'castle': 'assets/modes/pZMbnxzzCus/dm_castle.mp3', 'promote': 'assets/modes/pZMbnxzzCus/dm_promote.mp3', 'victory': 'assets/modes/pZMbnxzzCus/dm_victory.mp3', 'defeat': 'assets/modes/pZMbnxzzCus/dm_defeat.mp3', 'draw': 'assets/modes/pZMbnxzzCus/dm_draw.mp3', 'cine-hit': 'assets/modes/pZMbnxzzCus/dm_cinehit.mp3', 'jumpscare': 'assets/modes/pZMbnxzzCus/dm_scare.mp3' },
    hooks: {
      setup: function (ctx) { css(); ctx.setX('dm', { v: [], seen: [] }); },
      afterMove: function (ctx, m, info) { if (info.side !== 'b' || ctx.over) return null; return dreamTurn(ctx, info); },
      decorate: function (ctx, sq, p) {
        var cur = dm(ctx), name = ctx.name(sq), hit = null;
        cur.v.forEach(function (a) { if (a.sq === name) hit = a; });
        if (!hit) return null;
        css();
        return { cls: 'dm-seen', follow: false, html: '<img class="dm-ghost" alt="" draggable="false" src="' + CM.settings.pieceUrl(hit.c, hit.t) + '" style="' + (hit.c === 'b' ? GHOST_B : GHOST_W) + '">' };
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
