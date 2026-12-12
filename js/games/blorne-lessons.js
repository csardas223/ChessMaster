/* blorne-lessons: "Can YOU Get a Blorne Move?" (iwantcheckmate Short Rx3xiYu9mTI, 1:12, 2026-12-11).
   The Short opens a Chess.com-style screen: "Gotham Chess (2500)" against iwantcheckmate (2401), a "Blorne Move
   Challenge" card ("Lewy challenges you to play a Blorne move.", Join Challenge), then a puzzle screen with
   "0/6 puzzles solved" and Lewy talking in a white bubble ("You are walking when you should be running."), and it
   ends with the board turned into a QR code for lewylessons.com, the creator's own puzzle page.
   This module plays that challenge: the six puzzles of lewylessons.com (positions, the moves each puzzle offers,
   the answer, Lewy's lines and the Blorne / checkmate / victory badges are the creator's, read 2026-12-11), dressed
   the way the Short shows it. Rules of a puzzle: only the moves the puzzle offers can be played (some are not chess
   moves: a Black pawn, a pawn running the whole file, a board tile, two knights fusing). The answer earns Lewy's
   line (and the Blorne badge where the creator gives one); anything else is "walking": Lewy scolds and the piece
   slides back. Puzzle 6 is the Short's position and plays on, Black answering, until Rxh8#.
   Our own code (no code copied from lewylessons.com); see research/modes/Rx3xiYu9mTI.json for observed vs inferred. */
(function () {
  'use strict';
  var CM = window.CM;
  var DIR = 'assets/modes/Rx3xiYu9mTI/';
  var T = { move: 180, speech: 280, hold: 3000, slide: 680 };   /* lewylessons.com timings (game.js constants) */
  var LIGHT = '#edd7b2', DARK = '#b38664';                    /* the Short's squares, sampled at 1080p (maxres2, 0:30) */
  var FILES = 'abcdefgh';

  /* ---------------- the six puzzles (data from lewylessons.com, 2026-12-11) ---------------- */
  var PUZ = [
    { size: 5, pieces: { a2: 'wK', b5: 'bQ', c4: 'bK' }, moves: { a2: ['a3', 'a1'] }, e: ['a2', 'a1'],
      victory: 'That\'s right. You should <em>always</em> be running.',
      t: ['NO! That walks into checkmate. And you should <em>never</em> walk.'] },
    { size: 8, pieces: { a7: 'wP', b7: 'bP', c6: 'bP', d6: 'wP', e6: 'wP', f6: 'wP', g5: 'bP', h6: 'bP', a2: 'wP', b3: 'wP', c3: 'bP', d4: 'bP', e3: 'wP', f3: 'bP', g3: 'wP', h2: 'wP', e2: 'wK', d5: 'bK' },
      moves: { e2: ['d3', 'f3', 'f2', 'f1', 'e1', 'd1'], c3: ['c4'] }, e: ['c3', 'c4'], blorne: true,
      victory: 'You\'re running. You know it\'s inside you.',
      t: ['That\'s too slow. You\'re walking.', 'You walk as if it weren\'t already inside you.', 'STOP WALKING.'] },
    { size: 8, pieces: { b8: 'wQ', c3: 'bK', f2: 'bR', d1: 'bR', h1: 'wK' },
      moves: { h1: ['g1', 'g2', 'h2'], a1: ['h-1'] }, tile: { from: 'a1', to: 'h-1' }, e: ['h1', 'h-1'], blorne: true,
      victory: 'I thought you might walk forever! That was a long stride you took.',
      t: ['Walking, walking, and more walking. It gets old, doesn\'t it?'] },
    { size: 8, pieces: { a8: 'bK', e5: 'bB', e4: 'wN', d2: 'wN', h2: 'bQ', h1: 'wK' },
      moves: { e4: ['f6', 'g5', 'g3', 'f2', 'c3', 'c5', 'd6', 'd2'], d2: ['f3', 'f1', 'b1', 'b3', 'c4'] },
      fusion: { from: 'e4', to: 'd2', piece: 'wNR', targets: ['e4', 'f6', 'g8', 'f3', 'h4', 'f1', 'b1', 'b3', 'c4', 'b6', 'a8'] },
      e: ['d2', 'a8'],
      victory: 'Leaps! Bounds! Reach, my child, reach!',
      t: ['Small, small steps. Basically a waddle.', 'You\'re steps come from your understanding of your own limits.'] },
    { size: 8, pieces: { a8: 'bR', d8: 'bQ', f8: 'bR', g8: 'bK', a7: 'bP', e7: 'bB', f7: 'bB', g7: 'bP', b6: 'bP', c6: 'bN', e6: 'bP', g6: 'bP', c5: 'bP', d5: 'bP', f5: 'bP', d4: 'wP', e4: 'bN', f4: 'wB', c3: 'wP', d3: 'wB', e3: 'wP', f3: 'wN', a2: 'wP', b2: 'wP', c2: 'wQ', d2: 'wN', f2: 'wP', g2: 'wP', h2: 'wP', c1: 'wK', d1: 'wR', h1: 'wR' },
      moves: { d4: ['c5'], f4: ['e5', 'd6', 'c7', 'b8', 'g5', 'h6', 'g3'], c3: ['c4'], d3: ['c4', 'b5', 'a6', 'e4', 'e2', 'f1'], f3: ['e5', 'g5', 'h4', 'g1', 'e1'], a2: ['a3', 'a4'], b2: ['b3', 'b4'], c2: ['b3', 'a4', 'b1'], d2: ['b3', 'c4', 'e4', 'f1', 'b1'], g2: ['g3', 'g4'], h2: ['h3', 'h4', 'h8'], c1: ['b1'], d1: ['e1', 'f1', 'g1'], h1: ['g1', 'f1', 'e1'] },
      e: ['h2', 'h8'], blorne: true, promotion: 'wQ',
      victory: 'Feel it now. Feel it in your bones. Every step is a little longer, a little faster than the last.',
      t: ['You\'re viewing the world through a telescope with the scope of a needle.'] },
    { size: 8, short: true,   /* the Short's position (0:15-1:09) */
      pieces: { c8: 'bR', e8: 'bR', g8: 'bK', a7: 'bP', b7: 'bB', d7: 'bN', e7: 'bB', f7: 'bP', g7: 'bP', b6: 'bP', d6: 'bQ', e6: 'bP', g6: 'bP', b5: 'wB', c5: 'bP', d5: 'bP', e5: 'wN', h5: 'wP', d4: 'wP', f4: 'wB', c3: 'wP', e3: 'wP', a2: 'wP', b2: 'wP', c2: 'wQ', f2: 'wP', g2: 'wP', c1: 'wK', d1: 'wR', h1: 'wR' },
      t: ['STOP WALKING.', 'STOP THAT. STOP THAT. STOP THAT.'],
      /* the Short's own lines for this position, said while iwantcheckmate had not moved yet (0:29 and 0:54) */
      idle: [{ at: 14000, text: 'You are walking when you should be running.' }, { at: 39000, text: 'STOP. You are still walking. Run, my child, run.' }],
      o: [
        { moves: { b5: ['a6', 'c6', 'd7', 'c4', 'd3', 'e2', 'f1', 'a4'], e5: ['c6', 'd7', 'f7', 'g6', 'g4', 'f3', 'd3', 'c4'], h5: ['h6', 'g6'], d4: ['c5'], f4: ['g5', 'h6', 'g3', 'h2'], c3: ['c4'], e3: ['e4'], a2: ['a3', 'a4'], b2: ['b3', 'b4'], c2: ['b3', 'a4', 'd3', 'e4', 'f5', 'g6', 'd2', 'e2', 'b1'], f2: ['f3'], g2: ['g3', 'g4'], c1: ['d2', 'b1'], d1: ['d2', 'd3', 'e1', 'f1', 'g1'], h1: ['h2', 'h3', 'h4', 'g1', 'f1', 'e1'] },
          e: ['e5', 'f7'], blorne: true, a: ['g8', 'f7'], victory: 'YES MY CHILD, BELIEVE.' },
        { moves: { b5: ['a6', 'c6', 'd7', 'c4', 'd3', 'e2', 'f1', 'a4'], h5: ['h6', 'g6'], d4: ['c5'], f4: ['e5', 'd6', 'g5', 'h6', 'g3', 'h2'], c3: ['c4'], e3: ['e4'], a2: ['a3', 'a4'], b2: ['b3', 'b4'], c2: ['b3', 'a4', 'd3', 'e4', 'f5', 'g6', 'd2', 'e2', 'b1'], f2: ['f3'], g2: ['g3', 'g4'], c1: ['d2', 'b1'], d1: ['d2', 'd3', 'e1', 'f1', 'g1'], h1: ['h2', 'h3', 'h4', 'g1', 'f1', 'e1'] },
          e: ['c2', 'g6'], blorne: true, check: true, a: ['f7', 'g8'], victory: 'SPREAD YOUR WINGS.' },
        { moves: { g6: ['f7', 'e8', 'g7', 'h7', 'h6', 'g5', 'g4', 'g3', 'f5', 'e4', 'd3', 'c2', 'b1', 'f6', 'e6'], b5: ['a6', 'c6', 'd7', 'c4', 'd3', 'e2', 'f1', 'a4'], h5: ['h6'], d4: ['c5'], f4: ['e5', 'd6', 'g5', 'h6', 'g3', 'h2'], c3: ['c4'], e3: ['e4'], a2: ['a3', 'a4'], b2: ['b3', 'b4'], f2: ['f3'], g2: ['g3', 'g4'], c1: ['c2', 'd2', 'b1'], d1: ['d2', 'd3', 'e1', 'f1', 'g1'], h1: ['h2', 'h3', 'h4', 'g1', 'f1', 'e1'] },
          e: ['h5', 'h6'], blorne: true, a: ['e7', 'f6'], victory: 'RUN MY CHILD RUN.' },
        { moves: { g6: ['f7', 'e8', 'g7', 'h7', 'h5', 'g5', 'g4', 'g3', 'f5', 'e4', 'd3', 'c2', 'b1', 'f6'], h6: ['h7', 'g7'], b5: ['a6', 'c6', 'd7', 'c4', 'd3', 'e2', 'f1', 'a4'], d4: ['c5'], f4: ['e5', 'd6', 'g5', 'g3', 'h2'], c3: ['c4'], e3: ['e4'], a2: ['a3', 'a4'], b2: ['b3', 'b4'], f2: ['f3'], g2: ['g3', 'g4'], c1: ['c2', 'd2', 'b1'], d1: ['d2', 'd3', 'e1', 'f1', 'g1'], h1: ['h2', 'h3', 'h4', 'h5', 'g1', 'f1', 'e1'] },
          e: ['h6', 'g7'], blorne: true, a: ['f6', 'g7'], victory: 'DONT LET THEM CATCH YOU MY CHILD, RUN' },
        { moves: { g6: ['f7', 'e8', 'g7', 'h7', 'h6', 'h5', 'g5', 'g4', 'g3', 'f5', 'e4', 'd3', 'c2', 'b1', 'f6', 'e6'], b5: ['a6', 'c6', 'd7', 'c4', 'd3', 'e2', 'f1', 'a4'], d4: ['c5'], f4: ['e5', 'd6', 'g5', 'h6', 'g3', 'h2'], c3: ['c4'], e3: ['e4'], a2: ['a3', 'a4'], b2: ['b3', 'b4'], f2: ['f3'], g2: ['g3', 'g4'], c1: ['c2', 'd2', 'b1'], d1: ['d2', 'd3', 'e1', 'f1', 'g1'], h1: ['h2', 'h3', 'h4', 'h5', 'h6', 'h7', 'h8', 'g1', 'f1', 'e1'] },
          e: ['h1', 'h7'], blorne: true, a: ['e8', 'e7'], victory: 'THE PATH IS YOURS TO TAKE, RUN' },
        { moves: { h7: ['h8', 'h6', 'h5', 'h4', 'h3', 'h2', 'h1', 'g7'], g6: ['f7', 'e8', 'g7', 'h6', 'h5', 'g5', 'g4', 'g3', 'f5', 'e4', 'd3', 'c2', 'b1', 'f6', 'e6'], b5: ['a6', 'c6', 'd7', 'c4', 'd3', 'e2', 'f1', 'a4'], d4: ['c5'], f4: ['e5', 'd6', 'g5', 'h6', 'g3', 'h2'], c3: ['c4'], e3: ['e4'], a2: ['a3', 'a4'], b2: ['b3', 'b4'], f2: ['f3'], g2: ['g3', 'g4'], c1: ['c2', 'd2', 'b1'], d1: ['d2', 'd3', 'e1', 'f1', 'g1', 'h1'] },
          e: ['d1', 'h1'], blorne: true, a: ['g8', 'f8'], victory: 'RUN RUN RUN RUN RUN RUN RUN' },
        { moves: { h7: ['h8', 'h6', 'h5', 'h4', 'h3', 'h2', 'g7'], g6: ['f7', 'e8', 'g7', 'h6', 'h5', 'g5', 'g4', 'g3', 'f5', 'e4', 'd3', 'c2', 'b1', 'f6', 'e6'], b5: ['a6', 'c6', 'd7', 'c4', 'd3', 'e2', 'f1', 'a4'], d4: ['c5'], f4: ['e5', 'd6', 'g5', 'h6', 'g3', 'h2'], c3: ['c4'], e3: ['e4'], a2: ['a3', 'a4'], b2: ['b3', 'b4'], f2: ['f3'], g2: ['g3', 'g4'], c1: ['c2', 'd2', 'd1', 'b1'], h1: ['h2', 'h3', 'h4', 'h5', 'h6', 'g1', 'f1', 'e1', 'd1'] },
          e: ['h7', 'h8'], check: true, a: ['g7', 'h8'], victory: 'RUN' },
        { moves: { g6: ['f7', 'e8', 'g7', 'g8', 'h7', 'h6', 'h5', 'g5', 'g4', 'g3', 'f5', 'e4', 'd3', 'c2', 'b1', 'f6', 'e6'], b5: ['a6', 'c6', 'd7', 'c4', 'd3', 'e2', 'f1', 'a4'], d4: ['c5'], f4: ['e5', 'd6', 'g5', 'h6', 'g3', 'h2'], c3: ['c4'], e3: ['e4'], a2: ['a3', 'a4'], b2: ['b3', 'b4'], f2: ['f3'], g2: ['g3', 'g4'], c1: ['c2', 'd2', 'd1', 'b1'], h1: ['h2', 'h3', 'h4', 'h5', 'h6', 'h7', 'h8', 'g1', 'f1', 'e1', 'd1'] },
          e: ['h1', 'h8'], mate: { king: 'f8', winner: 'c1' } }
      ],
      n: [{ text: 'How strange that you can spend years walking, then one day choose a direction and run.', s: 6000 },
        { text: 'Stranger still, that day could be today. Run.', s: 5000 },
        { text: 'Run with the vigor of the child that feels the aid of the wind and knows they will surely fly.', s: 6000 },
        { text: 'A pawn can become anything if it keeps moving forward.', s: 5000 },
        { text: 'Run, my pawn. Run.', s: null }] }
  ];
  var START = { a8: 'bR', b8: 'bN', c8: 'bB', d8: 'bQ', e8: 'bK', f8: 'bB', g8: 'bN', h8: 'bR', a1: 'wR', b1: 'wN', c1: 'wB', d1: 'wQ', e1: 'wK', f1: 'wB', g1: 'wN', h1: 'wR' };
  FILES.split('').forEach(function (f) { START[f + '7'] = 'bP'; START[f + '2'] = 'wP'; });
  var FULL = { P: 8, N: 2, B: 2, R: 2, Q: 1, K: 1 };

  var CSS = [
    '.blq{position:absolute;inset:0;background:#302e2b;display:flex;flex-direction:column;overflow:hidden;font-family:var(--font,system-ui,sans-serif);user-select:none;-webkit-user-select:none}',
    '.blq-head{position:relative;flex:0 0 auto;padding:8px 10px 4px;min-height:0}',
    '.blq-talk{display:flex;align-items:center;gap:6px;height:var(--blq-ava)}',
    '.blq-lewy{height:100%;width:auto;flex:0 0 auto;display:block}',
    '.blq-speech{position:relative;flex:1 1 auto;min-height:62%;display:flex;align-items:center;padding:6px 12px;margin-left:8px;border-radius:var(--r-md,12px);background:#fdfdfd;color:#080808;font-weight:500;font-size:var(--blq-fs);line-height:1.2;letter-spacing:-.01em;text-wrap:pretty;opacity:0}',
    '.blq-speech.is-on{opacity:1}',
    '.blq-speech svg{position:absolute;right:calc(100% - 1px);top:22%;width:9px;height:17px;fill:#fdfdfd}',
    '.blq-count{margin:4px 2px 0;color:#8b8987;font-size:var(--blq-cfs);font-weight:500}',
    '.blq-card{display:flex;align-items:center;gap:10px;flex:1 1 auto;padding:8px 10px;border-radius:var(--r-md,12px);background:#262522;border:1px solid #3a3835}',
    '.blq-card img.p{height:100%;max-height:64px;aspect-ratio:1;object-fit:cover;object-position:50% 0;background:#111;border-radius:var(--r-sm,8px)}',
    '.blq-card b{display:flex;align-items:center;gap:6px;color:#fff;font-size:15px;font-weight:800}',
    '.blq-card b img{width:20px;height:20px}',
    '.blq-card small{display:block;color:#bab9b7;font-size:12.5px;margin:2px 0 6px}',
    '.blq-win{position:relative;flex:0 0 auto;overflow:hidden}',
    '.blq-track{position:absolute;inset:0}',
    '.blq-board{position:absolute;top:0;touch-action:none}',
    '.blq-sq{position:absolute;box-sizing:border-box}',
    '.blq-sq.is-hole{background:transparent!important}',
    '.blq-sq.is-blorne{background:#d59cde!important}',
    '.blq-sq.is-last::before,.blq-sq.is-sel::before{content:"";position:absolute;inset:0;background:rgba(255,255,51,.5)}',
    '.blq-sq.is-red::before{content:"";position:absolute;inset:0;background:rgba(235,97,80,.8)}',
    '.blq-sq.is-dot::after{content:"";position:absolute;left:33.5%;top:33.5%;width:33%;height:33%;border-radius:50%;background:rgba(0,0,0,.14)}',
    '.blq-sq.is-ring::after{content:"";position:absolute;inset:0;border-radius:50%;box-shadow:inset 0 0 0 calc(var(--sq) * .09) rgba(0,0,0,.14)}',
    '.blq-co{position:absolute;font-weight:700;font-size:calc(var(--sq) * .2);line-height:1;pointer-events:none}',
    '.blq-co.r{left:4%;top:4%}.blq-co.f{right:5%;bottom:3%}',
    '.blq-pc{position:absolute;width:var(--sq);height:var(--sq);pointer-events:none;z-index:2}',
    '.blq-pc img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}',
    '.blq-pc.nr img.k2{transform:translate(13%,-11%) scale(.9)}',
    '.blq-pc.nr img.k1{transform:translate(-6%,5%) scale(.92)}',
    '.blq-pc.is-moving{z-index:4}',
    '.blq-pc.is-drag{visibility:hidden}',
    '.blq-ghost{position:fixed;z-index:60;pointer-events:none;transform:scale(1.08)}',
    '.blq-tile{position:absolute;width:var(--sq);height:var(--sq);z-index:1;pointer-events:none;box-sizing:border-box}',
    '.blq-tile.is-home{transform:translateY(3px)}',
    '.blq-badge{position:absolute;width:calc(var(--sq) * .42);height:calc(var(--sq) * .42);z-index:5;pointer-events:none}',
    '.blq-arrows{position:absolute;inset:0;z-index:6;pointer-events:none;overflow:visible}',
    '.blq-qr{position:absolute;top:0;z-index:7;opacity:0;cursor:pointer;display:block}',
    '.blq-qr img{display:block;width:100%;height:100%}',
    '.blq-intro{position:absolute;left:0;right:0;top:0;bottom:0;z-index:20;display:grid;place-items:center;padding:12px;background:rgba(20,19,17,.35);backdrop-filter:blur(5px);-webkit-backdrop-filter:blur(5px)}',
    '.blq-modal{position:relative;display:flex;gap:12px;align-items:center;width:min(100%,520px);box-sizing:border-box;padding:28px 16px 18px;border-radius:var(--r-lg,16px);background:#302f2d;border:1px solid #45433f;box-shadow:0 10px 30px rgba(0,0,0,.45)}',
    '.blq-modal .p{width:27%;max-width:150px;aspect-ratio:230/270;object-fit:cover;object-position:50% 0;background:#151515;border-radius:var(--r-md,12px)}',
    '.blq-modal h3{display:flex;align-items:center;gap:6px;margin:0;color:#fff;font-size:min(24px,3.9vw);font-weight:800;line-height:1.1;white-space:nowrap}',
    '.blq-modal h3 img{width:1.3em;height:1.3em;flex:0 0 auto}',
    '.blq-modal p{margin:6px 0 12px;color:#c3c2c0;font-size:clamp(13px,3.7vw,17px);line-height:1.25}',
    '.blq-modal .btn{width:100%}',
    '.blq-x{position:absolute;right:4px;top:0;width:32px;height:32px;display:grid;place-items:center;padding:0;border:0;background:transparent;color:#a7a6a4;font:700 22px/1 var(--font,sans-serif);cursor:pointer;border-radius:var(--r-sm,8px)}',
    '.blq-x svg{width:18px;height:18px;stroke:currentColor;stroke-width:2.6;fill:none;stroke-linecap:round}'
  ].join('\n');

  CM.defineGame('blorne-lessons', function (host) {
    var root, head, win, track, cur = null, S = null, gen = 0, arrows = [], red = {};
    var reduced = function () { return host.reduced(); };
    var HEAD_K = 0.29;   /* head row height as a share of the board width (frame aspect 1 / (1 + HEAD_K)) */

    function el(tag, cls, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }
    function wait(ms, g) { return new Promise(function (r) { setTimeout(function () { r(g === gen); }, ms); }); }
    function anim(e, frames, opt) { if (reduced() || !e.animate) return Promise.resolve(); var a = e.animate(frames, opt); return new Promise(function (r) { a.onfinish = a.oncancel = function () { r(); }; }); }
    function xy(sq) { if (sq === 'h-1') return [7, 0]; return [FILES.indexOf(sq[0]), +sq.slice(1)]; }
    function pieceSrc(code) { return host.pieceUrl(code[0], code[1]); }

    function mount() {
      if (!document.getElementById('blq-css')) { var st = el('style'); st.id = 'blq-css'; st.textContent = CSS; document.head.appendChild(st); }
      host.canvas.style.display = 'none';
      root = el('div', 'blq'); root.setAttribute('data-mode', 'blorne');
      head = el('div', 'blq-head');
      win = el('div', 'blq-win'); track = el('div', 'blq-track'); win.appendChild(track);
      root.appendChild(head); root.appendChild(win);
      host.el.appendChild(root);
      win.addEventListener('pointerdown', onDown);
      win.addEventListener('contextmenu', function (e) { e.preventDefault(); });
      layout();
    }

    /* ---------------- sizes ---------------- */
    function layout() {
      if (!root) return;
      var W = root.clientWidth || (host.size && host.size.bw) || 360;
      root.style.setProperty('--blq-ava', Math.round(W * 0.185) + 'px');
      root.style.setProperty('--blq-fs', Math.max(12, Math.min(17, W * 0.039)).toFixed(1) + 'px');
      root.style.setProperty('--blq-cfs', Math.max(12, Math.min(18, W * 0.04)).toFixed(1) + 'px');
      head.style.height = Math.round(W * HEAD_K) + 'px';
      win.style.width = W + 'px'; win.style.height = W + 'px';
      if (cur) placeBoard(cur, 0);
    }
    function boardGeom(B) {
      var W = win.clientWidth || 360, n = B.size, rows = n + (B.def.tile ? 1 : 0);
      var sq = Math.floor(W / rows), bw = sq * n;
      return { sq: sq, bw: bw, left: Math.floor((W - bw) / 2) };
    }
    function placeBoard(B, offset) {
      var g = boardGeom(B); B.g = g;
      B.el.style.width = g.bw + 'px'; B.el.style.height = g.bw + 'px';
      B.el.style.left = (g.left + (offset || 0)) + 'px'; B.el.style.setProperty('--sq', g.sq + 'px');
      Object.keys(B.sqEl).forEach(function (k) { posSq(B, k); });
      Object.keys(B.pcs).forEach(function (k) { pos(B, B.pcs[k], k); });
      if (B.tileEl) pos(B, B.tileEl, B.tileAt);
      if (B.qr) { B.qr.style.width = g.bw + 'px'; B.qr.style.height = g.bw + 'px'; B.qr.style.left = g.left + 'px'; }
      drawArrows(B);
    }
    function sqBox(B, sq) { var p = xy(sq), s = B.g.sq; return { x: p[0] * s, y: (B.size - p[1]) * s, s: s }; }
    function posSq(B, sq) { var b = sqBox(B, sq), e = B.sqEl[sq]; e.style.left = b.x + 'px'; e.style.top = b.y + 'px'; e.style.width = e.style.height = b.s + 'px'; }
    function pos(B, e, sq) { var b = sqBox(B, sq); e.style.left = b.x + 'px'; e.style.top = b.y + 'px'; }

    /* ---------------- boards ---------------- */
    function makeBoard(def) {
      var n = def.size, B = { def: def, size: n, sqEl: {}, pcs: {}, el: el('div', 'blq-board'), badges: [] };
      B.el.setAttribute('role', 'group'); B.el.setAttribute('aria-label', n + ' by ' + n + ' board');
      for (var r = n; r >= 1; r--) for (var f = 0; f < n; f++) {
        var name = FILES[f] + r, s = el('div', 'blq-sq'), dark = (f + r) % 2 === 1;   /* a1 dark */
        s.dataset.sq = name; s.style.background = dark ? DARK : LIGHT;
        if (f === 0) { var c1 = el('span', 'blq-co r', String(r)); c1.style.color = dark ? LIGHT : DARK; s.appendChild(c1); }
        if (r === 1) { var c2 = el('span', 'blq-co f', FILES[f]); c2.style.color = dark ? LIGHT : DARK; s.appendChild(c2); }
        B.sqEl[name] = s; B.el.appendChild(s);
      }
      if (def.tile) {   /* lewylessons puzzle 3: the a1 square is a loose tile; its slot below h1 is off the board */
        var slot = el('div', 'blq-sq'); slot.dataset.sq = def.tile.to; slot.style.background = 'transparent';
        B.sqEl[def.tile.to] = slot; B.el.appendChild(slot);
        B.sqEl[def.tile.from].classList.add('is-hole');
        B.tileEl = el('div', 'blq-tile is-home'); B.tileEl.style.background = ((xy(def.tile.from)[0] + xy(def.tile.from)[1]) % 2 === 1) ? DARK : LIGHT;
        B.tileAt = def.tile.from; B.el.appendChild(B.tileEl);
      }
      Object.keys(def.pieces).forEach(function (sq) { addPiece(B, sq, def.pieces[sq]); });
      B.svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); B.svg.setAttribute('class', 'blq-arrows'); B.el.appendChild(B.svg);
      return B;
    }
    function pieceEl(code) {
      var p = el('div', 'blq-pc'); p.dataset.code = code;
      if (code === 'wNR') {   /* the creator's knightrider: two knights, one behind the other */
        p.classList.add('nr'); p.innerHTML = '<img class="k2" alt="" draggable="false" src="' + pieceSrc('wN') + '"><img class="k1" alt="" draggable="false" src="' + pieceSrc('wN') + '">';
      } else p.innerHTML = '<img alt="" draggable="false" src="' + pieceSrc(code) + '">';
      return p;
    }
    function addPiece(B, sq, code) { var p = pieceEl(code); B.pcs[sq] = p; B.el.appendChild(p); if (B.g) pos(B, p, sq); return p; }
    function setCode(p, code) { var n = pieceEl(code); p.className = n.className; p.dataset.code = code; p.innerHTML = n.innerHTML; }

    function slide(B, e, from, to, ms) {
      var a = sqBox(B, from), b = sqBox(B, to);
      pos(B, e, to); e.classList.add('is-moving');
      return anim(e, [{ transform: 'translate(' + (a.x - b.x) + 'px,' + (a.y - b.y) + 'px)' }, { transform: 'translate(0,0)' }], { duration: ms || T.move, easing: 'ease-out' })
        .then(function () { e.classList.remove('is-moving'); });
    }
    function slideFrom(B, e, rect, to) {   /* after a drag: from where the finger let go */
      var b = sqBox(B, to), br = B.el.getBoundingClientRect();
      pos(B, e, to); e.classList.add('is-moving');
      return anim(e, [{ transform: 'translate(' + (rect.left - br.left - b.x) + 'px,' + (rect.top - br.top - b.y) + 'px)' }, { transform: 'translate(0,0)' }], { duration: T.move, easing: 'ease-out' })
        .then(function () { e.classList.remove('is-moving'); });
    }

    function badge(B, sq, kind) {
      var src = { blorne: DIR + 'blorne.png', checkmate: DIR + 'checkmate.svg', victory: DIR + 'victory.svg' }[kind];
      var b = el('img', 'blq-badge'); b.src = src; b.alt = ''; b.dataset.kind = kind; b.draggable = false;
      var x = sqBox(B, sq), k = 0.42 * x.s, n = B.size, p = xy(sq);
      var left = x.x + x.s - k * 0.66, top = x.y - k * 0.34;
      if (p[0] === n - 1) left = x.x + x.s - k - 0.02 * x.s;   /* right edge: keep it inside (as the creator's page does) */
      if (p[1] === n) top = x.y + 0.02 * x.s;                   /* top edge */
      b.style.left = left + 'px'; b.style.top = top + 'px';
      B.el.appendChild(b); B.badges.push(b);
      if (kind === 'blorne') { B.sqEl[sq].classList.add('is-blorne'); b.dataset.sq = sq; if (B.tileEl && B.tileAt === sq) { B.tileEl.dataset.bg = B.tileEl.style.background; B.tileEl.style.background = '#d59cde'; } }
      return b;
    }
    function clearBlorne(B) {
      B.badges = B.badges.filter(function (b) { if (b.dataset.kind !== 'blorne') return true; var s = B.sqEl[b.dataset.sq]; if (s) s.classList.remove('is-blorne'); if (B.tileEl && B.tileEl.dataset.bg) { B.tileEl.style.background = B.tileEl.dataset.bg; delete B.tileEl.dataset.bg; } b.remove(); return false; });
    }

    /* ---------------- Lewy ---------------- */
    function headPuzzle() {
      head.innerHTML = '';
      var talk = el('div', 'blq-talk');
      var lw = el('img', 'blq-lewy'); lw.src = DIR + 'lewy.png'; lw.alt = 'Lewy'; lw.draggable = false;
      var sp = el('div', 'blq-speech'); sp.setAttribute('role', 'status'); sp.setAttribute('aria-live', 'polite');
      sp.innerHTML = '<svg viewBox="0 0 34 60" preserveAspectRatio="none" aria-hidden="true"><path d="M34 0 C34 25 26 37 0 41 C6 54 19 60 34 60 Z"/></svg><span class="blq-say"></span>';
      talk.appendChild(lw); talk.appendChild(sp);
      var cnt = el('div', 'blq-count'); cnt.id = 'blq-count';
      head.appendChild(talk); head.appendChild(cnt);
      S.speech = sp; S.sayEl = sp.querySelector('.blq-say'); S.countEl = cnt; count();
    }
    function headCard() {   /* the Short at 0:00 / 0:07: the challenge card in the side panel */
      head.innerHTML = '';
      var c = el('div', 'blq-card');
      c.innerHTML = '<img class="p" alt="" src="' + DIR + 'lewy.png"><div><b><img alt="" src="' + DIR + 'blorne.png">Blorne Move Challenge</b><small>Lewy challenges you to play a Blorne move.</small>' +
        '<button type="button" class="btn btn--primary blq-join" style="min-height:34px!important;padding:4px 14px!important;font-size:14px!important">Join Challenge</button></div>';
      c.style.height = '100%'; c.style.boxSizing = 'border-box';
      head.appendChild(c);
      c.querySelector('.blq-join').onclick = join;
    }
    function count() { if (S.countEl) S.countEl.textContent = S.solved + '/6 puzzles solved'; }
    function bubble(on) {
      var sp = S.speech; if (!sp) return Promise.resolve();
      sp.classList.toggle('is-on', on);
      return anim(sp, [{ offset: 0, opacity: 0, transform: 'translateX(-26px)' }, { offset: 0.2, opacity: 0.08, transform: 'translateX(-20px)' }, { offset: 0.4, opacity: 0.26, transform: 'translateX(-11px)' },
        { offset: 0.56, opacity: 0.65, transform: 'translateX(-3.5px)' }, { offset: 0.76, opacity: 0.91, transform: 'translateX(-0.5px)' }, { offset: 1, opacity: 1, transform: 'translateX(0)' }],
        { duration: T.speech, direction: on ? 'normal' : 'reverse' });
    }
    function say(html, hold, g) {
      if (!S.sayEl) return Promise.resolve(false);
      S.sayEl.innerHTML = html; S.speech.style.fontSize = html.replace(/<[^>]+>/g, '').length > 60 ? 'calc(var(--blq-fs) * .86)' : '';
      S.lastSay = html.replace(/<[^>]+>/g, '');
      return bubble(true).then(function () { return wait(hold == null ? T.hold : hold, g); });
    }
    function unsay() { return bubble(false); }

    /* ---------------- flow ---------------- */
    function newGame() {
      gen++; S = { solved: 0, idx: -1, phase: 'intro', wrong: 0, turn: 0, moves: {}, sel: null };
      track.innerHTML = ''; arrows = []; red = {};
      cur = makeBoard({ size: 8, pieces: START }); track.appendChild(cur.el); placeBoard(cur, 0);
      headCard(); captured(null);
      host.status('Lewy challenges you to play a Blorne move.');
      var g = gen;
      wait(reduced() ? 50 : 900, g).then(function (ok) { if (ok && S.phase === 'intro') openModal(); });
    }
    function openModal() {
      closeModal();
      var ov = el('div', 'blq-intro'); ov.id = 'blq-intro';
      ov.innerHTML = '<div class="blq-modal" role="dialog" aria-label="Blorne Move Challenge"><button type="button" class="blq-x" aria-label="Close"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg></button>' +
        '<img class="p" alt="Lewy" src="' + DIR + 'lewy.png"><div style="flex:1 1 auto;min-width:0"><h3><img alt="" src="' + DIR + 'blorne.png">Blorne Move Challenge</h3>' +
        '<p>Lewy challenges you to play a Blorne move.</p><button type="button" class="btn btn--primary btn--big blq-join">Join Challenge</button></div></div>';
      root.appendChild(ov);
      ov.querySelector('.blq-join').onclick = join;
      ov.querySelector('.blq-x').onclick = closeModal;
      anim(ov.firstChild, [{ opacity: 0, transform: 'scale(.96)' }, { opacity: 1, transform: 'none' }], { duration: 220, easing: 'ease-out' });
      anim(ov, [{ opacity: 0 }, { opacity: 1 }], { duration: 220, easing: 'ease-out' });
    }
    function closeModal() { var o = document.getElementById('blq-intro'); if (o) o.remove(); }
    function join() {
      if (S.phase !== 'intro') return;
      closeModal(); S.phase = 'busy'; host.sound('move-self');
      headPuzzle(); loadPuzzle(0, true);
    }
    function loadPuzzle(i, first) {
      var g = gen, def = PUZ[i], old = cur, B = makeBoard(def);
      S.idx = i; S.wrong = 0; S.turn = 0; S.moves = copyMoves(def.o ? def.o[0].moves : def.moves); S.sel = null; S.moved = false;
      arrows = []; red = {};
      var W = win.clientWidth, gap = Math.round(W * 0.08);
      track.appendChild(B.el); placeBoard(B, W + gap);
      host.status('Puzzle ' + (i + 1) + ' of 6');
      captured(def);
      var go = reduced() ? Promise.resolve() : Promise.all([anim(old.el, [{ transform: 'translateX(0)' }, { transform: 'translateX(' + (-(W + gap)) + 'px)' }], { duration: T.slide, easing: 'cubic-bezier(.45,0,.2,1)', fill: 'forwards' }),
        anim(B.el, [{ transform: 'translateX(0)' }, { transform: 'translateX(' + (-(W + gap)) + 'px)' }], { duration: T.slide, easing: 'cubic-bezier(.45,0,.2,1)' })]);
      return go.then(function () {
        if (g !== gen) return;
        old.el.remove(); cur = B; placeBoard(B, 0); B.el.style.transform = '';
        S.phase = 'ready'; render();
        if (def.idle) idle(def, g);
        void first;
      });
    }
    function idle(def, g) {   /* the Short's two lines while the position sits unplayed (0:29, 0:54) */
      var t0 = Date.now();
      def.idle.forEach(function (ln) {
        wait(ln.at, g).then(function (ok) {
          if (!ok || S.moved || S.idx !== PUZ.indexOf(def) || S.phase !== 'ready' || Date.now() - t0 < ln.at - 50) return;
          say(ln.text, T.hold, g).then(function (ok2) { if (ok2 && S.phase === 'ready') unsay(); });
        });
      });
    }
    function copyMoves(m) { var o = {}; Object.keys(m).forEach(function (k) { o[k] = m[k].slice(); }); return o; }
    function captured(def) {
      if (!def || def.size !== 8 || def.fusion || def.tile) { host.setCaptured([], []); return; }
      var have = { w: {}, b: {} }, total = 0, ok = true;
      Object.keys(cur && cur.def === def ? piecesNow() : def.pieces).forEach(function () { total++; });
      var src = cur && cur.def === def ? piecesNow() : def.pieces;
      Object.keys(src).forEach(function (k) { var c = src[k]; have[c[0]][c[1]] = (have[c[0]][c[1]] || 0) + 1; });
      Object.keys(have).forEach(function (c) { Object.keys(have[c]).forEach(function (t) { if (have[c][t] > FULL[t]) ok = false; }); });
      if (!ok || total < 20) { host.setCaptured([], []); return; }
      var lost = function (c) { var out = []; ['P', 'N', 'B', 'R', 'Q'].forEach(function (t) { for (var i = have[c][t] || 0; i < FULL[t]; i++) out.push(pieceSrc(c + t)); }); return out; };
      host.setCaptured(lost('w'), lost('b'));   /* top (Gotham) has taken White's pieces, bottom (you) Black's: the Short's knight icons */
    }
    function piecesNow() { var o = {}; Object.keys(cur.pcs).forEach(function (k) { o[k] = cur.pcs[k].dataset.code; }); return o; }

    /* ---------------- input ---------------- */
    function sqAt(B, cx, cy) {
      var r = B.el.getBoundingClientRect(), s = B.g.sq, f = Math.floor((cx - r.left) / s), rk = B.size - Math.floor((cy - r.top) / s);
      if (B.def.tile && f === 7 && rk === 0) return 'h-1';
      if (f < 0 || f >= B.size || rk < 1 || rk > B.size) return null;
      return FILES[f] + rk;
    }
    function sources() { return Object.keys(S.moves); }
    function render() {
      var B = cur; if (!B) return;
      var tg = S.sel ? S.moves[S.sel] || [] : [];
      Object.keys(B.sqEl).forEach(function (k) {
        var e = B.sqEl[k];
        e.classList.toggle('is-sel', S.sel === k);
        e.classList.toggle('is-last', !!(S.last && S.last.indexOf(k) >= 0) && S.sel !== k);
        e.classList.toggle('is-red', !!red[k]);
        var t = tg.indexOf(k) >= 0, occ = !!B.pcs[k] && !(B.def.fusion && k === B.def.fusion.to && S.sel === B.def.fusion.from);
        e.classList.toggle('is-dot', t && !occ); e.classList.toggle('is-ring', t && occ);
        e.style.cursor = S.phase === 'ready' && (sources().indexOf(k) >= 0 || t) ? 'pointer' : '';
      });
      drawArrows(B);
    }
    var drag = null, rdrag = null;
    function onDown(e) {
      if (!cur || S.phase !== 'ready') return;
      var sq = sqAt(cur, e.clientX, e.clientY);
      if (e.button === 2) { rdrag = { from: sq }; win.setPointerCapture(e.pointerId); win.onpointerup = onRUp; return; }
      if (e.button !== 0 && e.pointerType === 'mouse') return;
      if (Object.keys(red).length || arrows.length) { red = {}; arrows = []; }
      if (S.sel && sq && (S.moves[S.sel] || []).indexOf(sq) >= 0) { var f0 = S.sel; S.sel = null; render(); play(f0, sq); return; }
      if (sq && S.moves[sq]) {
        S.sel = S.sel === sq ? null : sq; render();
        if (!S.sel) return;
        var pc = cur.pcs[sq] || (cur.def.tile && sq === cur.tileAt ? cur.tileEl : null);
        if (!pc) return;
        drag = { id: e.pointerId, from: sq, pc: pc, x: e.clientX, y: e.clientY, ghost: null };
        try { win.setPointerCapture(e.pointerId); } catch (_) { }
        win.onpointermove = onMove; win.onpointerup = win.onpointercancel = onUp;
      } else { S.sel = null; render(); }
    }
    function onMove(e) {
      if (!drag || e.pointerId !== drag.id) return;
      if (!drag.ghost) {
        if (Math.hypot(e.clientX - drag.x, e.clientY - drag.y) < 6) return;
        var r = drag.pc.getBoundingClientRect(); drag.gx = r.width / 2; drag.gy = r.height / 2;
        drag.ghost = drag.pc.cloneNode(true); drag.ghost.className += ' blq-ghost'; drag.ghost.style.width = r.width + 'px'; drag.ghost.style.height = r.height + 'px';
        drag.ghost.style.left = drag.ghost.style.top = '0';
        document.body.appendChild(drag.ghost); drag.pc.classList.add('is-drag');
      }
      drag.ghost.style.left = (e.clientX - drag.gx) + 'px'; drag.ghost.style.top = (e.clientY - drag.gy) + 'px';
    }
    function onUp(e) {
      var d = drag; drag = null; win.onpointermove = win.onpointerup = win.onpointercancel = null;
      if (!d || !d.ghost) return;
      var rect = d.ghost.getBoundingClientRect(); d.ghost.remove(); d.pc.classList.remove('is-drag');
      var to = e.type === 'pointerup' ? sqAt(cur, e.clientX, e.clientY) : null;
      if (to && (S.moves[d.from] || []).indexOf(to) >= 0) { S.sel = null; render(); play(d.from, to, rect); }
      else { slideFrom(cur, d.pc, rect, d.from); }
    }
    function onRUp(e) {   /* right click: a red square; right drag: an orange arrow (the annotations the Short draws, 0:22-0:54) */
      win.onpointerup = null; var a = rdrag; rdrag = null; if (!a || !cur) return;
      var to = sqAt(cur, e.clientX, e.clientY);
      if (!a.from || !to) return;
      if (a.from === to) { if (red[to]) delete red[to]; else red[to] = 1; }
      else { var k = a.from + to, i = arrows.indexOf(k); if (i >= 0) arrows.splice(i, 1); else arrows.push(k); }
      render();
    }
    function drawArrows(B) {
      if (!B.svg || !B.g) return;
      var s = B.g.sq, n = B.size, c = function (sq) { var p = xy(sq); return [(p[0] + 0.5) * s, (n - p[1] + 0.5) * s]; };
      B.svg.setAttribute('viewBox', '0 0 ' + B.g.bw + ' ' + B.g.bw); B.svg.setAttribute('width', B.g.bw); B.svg.setAttribute('height', B.g.bw);
      B.svg.innerHTML = (B === cur ? arrows : []).map(function (k) {
        var a = c(k.slice(0, 2)), b = c(k.slice(2)), dx = Math.abs(xy(k.slice(0, 2))[0] - xy(k.slice(2))[0]), dy = Math.abs(xy(k.slice(0, 2))[1] - xy(k.slice(2))[1]);
        var pts = (dx === 1 && dy === 2) || (dx === 2 && dy === 1) ? [a, dy === 2 ? [a[0], b[1]] : [b[0], a[1]], b] : [a, b];
        var w = s * 0.18, last = pts[pts.length - 1], prev = pts[pts.length - 2], ang = Math.atan2(last[1] - prev[1], last[0] - prev[0]), hl = s * 0.42, hw = s * 0.4;
        var tip = [last[0] - Math.cos(ang) * s * 0.1, last[1] - Math.sin(ang) * s * 0.1], base = [tip[0] - Math.cos(ang) * hl, tip[1] - Math.sin(ang) * hl];
        var line = pts.slice(0, -1).concat([base]).map(function (p) { return p[0].toFixed(1) + ',' + p[1].toFixed(1); }).join(' ');
        var nx = -Math.sin(ang) * hw / 2, ny = Math.cos(ang) * hw / 2;
        return '<polyline points="' + line + '" fill="none" stroke="rgba(255,170,0,.8)" stroke-width="' + w.toFixed(1) + '" stroke-linejoin="miter"/>' +
          '<polygon fill="rgba(255,170,0,.8)" points="' + tip.map(function (v) { return v.toFixed(1); }).join(',') + ' ' + (base[0] + nx).toFixed(1) + ',' + (base[1] + ny).toFixed(1) + ' ' + (base[0] - nx).toFixed(1) + ',' + (base[1] - ny).toFixed(1) + '"/>';
      }).join('');
    }

    /* ---------------- a move ---------------- */
    function play(from, to, dragRect) {
      if (S.phase !== 'ready') return;
      var B = cur, def = B.def, g = gen; S.phase = 'busy'; S.moved = true; S.sel = null; clearBlorne(B); red = {}; arrows = [];
      if (S.speech && S.speech.classList.contains('is-on')) unsay();
      /* the loose tile (puzzle 3) */
      if (def.tile && from === B.tileAt && B.tileEl) {
        delete S.moves[from]; B.tileAt = to; B.tileEl.classList.remove('is-home'); B.sqEl[to].style.background = 'transparent';
        S.moves[def.e[0]] = (S.moves[def.e[0]] || []).concat([to]); host.sound('move-self');
        (dragRect ? slideFrom(B, B.tileEl, dragRect, to) : slide(B, B.tileEl, from, to)).then(function () { if (g !== gen) return; S.last = [from, to]; S.phase = 'ready'; render(); });
        return;
      }
      var step = def.o ? def.o[S.turn] : def, right = from === step.e[0] && to === step.e[1];
      var fus = def.fusion && from === def.fusion.from && to === def.fusion.to;
      var pc = B.pcs[from], taken = B.pcs[to] && !fus ? B.pcs[to] : null, takenCode = taken && taken.dataset.code;
      delete B.pcs[from];
      if (taken) taken.remove();
      if (fus) { var other = B.pcs[to]; if (other) other.remove(); }
      B.pcs[to] = pc;
      var promo = right && def.promotion;
      host.sound(taken ? 'capture' : promo ? 'promote' : right && step.check ? 'move-check' : 'move-self');
      var moved = dragRect ? slideFrom(B, pc, dragRect, to) : slide(B, pc, from, to);
      moved.then(function () {
        if (g !== gen) return null;
        S.last = [from, to]; render();
        if (fus) { setCode(pc, def.fusion.piece); badge(B, to, 'blorne'); delete S.moves[from]; S.moves[to] = def.fusion.targets.slice(); S.phase = 'ready'; render(); return null; }
        if (promo) setCode(pc, def.promotion);
        if (right && step.blorne) badge(B, to, 'blorne');
        captured(def);
        if (right && step.mate) return finale(step);
        if (right) return say(step.victory, T.hold, g).then(function (ok) { if (!ok) return null; return step.a ? reply(step) : nextPuzzle(); });
        var line = def.t[Math.min(S.wrong++, def.t.length - 1)];
        return say(line, T.hold, g).then(function (ok) {
          if (!ok) return null;
          /* walking: the piece goes back, whatever it took comes back */
          delete B.pcs[to]; B.pcs[from] = pc;
          if (taken) { B.el.insertBefore(taken, pc); B.pcs[to] = taken; pos(B, taken, to); taken.dataset.code = takenCode; }
          S.last = null;
          return Promise.all([slide(B, pc, to, from), unsay()]).then(function () { if (g !== gen) return; S.phase = 'ready'; render(); });
        });
      });
    }
    function reply(step) {   /* puzzle 6: Black answers */
      var B = cur, g = gen, f = step.a[0], t = step.a[1], pc = B.pcs[f], taken = B.pcs[t];
      clearBlorne(B);
      if (taken) taken.remove();
      delete B.pcs[f]; B.pcs[t] = pc;
      host.sound(taken ? 'capture' : 'move-opponent');
      return slide(B, pc, f, t).then(function () {
        if (g !== gen) return;
        S.last = [f, t]; S.turn++; S.moves = copyMoves(B.def.o[S.turn].moves); captured(B.def);
        return unsay().then(function () { if (g !== gen) return; S.phase = 'ready'; render(); });
      });
    }
    function nextPuzzle() {
      S.solved++; count();
      var i = S.idx + 1; unsay();
      if (i >= PUZ.length) return null;
      return loadPuzzle(i);
    }
    function finale(step) {   /* Rxh8#: the creator's checkmate and victory badges, his closing lines, then the Short's QR code */
      var B = cur, g = gen; S.phase = 'done'; S.solved++; count();
      badge(B, step.mate.king, 'checkmate'); badge(B, step.mate.winner, 'victory');
      host.status('Checkmate. White wins.');
      var lines = B.def.n, i = 0;
      var next = function () {
        if (g !== gen) return null;
        var ln = lines[i++]; if (!ln) return null;
        if (ln.s === null) return say(ln.text, 2600, g).then(function (ok) { if (ok) qr(); });
        return say(ln.text, ln.s, g).then(function (ok) { if (!ok) return null; return unsay().then(next); });
      };
      return next();
    }
    function qr() {   /* the Short's last frame (1:10): the board is a QR code to lewylessons.com, in the creator's square colours */
      var B = cur, g = gen, a = el('a', 'blq-qr');
      a.href = 'https://lewylessons.com/'; a.target = '_blank'; a.rel = 'noopener'; a.setAttribute('aria-label', 'QR code: lewylessons.com');
      a.innerHTML = '<img alt="" src="' + DIR + 'qr.svg">';
      B.qr = a; win.appendChild(a); placeBoard(B, 0);
      var tk = head.querySelector('.blq-talk'); if (tk) tk.style.visibility = 'hidden';
      host.status('Scan it: lewylessons.com');
      anim(a, [{ opacity: 0 }, { opacity: 1 }], { duration: reduced() ? 1 : 120, fill: 'forwards' }).then(function () { a.style.opacity = 1; });
      wait(2600, g).then(function (ok) { if (ok) host.over({ result: 'win', title: 'Blorne Move Challenge', why: '6/6 puzzles solved', newLabel: 'Play again' }); });
    }

    return {
      start: function () { var gc = document.getElementById('game-controls'); if (gc) { gc.hidden = true; gc.innerHTML = ''; } mount(); newGame(); },
      newGame: function () { newGame(); },
      stop: function () { gen++; closeModal(); var gh = document.querySelector('.blq-ghost'); if (gh) gh.remove(); },
      key: function () { },
      resize: function () { layout(); },
      redraw: function () { layout(); },
      /* QA hooks (tools/qa_blorne_short.py): read-only state and the puzzle table */
      _qa: function () { return { phase: S.phase, idx: S.idx, solved: S.solved, turn: S.turn, moves: S.moves, pieces: cur ? piecesNow() : {}, say: S.lastSay || '', sayOn: !!(S.speech && S.speech.classList.contains('is-on')), badges: cur ? cur.badges.map(function (b) { return b.dataset.kind; }) : [], tileAt: cur && cur.tileAt || null, qr: !!(cur && cur.qr) }; },
      _puz: PUZ,
      _goto: function (i) { if (S.phase === 'intro') { closeModal(); headPuzzle(); } S.phase = 'busy'; S.solved = i; count(); return loadPuzzle(i); }
    };
  });
})();
