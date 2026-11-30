/* Chinese Chess vs Regular Chess... on Chess.com? (video Qkj02_53ZBk, 23:13, 2026-11-29), by iwantcheckmate.
   The variant is Chess.com's "Sovereigns" (video description: "Try this variant at https://www.chess.com/variants/sovereigns";
   by Dan-kyu_System, variants.world/posts/2057, based on Synochess). Sources: research/modes/Qkj02_53ZBk.json (every rule
   with its transcript time or rules-page citation), research/ref/Qkj02_53ZBk/ (transcript, the variant's FEN4 from the
   Chess.com Variants Wiki, the YouTube stills).
   What the video does: two games vs boing1234 (1738) at 5 min + 10 s delay. Game 1 he is White (a normal army with a
   second, non-royal king where the queen was) and loses to checks; game 2 he is Black (the Xiangqi-style army) and wins.
   Rules, each with its source:
   - setup White R N B k K B N R / 8 pawns; Black R H Y k K Y H R, Dabbaba-riders b6 g6, Wazirs b5 c5 f5 g5; the royal kings
     are e1 / e8, the d-file kings are not royal (FEN4 + royal h4/h11; 0:06; still maxres1)
   - Black's bank: one Wazir, dropped instead of a move on an empty square of ranks 5-8 (FEN4 bank yW; wiki "first 4 ranks";
     0:57, 2:18, 15:35 "I can only put Bob on my half of the board"). Captures never go to the bank (FEN4; not crazyhouse)
   - Wazir "Bob" W (2:24); Alibaba = 2-square leap in all 8 directions, DA (1:30, 5:14, 16:47); Dabbaba-rider = repeated
     2-square orthogonal leaps, DD (1:43, 5:10, 16:51, 21:06); Xiangqi horse = knight blocked on its first orthogonal step,
     nN (3:09, 14:58, 17:32); non-royal king = moves like a king, never in check, capturable (5:57, 6:16)
   - a side loses when its royal king is checkmated or has been checked 7 times; 7 lives on each royal king (0:06, 10:54,
     10:57; FEN4 lives 7; stills maxres1/2 show the number counting down on the royal king)
   - the stalemated side loses (12:09; variants.world "Stalemate loss"; wiki)
   - White pawns promote on rank 7 to R, B or N (wiki; variants.world "=BNR", "10th" in 14x14 coordinates); never shown
   - castling as in chess for the royal king (FEN4 castling flags; 1:43)
   - clock 5 min + 10 s delay (4:20-4:36)
   INFERRED: the bot (built-in search; a 1738 human in the video), draw rules (the site's standard 100-ply rule, no
   repetition), drops may give check, promotion picker order N R B, the opponent's initials chip instead of his own picture.
   Art: Chess.com's own variant pieces (assets/img/fairy, tools/sov_art.py; Wazir already there), Neo standard pieces (site
   default = the set the video shows), royal marker assets/modes/Qkj02_53ZBk/royal-badge.svg drawn by us to match the frame.
   LICENSES.md rows. */
(function () {
  var DIR = 'assets/modes/Qkj02_53ZBk/';
  var LIVES = 7, KEY = 'sov.side';
  var FAIRY = 'assets/img/fairy/';
  var opp = function (c) { return c === 'w' ? 'b' : 'w'; };
  var GAMES = [
    { side: 'w', label: 'Game 1 · White', opp: { rating: 1738 } },   /* 0:26 "We have the white pieces against Boing"; still maxres2 */
    { side: 'b', label: 'Game 2 · Black', opp: { rating: 1759 } }    /* 12:28 rematch "this time we get the variant pieces"; still maxres3 */
  ];
  function gameIndex() { var s = CM.store ? CM.store.get(KEY, 0) : 0; return s === 1 ? 1 : 0; }
  function livesLeft(st, c) { return Math.max(0, LIVES - ((st.checks && st.checks[opp(c)]) || 0)); }
  function css() {
    if (typeof document === 'undefined' || document.getElementById('sov-css')) return;
    var s = document.createElement('style'); s.id = 'sov-css';
    /* the royal marker + lives number as Chess.com's variants board draws them (still maxres1: a large grey digit over the
       king, a cream fleur-de-lis disc at the bottom right, about 40% of the square) */
    s.textContent =
      '.sov-lives{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;pointer-events:none;' +
      'font:800 68cqh/1 "Nunito", system-ui, sans-serif;letter-spacing:-.02em;transform:translate(-3%,4%)}' +
      '.pc-att:has(> .sov-lives){container-type:size}' +
      '.sov-lives--w{color:rgba(78,78,78,.86)}.sov-lives--b{color:rgba(236,236,236,.9)}' +
      '.sov-royal{position:absolute;right:-2%;bottom:-2%;width:42%;height:42%;pointer-events:none;filter:drop-shadow(0 1px 1px rgba(0,0,0,.25))}' +
      '.pc-att .sov-lives, .pc-att .sov-royal{z-index:1}';
    document.head.appendChild(s);
  }
  /* the bot's bank, shown in its player card so a drop glides in from somewhere (spec-game reads [data-hand-of]) */
  function drawBank(ctx) {
    if (typeof document === 'undefined') return;
    var bot = ctx.bot, h = (ctx.state.hands && ctx.state.hands[bot]) || [];
    var el = document.getElementById('sov-bank');
    var flip = ctx.game && ctx.game.flipped ? ctx.game.flipped() : false;
    var card = document.getElementById(((bot === 'b') !== flip) ? 'card-top' : 'card-bottom');
    if (!card) return;
    if (!el) { el = document.createElement('div'); el.id = 'sov-bank'; el.className = 'hand sov-bank'; }
    if (el.parentNode !== card) card.insertBefore(el, card.querySelector('.clock'));
    el.setAttribute('data-hand-of', bot);
    el.setAttribute('aria-label', 'Opponent bank');
    el.innerHTML = h.length ? '<button type="button" data-drop="W" aria-pressed="false" aria-disabled="true" tabindex="-1" title="Opponent bank: Wazir, drops on ranks 5-8"><img src="' + FAIRY + 'wazir_' + bot + '.png" alt="Wazir in the opponent\'s bank"><small>' + h.length + '</small></button>' : '';
  }
  function drawPicker(ctx) {
    if (typeof document === 'undefined') return;
    var pane = document.getElementById('pane-info'); if (!pane) return;
    var box = pane.querySelector('.gpicker.sov-games');
    if (!box) {
      var hd = document.createElement('h2'); hd.className = 'info__h sov-games-h'; hd.textContent = 'Game';
      box = document.createElement('div'); box.className = 'gpicker sov-games'; box.setAttribute('role', 'group'); box.setAttribute('aria-label', 'Game');
      box.style.padding = '8px 0 4px';
      var info = pane.querySelector('.info') || pane; info.appendChild(hd); info.appendChild(box);
    }
    var on = gameIndex();
    box.innerHTML = GAMES.map(function (g, i) { return '<button type="button" data-sov-game="' + i + '" aria-pressed="' + (i === on) + '">' + g.label + '</button>'; }).join('');
    box.onclick = function (e) {
      var b = e.target.closest('[data-sov-game]'); if (!b) return;
      CM.store.set(KEY, +b.dataset.sovGame); if (ctx.game && ctx.game.newGame) ctx.game.newGame();
    };
  }

  CM.mode({
    id: 'Qkj02_53ZBk',
    title: 'Chinese Chess vs Regular Chess... on Chess.com?',
    name: 'Sovereigns',
    category: 'Variants & Games',
    description: 'Chess.com\'s Sovereigns. White has a normal army with a second, non-royal king where the queen was. Black has a Xiangqi-style army: Xiangqi horses (blocked knights), Alibabas (jump 2 squares any way), Dabbaba-riders (jump 2, 4, 6 squares straight), four Wazirs ("Bob", one step straight) and one more Wazir in the bank to drop on ranks 5-8. Only the king with the fleur-de-lis can be checked; the number on it is its lives.',
    how_to_win: 'Checkmate the royal king or check it 7 times. A stalemated player loses.',
    player_side: 'white',
    player: { name: 'You', rating: null, avatar: 'assets/modes/uUXev8TPVak/iwantcheckmate.png' },   /* iwantcheckmate's purple king (stills maxres2/3) */
    opponent: { name: 'boing1234', rating: 1738, flag: false, tagline: 'First time in this variant. Big fan of the strategy jams.' },  /* chat 0:49, 12:38; maxres2 (1738) */
    board: { files: 8, ranks: 8, light: '#ebecd0', dark: '#739552' },   /* chess.com Green (stills read #edf0d3 / #799e59, compression) */
    pieces: {
      U: { name: 'King (not royal)', moves: 'K', value: 330, glyph: 'K', badge: '' },
      Y: { name: 'Alibaba', moves: 'DA', value: 300, img: { w: FAIRY + 'alibaba_w.png', b: FAIRY + 'alibaba_b.png' } },
      T: { name: 'Dabbaba-rider', moves: 'DD', value: 330, img: { w: FAIRY + 'dabbabarider_w.png', b: FAIRY + 'dabbabarider_b.png' } },
      H: { name: 'Xiangqi horse', moves: 'nN', value: 240, img: { w: FAIRY + 'xiangqihorse_w.png', b: FAIRY + 'xiangqihorse_b.png' } },
      W: { name: 'Wazir', moves: 'W', value: 160 }
    },
    setup: { fen: 'rhyukyhr/8/1t4t1/1ww2ww1/8/8/PPPPPPPP/RNBUKBNR', hands: { w: [], b: ['W'] } },
    rules: {
      drops: true,                                 /* the one banked Wazir; hooks keep captures out of the bank */
      promotion: { choices: ['N', 'R', 'B'], zone: 2 },
      stalemate: 'loss',
      win: [{ type: 'checkmate' }, { type: 'nchecks', n: LIVES }]
    },
    bot: { engine: 'search', elo: 1738, depth: 3, time_ms: 900, min_ms: 450 },
    sounds: { 'game-start': 'assets/modes/Qkj02_53ZBk/sov_start.mp3', 'move-self': 'assets/modes/Qkj02_53ZBk/sov_move.mp3', 'move-opponent': 'assets/modes/Qkj02_53ZBk/sov_move_opp.mp3', 'capture': 'assets/modes/Qkj02_53ZBk/sov_capture.mp3', 'move-check': 'assets/modes/Qkj02_53ZBk/sov_check.mp3', 'castle': 'assets/modes/Qkj02_53ZBk/sov_castle.mp3', 'promote': 'assets/modes/Qkj02_53ZBk/sov_promote.mp3', 'victory': 'assets/modes/Qkj02_53ZBk/sov_victory.mp3', 'defeat': 'assets/modes/Qkj02_53ZBk/sov_defeat.mp3', 'draw': 'assets/modes/Qkj02_53ZBk/sov_draw.mp3' },   /* v9 per-mode sound set (tools/sfx/modes_v9.py, wire_v9.py) */
    clock: { w: 300, b: 300, inc: 0, delay: 10 },   /* 4:20 "5 minutes with 10 second delay" */
    messages: { win_title: 'GG' },
    hooks: {
      /* rule hooks (pure) */
      moves: function (V, st, out) {   /* a drop only on the dropper's own half (Black: ranks 5-8) */
        return out.filter(function (m) { return !m.drop || V.geo.relRow(m.t, m.c) < V.geo.ranks / 2; });
      },
      onMake: function (V, st, m, n) { if (!m.drop) n.hands = st.hands; },   /* no capture ever reaches a bank */
      /* game hooks */
      setup: function (ctx) {
        var g = GAMES[gameIndex()];
        ctx.game.human = g.side; ctx.game.botColor = opp(g.side);
        ctx.spec.player_side = g.side === 'w' ? 'white' : 'black';
        ctx.setOpponent({ name: 'boing1234', rating: g.opp.rating, avatar: null, flag: false });   /* no flag: the video shows none we could verify */
      },
      onStart: function (ctx) { css(); drawPicker(ctx); drawBank(ctx); },
      afterMove: function (ctx) { drawBank(ctx); return null; },
      onUndo: function (ctx) { drawBank(ctx); },
      onExit: function () { var el = typeof document !== 'undefined' && document.getElementById('sov-bank'); if (el) el.remove(); },
      decorate: function (ctx, sq, p) {
        if (!p || p.t !== 'K' || (p.c !== 'w' && p.c !== 'b')) return null;
        var n = livesLeft(ctx.state, p.c);
        return { html: '<span class="sov-lives sov-lives--' + p.c + '" aria-label="' + n + ' lives">' + n + '</span><img class="sov-royal" src="' + DIR + 'royal-badge.svg" alt="">' };
      },
      status: function (ctx) {
        var st = ctx.state, me = ctx.human, bot = ctx.bot, bank = (st.hands.b || []).length;
        var line = 'Lives: you ' + livesLeft(st, me) + ', ' + ctx.opponent.name + ' ' + livesLeft(st, bot) + '.';
        if (bank) line += me === 'b' ? ' Your bank: 1 Wazir, tap it to drop on ranks 5-8.' : ' Black can still drop a Wazir on ranks 5-8.';
        return line;
      }
    },
    source: { research: 'research/modes/Qkj02_53ZBk.json', confidence: 'high', notes: 'Rules from the Chess.com Variants Wiki (FEN4) + variants.world + transcript; bot, draw rules and drop-check inferred.' }
  });
})();
