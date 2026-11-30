/* Sovereigns (data/modes/Qkj02_53ZBk.js, Chess.com variant from video Qkj02_53ZBk): the variant's rules in the engine.
   Sources per rule: research/modes/Qkj02_53ZBk.json. Run with `npm test`. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';
import { makeSandbox } from './engine-sandbox.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const ID = 'Qkj02_53ZBk';

function load(fen, turn, hands) {
  const sb = makeSandbox();
  vm.runInContext(fs.readFileSync(path.join(ROOT, 'data/modes', ID + '.js'), 'utf8'), sb, { filename: ID + '.js' });
  const CM = sb.CM;
  const raw = CM.MODES[ID];
  const spec = CM.spec.normalize(Object.assign({}, raw, fen ? { setup: { fen, turn: turn || 'w', hands: hands || { w: [], b: [] } } } : {}));
  const V = CM.spec.buildVariant(spec, raw.hooks);
  const st = CM.spec.initialState(V, spec);
  if (turn) st.turn = turn;
  return { CM, V, st };
}
const to = (V, list, from) => Array.from(list).filter((m) => m.f === V.geo.parse(from)).map((m) => V.geo.name(m.t)).sort();
const mv = (V, st, f, t) => { const m = V.legal(st).find((x) => x.f === V.geo.parse(f) && x.t === V.geo.parse(t)); assert.ok(m, f + t + ' should be legal'); return V.make(st, m); };

test('start: setup from the FEN4, White to move, Black banks one Wazir', () => {
  const { V, st } = load();
  const at = (s) => { const p = st.b[V.geo.parse(s)]; return p ? p.c + p.t : '-'; };
  assert.deepEqual(['a1', 'b1', 'c1', 'd1', 'e1', 'f1', 'g1', 'h1'].map(at), ['wR', 'wN', 'wB', 'wU', 'wK', 'wB', 'wN', 'wR']);
  assert.deepEqual(['a8', 'b8', 'c8', 'd8', 'e8', 'f8', 'g8', 'h8'].map(at), ['bR', 'bH', 'bY', 'bU', 'bK', 'bY', 'bH', 'bR']);
  assert.deepEqual(['b6', 'g6', 'b5', 'c5', 'f5', 'g5'].map(at), ['bT', 'bT', 'bW', 'bW', 'bW', 'bW']);
  assert.equal(st.turn, 'w');
  assert.deepEqual(Array.from(st.hands.b), ['W']);
  assert.equal(V.def('K').royal, true);
  assert.ok(!V.def('U').royal, 'the d-file king is not royal');
});

test('piece moves: Wazir, Alibaba, Dabbaba-rider, Xiangqi horse, non-royal king', () => {
  const { V, st } = load('4k3/8/8/8/3w4/8/8/4K3', 'b');
  assert.deepEqual(to(V, V.legal(st), 'd4'), ['c4', 'd3', 'd5', 'e4']);
  const a = load('4k3/8/8/8/3y4/8/8/4K3', 'b');
  assert.deepEqual(to(a.V, a.V.legal(a.st), 'd4'), ['b2', 'b4', 'b6', 'd2', 'd6', 'f2', 'f4', 'f6']);
  const a2 = load('4k3/8/8/2PPP3/2PyP3/2PPP3/8/4K3', 'b');   /* jumps over a full ring */
  assert.equal(to(a2.V, a2.V.legal(a2.st), 'd4').length, 8);
  const d = load('4k3/8/8/8/3t4/8/8/4K3', 'b');
  assert.deepEqual(to(d.V, d.V.legal(d.st), 'd4'), ['b4', 'd2', 'd6', 'd8', 'f4', 'h4']);
  const d2 = load('3k4/3P4/8/3P4/3t4/8/8/4K3', 'b');   /* leaps over the pawn on d5 to d6 (d8 is its own king) */
  assert.ok(to(d2.V, d2.V.legal(d2.st), 'd4').includes('d6'), 'leaps over d5');
  const d3 = load('4k3/8/3P4/8/3t4/8/8/4K3', 'b');     /* the landing square d6 is occupied: capture, stop */
  const d3m = to(d3.V, d3.V.legal(d3.st), 'd4');
  assert.ok(d3m.includes('d6') && !d3m.includes('d8'));
  const h = load('4k3/8/8/8/3h4/3P4/8/4K3', 'b');      /* leg d3 blocked: no c2 / e2; others free */
  assert.deepEqual(to(h.V, h.V.legal(h.st), 'd4'), ['b3', 'b5', 'c6', 'e6', 'f3', 'f5']);
  const u = load('4k3/8/8/8/3U4/8/8/4K3', 'w');
  assert.equal(to(u.V, u.V.legal(u.st), 'd4').length, 8);
});

test('the non-royal king may be attacked and captured; only the royal king is checked', () => {
  const { V, st } = load('4k3/8/8/8/8/8/3r4/3UK3', 'w');   /* black rook d2 attacks the non-royal d1 */
  assert.equal(V.inCheck(st, 'w'), false);
  const b = load('4k3/8/8/8/8/8/3r4/3UK3', 'b');
  const n = mv(b.V, b.st, 'd2', 'd1');
  assert.equal(n.b[b.V.geo.parse('d1')].t, 'R');
  assert.equal(b.V.result(n, b.V.legal(n)), null);
});

test('drop: the banked Wazir lands only on Black\'s half (ranks 5-8), and captures never enter the bank', () => {
  const { V, st } = load('4k3/8/8/8/8/8/8/R3K3', 'b', { w: [], b: ['W'] });
  const drops = Array.from(V.legal(st)).filter((m) => m.drop);
  assert.ok(drops.length > 0);
  assert.ok(drops.every((m) => V.geo.rank(m.t) >= 5), 'only ranks 5-8');
  assert.ok(drops.some((m) => V.geo.name(m.t) === 'h6'), 'h6 as in the video (2:18)');
  const n = V.make(st, drops.find((m) => V.geo.name(m.t) === 'a5'));
  assert.equal(n.b[V.geo.parse('a5')].t, 'W');
  assert.equal(n.hands.b.length, 0, 'the bank is empty after the drop');
  const n2 = mv(V, n, 'a1', 'a5');   /* White takes the dropped Wazir: nothing goes to White's hand */
  assert.equal(n2.hands.w.length, 0);
  assert.equal(Array.from(V.legal(n2)).filter((m) => m.drop).length, 0);
});

test('seven checks win; the counter counts each checking move', () => {
  const g = load('4k3/8/8/8/8/8/8/R3K3', 'w');
  g.st.checks = { w: 6, b: 0 };   /* White has given six checks; Ra8+ is the seventh */
  const n = mv(g.V, g.st, 'a1', 'a8');
  assert.equal(n.checks.w, 7);
  const r = g.V.result(n, g.V.legal(n));
  assert.ok(r && r.w === 'w' && /7 checks/.test(r.why), JSON.stringify(r));
  const g6 = load('4k3/8/8/8/8/8/8/R3K3', 'w');
  g6.st.checks = { w: 5, b: 0 };
  const n6 = mv(g6.V, g6.st, 'a1', 'a8');
  assert.equal(n6.checks.w, 6);
  assert.equal(g6.V.result(n6, g6.V.legal(n6)), null, 'six checks do not end it');
});

test('stalemate: the stalemated side loses', () => {
  /* White Kf7 + pawn g6, Black Kh8 to move: no legal move, not in check */
  const { V, st } = load('7k/5K2/6P1/8/8/8/8/8', 'b');
  const legal = V.legal(st);
  assert.equal(legal.length, 0);
  assert.equal(V.inCheck(st, 'b'), false);
  const r = V.result(st, legal);
  assert.ok(r && r.w === 'w' && r.why === 'stalemate', JSON.stringify(r));
});

test('promotion: a white pawn promotes on rank 7 to N, R or B', () => {
  const { V, st } = load('4k3/8/P7/8/8/8/8/4K3', 'w');
  const p = Array.from(V.legal(st)).filter((m) => m.f === V.geo.parse('a6'));
  assert.deepEqual(p.map((m) => m.promo).sort(), ['B', 'N', 'R']);
  assert.ok(p.every((m) => V.geo.name(m.t) === 'a7'));
});
