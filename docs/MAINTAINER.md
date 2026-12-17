# Maintainer guide

Chess Master has a daily maintainer (Hark, since 2026-11-26). The owner checks in now and then; the binding owner rules
are in HANDOFF.md ("Owner's standing rules") and CONTRIBUTING.md. This file is the routine and the tools for it.

## Daily routine, in priority order

1. **New videos first.** Read the channel feed
   (`https://www.youtube.com/feeds/videos.xml?channel_id=UCLcvOp09qfzMdm4zl9z5Hhg`) and compare its ids with
   `data/videos.json`. For each new upload:
   - **Every upload gets its own playable mode, FEATURED with the NEW tag** (owner 2026-12-11: "When there is a video uploaded,
     YOU MAKE THE MODE.", "It isnt regular chess if you look."). Look at the footage (stills, storyboard) before judging; a
     QR code or link in a Short may point at the creator's own game (Rx3xiYu9mTI -> lewylessons.com).
   - Variant video: add it as coming soon with the **under construction template** (`templates/under-construction/`),
     which puts it in the lobby's hero slot by itself. Research it from the video (transcript, thumbnail, frames) into
     `research/modes/<id>.json` from `templates/new-mode/research.json`, build `data/modes/<id>.js` from
     `templates/new-mode/mode.js`, art through `templates/new-mode/ART_CHECKLIST.md`, its own sound set through
     `templates/new-mode/SOUND_CHECKLIST.md` (a start of its own and themed move / capture / check / result sounds;
     `test/mode-sounds.test.mjs` fails for a mode from 2026-11-21 on that shares them), phone QA from
     `templates/new-mode/qa_mode.py`. Flip each `build` part to true as it lands. When it is fully playable, point
     `FEATURED` (js/lobby/hype.js) at it and drop `coming_soon`, then run `python3 tools/new_tag_embeds.py` (every time
     FEATURED changes: tags the new mode's link-preview image with the owner's NEW tag, untags the old one, rebuilds the
     share pages; `npm test` fails if it was skipped). Platforms cache previews, so a link already posted keeps its old
     picture; new posts of the share link get the new versioned image.
2. **Video accuracy.** Pick a few rows from `research/accuracy_ledger.md`, oldest-checked first (never-checked rows are
   ordered by views). Compare rules, board, art, characters and pacing with the video; fix what differs; set the date
   and a short result on the row.
3. **QA.** Every day: `npm test`, `npm run lint` (0 errors), `npm run sweep`, `node qa/validate-modes.mjs`,
   `python3 tools/qa_ui.py`, `python3 tools/qa_motion.py`. Rotate one heavy suite per day:
   `tools/qa_all.py --widths 390,360 --par 1` (about an hour), `tools/qa_battle3d.py --slow`, `tools/qa_fps3d.py`,
   `tools/qa_cine/cine.py <ids>`. Phone size is 390x844 touch (owner's Galaxy Z Flip6; cover screen 360x374).
4. **Art.** Screenshot what changed and look at every shot at full size and at phone size
   (`templates/new-mode/ART_CHECKLIST.md`).
5. **HANDOFF.md.** Finish its open items; when none are left, move lasting facts into STATUS.md or docs/ and delete it.
6. **Large updates** in multi-day steps; a UI pass on lobby, menus, HUD and transitions every week or two, with
   before/after screenshots.

## Rotation log

| date | heavy suite | result |
|---|---|---|
| 2026-11-26 | qa_all 390+360 (earlier session) | 510/510 |
| 2026-11-26 | qa_battle3d --slow (desktop + phone) | PASS, 61 ok (taps on the 3D board fall back to tryMove in headless; fps is software GL, not a phone number) |
| 2026-11-29 | qa_all 390+360 | 1023/1024; Spell Chess hTTtJIdPVrc @360 overflowed 1 px once (scrollWidth 361), passed on rerun at both widths (flaky). One run stalled on patgvfwk5gA@360 past its 35 s timeout (harness, not the mode: it passed on resume) |

| 2026-12-06 | (none; three new modes built) | qa_scp2521 / qa_alfil / qa_sergeant at 390 + 360 pass |
| 2026-12-12 | (none; Talking Dog John built) | qa_dogjohn at 390 + 360 pass; qa_ui / qa_motion run after |
| 2026-12-14 | (none; Evil Mittens built) | qa_mittens at 390 + 360 pass; qa_ui / qa_motion run after |
| 2026-12-17 | (none; Tricky Move Hunt built) | qa_tricky at 390 + 360 pass; qa_ui / qa_motion run after |

Next in rotation: qa_fps3d, then qa_cine/cine.py on the horror ids, then qa_all.

## Sounds per mode

Since v9 (2026-11-29, owner: the recent modes "kept using the same starting match sound and in general all the
sounds") every mode from `FEATURED_ERA` = 2026-11-21 on has its own set in its `sounds` map: game start, move-self,
move-opponent, capture, move-check, castle, promote, victory, defeat, draw, and for horror modes `cine-hit` (the
horror-cine intro / key-capture sting, which otherwise is the shared explosion) and `jumpscare`. Built by
`tools/sfx/modes_v9.py` + `make_v9.py`, wired by `wire_v9.py`, gated by `v9_gate.py`; `node tools/sfx/mode_sound_table.mjs`
prints what each event resolves to. Older modes still use the core set / family sets (js/core/sound-sets.js).

## Reusable bits from recent modes

- `bot.book` (js/bot/bot.js): a mode's opening line for its bot (`['c7c5', 'd8b6', ...]`), played while legal in the
  first `bot.bookPlies` (16) plies unless the built-in search scores it > 250 cp worse; set per game in `hooks.setup`
  (`ctx.spec.bot = Object.assign({}, ctx.spec.bot, { book })`). Used by the Brilliant Move Hunt (3eP9gACPu-E).
- Live move grading in any standard-chess mode: load `js/modes/g2_fish.js` (`CM.util.loadScript`) and call
  `CM.mirrorReview.review(V, stBefore, move, startState, prevMove, oppLoss)` without changing it (data/modes/3eP9gACPu-E.js).
- One-shot `confetti` fx (js/fx/ability-fx.js): `ctx.fx({ type: 'confetti', at: sq, color, colors, count, radius })`.
  (`burst` is game-fx.js's capture sparks; do not reuse the name.)

## NEW tag

The owner's badge (2026-11-28), recreated as vectors: `assets/ui/new-tag.svg` (master, shapes only, no font) and
`assets/ui/new-tag.png` (732x320 render). The new mode = the one pinned as `FEATURED`. In the lobby `L.newTag(id)`
(js/lobby/lobby.js) puts it top-left on that mode's thumbnails and js/lobby/hype.js on the featured banner (top-left on
phones, top-right from 900 px); it also replaces the old NEW pills on the new-video strip and the coming-soon banner.
Link previews: `tools/new_tag_embeds.py` (above). Edit the tag only in the SVG, then re-render the PNG
(headless Chromium at device scale 2, 366x160 viewport) and re-run new_tag_embeds.py.

## Templates

See `templates/README.md`. The under-construction UI is the lobby's coming-soon banner + screen (js/lobby/hype.js,
css/hype.css): video-themed by its own thumbnail and an optional `accent`, with a six-part `build` list
(rules, board, art, characters, sound, phone QA) so an unfinished mode never looks finished.
Check it with `python3 tools/qa_under_construction.py --out /tmp/qa_uc`.

## Environment notes (sandbox)

- Headless Chromium: `LD_LIBRARY_PATH=/tmp/libs/root/usr/lib/aarch64-linux-gnu:/tmp/libs/root/lib/aarch64-linux-gnu`
  (unpack libatk1.0-0t64, libxcomposite1, libxdamage1, libatspi2.0-0t64, libxres1 there if missing; see HANDOFF.md).
- CDN engines (Stockfish/Maia on unpkg/jsDelivr) fail from the sandbox with 407 / ERR_TUNNEL: environment, not an app error.
- Fresh clone per day; small commits; `git pull --no-rebase` before every push; never force-push; main only.

## Creators

Data and UI should stay creator-agnostic: new entries carry `creator` (`iwantcheckmate` today). Other creators' videos
are added only after the owner approves the creator list.

## Owner questions

Ask at most one short question per daily report, only for decisions that are the owner's (taste, scope, new creators,
anything destructive). Open ones are listed in HANDOFF.md "Questions still open with the owner".
- 2026-12-04: Camel Chess shipped (Short); no heavy suite rotated; npm test 40/40, lint 0 errors, sweep, validate-modes 0 errors, qa_ui 43/43, qa_motion ok, qa_camel 390+360 pass locally; live verified by file hashes (the sandbox browser could not reach the live site; qa_camel --base is there for it).
- 2026-12-05: SCP-2852 (OMs99DNAEHg) built from the transcript alone: the creator's page was not up yet, so the per-square form table is inferred (research JSON "inferred"). Re-check iwantcheckmate.com/challenges/scp-2852/ daily and swap in his table when it appears. Heavy suite: none (new-mode day).
- 2026-12-07: SCP-1875 (3YnsJ9oG6Ds) built from the transcript alone: the creator's page was not up, so the over-4000 jump (how often, which piece) is inferred (research JSON "inferred"). Re-check iwantcheckmate.com/challenges/scp-1875/ daily. Also SCP-2852's page still not published (checked 2026-12-07). Heavy suite: none (new-mode day).
- 2026-12-08: SCP-990 (pZMbnxzzCus, 'the dream man') built from the transcript and stills: the creator's page was not up, so vision timing / type choice / non-adjacent squares are inferred (research JSON "inferred"). Re-check iwantcheckmate.com/challenges/scp-990/, scp-1875 and scp-2852 daily. Heavy suite: none (new-mode day). qa_ui had one flaky 'every piece set is drawn' fail, green on re-run.
- 2026-12-09: Stockfish -100 Elo per point (v_RumEOi10w) built from the transcript and stills: no creator page, so the unfavourable-trade test, floor and low-Elo strength are inferred (research JSON). Re-check iwantcheckmate.com daily. Heavy suite: none (new-mode day). qa: python3 tools/qa_stockfish100.py (offline the card relabels to the built-in bot, the test accepts that).
- 2026-12-11: Blorne Move Challenge (Rx3xiYu9mTI) built from the Short's stills/storyboard + the creator's lewylessons.com (decoded from the Short's QR code); FEATURED + NEW tag. Heavy suite: none (new-mode day). qa_ui 42/43 (the known skins check cooke/chessnut/mpchess).
- 2026-12-11: Blorne Move Hunt (Wxicoona1IY) rebuilt as a full mode after the 12-10 run had filed it as normal chess (owner: every upload gets its mode; look at the footage). The Blorne test is inferred (research JSON), checked against the video's own Bxg6. Not featured (the Short Rx3xiYu9mTI, built in parallel, owns FEATURED). Heavy suite: none (new-mode day).
