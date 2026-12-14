/* Can I BEAT Evil Mittens? (video bAH8qYUsPrE, 16:23, 2026-12-14), by iwantcheckmate.
   Sources: research/modes/bAH8qYUsPrE.json (rules with transcript times, observed vs inferred), research/ref/bAH8qYUsPrE/
   (the video's thumbnail and auto-thumbnails; 1080p paused stills read through the browser on 2026-12-14).
   iwantcheckmate.com had no page for it on 2026-12-14.
   What the video does: two games of chess as White against "Evil Mittens (3600)" (a Stockfish-strength cat). Once per game
   the player may click "evil Gotham" (a purple crown button in his own row) and he randomly eliminates one of Evil Mittens'
   pieces (0:00-0:11: "at any point during the game, I can click on evil Gotham and he will randomly eliminate one of Evil
   Mittens pieces. But I can only do this once. My goal is to defeat Evil Mittens"). Every black piece can be picked, the king
   too (0:52 "a 50-50 chance that the king gets eliminated"). Game 1 (9:15): the queen goes; Game 2 (14:48): a bishop goes
   and he wins by checkmate. The game is a king-capture variant (12:00: "you have to account for the fact that a piece might
   disappear and leave the king in check ... the king should be able to get captured").
   The mode: that game. Chess.com board (cream / tan squares, olive last move, red check), Staunty pieces, Evil Mittens' card
   (the cat cut from the video's own frame), the purple crown button as the video draws it, the piece simply gone (the video
   shows no flash; ours is a ~0.2 s vanish so it can be followed), the player's avatar greyed for a few seconds like the
   video's "shocked" avatar. INFERRED (research file): uniform pick over all 16 black pieces, the button dimming after use,
   Mittens' strength (Stockfish at 3600 where the site's engine allows), standard check rules (the video's king-capture
   rule is not applied to White walking into check). Art: assets/modes/bAH8qYUsPrE/ (source.notes, LICENSES.md).
   Sounds: tools/sfx/modes_evm.py set 'evm'. */
(function () {
  var DIR = 'assets/modes/bAH8qYUsPrE/', ID = 'bAH8qYUsPrE';
  var hasDoc = typeof document !== 'undefined';
  var STYLE_ID = 'evm-style', timer = 0;

  function injectCss() {
    if (!hasDoc || document.getElementById(STYLE_ID)) return;
    var s = document.createElement('style'); s.id = STYLE_ID;
    s.textContent = [
      '.evm-btn{flex:none;width:40px;height:40px;margin-left:auto;padding:0;border:0;border-radius:8px;background:url(' + DIR + 'gotham.svg) center/100% 100% no-repeat;cursor:pointer;-webkit-tap-highlight-color:transparent;transition:filter .2s ease-out,opacity .2s ease-out,transform .12s ease-out}',
      '.evm-btn:active:not([disabled]){transform:scale(.94)}',
      '.evm-btn:focus-visible{outline:2px solid #fff;outline-offset:2px}',
      '.evm-btn[disabled]{cursor:default;opacity:.42;filter:saturate(.5)}',
      '#youava.evm-shock img{filter:grayscale(1);transition:filter .25s ease-out}',
      '#youava img{transition:filter .6s ease-out}'
    ].join('\n');
    document.head.appendChild(s);
  }
  function btn() { return hasDoc ? document.querySelector('.evm-btn') : null; }
  function dropBtn() { var b = btn(); if (b) b.remove(); clearTimeout(timer); var a = hasDoc && document.getElementById('youava'); if (a) a.classList.remove('evm-shock'); }
  function used(ctx) { return !!(ctx.state.x && ctx.state.x.evm); }

  function press(ctx) {
    var G = ctx.game, st = ctx.state, V = ctx.V;
    if (G.over || used(ctx) || st.turn !== ctx.human || G.busy) return;
    var foes = [];
    st.b.forEach(function (p, i) { if (p && p.c === ctx.bot && V.geo.valid[i]) foes.push(i); });
    if (!foes.length) return;
    var sq = ctx.pick(foes), p = st.b[sq], img = CM.settings.pieceUrl(p.c, p.t), name = ctx.name(sq);
    var kind = V.def(p.t).royal ? 'king' : ({ P: 'pawn', N: 'knight', B: 'bishop', R: 'rook', Q: 'queen' }[p.t] || 'piece');
    ctx.setX('evm', { sq: name, kind: kind });
    var b = btn(); if (b) { b.disabled = true; b.setAttribute('aria-label', 'Evil Gotham has been used'); }
    ctx.sound('evm_arm');
    var av = document.getElementById('youava'); if (av) { av.classList.add('evm-shock'); clearTimeout(timer); timer = setTimeout(function () { av.classList.remove('evm-shock'); }, 6000); }
    CM.abilityFx.wait(ctx, 380).then(function () {
      if (G.over || ctx.game !== CM.gameUI.controller) return;
      ctx.remove(sq);
      ctx.sound('evm_zap');
      var fx = ctx.fx({ type: 'vanish', at: sq, piece: img, duration_ms: 220 });
      ctx.refresh({ instant: true });
      Promise.resolve(fx).then(function () { ctx.sound('evm_gone'); });
    });
  }

  function mountBtn(ctx) {
    injectCss();
    var bar = hasDoc && document.getElementById('card-bottom'); if (!bar) return;
    var b = btn(); if (b) b.remove();
    b = document.createElement('button'); b.type = 'button'; b.className = 'evm-btn';
    b.setAttribute('aria-label', 'Evil Gotham: eliminate a random Evil Mittens piece (once per game)'); b.title = 'Evil Gotham';
    b.addEventListener('click', function () { press(ctx); });
    var clock = bar.querySelector('.clock'); bar.insertBefore(b, clock || null);
  }

  CM.mode({
    id: ID,
    title: 'Can I BEAT Evil Mittens?',
    name: 'Evil Mittens',
    category: 'Challenges & Odds',
    description: 'Chess against Evil Mittens, a 3600-rated cat. Once per game you can call on Evil Gotham: he eliminates one of Mittens\u2019 pieces at random. The queen, a pawn, even the king.',
    how_to_win: 'Checkmate Evil Mittens or capture his king. Press the crown button once, when his position is delicate enough that any lost piece hurts.',
    player_side: 'white',
    /* the video's own cards: "Evil Mittens (3600)" with the US flag, "iwantcheckmate" with the US flag (maxres1 / maxres2) */
    player: { name: 'iwantcheckmate', rating: null, flag: 'us', avatar: DIR + 'me.png' },
    opponent: { name: 'Evil Mittens', rating: 3600, elo: 3600, flag: 'us', avatar: DIR + 'mittens.png', tagline: 'Evil Gotham eliminates one random piece of mine. Once. Good luck.' },
    board: { files: 8, ranks: 8 },
    /* squares and last-move olive sampled from the 1280x720 still maxres1 (light #ead3b3, dark #b58863, olive #b7b551) */
    theme: { light: '#ecd6b2', dark: '#b58863', hl: 'rgba(183,181,81,.78)', pieces: 'staunty' },
    setup: { fen: 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR' },
    rules: {},
    bot: { engine: 'auto', style: 'elo', time_ms: 600 },
    sounds: { 'game-start': 'assets/modes/bAH8qYUsPrE/evm_start.mp3', 'move-self': 'assets/modes/bAH8qYUsPrE/evm_move.mp3', 'move-opponent': 'assets/modes/bAH8qYUsPrE/evm_move_opp.mp3', 'capture': 'assets/modes/bAH8qYUsPrE/evm_capture.mp3', 'move-check': 'assets/modes/bAH8qYUsPrE/evm_check.mp3', 'castle': 'assets/modes/bAH8qYUsPrE/evm_castle.mp3', 'promote': 'assets/modes/bAH8qYUsPrE/evm_promote.mp3', 'victory': 'assets/modes/bAH8qYUsPrE/evm_victory.mp3', 'defeat': 'assets/modes/bAH8qYUsPrE/evm_defeat.mp3', 'draw': 'assets/modes/bAH8qYUsPrE/evm_draw.mp3' , 'evm_arm': DIR + 'evm_arm.mp3', 'evm_zap': DIR + 'evm_zap.mp3', 'evm_gone': DIR + 'evm_gone.mp3' },
    hooks: {
      init: function () { injectCss(); },
      setup: function (ctx) { dropBtn(); ctx.setX('evm', null); if (ctx.setOpponent) ctx.setOpponent({ rating: 3600, elo: 3600 }); },
      onStart: function (ctx) { mountBtn(ctx); },
      onExit: function () { dropBtn(); },
      status: function (ctx) {
        var e = ctx.state.x && ctx.state.x.evm;
        if (e) return 'Evil Gotham removed the ' + e.kind + ' on ' + e.sq + '.';
        return 'One press of the crown button removes a random Evil Mittens piece.';
      }
    },
    source: { research: 'research/modes/bAH8qYUsPrE.json', confidence: 'medium', notes: 'The one-use random elimination, the 3600 opponent card, the purple crown button and the king-capture remark are the video\u2019s. The pick odds, the dimming after use, Mittens\u2019 exact strength and the check rule are inferred (research JSON).' }
  });
})();
