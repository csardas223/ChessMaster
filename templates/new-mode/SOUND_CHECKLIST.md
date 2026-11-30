# New-mode sound checklist

Owner, 2026-11-29: the recent modes "kept using the same starting match sound and in general all the sounds".
Every new mode gets its own sound identity. `npm test` (test/mode-sounds.test.mjs) fails when a mode from
`FEATURED_ERA` (2026-11-21) on plays a shared start, shares a start or a board cue with another recent mode, or a
horror mode borrows the shared intro sting.

1. **Theme first.** Write one line on what the video sounds like (place, material, monster, mood). SCP modes are
   eerie but each SCP differs (forest and whispers, papier-mache, cracking stone, inside your head...); a Chess.com
   variant stays crisp and readable.
2. **The set** (keys of the mode's `sounds` map, all resolved by `CM.sound.scope`, js/core/sound.js):
   - `game-start`: a bespoke 1.5-2.8 s start, never a core take, a family start or another mode's start.
   - `move-self`, `move-opponent`, `capture`, `move-check`, `castle`, `promote`: 60-450 ms, crisp; the mode's own
     material on a short low body. Give the set one tonal signature (a `TONE` entry in tools/sfx/modes_v9.py).
   - `victory`, `defeat`, `draw`: the mode's knock + a bowed swell (no struck tones).
   - horror modes in js/fx/horror-cine.js: `cine-hit` (intro / key-capture sting; else the shared explosion plays) and
     `jumpscare` when its REG entry has `scare:` without `own: 1`.
   - keep the mode's ability sounds; check they do not duplicate another mode's.
3. **Build** a section in `tools/sfx/modes_v9.py` (SETS table), then `python3 tools/sfx/make_v9.py <names>` and
   `python3 tools/sfx/wire_v9.py` (adds the keys to `data/modes/<id>.js`).
4. **Rules.** CC0 clips from `tools/sfx/sources/` only (new clips: CC0 or a licence that allows redistribution as sound
   effects, listed in tools/sfx/sources.md; never Sonniss GDC, never the Lichess set, never audio from the video). No
   bells, chimes, dings, glass, synth leads, chiptune or cartoon brass. Board cues about -19 LUFS momentary max, starts
   and results about -16 / -17 LUFS short-term max, true peak <= -1.5 dBTP on the encoded file.
5. **Gates.** `python3 tools/sfx/v9_gate.py` (true peak, struck ring, near-duplicates), `npm test`,
   `python3 tools/sfx/qa_sound.py . 8873 <new files>`, and `node tools/sfx/mode_sound_table.mjs <id>` to read which
   file each event resolves to. In a headless browser, check the network log shows the mode's own files at start, on a
   move and on a capture.
6. **LICENSES.md** row naming the files and the clips they came from. Say plainly that nobody has listened to them yet.
