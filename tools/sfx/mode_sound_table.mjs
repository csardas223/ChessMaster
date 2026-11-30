/* Which file each sound event resolves to, per mode, exactly as js/core/sound.js resolves it in a game
   (CM.sound.scope(spec.sounds, id): family set > per-id override > the mode's own `sounds` map; game-start without
   any of those is one of the shared core takes).
   Usage (repo root): node tools/sfx/mode_sound_table.mjs [id ...] [--json]
   With no ids: the featured-era modes (data/modes/*.js whose video date in data/videos.json is on or after
   FEATURED_ERA in test/mode-sounds.test.mjs). */
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', '..');
export const EVENTS = ['game-start', 'move-self', 'move-opponent', 'capture', 'move-check', 'castle', 'promote', 'game-end', 'victory', 'defeat', 'draw'];

export function loadSpec(id) {
  const file = path.join(ROOT, 'data', 'modes', id + '.js');
  let spec = null;
  const noop = () => {};
  const CM = new Proxy({ mode: (s) => { spec = s; } }, { get: (t, k) => (k in t ? t[k] : noop) });
  const win = { CM };
  const ctx = { CM, window: win, console: { log: noop, warn: noop }, document: undefined };
  vm.runInNewContext(fs.readFileSync(file, 'utf8'), ctx, { timeout: 2000 });
  return spec || {};
}

export function soundEngine() {
  const win = { CM: {} };
  const doc = { addEventListener() {}, removeEventListener() {} };
  const ctx = { window: win, document: doc, Audio: function () { return {}; }, console };
  vm.runInNewContext(fs.readFileSync(path.join(ROOT, 'js/core/sound-sets.js'), 'utf8'), ctx);
  vm.runInNewContext(fs.readFileSync(path.join(ROOT, 'js/core/sound.js'), 'utf8'), ctx);
  return win.CM.sound;
}

export function resolvedFor(id, spec) {
  const S = soundEngine();
  S.scope(spec.sounds || null, id);
  const out = {};
  for (const e of EVENTS) out[e] = S.resolved(e);
  /* ability sounds: every other key in the mode's map */
  out.abilities = Object.keys(spec.sounds || {}).filter((k) => !EVENTS.includes(k) && !['move', 'check', 'start', 'end'].includes(k)).map((k) => k + '=' + spec.sounds[k]);
  return out;
}

export function featuredEra(cutoff) {
  const vids = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/videos.json'), 'utf8'));
  return vids.filter((v) => v.date >= cutoff && fs.existsSync(path.join(ROOT, 'data/modes', v.id + '.js')))
    .sort((a, b) => (a.date < b.date ? 1 : -1)).map((v) => ({ id: v.id, date: v.date, title: v.title }));
}

if (import.meta.url === 'file://' + process.argv[1]) {
  const args = process.argv.slice(2);
  let ids = args.filter((a) => !a.startsWith('--'));
  if (!ids.length) {
    const t = fs.readFileSync(path.join(ROOT, 'test/mode-sounds.test.mjs'), 'utf8').match(/FEATURED_ERA = '([\d-]+)'/);
    ids = featuredEra(t ? t[1] : '2026-11-21').map((v) => v.id);
  }
  const rows = ids.map((id) => { const s = loadSpec(id); return { id, name: s.name, ...resolvedFor(id, s) }; });
  if (args.includes('--json')) console.log(JSON.stringify(rows, null, 1));
  else for (const r of rows) {
    console.log('== ' + r.id + ' ' + r.name);
    for (const e of EVENTS) console.log('  ' + e.padEnd(14) + r[e]);
    console.log('  abilities     ' + (r.abilities.join(', ') || '-'));
  }
}
