/* Chess, But SCP-2852 is Everybody and Nobody at Once (video OMs99DNAEHg, 26:58, 2026-12-05), by iwantcheckmate.
   Sources: the video's full transcript and YouTube stills (research/modes/OMs99DNAEHg.json). The creator's own playable
   page was NOT published when this was built (iwantcheckmate.com lists no SCP-2852 challenge on 2026-12-05; the video says
   "you can go play this yourself on iwantcheckmate.com"), so there is no site code to read: the rules below come from the
   narration alone, and the per-square form table is partly inferred (see INFERRED). Re-check the site on later days.
   What the video does: normal chess vs Stockfish (3600), White vs Black engine, with one neutral piece, the "John Doe"
   (SCP-2852), on e4 (0:18-0:25). It blends in by becoming "the most likely non-pawn piece to sit on a given square" and
   changes form as it moves (0:01-0:15). Five games are shown (lost, lost, lost, lost, won by mate).
   Rules, each with its source:
   - John Doe starts on e4 as a black knight (0:27 "the most common non-pawn piece to sit on the E4 square
     is the knight"; 0:48 "the D2 and F2 pawn are both under attack", so the knight is black)
   - it is not capturable (3:18 "the SCP is not capturable") and sits in the way: nothing lands on it and lines run into
     it (7:40 "John Doe moving in the line of sight to block and then moving out of the way later"; 4:55 a discovered attack "by way of John Doe")
   - it moves once after each of Stockfish's moves (0:55-1:05, 2:09-2:17: every John Doe move follows the engine's), at
     random ("the SCP does move around completely randomly", 0:37), as the piece it currently is (1:17 a white king "has
     eight different squares", 1:39 on e1 "reduced to five"); a sliding form is stopped by the first piece in its way
   - it captures anything: either colour, its own side's pieces, kings (8:33 "capturing the pawn the fish just placed",
     23:20 "targeting its own pieces", 3:24 "Oh, I get captured by the SCP"; 22:17 "will this knight ever take the king");
     capturing a king ends the game for the king's side (5:23 "Take the king. Maybe ends the game"; game 1 was lost this way, 3:24)
   - after it lands it becomes the most common non-pawn piece of that square, colour included (4:42 "because now it's on
     the black side of the board, it turns into a black knight"; 5:30 "retreat to C4, turning back into a white knight";
     5:31 "the color change is more so indicative of what the most likely piece to be on that square would be"; 1:07 f2 is
     a white king, 1:31 e1 a white king, 2:14 it takes a bishop on f1 "remaining a white king"; 11:43 "most squares
     just turn into knights"). It captures as the form it HAD, then changes into the form of the square it took
   - its attacks are not check: a king can stand on a square it attacks (5:16 "it's possible to just take the black king
     on the next turn"); normal check and checkmate otherwise, and a discovered line John Doe opens is a real check,
     so the side to move can take the king (6:43 "John Doe moves out of the way, I win the king")
   - normal chess otherwise: castling, en passant, promotion to Q/R/B/N, stalemate and draws as usual
   INFERRED (flagged, not in the video): the table. The video names only some squares: e4 black knight, f2 / e1 / f1 white
   king, c2 white queen, e6 black bishop, b5 black / c4 white / b8 / c6 black knights, and says most squares are knights.
   Every other square is a knight here, white up to the c/d files on rank 4 and below, black from the e file on rank 4
   up (rank 4 had e4 black and c4 white). The creator's real table (his page is not up) will replace it. The drawing: the
   form is drawn as the Staunty piece it has become (the video draws it as a plain piece: "blends in"), and a small
   round portrait chip marks it on the board (ours, so a phone player can find it; the video leaves it unmarked).
   Art: assets/modes/OMs99DNAEHg/john-doe.png is the bust cut from the video's thumbnail (maxresdefault, flat tile
   colours keyed out, edges eroded and softened), john-doe-face.png its round chip crop; pieces Staunty (the site's and the
   video's set); board #f0d8b4 / #b58763 from the stills (maxresdefault tile colours measured). Sources: assets/modes/OMs99DNAEHg/source.notes, LICENSES.md. */
(function () {
  var DIR = 'assets/modes/OMs99DNAEHg/';
  var NAMES = { K: 'king', Q: 'queen', R: 'rook', B: 'bishop', N: 'knight' };
  var LINES = { B: [[1, 1], [-1, 1], [1, -1], [-1, -1]], R: [[1, 0], [-1, 0], [0, 1], [0, -1]] };
  LINES.Q = LINES.B.concat(LINES.R);
  var KING = LINES.Q, KNIGHT = [[1, 2], [2, 1], [-1, 2], [-2, 1], [1, -2], [2, -1], [-1, -2], [-2, -1]];
  /* the form a square makes of it, rank 8 down to rank 1, files a to h (see INFERRED above) */
  var TABLE = ['bN bN bN bN bN bN bN bN', 'bN bN bN bN bN bN bN bN', 'bN bN bN bN bB bN bN bN', 'bN bN bN bN bN bN bN bN',
    'wN wN wN wN bN bN bN bN', 'wN wN wN wN wN wN wN wN', 'wN wN wQ wN wN wK wN wN', 'wN wN wN wN wK wK wN wN'].map(function (r) { return r.split(' '); });
  function formAt(g, s) { return TABLE[g.ranks - g.rank(s)][g.col(s)] || 'wN'; }
  function formName(f) { return (f[0] === 'w' ? 'white ' : 'black ') + NAMES[f[1]]; }
  function formImg(f) { return 'assets/pieces/staunty/' + f + '.svg?jd'; }   /* the query keeps the board's slide matcher from pairing John Doe with a same-looking piece */

  function find(st) { for (var i = 0; i < st.b.length; i++) if (st.b[i] && st.b[i].t === 'JD') return i; return -1; }
  function form(p) { return (p && p.ab) || 'bN'; }

  /* its moves: the form's moves from its square, onto an empty square or ANY piece (either colour, kings too) */
  function jdMoves(ctx, s) {
    var g = ctx.geo, b = ctx.state.b, t = form(b[s])[1], out = [];
    var open = function (j) { return j >= 0 && !(b[j] && b[j].t === 'JD'); };
    if (t === 'N' || t === 'K') {
      (t === 'N' ? KNIGHT : KING).forEach(function (d) { var j = g.step(s, d[0], d[1]); if (open(j)) out.push(j); });
    } else {
      LINES[t].forEach(function (d) { var j = g.step(s, d[0], d[1]); while (j >= 0) { if (b[j]) { out.push(j); break; } out.push(j); j = g.step(j, d[0], d[1]); } });
    }
    return out;
  }

  /* en passant only survives when its square is still empty and the pawn that made it is still there */
  function fixEp(ctx) {
    var st = ctx.state; if (st.ep == null || st.ep < 0) return;
    var p = st.epv >= 0 ? st.b[st.epv] : null;
    if (st.b[st.ep] || !p || p.t !== 'P' || p.c === 'n') { st.ep = -1; st.epv = -1; }
  }

  function jdTurn(ctx) {
    var AF = CM.abilityFx, s = find(ctx.state); if (s < 0 || ctx.over) return null;
    var moves = jdMoves(ctx, s);
    return AF.wait(ctx, 380).then(function () {
      if (ctx.over || !moves.length) return;
      var to = ctx.pick(moves), V = ctx.V, g = ctx.geo, victim = ctx.at(to), nf = formAt(g, to);
      ctx.sound(victim ? 'jd_take' : 'jd_step');
      if (victim) {
        var got = victim.c === 'w' ? 'b' : 'w';
        (ctx.game.cap[got] = ctx.game.cap[got] || []).push({ t: victim.t, c: victim.c });
        ctx.state.half = 0;
      }
      ctx.move(s, to);   /* it slides as the piece it WAS; the new form is drawn once it has landed */
      fixEp(ctx); s = to; ctx.refresh();
      return AF.wait(ctx, 340).then(function () {
        if (victim && V.def(victim.t).royal) {   /* it took a king: that side loses */
          ctx.endGame(victim.c === 'w' ? 'b' : 'w', 'John Doe took the ' + (victim.c === 'w' ? 'white' : 'black') + ' king');
          return;
        }
        ctx.set(s, Object.assign({}, ctx.at(s), { ab: nf }));
        ctx.sound('jd_morph'); ctx.refresh({ instant: true });
        return ctx.fx({ type: 'pulse', at: s, color: '#e8dcc4', peak: 0.55, duration_ms: 520 });
      }).then(function () {
        var foe = V.opp(ctx.state.turn);
        if (!ctx.over && ctx.state.turn === ctx.human && V.inCheck(ctx.state, foe)) ctx.toast('John Doe opened a line: the Stockfish king is in check. Take it!', 2600);
      });
    }).then(function () { if (!ctx.over) ctx.refresh(); });
  }

  var CHIP = 'position:absolute;right:0;bottom:0;width:46%;height:46%;border-radius:50%;overflow:hidden;box-shadow:0 0 0 2px #f4ead8,0 1px 5px rgba(0,0,0,.6);background:#c8b08c;z-index:2;pointer-events:none';
  var RING = 'position:absolute;inset:3%;border-radius:50%;box-shadow:0 0 0 1.5px rgba(244,234,216,.6),inset 0 0 14px rgba(244,234,216,.28);z-index:0;pointer-events:none';

  CM.mode({
    id: 'OMs99DNAEHg',
    title: 'Chess, But SCP-2852 is Everybody and Nobody at Once',
    name: 'SCP-2852',
    category: 'Horror Chess',
    description: 'A neutral John Doe stands on e4 and cannot be captured. After each of Stockfish\'s moves it makes a random move as the piece it is, takes anything it lands on, then becomes the piece most likely to stand on its new square.',
    how_to_win: 'Checkmate Stockfish. John Doe moves at random and takes any piece of either colour, kings included, so keep your king out of its reach and hope it opens a line.',
    player_side: 'white',
    player: { name: 'You', rating: null, avatar: 'assets/modes/uUXev8TPVak/iwantcheckmate.png' },   /* purple king avatar (YouTube still maxres2) */
    opponent: { name: 'Stockfish', rating: 3600, avatar: 'assets/modes/inm7KvllVu0/stockfish.png',   /* "Stockfish (3600)" with the trout avatar (maxres2) */
      tagline: 'Refers to everything by its name.' },
    board: { files: 8, ranks: 8 },
    theme: { light: '#f0d8b4', dark: '#b58763', pieces: 'staunty' },
    pieces: { JD: { name: 'John Doe', moves: '', value: 0, blocker: true, capturable: false, img: formImg('bN'), neutralGlow: false } },
    setup: { fen: 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR', place: [{ type: 'JD', color: 'n', at: 'e4' }] },
    rules: {},
    bot: { engine: 'search', style: 'best', depth: 4, time_ms: 700 },
    sounds: { 'jd_step': DIR + 'jd_step.mp3', 'jd_morph': DIR + 'jd_morph.mp3', 'jd_take': DIR + 'jd_take.mp3', 'game-start': 'assets/modes/OMs99DNAEHg/jd_start.mp3', 'move-self': 'assets/modes/OMs99DNAEHg/jd_move.mp3', 'move-opponent': 'assets/modes/OMs99DNAEHg/jd_move_opp.mp3', 'capture': 'assets/modes/OMs99DNAEHg/jd_capture.mp3', 'move-check': 'assets/modes/OMs99DNAEHg/jd_check.mp3', 'castle': 'assets/modes/OMs99DNAEHg/jd_castle.mp3', 'promote': 'assets/modes/OMs99DNAEHg/jd_promote.mp3', 'victory': 'assets/modes/OMs99DNAEHg/jd_victory.mp3', 'defeat': 'assets/modes/OMs99DNAEHg/jd_defeat.mp3', 'draw': 'assets/modes/OMs99DNAEHg/jd_draw.mp3', 'cine-hit': 'assets/modes/OMs99DNAEHg/jd_cinehit.mp3', 'jumpscare': 'assets/modes/OMs99DNAEHg/jd_scare.mp3' },   /* v9 per-mode sound set (tools/sfx/modes_v9.py, wire_v9.py) */
    hooks: {
      setup: function (ctx) { var s = find(ctx.state); if (s >= 0) ctx.set(s, Object.assign({}, ctx.at(s), { ab: 'bN' })); },
      afterMove: function (ctx, m, info) { if (info.side !== 'b' || ctx.over) return null; return jdTurn(ctx); /* after Black's move only, like the video */ },
      decorate: function (ctx, sq, p) {
        if (!p || p.t !== 'JD') return null;
        var f = form(p);
        return { img: formImg(f), html: '<span class="jd-ring" style="' + RING + '"></span><span class="jd-chip" style="' + CHIP + '"><img src="' + DIR + 'john-doe-face.png" alt="" draggable="false" style="width:100%;height:100%;object-fit:cover;display:block"></span>' };
      },
      status: function (ctx) {
        var s = find(ctx.state); if (s < 0) return '';
        return 'John Doe is on ' + ctx.name(s) + ' as a ' + formName(form(ctx.at(s))) + '.';
      }
    },
    source: { research: 'research/modes/OMs99DNAEHg.json', confidence: 'medium', notes: 'Rules from the transcript; the creator\'s page was not up on 2026-12-05, so the per-square form table is partly inferred (research JSON).' }
  });
})();
