/* Per-mode sound identity guard (owner 2026-11-29: "the last few modes you made ... kept using the same starting match
   sound and in general all the sounds. Fix that.").

   FEATURED_ERA: every mode whose video (data/videos.json `date`) is on or after this date and that has a
   data/modes/<id>.js must have its OWN sound set: its own game-start (not one of the shared core takes, not a family
   start, and not another featured-era mode's), and its own move-self / move-opponent / capture / move-check (not the
   core files, not another featured-era mode's). Horror modes in js/fx/horror-cine.js need their own 'cine-hit'
   (the intro sting; otherwise every horror intro plays the shared explosion) and, when they have a loss scare that is
   not their own, their own 'jumpscare'. The cutoff is the first video of the v9 pass (Waldo, 2026-11-21); older modes
   keep the shared / family sets until someone gives them their own.
   Resolution is exactly js/core/sound.js (tools/sfx/mode_sound_table.mjs runs it in a vm). New modes: see
   templates/new-mode/SOUND_CHECKLIST.md. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadSpec, resolvedFor, featuredEra } from '../tools/sfx/mode_sound_table.mjs';

export const FEATURED_ERA = '2026-11-21';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const ERA = featuredEra(FEATURED_ERA);
const SETS = (() => { const t = fs.readFileSync(path.join(ROOT, 'js/core/sound-sets.js'), 'utf8'); return JSON.parse(t.slice(t.indexOf('{'), t.lastIndexOf('}') + 1)); })();
const CORE_TAKES = SETS.takes['game-start'];
const FAMILY_FILES = new Set(Object.values(SETS.families).flatMap((f) => Object.values(f)));
const BOARD = ['move-self', 'move-opponent', 'capture', 'move-check'];
const rows = ERA.map((v) => { const s = loadSpec(v.id); return { ...v, spec: s, r: resolvedFor(v.id, s) }; });

test('featured era is not empty and starts at the documented cutoff', () => {
  assert.ok(rows.length >= 6, 'expected the recent modes, got ' + rows.map((x) => x.id).join(', '));
  for (const x of rows) assert.ok(x.date >= FEATURED_ERA);
});

test('every featured-era mode has its own game-start, and no two share one', () => {
  const seen = new Map();
  for (const { id, title, r } of rows) {
    const s = r['game-start'];
    assert.ok(s && !CORE_TAKES.includes(s) && !s.startsWith('assets/sounds/'), `${id} (${title.slice(0, 40)}) plays a shared start: ${s}`);
    assert.ok(!FAMILY_FILES.has(s), `${id} plays a family start: ${s}`);
    assert.ok(fs.existsSync(path.join(ROOT, s)), `${id}: missing ${s}`);
    assert.ok(!seen.has(s), `${id} and ${seen.get(s)} share the start ${s}`);
    seen.set(s, id);
  }
});

test('every featured-era mode has its own move / capture / check sounds, and no two share one', () => {
  for (const ev of BOARD) {
    const seen = new Map();
    for (const { id, r } of rows) {
      const f = r[ev];
      assert.ok(f && !f.startsWith('assets/sounds/'), `${id}: ${ev} falls back to the shared ${f}`);
      assert.ok(fs.existsSync(path.join(ROOT, f)), `${id}: missing ${f}`);
      assert.ok(!seen.has(f), `${id} and ${seen.get(f)} share ${ev} ${f}`);
      seen.set(f, id);
    }
  }
});

test('featured-era horror modes have their own cine-hit (and scare where the mode borrows the shared one)', () => {
  const cine = fs.readFileSync(path.join(ROOT, 'js/fx/horror-cine.js'), 'utf8');
  const seen = new Map();
  for (const { id, spec } of rows) {
    const m = cine.match(new RegExp("'" + id.replace(/[-]/g, '\\-') + "': \\{([^\\n]*)\\}"));
    if (!m) continue;
    const snd = spec.sounds || {};
    assert.ok(snd['cine-hit'], `${id}: horror intro would play the shared explosion (no 'cine-hit' in its sounds)`);
    assert.ok(fs.existsSync(path.join(ROOT, snd['cine-hit'])), `${id}: missing ${snd['cine-hit']}`);
    assert.ok(!seen.has(snd['cine-hit']), `${id} and ${seen.get(snd['cine-hit'])} share a cine-hit`);
    seen.set(snd['cine-hit'], id);
    if (/scare: A\(/.test(m[1]) && !/own: 1/.test(m[1])) assert.ok(snd.jumpscare, `${id}: its loss scare would play the shared jumpscare`);
  }
});

test('every file in a featured-era sounds map exists', () => {
  for (const { id, spec } of rows) {
    for (const [k, v] of Object.entries(spec.sounds || {})) {
      if (typeof v !== 'string') continue;
      assert.ok(fs.existsSync(path.join(ROOT, v)), `${id}: sounds.${k} -> missing ${v}`);
    }
  }
});
