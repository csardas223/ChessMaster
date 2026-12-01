/* Brilliant Move Hunt (data/modes/3eP9gACPu-E.js, video "Chess, But It's BIG NEWS"): the parts that run without a browser.
   Sources: research/modes/3eP9gACPu-E.json. The grading itself is MirrorFish's review (test/mirror-review.test.mjs).
   Run with `npm test`. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';
import { makeSandbox } from './engine-sandbox.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const ID = '3eP9gACPu-E';

function load() {
  const sb = makeSandbox();
  vm.runInContext(fs.readFileSync(path.join(ROOT, 'js/bot/bot.js'), 'utf8'), sb, { filename: 'bot.js' });
  vm.runInContext(fs.readFileSync(path.join(ROOT, 'js/modes/g2_fish.js'), 'utf8'), sb, { filename: 'g2_fish.js' });
  vm.runInContext(fs.readFileSync(path.join(ROOT, 'data/modes', ID + '.js'), 'utf8'), sb, { filename: ID + '.js' });
  const CM = sb.CM, raw = CM.MODES[ID], spec = CM.spec.normalize(raw);
  const V = CM.spec.buildVariant(spec, raw.hooks);
  return { CM, V, raw, spec, st: CM.spec.initialState(V, spec) };
}
const uci = (V, m) => (m ? V.geo.name(m.f) + V.geo.name(m.t) : null);

test('mode: normal chess, 3 | 0, Chess.com Green, Stockfish bot, own sound set incl. the Brilliant sting', () => {
  const { raw, V, st, CM } = load();
  assert.equal(raw.setup.fen, 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR');
  assert.equal(JSON.stringify(raw.clock), JSON.stringify({ w: 180, b: 180, inc: 0 }));
  assert.equal(raw.board.light + raw.board.dark, '#ebecd0#739552');
  assert.equal(raw.bot.engine, 'stockfish');
  assert.equal(V.legal(st).length, 20);
  assert.ok(CM.bot.stockfishCompatible(V), 'the hooks must not stop Stockfish from playing');
  for (const k of ['game-start', 'move-self', 'move-opponent', 'capture', 'move-check', 'castle', 'promote', 'victory', 'defeat', 'draw', 'brilliant']) {
    assert.ok(raw.sounds[k] && raw.sounds[k].startsWith('assets/modes/' + ID + '/bmh_'), k);
    assert.ok(fs.existsSync(path.join(ROOT, raw.sounds[k])), raw.sounds[k]);
  }
});

test('game 2 book: the video\'s ...c5, ...Qb6, ...Nc6, ...d6, ...e5 against the London (3:31-4:09)', () => {
  const { CM, V } = load();
  let { st } = load();
  const play = (u) => { const m = V.fromUCI(V.legal(st), u); assert.ok(m, u); st = m.n || V.make(st, m); };
  const book = ['c7c5', 'd8b6', 'b8c6', 'd7d6', 'e7e5', 'g7g6', 'f8g7'], got = [];
  for (const w of ['d2d4', 'c1f4', 'e2e3', 'g1f3', 'b2b3']) { play(w); const u = uci(V, CM.bot.bookMove(V, st, V.legal(st), { book })); got.push(u); play(u); }
  assert.deepEqual(got, ['c7c5', 'd8b6', 'b8c6', 'd7d6', 'e7e5']);
});

test('book never hangs a piece and stops after bookPlies', () => {
  const { CM, V, spec } = load();
  /* Black to move; the white pawn on d5 covers c6, so ...Nc6 would hang the knight */
  const st = CM.spec.initialState(V, Object.assign({}, spec, { setup: { fen: 'rnbqkbnr/pp1ppppp/8/2pP4/8/8/PPP1PPPP/RNBQKBNR', turn: 'b' } }));
  assert.equal(uci(V, CM.bot.bookMove(V, st, V.legal(st), { book: ['b8c6'] })), null);
  const late = Object.assign({}, st, { ply: 20 });
  assert.equal(CM.bot.bookMove(V, late, V.legal(late), { book: ['g8f6'] }), null);
});

test('11...Na4!! (Byrne - Fischer 1956) is a sacrifice in the MirrorFish review, and grades Brilliant on its scores', () => {
  const { CM, V, spec } = load();
  const R = CM.mirrorReview;
  const st = CM.spec.initialState(V, Object.assign({}, spec, { setup: { fen: 'r2q1rk1/pp2ppbp/1np2np1/2Q3B1/3PP1b1/2N2N2/PP3PPP/3RKB1R', turn: 'b' } }));
  const m = V.fromUCI(V.legal(st), 'b6a4');
  assert.ok(m && R.isSacrifice(V, st, m), 'Na4 leaves the knight en prise');
  /* Stockfish 18 depth 16 scores from tools/mirror_validate/fairy_sf18_d16.json (Game of the Century#21) */
  assert.equal(R.grade({ best: { cp: 169 }, second: { cp: 23 }, played: { cp: 169 }, playedIsBest: true, sac: true }).k, 'brilliant');
});
