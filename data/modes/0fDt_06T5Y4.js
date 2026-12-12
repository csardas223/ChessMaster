/* Chess, But Talking Dog John Has a Request (video 0fDt_06T5Y4, 7:58, 2026-12-12), by iwantcheckmate.
   Sources: research/modes/0fDt_06T5Y4.json (every rule with its transcript time or frame; observed vs inferred),
   research/ref/0fDt_06T5Y4/ (the video's thumbnail and auto-thumbnails maxres1-3). iwantcheckmate.com had no page for it on 2026-12-12.
   What the video does: two games of chess as White against "Talking Dog John (???)" (Black). Every few moves John interrupts
   with an iOS-style permission card: "Talking Dog John would like to ..." (0:37-0:50, 1:40-1:55, 2:35, 5:55, 7:25). He asks
   to move your king to a random square ("Your king looks uncomfortable on e1."), to remove one of your pieces ("I need a
   little more space."), or to capture one of your pieces with one of his ("Please allow me to move my bishop on f8 to a2.").
   Allowed, the request is carried out and counts as his turn (1:04 "the pop-ups count as Jon's turn"). Some cards have two
   "Allow" buttons (no choice); others offer "Don't Allow", and then John just plays a normal move. A request can never come
   in the first two moves, never twice in a row, and always within five moves (5:42, 7:10: "there is a limit"). Because
   a request uses up his turn, a king you have checked can be left in check: allow the request and take the king (5:05-5:12, 7:25-7:38).
   The mode: that game. Chess.com-style board (brown, olive last move, red check) with the Staunty pieces, rank and file
   labels inside the squares, John's avatar cut from the video's thumbnail, the permission card rebuilt from the thumbnail
   and the 0:38 / 5:55 frames (icon + hand badge are the video's own), the end card cut from maxres3 (the video's last 10 seconds).
   INFERRED (research file "inferred"): the exact request odds, which requests may be forced, the king-move target being any
   empty square, John's strength (built-in search at depth 3 that plays its 2nd/3rd best move half the time), no removal of a king.
   Art: assets/modes/0fDt_06T5Y4/ (source.notes, LICENSES.md). Sounds: tools/sfx/modes_dog.py set 'dog'. */
(function () {
  var DIR = 'assets/modes/0fDt_06T5Y4/', ID = '0fDt_06T5Y4';
  var NAMES = { P: 'pawn', N: 'knight', B: 'bishop', R: 'rook', Q: 'queen', K: 'king' };
  var hasDoc = typeof document !== 'undefined';
  var STYLE_ID = 'dog-style';

  function injectCss() {
    if (!hasDoc || document.getElementById(STYLE_ID)) return;
    var s = document.createElement('style'); s.id = STYLE_ID;
    s.textContent = [
      '.dog-ov{position:absolute;inset:0;z-index:30;display:flex;align-items:center;justify-content:center;background:rgba(18,17,16,.46);-webkit-backdrop-filter:blur(7px);backdrop-filter:blur(7px);animation:dog-in .22s ease-out both;touch-action:manipulation}',
      '.dog-card{box-sizing:border-box;width:min(88%,338px);padding:5.2% 5.2% 5%;border-radius:28px;background:#242321;box-shadow:0 14px 40px rgba(0,0,0,.5),inset 0 0 0 1px rgba(255,255,255,.05);color:#fff;font-family:inherit;animation:dog-pop .26s cubic-bezier(.2,.8,.3,1) both}',
      '.dog-card img.ic{display:block;width:21%;max-width:72px;height:auto;margin:0 0 5%}',
      '.dog-card h3{margin:0;font-size:clamp(16px,5.2vw,21px);font-weight:700;line-height:1.2;letter-spacing:-.01em;color:#fff}',
      '.dog-card p{margin:8px 0 0;font-size:clamp(13.5px,4.4vw,17px);line-height:1.3;color:#a9a8a5}',
      '.dog-btns{display:flex;gap:2.8%;margin-top:6.5%}',
      '.dog-btns button{flex:1 1 0;min-height:44px;padding:0;border:0;border-radius:999px;background:#3b3b39;color:#fff;font:inherit;font-size:clamp(15px,4.6vw,18px);font-weight:500;cursor:pointer;-webkit-tap-highlight-color:transparent;transition:background .12s,transform .12s}',
      '.dog-btns button:active{background:#505050;transform:scale(.97)}',
      '.dog-btns button:focus-visible{outline:2px solid #fff;outline-offset:2px}',
      '.dog-end{position:fixed;inset:0;z-index:2000;display:flex;align-items:center;justify-content:center;background:#0f93ae;animation:dog-in .6s ease-out both;cursor:pointer}',
      '.dog-end img{width:100%;height:100%;object-fit:contain;object-position:50% 50%;display:block}',
      '@keyframes dog-in{from{opacity:0}to{opacity:1}}',
      '@keyframes dog-pop{from{opacity:0;transform:scale(.94) translateY(6px)}to{opacity:1;transform:none}}',
      '@media (prefers-reduced-motion:reduce){.dog-ov,.dog-card,.dog-end{animation:none}}'
    ].join('\n');
    document.head.appendChild(s);
  }
  function clearOv() { if (!hasDoc) return; var o = document.querySelectorAll('.dog-ov, .dog-end'); for (var i = 0; i < o.length; i++) o[i].remove(); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  function dj(ctx) { var d = ctx.state.x && ctx.state.x.dj; return d || { n: 0, last: 0, said: '' }; }

  /* ---------- which request, if any, John makes after this move of yours ---------- */
  /* 0:37 first request on his 3rd turn at the earliest ("What could you possibly already want on move three?", 5:16);
     5:42 "the dog cannot make requests more than every second move"; 7:10 "it has to happen within five moves" */
  function wants(n, last, rnd) {
    var gap = n - last;
    if (n < 3 || gap < 2) return false;
    if (gap >= 5) return true;
    return rnd < (gap === 2 ? 0.2 : gap === 3 ? 0.35 : 0.5);
  }
  function makeRequest(ctx, st) {
    var V = ctx.V, g = V.geo, kinds = [], req;
    var kingSq = -1, whites = [], empties = [];
    st.b.forEach(function (p, i) {
      if (!g.valid[i]) return;
      if (!p) { empties.push(i); return; }
      if (p.c === 'w') { if (V.def(p.t).royal) kingSq = i; else whites.push(i); }
    });
    var caps = V.legal(st).filter(function (m) { return m.cap && m.cap.c === 'w' && !V.def(m.cap.t).royal; });
    if (kingSq >= 0 && empties.length) kinds.push('king');
    if (whites.length) kinds.push('remove');
    if (caps.length) kinds.push('capture');
    if (!kinds.length) return null;
    var kind = ctx.pick(kinds);
    if (kind === 'king') {
      var to = ctx.pick(empties);
      return { kind: kind, from: kingSq, to: to, force: ctx.chance(0.4),
        title: 'Talking Dog John would like to move your king to ' + ctx.name(to) + '.',
        body: 'Your king looks uncomfortable on ' + ctx.name(kingSq) + '. Please allow me to move it. Thanks.' };
    }
    if (kind === 'remove') {
      var sq = ctx.pick(whites), pc = st.b[sq];
      return { kind: kind, sq: sq, force: ctx.chance(0.4),
        title: 'Talking Dog John would like to remove your ' + NAMES[pc.t] + ' on ' + ctx.name(sq) + ' from the board.',
        body: 'I need a little more space. Please allow me to remove this piece. Thanks.' };
    }
    var cm = ctx.pick(caps.filter(function (m) { return !m.promo || m.promo === 'Q'; }).concat([]));
    if (!cm) cm = caps[0];
    return { kind: kind, move: cm, force: false,
      title: 'Talking Dog John would like to capture your ' + NAMES[cm.cap.t] + ' on ' + ctx.name(cm.t) + '.',
      body: 'Please allow me to move my ' + NAMES[cm.p] + ' on ' + ctx.name(cm.f) + ' to ' + ctx.name(cm.t) + '. Thanks.' };
  }

  /* ---------- the permission card (frames 0:38-0:44, 2:35, 5:55; thumbnail) ---------- */
  function ask(ctx, req) {
    injectCss();
    var wrap = hasDoc && document.getElementById('board-wrap');
    if (!wrap) return Promise.resolve(true);
    var G = ctx.game, gid = G.gid;
    return new Promise(function (resolve) {
      clearOv();
      var ov = document.createElement('div'); ov.className = 'dog-ov'; ov.setAttribute('role', 'alertdialog'); ov.setAttribute('aria-label', 'Request from Talking Dog John');
      ov.innerHTML = '<div class="dog-card"><img class="ic" alt="" src="' + DIR + 'popup-icon.png"><h3>' + esc(req.title) + '</h3><p>' + esc(req.body) + '</p>' +
        '<div class="dog-btns"><button type="button" data-a="no">' + (req.force ? 'Allow' : 'Don\u2019t Allow') + '</button><button type="button" data-a="yes">Allow</button></div></div>';
      wrap.appendChild(ov);
      ctx.sound('dog_ask');
      var done = false;
      function pick(allow) {
        if (done) return; done = true;
        ov.style.transition = 'opacity .16s'; ov.style.opacity = '0';
        setTimeout(function () { ov.remove(); }, 170);
        ctx.sound(allow ? 'dog_allow' : 'dog_deny');
        resolve(allow);
      }
      ov.addEventListener('click', function (e) { var b = e.target.closest && e.target.closest('button'); if (b) pick(b.getAttribute('data-a') === 'yes' || req.force); });
      /* the game moved on (New game / Exit): drop the card */
      var iv = setInterval(function () { if (done || !ov.isConnected || gid !== G.gid) { clearInterval(iv); if (!done) { done = true; ov.remove(); } } }, 250);
      var b = ov.querySelector('button[data-a="yes"]'); if (b && b.focus) try { b.focus({ preventScroll: true }); } catch (e) { /* no focus */ }
    });
  }

  /* ---------- carrying an allowed request out; it uses up John's turn ---------- */
  function endTurn(ctx, text) {
    var G = ctx.game, st = G.state;
    var d = dj(ctx);
    ctx.state = Object.assign({}, st, { turn: 'w', ply: st.ply + 1, ep: -1, epv: -1, half: (st.half || 0) + 1 });
    ctx.setX('dj', { n: d.n, last: d.n, said: text });
    G.sans.push({ san: '\u2014', c: 'b', txt: text });
  }
  function carryOut(ctx, req) {
    var V = ctx.V, st = ctx.state, d = dj(ctx);
    if (req.kind === 'king') {
      var k = ctx.at(req.from); ctx.set(req.from, null); ctx.set(req.to, Object.assign({}, k, { m: (k.m || 0) + 1 }));
      endTurn(ctx, 'John moved your king to ' + ctx.name(req.to));
      ctx.sound('move-opponent');
      ctx.refresh();
      return CM.abilityFx.wait(ctx, 520);
    }
    if (req.kind === 'remove') {
      var p = ctx.at(req.sq), img = CM.settings.pieceUrl(p.c, p.t);
      ctx.remove(req.sq);
      endTurn(ctx, 'John removed your ' + NAMES[p.t] + ' on ' + ctx.name(req.sq));
      ctx.sound('dog_gone');
      var fx = ctx.fx({ type: 'vanish', at: req.sq, piece: img, duration_ms: 320 });
      ctx.refresh({ instant: true });
      return Promise.resolve(fx).then(function () { return CM.abilityFx.wait(ctx, 160); });
    }
    /* capture: one of John's own legal captures, as an ordinary move of his (it slides) */
    var m = req.move, G = ctx.game, text = 'John took your ' + NAMES[m.cap.t] + ' on ' + ctx.name(m.t) + ' with his ' + NAMES[m.p];
    ctx.state = m.n || V.make(st, m);
    ctx.setX('dj', { n: d.n, last: d.n, said: text });
    G.sans.push({ san: V.san(st, m, V.legal(st), ctx.state), c: 'b', txt: text });
    ctx.sound('capture');
    ctx.refresh();
    return CM.abilityFx.wait(ctx, 520);
  }

  CM.mode({
    id: ID,
    title: 'Chess, But Talking Dog John Has a Request',
    name: 'Talking Dog John',
    category: 'Challenges & Odds',
    description: 'Two games of chess against Talking Dog John, who keeps interrupting with permission requests: move your king to a random square, remove one of your pieces, capture another. Some you can turn down. Some you cannot. Each one uses up his turn.',
    how_to_win: 'Checkmate John, or capture his king. A request that uses his turn while his king is in check leaves it open.',
    player_side: 'white',
    /* names as the video shows them (maxres2): "Talking Dog John (???)" top, "iwantcheckmate" with the US flag bottom */
    player: { name: 'iwantcheckmate', rating: null, flag: 'us', avatar: 'assets/avatars/iwantcheckmate.png' },
    opponent: { name: 'Talking Dog John', rating: '???', avatar: DIR + 'john.png', tagline: 'Please allow me to move your king. Thanks.' },
    board: { files: 8, ranks: 8 },
    /* squares and last-move olive sampled from maxres2 (light #f0dab3-ish, dark #b58763, olive #b6bd55 over both) */
    theme: { light: '#f0d9b5', dark: '#b58863', hl: 'rgba(198,220,71,.55)', pieces: 'staunty' },
    setup: { fen: 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR' },
    rules: {},
    bot: { engine: 'search', style: 'nth_half', depth: 3, time_ms: 500 },
    sounds: { 'game-start': 'assets/modes/0fDt_06T5Y4/dog_start.mp3', 'move-self': 'assets/modes/0fDt_06T5Y4/dog_move.mp3', 'move-opponent': 'assets/modes/0fDt_06T5Y4/dog_move_opp.mp3', 'capture': 'assets/modes/0fDt_06T5Y4/dog_capture.mp3', 'move-check': 'assets/modes/0fDt_06T5Y4/dog_check.mp3', 'castle': 'assets/modes/0fDt_06T5Y4/dog_castle.mp3', 'promote': 'assets/modes/0fDt_06T5Y4/dog_promote.mp3', 'victory': 'assets/modes/0fDt_06T5Y4/dog_victory.mp3', 'defeat': 'assets/modes/0fDt_06T5Y4/dog_defeat.mp3', 'draw': 'assets/modes/0fDt_06T5Y4/dog_draw.mp3', 'dog_ask': DIR + 'dog_ask.mp3', 'dog_allow': DIR + 'dog_allow.mp3', 'dog_deny': DIR + 'dog_deny.mp3', 'dog_gone': DIR + 'dog_gone.mp3' },
    hooks: {
      init: function () { injectCss(); },
      setup: function (ctx) { clearOv(); ctx.setX('dj', { n: 0, last: 0, said: '' }); },
      onExit: function () { clearOv(); },
      afterMove: function (ctx, m, info) {
        if (info.by !== 'player' || ctx.over) return null;
        var st = ctx.state, V = ctx.V;
        if (st.turn !== 'b') return null;
        var d = dj(ctx), n = d.n + 1;
        ctx.setX('dj', { n: n, last: d.last, said: d.said });
        if (!V.legal(st).length) return null;                    /* mate or stalemate: nothing left for him to ask */
        if (!wants(n, d.last, Math.random())) return null;
        var req = makeRequest(ctx, st); if (!req) return null;
        var G = ctx.game, gid = G.gid;
        return CM.abilityFx.wait(ctx, 650).then(function () {
          if (gid !== G.gid || G.over) return null;
          return ask(ctx, req).then(function (allow) {
            if (gid !== G.gid) return null;
            if (!allow) { ctx.setX('dj', { n: n, last: n, said: 'You turned down John\u2019s request.' }); return null; }
            return carryOut(ctx, req);
          });
        });
      },
      onGameOver: function (ctx, over) {
        /* the video's last 10 seconds: the finished position, then a hard cut to the end card (maxres3) */
        if (!hasDoc || !over || over.w !== ctx.human || /time/.test(over.why || '') || /resign/.test(over.why || '')) return false;
        injectCss();
        ctx.after(1500, function () {
          if (ctx.game !== CM.gameUI.controller) return;
          var e = document.createElement('div'); e.className = 'dog-end'; e.setAttribute('role', 'img'); e.setAttribute('aria-label', 'End card');
          e.innerHTML = '<img alt="" src="' + DIR + 'endcard.jpg">';
          var gone = function () { if (e.isConnected) e.remove(); };
          e.addEventListener('click', gone); document.body.appendChild(e); setTimeout(gone, 3600);
        });
        return false;
      },
      status: function (ctx) {
        var d = dj(ctx);
        return d.said || 'John will ask for something every few moves. Some requests you cannot turn down.';
      }
    },
    source: { research: 'research/modes/0fDt_06T5Y4.json', confidence: 'medium', notes: 'Request wording, the allow / don\u2019t allow cards, the turn rule and the five-move limit are the video\u2019s. The odds, which cards are forced, the king-move target and John\u2019s strength are inferred (research JSON).' }
  });
})();
