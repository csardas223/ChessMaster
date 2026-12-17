# HANDOFF: notes for contributors working on Chess Master

Last updated: 2026-12-01 (Brilliant Move Hunt); 2026-11-26, 6:20 PM ET (done items removed; old notes in research/history/HANDOFF_2026-11-26.md). Read this first, then `STATUS.md`, `CONTRIBUTING.md`, `LICENSES.md`,
`docs/ARCHITECTURE.md`. This file replaces the old main HANDOFF and the rebuild notes (`rebuild/NEXT_AI.md`,
`rebuild/HANDOFF.md`, `rebuild/RESUME_NOTE.md`, kept as history in `research/history/REBUILD_*.md`).

## NEXT AI: read this first (Hark, 2026-11-26 6:10 PM ET)
- **Tricky Move Hunt** (P5shB13fkR8 "Chess.com Made a NEW Move Type..." 13:08, Hark maintainer, 2026-12-17): playable + FEATURED + NEW tag the day after it came out (replaced Evil Mittens; its art stays). iwantcheckmate.com had no page for it. The video: Chess.com's new "Tricky" grade (violet "!?" disc); he plays 3|0 games hoping for one. The mode (data/modes/P5shB13fkR8.js, cloned from the Blorne hunt): Game 1 as Black vs V-chess11 (2120, Egypt flag), Game 2 as White vs h1tman44 (2101, Nigeria flag), picker in the Mode tab; Chess.com Brown + Neo; the "!?" intro disc (assets/ui/move-quality/tricky.svg, traced from the video's maxres1); every move of yours is graded in secret (CM.mirrorReview, unchanged) and after the game the result card shows a Game Review panel (Accuracy + the video's 11 rows, Tricky between Great and Book) and which move was Tricky. INFERRED (research/modes/P5shB13fkR8.json): the Tricky test = a sacrifice (the review's own test) that grades Best/Excellent/Good/Inaccuracy but is not Brilliant (Chess.com only describes it, and also counts "tactical threats", which we do not test), bot books, accuracy over your moves only. Not built: the opponent column, the 11:06 coach bubble. Own sound set 'trk' (tools/sfx/modes_trk.py + trk_reveal; unheard). QA `python3 tools/qa_tricky.py --sf-dir DIR` (390x844 + 360x780, real taps, Stockfish 18). [ ] owner: play it on the phone, say if the Tricky test feels right, listen to the sounds.
- **Evil Mittens** (bAH8qYUsPrE "Can I BEAT Evil Mittens?" 16:23, Hark maintainer, 2026-12-14): playable + FEATURED + NEW tag the day it came out (replaced Talking Dog John; its art stays). Two games as White vs "Evil Mittens (3600)" (cat cut from the video's maxres1 frame). A purple crown button (assets/modes/bAH8qYUsPrE/gotham.svg, in the player row) is the video's "evil Gotham": ONE press per game removes a random Black piece (any, the king too = win); the piece vanishes (~0.2 s), the player's avatar greys for 6 s, the button dims (dimming is ours). Bot = site engine at 3600 ('auto'); standard check rules, so the video's "king capture" blunder case (White walking into check) is not applied. iwantcheckmate.com had no page for it. INFERRED (research/modes/bAH8qYUsPrE.json): uniform pick, dimming, strength, check rule. Own sound set 'evm' (tools/sfx/modes_evm.py, registered in modes_v9.py) + evm_arm / evm_zap / evm_gone; unheard. QA `python3 tools/qa_mittens.py` (390x844 + 360x780, real taps). [ ] owner: play it on the phone (button size/position, how Mittens plays), listen to the sounds.
- **Talking Dog John** (0fDt_06T5Y4 "Chess, But Talking Dog John Has a Request" 7:58, Hark maintainer, 2026-12-12): playable + FEATURED + NEW tag the day it came out (replaced the Blorne Move Challenge; its art stays). iwantcheckmate.com had no page for it. Two games as White vs "Talking Dog John (???)" (dog icon cut from the video's thumbnail); after your move John may interrupt with the video's iOS-style permission card (rebuilt in CSS over the blurred board, the thumbnail's icon + hand badge): move your king to a random empty square, remove one of your pieces (never the king), or capture one of your pieces with one of his. Allow = carried out and it is John's turn (the king slides, a removed piece shrinks with the `vanish` fx, a capture slides); Don't Allow = he plays an ordinary move; 40 % of king / removal cards show two "Allow" buttons (no choice). Frequency: none before his 3rd turn, never on consecutive turns, certain after 5 (state.x.dj {n,last}). A request can leave his king in check, so allow it and take the king (standard rules already let you capture a king that is en prise). After a win the video's end card (maxres3) shows ~3.5 s. Bot = built-in search depth 3, 'nth_half'. INFERRED (research/modes/0fDt_06T5Y4.json): odds, which cards are forced, king target, John's strength, end-card timing. NOT built: the auto-thumbnail maxres1 card "take all your pieces off the board. But leave the king." was not in the final cut. Own sound set 'dog' (tools/sfx/modes_dog.py, registered in modes_v9.py) + dog_ask / dog_allow / dog_deny / dog_gone; unheard. QA `python3 tools/qa_dogjohn.py` (390x844 + 360x780, real taps, forced request kinds via a Math.random sequence). [ ] owner: play it on the phone (card size, John's strength, how often he asks), listen to the sounds.
- **Blorne Move Challenge** (Rx3xiYu9mTI "Can YOU Get a Blorne Move?" 1:12 Short, Hark maintainer, 2026-12-11; owner: "When there is a video uploaded, YOU MAKE THE MODE." / "It isnt regular chess if you look."): playable + FEATURED + NEW tag (replaced Stockfish -100; its art stays). Not normal chess: the Short is a Chess.com-style 'Blorne Move Challenge' from 'Gotham Chess (2500)' (Lewy) that ends on a QR code to **lewylessons.com**, the creator's own six-puzzle page; the Short's position is its puzzle 6. The mode (`frame: 'game'`, js/games/blorne-lessons.js, DOM board in the game frame) plays those six puzzles with the page's data (positions, offered moves incl. non-chess ones: Black's pawn, a loose a1 tile to the slot under h1, two knights fusing into a knightrider, h2-h8; answers, Lewy's lines, Blorne / checkmate / victory badges, 180/280/3000/680 ms timings) in the Short's look (challenge card + modal, Lewy bubble row, 'x/6 puzzles solved', chess.com yellow/dots, the Short's #edd7b2/#b38664 squares, traced QR finale). P6 line verified with Stockfish 17.1 (legal, ends Rxh8#). INFERRED (research/modes/Rx3xiYu9mTI.json): page order (the Short calls its position 'puzzle one'), the counter counting up, the Short's two lines on a 14 s / 39 s idle timer, QR after the last puzzle. Not drawn: US flags / blue diamond by the names. Sound set 'blq' (tools/sfx/modes_blq.py, unheard). QA `python3 tools/qa_blorne_short.py --part a|b [--idle]` (390+360, local and live). Check lewylessons.com for changes (the page may grow: it is an ARG).
- **Blorne Move Hunt** (Wxicoona1IY "Chess, But I Try to Get a Blorne Move" 4:04, Hark maintainer, 2026-12-11): now a full playable mode (the 2026-12-10 run had wrongly filed it as "normal chess, data entry only", commit b7a98496; owner: "When there is a video uploaded, YOU MAKE THE MODE" / "It isnt regular chess if you look"). NOT featured (the newer Short Rx3xiYu9mTI owns FEATURED / NEW). Looked at frame by frame (1080p60 player stills 0:05-3:49, storyboard, thumbnails; research/ref/Wxicoona1IY/, research/modes/Wxicoona1IY.json "observed" vs "inferred"). The video: one Chess.com 3|0 game as White vs AlexSleptsov04 (1972, Swiss flag) hunting "Blorne", a classification he invented (magenta badge; title card 0:01.5-0:06), no grades during play, resignation (red "Resign" / green "Winner" pills + white confetti, 3:20), the result card with "1 Blorne / 10 Best / 1 Brilliant" (3:28), then black + panting, a night clip, Lewy calling (3:32-3:50). The mode does all of that: Chess.com Brown + Neo, Stockfish 1972 with the video's opening book, hidden grading (CM.mirrorReview unchanged), the title card (disc CUT from the 0:05 frame), result pills/discs + the new one-shot fx `resultburst` (js/fx/ability-fx.js), our game-over card with the three chips + "Blorne: n. SAN", and with a Blorne the black screen + breathing + Lewy's call (creator's lewy.png; Accept opens the Short's mode, Decline closes). INFERRED: the Blorne test = a sacrifice by the review's Brilliant test (isSacrifice) with an expected-points loss in (0.02, 0.20] (checked: the video's own 1:54 Bxg6 grades Mistake 0.114 + sacrifice with Stockfish 18 = Blorne); bot resigns after 2 White moves in a row at +5 from move 15; the call buttons. Swiss flag added to js/ui/game-ui.js FLAGS (additive). Own sound set 'bln' (tools/sfx/modes_bln.py, registered in modes_v9.py) + bln_reveal / bln_breath / bln_buzz; unheard. QA `python3 tools/qa_blorne.py --sf-dir DIR` (390x844 + 360x780, real taps). [ ] owner: play it, judge the Blorne test and the ending, listen to the sounds.
- **Stockfish -100 Elo per point** (v_RumEOi10w "Stockfish, But It Loses 100 ELO For Every 1 Point of Material I Lose" 10:33, Hark maintainer, 2026-12-09): playable + FEATURED the day it came out (replaced SCP-990; its art stays). Normal chess, you are White vs Stockfish 3600. Every White piece Black takes drops it by 100 x the piece's value (rook -500, queen -900) unless White's previous move took a piece of equal or greater value (even trade); floor 100; the live rating shows on the card and in the status line, with a toast and the sfe_drop sound. Engine = the site's Stockfish at UCI_Elo (1320-3190, full above), Maia below 1320 (the bot's `ctx.opponent.elo` is updated through ctx.setOpponent). INFERRED: the trade test, floor, weak-engine strength. Own v9 sound set 'sfe' + sfe_drop (unheard). QA `python3 tools/qa_stockfish100.py`. [ ] owner: play it on the phone, listen to the sounds, say whether the drop rule feels right.
- **SCP-990** (pZMbnxzzCus "Chess, But the Man Is Dreaming About Your Death" 9:59, Hark maintainer, 2026-12-08): playable + FEATURED the day it came out (replaced SCP-1875; its art stays). Built from the transcript and stills ONLY: iwantcheckmate.com had no SCP-990 page yet. Neutral blocker `DM` (the video's head-and-shoulders photo cutout filling the square; look re-checked from 1080p frames 2026-12-09) on e4; after Black's move every vision lands (a random piece of the foreseen type/colour slides to the square, takes whatever is there, a taken king ends the game), then pieces beside it that stood there at the last turn (or just landed) are foreseen (random type of the other colour). Vision drawn as the video does (0:28): the piece on the square faded under a full-size see-through ghost of the foreseen piece; the video's pink squares and arrows are the creator's annotation pen, not drawn. OPEN: the video has him on e4 at 0:00-0:25 and on e5 from 0:28 to the end (why is not known). State in ctx.state.x.dm. INFERRED: timing, type choice, no non-adjacent squares (the video's king-to-f6 visions). Sound set 'dm' + dm_vision/dm_strike (unheard). QA python3 tools/qa_scp990.py. Check the creator's page daily and replace the inferred parts.
- **SCP-1875** (3YnsJ9oG6Ds "Chess, But SCP-1875 Is a 4000 ELO Engine" 13:18, Hark maintainer, 2026-12-07): playable + FEATURED the day it came out (replaced SCP-2521; its art stays). Built from the transcript and stills ONLY: iwantcheckmate.com had no SCP-1875 page yet. Normal chess, you are White vs SCP-1875 (rating "???", Russian flag, the two faces from the thumbnail as avatar). Every Black move rolls 800-2500 Elo (leans low, mean ~1480; the narrator says ~1450) and the built-in search plays at that strength (botPick hook, CM.bot.pickByStrength); a hanging king is always taken; the status line names the last move's Elo. The over-4000 move is INFERRED from two shown cases (queen onto the h1 rook at move 2; a Black piece on a1 where a rook was): 6% of Black moves from ply 2, a Black non-king piece slides onto a White rook and takes it, a pawn arriving on rank 1 queens, best static score wins, never leaves Black's own king in check, no White rook = a normal move; it is a synthetic move (m.n not needed, V.make applies it) with the si_glitch sound, pulses and a toast. Own v9 sound set 'si' (cold dry knocks on stone and paper, a thin tritone pair, a stuttering knock repeated with shrinking gaps) + si_glitch; unheard. QA `python3 tools/qa_scp1875.py` (390x844 + 360x780, real taps, forced jump). [ ] Re-check iwantcheckmate.com/challenges/scp-1875/ daily and replace the inferred glitch rules with his. [ ] owner: play it on the phone, listen to the sounds.
- **SCP-2521, Alfil and Sergeant** (zOxwjTm3cB4 "Chess, But █████ █████ ██ ████████" 6:16, q7wjyqzIcSA "How Much is an Alfil Worth?" and q5YUvZH0_60 "How Much is a Sergeant Worth?" Shorts; Hark maintainer, 2026-12-06): all three playable the day they came out; SCP-2521 is FEATURED (replaced SCP-2852; its art stays). SCP-2521: the creator's own page iwantcheckmate.com/challenges/scp-2521/ (game.js, noname.png) gave the rules: neutral Noname on e4; after EVERY move every piece on the 8 squares around it vanishes (both colours, kings too: one king = that side loses, both = draw); after each Black move a hidden 2-5 counter runs down and at 0 Noname steps to a random empty neighbour; NO check rule (`rules.check: 'none'`, a king may be taken). The video's title is redacted, so the match to SCP-2521 is by rules (research JSON). New one-shot fx `vanish` (js/fx/ability-fx.js); botPick re-scores the search for what the aura erases; no aura is drawn on the board (as in the video's gameplay; 2026-12-09 look fix, see below). Alfil = bishops as (2,2) leapers (chess.com Alfil art), Sergeant = every pawn a sergeant (moves and captures 1 forward / diagonally forward, double step from the start square; chess.com Sergeant art), both explainer Shorts with an inferred game like Camel Chess; art rendered by tools/short_art.py. Own v9 sound sets 'nn' (heartbeat), 'alf' (stone, timpani, log drum), 'sgt' (march, muted snare); all unheard. QA `python3 tools/qa_scp2521.py`, `qa_alfil.py`, `qa_sergeant.py` (390x844 + 360x780, real taps). [ ] owner: play all three on the phone and listen to the sounds.
- **SCP-2521 look fix** (zOxwjTm3cB4, Hark maintainer, 2026-12-09; owner: effects 'not video accurate'): matched to 1080p60 frames + the creator's game.css/game.js (research/modes/zOxwjTm3cB4.json `look`, frames in research/ref/zOxwjTm3cB4/frame-*.jpg). Pink aura removed; an erased piece lands, then shrinks 300 ms linear; Noname's hop is a ~100 ms glide and the new neighbours vanish at once; a king under attack and the lost king's square are red, with the site's confetti (new one-shot fx `kingburst`, js/fx/ability-fx.js); olive last move, magenta selected square, small grey dots and a capture ring inside the square. Shared, additive theme keys `sel`, `dotSize`, `cap` (with `hl`, `dot` now passed through by js/game/spec-game.js to js/core/settings.js; unset = the old look, css/board.css var fallbacks; the board's default capture ring is still clipped invisible site-wide, left as is). js/fx/horror-cine.js REG flag `video: 1` turns the horror cinema layer off for a mode (only SCP-2521). QA `python3 tools/qa_scp2521.py` (390x844 + 360x780, real taps, now also red squares, kingburst, selection look). [ ] owner: should the game end on checkmate like the video (5:48 back-rank mate) instead of king capture like the creator's page?
- **SCP-2852** (OMs99DNAEHg "Chess, But SCP-2852 is Everybody and Nobody at Once", Hark maintainer, 2026-12-05): playable + FEATURED (replaced Camel Chess; its art stays). Built the day it came out from the full transcript and stills ONLY: iwantcheckmate.com had no SCP-2852 page yet (the video says to play it there). Neutral blocker `JD` (data/modes/OMs99DNAEHg.js) on e4 starting as a black knight; after each Stockfish move it moves at random as its current form (any piece incl. kings, either colour, sliders stop at the first piece), then becomes the form of the square it landed on (TABLE in the mode file); taking a king ends the game for that side; it cannot be captured; its attacks are not check. The form table is INFERRED (~15 squares named in the video, every other square a knight, as the narrator says); real-game piece-square stats did not match the video so were not used. The form is drawn as the Staunty piece (`?jd` query keeps the board's slide matcher from pairing it with a same-looking piece) with a round portrait chip + ring (ours; the portrait is cut from the video's thumbnail). Own v9 sound set 'jd' + jd_step / jd_morph / jd_take (tools/sfx/modes_v9.py; unheard). Horror intro in js/fx/horror-cine.js. QA `python3 tools/qa_scp2852.py` (390x844 + 360x780, real taps, forced scenarios for rook stop, king takes, uncapturable). [ ] Re-check iwantcheckmate.com/challenges/scp-2852/ daily and replace the table with the creator's. [ ] owner: play it on the phone (is the chip too loud? pacing), listen to the sounds.
- **Camel Chess** (lbGTc1ZP9kI "How Much is a Camel Worth?", 23 s Short, Hark maintainer, 2026-12-04): playable + FEATURED (replaced Brilliant Move Hunt; its lobby art stays). Explainer with no game, so the mode is normal chess with all four knights as camels (3,1 leapers, chess.com Camel art = the video's), built-in search bot, promotion Q/camel/R/B; rules and inferences in research/modes/lbGTc1ZP9kI.json. Own v9 sound set 'cml' (desert caravan: frame drum, hide, sand, cello fifths; tools/sfx/modes_v9.py; unheard). QA `python3 tools/qa_camel.py` (390x844 + 360x780, real taps, camel colour rule). [ ] owner: play it on the phone, listen to the sounds.
- **Brilliant Move Hunt** (3eP9gACPu-E "Chess, But It's BIG NEWS", Hark cm_bmh, 2026-12-01; owner: no mode left on Coming soon): playable + FEATURED (replaced Sovereigns; its lobby art stays). Normal chess 3|0 vs Stockfish on Chess.com Green + Neo, as in the video (stills maxres1/2). Mode tab picker: Game 1 Black vs a London (opponent not shown in the video: Chess.com's "Opponent" placeholder, Stockfish ~2000, London order guessed) / Game 2 White vs ASBEL27 2079 (Venezuela) whose book is the video's ...c5 ...Qb6 ...Nc6 ...d6 ...e5 (new generic `bot.book`, js/bot/bot.js: played while legal in the first 16 plies unless the built-in search scores it > 250 cp worse). Every move you play is graded live with MirrorFish's review (CM.mirrorReview from js/modes/g2_fish.js, loaded on demand, logic unchanged; Stockfish 18 depth 16, a separate worker from the bot's Stockfish 19); badge + square tint like MirrorFish; the first Brilliant fires a one-shot celebration: the video's !! disc (traced from still maxres1, assets/modes/3eP9gACPu-E/brilliant-big.svg) pops over the board ~2.6 s, new one-shot fx `confetti` (js/fx/ability-fx.js; `burst` was taken by game-fx.js) from the square, and the 'brilliant' sting; it counts in CM.store 'bmh.hunt' and the result card says "Brilliant found". HUD under your bar: moves, best grade so far, brilliants found. Own v9 sound set 'bmh' (tools/sfx/modes_v9.py, unheard). QA `python3 tools/qa_bmh.py [--sf-dir DIR] [--base URL]` (real taps at 390x844 + 360x780; DIR = unpacked `npm pack stockfish@18.0.8 stockfish@19.0.1`; the brilliant check uses the mode's QA hook `CM.bmh.qaFen` with Byrne - Fischer 1956 before 11...Na4!!); rules test test/bmh.test.mjs. [ ] owner: play it on the phone (grading speed on the Flip6 at depth 16, the pop's look) and listen to the sounds.
- **SFX v9: a sound identity per recent mode** (Hark cm_snd, 2026-11-29 ~11:55 PM ET; owner: the last few modes "kept using the same starting match sound and in general all the sounds"). Before: Sovereigns, SCP-4000 and SCP-956 played the shared core set for everything (they were never added to js/core/sound-sets.js), SCP-4975 and Darkness the shared horror family start/capture, every mode the same move/check/castle/promote/results, and every horror intro the same 'cine-hit' (= explosion.wav) via js/fx/horror-cine.js. Now the 8 modes from FEATURED_ERA 2026-11-21 on (Sovereigns, SCP-4000, SCP-956, SCP-4975, Jupiter 2011, SCP-2774, Darkness, Waldo) each have their own start (Jupiter / SCP-2774 / Waldo keep theirs; Darkness gets back its v6 dark_start.wav), move-self, move-opponent, capture, move-check, castle, promote, victory, defeat, draw, and for horror modes 'cine-hit' + 'jumpscare' (Waldo keeps its own scare). Ability sounds unchanged. Built by tools/sfx/modes_v9.py + make_v9.py (CC0 clips already in tools/sfx/sources, no new sources), wired into each `sounds` map by wire_v9.py, gated by v9_gate.py (true peak, struck ring, near-duplicates); `node tools/sfx/mode_sound_table.mjs [id]` prints what each event resolves to; `python3 tools/sfx/qa_mode_sounds.py` checks in Chromium that start / move / capture play the mode's own files. Guard: test/mode-sounds.test.mjs (+ templates/new-mode/SOUND_CHECKLIST.md). Darkness: its consume still calls 'capture' (site behaviour), which now resolves to its own dark_capture. [ ] owner: listen on the phone; nobody has heard v9 yet.
- **Sovereigns** (Qkj02_53ZBk, Hark cm_sov, 2026-11-29 ~11 PM ET; owner "Finish it"): playable + FEATURED (replaced SCP-4000; its lobby art stays). The video plays Chess.com's variant Sovereigns (description link chess.com/variants/sovereigns). Rules from the Chess.com Variants Wiki FEN4 + variants.world/posts/2057 + transcript, each cited in research/modes/Qkj02_53ZBk.json and research/accuracy_ledger.md (section at the end). Black: R, Xiangqi horse `H` (nN), Alibaba `Y` (DA), non-royal king `U`, royal K, Dabbaba-rider `T` (DD), 4 Wazirs + 1 banked Wazir dropped on ranks 5-8 (rules.drops + hooks keep captures out of the bank). White: chess with a non-royal king on d1. 7 checks lose (lives number + our fleur-de-lis marker on each royal king, hooks.decorate), stalemated side loses, White promotes on rank 7 to N/R/B, 5:00 + 10 s delay (new generic `clock.delay`, js/game/spec-game.js). Game picker in the Mode tab: Game 1 White (boing1234 1738) / Game 2 Black (1759), like the video's rematch. Bot = built-in search (Fairy-Stockfish has no Sovereigns preset). Chess.com fairy art: assets/img/fairy/{alibaba,dabbabarider,xiangqihorse}_*.png via tools/sov_art.py. Small generic UI fixes: a bot drop glides from a `[data-hand-of=<colour>]` bank chip; `flag: false` on a profile now reaches the avatar chips; hero gradient covers the art's last pixel row (css/hype.css). QA `python3 tools/qa_sovereigns.py` (390x844 + 360x780, ~100 s each), rules test test/sovereigns.test.mjs. [ ] owner: play it on the phone (bot strength, the lives marker look).
- **NEW tag** (Hark cm_scp956, 2026-11-28 ~2:45 PM ET; owner: "use this as the 'new' tag ... put that tag in the corner of the image of the embed, but remove it once it's not the new mode"). The owner's badge recreated as vectors: assets/ui/new-tag.svg (+ .png). Lobby: top-left on the FEATURED mode's thumbnails (L.newTag, js/lobby/lobby.js) and the featured banner (replaces the "New mode" pill); inline on the new-video strip / coming-soon banner. Link previews: `python3 tools/new_tag_embeds.py` after every FEATURED change (tags that mode's share image, assets/og/new/<id>-new-<hash>.jpg, untags the rest; test/new-tag-embed.test.mjs enforces it). Docs: MAINTAINER.md "NEW tag", templates/under-construction/README.md step 3.
- **Circular Chess drawn round** (ePpFGTNs5sE, Hark cm_scp956, 2026-11-27 ~11 PM ET; owner: "isn't accurate to the video"). Was an unrolled 8x8. Now 20 files a-t x 8 rings, 152 squares, extra knights j8 s8 / i8 t8, pawns inward with R/B/N promotion (research/modes/ePpFGTNs5sE.json, dev rules video 2lIS76dOB2Q). Engine: plain 20x8 `wrapFiles` grid + holes + both colours `forward: 'up'`; `js/modes/circular.js` draws the annulus as an SVG over #board-wrap (grid hidden like scene3d), slides along arcs, overrides `board.rectOf` for promo/VFX, dedupes both-way ring moves. QA: `/workspace/work/cm_circ/play.py <width>` (33 checks). Open: no pinch zoom on the round board (cells ~19 px at 390; taps snap to the nearest legal target).
- **The Fly 3D fly reworked** (cm-fly-carry, 2026-11-27 ~12:15 PM ET; owner: "the fly is way smaller, the wings flap, and it actually picks up pieces and moves them not using telekinesis. And make the art accurater"). js/fx/view3d.js `fly` preset only, plus a small generic hook in rebuild(): a preset's `carry(V, obj, from, to)` takes over the bot's own move animation and `carryCaptured(V, obj)` keeps the captured piece until the carrier lands. The video plays Ernesto's flychess-hq.vercel.app (three.js); our fly is our own meshes built to that app's measured proportions/colours (square = 1: body .88 wide, 2.05 long, wings 3.35 tip to tip but faint): tan abdomen, darker thorax, dark head, glossy red eyes, 6 three-joint legs, two-leaf translucent wings beating ~8 Hz (12 Hz carrying). Hovers off the fly's side (follows Flip), bob + wander. Carry 1.4 s: fly over, grip with front legs, lift, carry hanging under it with a soft shadow, set down, fly back. Your moves still slide (as in the app). Reduced motion only slows the wing beat; carrying stays. The 5-square giant fly was the video's end card, not gameplay (avatar fly.png is still that crop). NOT done: the app's victory end card (fly grows + explodes, red sky) and the brain side panel. QA `tools/qa_fly_carry.py [--shots DIR] [--only 390|360]` (needs the /tmp/libs LD_LIBRARY_PATH on this sandbox; ~3 min each, full game to checkmate). Size note: the brief guessed 25-35% of a square; the app's source says ~0.9 square wide, so we followed the source (one constant, FLY_SCALE, if the owner wants it smaller).
- **Piece-set loading** (Hark cm_pl, 2026-11-27 ~11:50 AM ET, owner on the Z Flip6: "most piece sets don't load every piece fast enough, takes like a minute"). Root cause: picking a set swapped every board `<img>` to the new URLs at once (board blank until each loaded) while opening Options fired 102 picker thumbnails (34 sets x 3, ~580 KB) that queued ahead of the chosen set's 12 pieces; no service worker, Pages sends `max-age=600`. Files are small except staunton3d (708 KB, 512 px; kept, owner rule sprites >= 512 px) and duolingo (245 KB SVG). Fix (545e3cab): `CM.settings.piecesShown()` = the set the board draws; `set('pieces')` keeps the old set until `whenPieces(new)` (12 images, fetchPriority high, load + decode) resolves, then emits `settings`/`pieces` again so board + Options preview swap together; the active set preloads at script load; picker thumbnails use `data-src` + IntersectionObserver, start after the active set, low priority. `get('pieces')` is still the chosen set. Fast 3G at 390 (local mirror of the deploy): tap -> all pieces 3.0 s (cburnett) / 3.5 s (duolingo) / 4.8 s (staunton3d) with the board blank the whole time and 108 piece requests -> 1.9 / 2.5 / 4.9 s, 0 blank squares, 12 requests. QA `tools/qa_piece_load.py URL sets [fast3g]`, `tools/qa_themes.py` (now checks thumbnails are lazy and load on scroll). No SW added (deploys change many times a day; a stale-cache risk for little gain). [ ] owner: retest on the phone.
- **Neo is the site default** (Hark cm_neo, 2026-11-27 ~11:20 AM ET, owner "Use Neo"): `DEFAULTS.pieces = 'neo'`, picker starts "Neo (default)", "Staunty". Saved settings without `piecesPicked` (auto-saved old default cburnett/staunty) move to Neo; explicit picks are kept; forced-set modes (Duolingo, 3D Glasses) unchanged. QA `tools/qa_neo_default.py` (390, fresh storage). Supersedes "Site default stays Staunty" below.
Piece sets + board themes (Hark cm_themes, 2026-11-27 ~11:20 AM ET), owner "Update the pieces options and board color options" + "Add the neo pieces":
- NEW pieces: **Neo** (`neo`, chess.com's default set, 12 PNGs 300 px from images.chesscomfiles.com/chess-themes/pieces/neo/300/, unmodified;
  (c) Chess.com, NOT open-licensed and not ours to license: see assets/pieces/neo/source.notes + LICENSES.md row; remove if Chess.com objects),
  **Duolingo** (`duolingo`, copies of the Duolingo Chess mode's traced SVGs from a8e4a28e; re-copy if tools/duo_pieces.py is rerun),
  **3D Staunton** (`staunton3d`, the 3D Glasses mode's PNGs, was never in the picker). Site default stays Staunty (Neo was not the default).
- NEW board: **Duolingo** (`duolingo`): #ffffff/#f2f4f5, #e7eced frame. Board themes may now carry `frame` (-> `html.has-board-frame` +
  `--board-frame`, css/board.css) and `coord` (-> `--coord-c`, coordinate label colour; default is still the opposite square's colour).
  A mode with its own squares drops both. Coordinates follow the global Coordinates setting.
- pieceUrl now reads `ext` from PIECES for every set (staunton3d special case removed). Picker order = default + chess.com-like first
  (Staunty, Neo, 3D Staunton, Cburnett, Merida, ...), stylised next, novelty last. Renamed "Classic (cburnett)" -> "Cburnett",
  "Kiwen-suwi" -> "Kiwen Suwi". Nothing was broken: all 34 sets x 12 pieces load, all 17 boards render; none removed.
- Selected swatch: was a 3px green inset ring (invisible on Green / green-ish thumbnails); now + white outer ring, green check badge,
  bold label (css/base.css, after `.swatches--pieces`; balatro.css untouched).
- Modes that force a set keep it (3D Glasses -> staunton3d, Duolingo Chess -> its own SVGs) with any user set chosen (QA'd).
- QA: `python3 tools/qa_themes.py [--sizes 390x844,360x780] [--shots DIR]` (thumbnails, all 12 pieces/set, preview live, standard game per
  new option, frame/coords, localStorage reload, forced-set modes, 0 console errors; `--shots` also writes themes_sheet.png).
  Near-duplicates kept but worth an owner look: Blue vs Ice, Brown vs Classic boards. [ ] owner: OK to ship Chess.com's Neo art in a public repo?

Shipped today on main: SFX v8 themed captures; Spinner Wheel stop angle; SCP-409 aura follows board flip; new social card
(assets/og/og-default.png, works on Discord/X); mobile UI sweep + ONE button system (css/balatro.css "BUTTON SYSTEM",
tools/qa_mobile_sweep.py); longer README (tools/readme_store.py --capture && tools/readme_long.py --capture).
Do next, in order: (1) wait for owner feedback on the look/buttons on the Z Flip6 and iterate; (2) DONE 752787cf: README in-game cards
(Backrooms, 4 Player, Chessformer, Atomic, Dice) cropped to the board, mid-game (`readme_long.py --capture --ingame-cards`); (3) accuracy rows RDl-EmbTRWc, M0rsyuvaTrk (DONE t2b),
WEYUcaJTBso (DONE t2b), NK4Upb_s8Ok, boaA9_TjXeU, xg_djfCrRes; (4) DONE (t3a/t3b, re-checked t3b-jupiter): mobile leftovers in item 6 (4p team chips at 360px, cover screen
per-mode, 3D/FPS buttons); (5) older backlog below. Owner-only: listen test of SFX v7/v8, Soko playtest, delete the
chessmaster-game repo, open questions (piece-set licence, peak standard, zoom lock UZ79sKLa6z4, Minecraft/Roblox 3D tab).
SCP-4975 (HuZlhHnES7M, Hark cm_4975, 7:30 PM ET): video id confirmed (oEmbed + watch page: 137,008 views, 16:12), views in data/videos.json, research/modes/HuZlhHnES7M.json (rules with timestamps), trout Stockfish avatar like the video, shattered-king game over now says why (was "the king was captured"), hero title = video title; QA `python3 tools/qa_scp4975.py` (alias #/play/icm-scp4975 -> /play/scp-4975/, crawl/crack/shatter per round, king shatter). SFX keys still say icm-scp4975 (tools/sfx/modes_v6.py, assets stay in assets/modes/icm-scp4975/): fine, don't rename.
SCP-4000 (b2QHgQAQTp0, Hark cm_scp956, 2026-11-28 ~1 PM ET): playable + FEATURED (replaced SCP-956; its lobby art stays).
Primary sources: the creator's page iwantcheckmate.com/challenges/scp-4000/ (game.js: rules, timings, rabbit.png) and the
transcript (research/modes/b2QHgQAQTp0.json). Neutral blocker S40 on e4 with identity `p.ab` (starts 'wK'); after Black's
move it hops with that identity to an empty square, then (1 s pause, new one-shot fx `tremor` on both, 1 s pause) swaps with a
random neighbour of either colour and copies it; a pawn swapped onto its last rank queens; castling/ep fixed up. Sounds
tools/sfx/modes_scp4000.py (unheard). Cine REG entry. QA `python3 tools/qa_scp4000.py` (390x844 + 360x780).
[ ] owner: judge pacing (the site's 3.3 s per swap is kept), sounds, and the status line.
Finding (2026-11-28, not fixed): the videos' piece set is NOT pure Staunty. Pawns, knights, bishops and rooks match Staunty
(= iwantcheckmate.com /pieces/*.svg today, identical paths), but the queen in the SCP-4000 and SCP-956 stills (maxres2) has a
5-ball crown and the king a two-lobed crown with a cross; Staunty's are a one-ball queen and a cup-shaped king. No set in
assets/pieces matches those two exactly. [ ] owner: trace K/Q from gameplay frames for the iwantcheckmate modes, or keep Staunty?
SCP-956 Pinata (agJbUnr6PCQ, Hark cm_scp956, 2026-11-27 ~9:30 AM ET): playable + FEATURED. Rules from the transcript
(research/modes/agJbUnr6PCQ.json): a hidden pinata bonks every pawn (both colours) next to it after each move, each bonk
hides one more pinata on a square touching no pawn, a piece landing on a pinata repositions it (random, may bonk at once),
no pawns = no pinatas, a bonk can expose a king (take it). Original pinata/bat art (not the creator's drawing), new one-shot
fx `swing` + `knock` in js/fx/ability-fx.js, sounds tools/sfx/modes_scp956.py (unheard), cine REG entry. QA
`python3 tools/qa_scp956.py` (390x844 + 360x780). [ ] owner: judge art, pacing, sounds on the phone.
Lobby thumbnails audited vs YouTube (thumbs-audit, 65ea64cf/8379203f): 18 local `assets/modes/<id>/thumb.jpg` on video modes compared to i.ytimg.com maxresdefault (SCP-4975/HuZlhHnES7M + icm-* skipped); 15 were already identical, 3 site cards did not match and now carry the real YouTube thumbnail (7csbf0L-uio Portals, BYg7rV53WrM Darkness, vPEVQgvjoL4 Mal0; old files in docs/promo-archive/2026-11-26_65ea64cf). Every other video mode hotlinks i.ytimg.com (mqdefault 200 for all 561 videos). A new thumb.jpg must be the video's own YouTube thumbnail.
README audited as GitHub renders it (t1b, 1718b2b1): all 49 images load, all 26 play/<slug>/ + repo links 200, numbers band = repo (511/561/5/31/16), alt texts fixed to lobby names, caption says card titles are video thumbnails (Evil Joker Chess? = Chess Survivors, Boat Chess? = Chaturaji), Gun King still added (tools/readme_gunking.py), 390px render: no overflow, images scale (requirements table scrolls sideways, like any GitHub table).

Jupiter 2011 Mg2Upjjo2yg (t3b-jupiter): the traced 45x23 Skeld, grey pod (row 11 cols 42-44), video start position and plain CSS squares were
already on main (16d7ceca); now also no coordinates on the board (new spec flag `board.coords: false`, js/ui/board-view.js), lichess cburnett
white pieces (theme.pieces), and the astronauts are video-style greyscale busts (thumbnail faces on a spacesuit collar,
tools/art_jupiter_busts.py; owner to judge them on the phone). HUD astronaut chips are 32 px tap targets.

Button press fix (Hark cm_btn, 2026-11-27, owner on the Z Flip6: "edge disappears but the button doesn't go down"): root cause = the
reduced-motion rules (prefers-reduced-motion, which Samsung "Remove animations"/power saving turn on, and the app's Reduce motion
setting) forced `transform: none !important` on .btn/.feat__play/.tab/.sort/.gctl etc. while the edge still went 3 -> 1 px, and on
touch Chrome paints :active late (headless never), so quick taps showed little. Fix: "PRESS" block at the end of css/balatro.css
(face translateY = edge height 3 px, edge -> 0, bottom anchored, 90 ms ease, kept under reduced motion) + js/ui/press.js
([data-pressed] from pointer events, held >= 90 ms; empty touchstart listener for iOS). New 3D buttons: add the selector to BOTH the
PRESS block and SEL in press.js. QA `python3 tools/qa_button_press.py OUT [--ctx touch390|touch360|mouse1280] [--motion reduce]`.
Not covered by the QA (not reached in headless): intro card / in-game .btn / plain mode buttons (Dice intro not shown), 3D bars.

Maintainer (Hark daily task, from 2026-11-26 9:30 PM ET): routine in docs/MAINTAINER.md, templates in templates/
(under construction, mode file, research JSON, art checklist, QA skeleton), video-accuracy ledger research/accuracy_ledger.md.

## START HERE (contributors)
Anyone can pick up an item below. When you finish an item, REMOVE it (note the commit in the NEXT AI block or your report);
when you start one, put your handle on it. Write facts, not session logs.

### Open, in priority order
1. **Owner judges the new look** (direction 4:26 PM: "Balatro + chess.com + Steam store page"). Shipped: css/balatro.css
   (card-table theme over the chess.com layout: Jersey 15 pixel display type, swirling felt, rimmed slabs with hard
   shadows, sinking colour buttons, tilting cards, dealt-card match banner) and the README rebuilt as a Steam store page
   with static art in that style (tools/readme_store.py, no GIFs). Next: iterate on owner feedback; candidates: Balatro-
   style result screen, chip/score counters that tick up, card-deal animation on Home shelves, a lobby "deck" view.
2. **Clipping sweep** continues (see 6).
3. **Soko Chess owner playtest** on a phone (rebuilt this session, below). Unknown real layouts: if anyone has the Steam game,
   transcribe levels 1-3, 5-8, 10 into `LEVELS` (same row format) and rerun `node tools/soko_bfs_verify.mjs`.
4. **QA / accuracy backlog**: qa_all sweep finish (`## s5-qa`), 3D QA reruns + Chess Arena/Table Tactics camera DONE (qa3d, `## qa3d` in polish_report) [qa3d still running the qa_all sweep],
   accuracy audit rows: NK4Upb_s8Ok (DONE cm_acc: 12-floor engine, video card pairs, souls, grenades, 21-heart boss; tools/qa_sk3.py),
   boaA9_TjXeU (DONE cm_acc: Thermopylae from the 1:55 frame; tools/qa_thermo.py), xg_djfCrRes (DONE cm_acc: Labyrinth 82; tools/qa_lab82.py),
   RDl-EmbTRWc (PARTLY cm_acc: one-way ledges on g6_levels; tools/qa_cf1.py), M0rsyuvaTrk (DONE t2b: gifts, payback any-piece, ending cutscene; tools/qa_kotb.py), WEYUcaJTBso (DONE t2b: out-of-town ring, rules 7/12/14/24 cheats, real rule book) (`## s5-accuracy`, research/accuracy_audit.md).
   cm_h5 2026-11-27: DONE Thermopylae 2:00 + 5 s delay clock (592f69ae, tools/qa_thermo.py --flag), Labyrinth 82 resigned-king bot
   (16925877, g6_4pc params.zombie, trigger inferred, tools/qa_lab82.py --zombie), Chessformer pawn promotion + any-rank double step
   (Level 12 is a promotion puzzle, tools/qa_cf12.py). Shotgun King transcript re-read: gaps below confirmed with timestamps in research/modes/NK4Upb_s8Ok.json.
   Still not built: Shotgun King Rank 3 piece 'intends to move' telegraphs,
   -1 speed, bishop healing, Tag Team swaps, piercing; Chessformer levels beyond the two legible stills (the itch.io build's ex/scene-N.scn
   files hold all 29 levels but are not decoded; video levels 19-20 also need a key that unlocks a box / the promotion).
5. **More mode sound effects** (owner 4:33 PM; captures DONE 5:50 PM, see checklist; left: owner listen, optional check stingers): give modes extra SFX that fit each mode's theme and make sense for what
   happens on the board (a spell cast, a gun, a monster step, a level clear), but keep them subtle: short, quiet
   (match the -1.2 dBTP true-peak standard, sit under the move sounds), no long loops, no repeats on every move, never
   obnoxious. Own or open-licensed sounds only, with a LICENSES.md row. Wire them through `sounds:` in the mode file or
   js/core/sound-sets.js; check with tools/sfx/qa_sound.py.
6. **Clipping / "unclean" sweep**: owner reports clipping bugs. Fixed so far: Most watched rank numerals hidden under the art,
   two-digit ranks, game-frame HUD text over pieces, status pill accent bent into a bracket. Keep hunting with full-page
   shots at 390x844 and 1366x800 (any mode via `#/play/<id>`), fix, and list what you fixed here.
   **Mobile UI sweep 2026-11-26 (Hark)**, Galaxy Z Flip6 sizes 390x844, 360x780, 412x915 and the cover screen 360x374,
   touch + DPR 2.6. Tools: `tools/qa_mobile_sweep.py OUT [--sizes 390x844,360x780] [--modes ids]` (needs a server on :8765:
   `python3 -m http.server 8765`; full-page + per-viewport shots of Home, search, options, 11 modes, promotion, game over,
   loading, plus an audit of document overflow, elements past the viewport, clipped text, tap targets < 32 px) and
   `tools/qa_button_inventory.py OUT` (computed style of every button on 11 screens). Fixed:
   - c6456296 **one button system** (owner 5:45 PM "make the buttons consistent"): `--btn-*` tokens + "BUTTON SYSTEM" block
     at the end of css/balatro.css. Primary `.btn--primary` green #81b64c / edge #45753c, secondary `.btn` #3c3a37 / edge
     #1f1e1c, 12 px corners, 3 px hard bottom edge that sinks 2 px on press, tiers 44 px/15 px and 52 px/18 px
     (`.btn--big`, Play now, game-over New Game), icon tier 44x44; bold sans everywhere (Tap to start no longer Jersey 15);
     Play/Roll/See all/Clear/tabs/hero/randomizer/game-over/intro/hype/odds Peek/plain mode buttons/gctl pad all on it;
     sort select, search clear, HUD chips (Jupiter Key lines/Map), option selects now 44 px tap areas. Themed video UIs
     keep their look on purpose (Soko level bar, Duolingo, Ouroboros book, Wizard cards, Chess Arena, FPS/3D HUDs).
   - b1dc56bf 4-player bars: opponent name was "B..." at 390 and empty at 360 (team chips ate the row).
   - 865d8e70 Pac-Man sO-lD2On610 seat chips wrapped to 2 lines and poked above the top bar, name cut to "C"; names
     keep full width everywhere, rating drops out first; multi-line buttons get vertical padding.
   - 37fc805c long mode titles in the game bar lost their last word at 360-390 px (now step down to ~14-15 px);
     board/piece swatch names ("High contrast", "Classic (cburnett)") wrap instead of ellipsis.
   - 95a91e8c game-over / intro card on the Flip cover screen (360x374) was cut top and bottom with no scroll; now fits
     and scrolls inside.
   Checked: re-shot every fix, audit 0 document overflow / 0 elements past the viewport on all screens, npm test 13,
   lint 0 errors, qa_ui 43/43.
   **Leftovers part A (Hark t3a, 2026-11-26 ~7 PM ET)**:
   - [x] b682e83e 4-player team chips cut names at 360 ("Croiss...", "Gr..."): on phones (<= 420 px) the other players stack
     as two compact one-line rows (17 px avatar, 11.5 px bold) beside the opponent's name; full names at 360/412, 0 clipped text.
   - [x] cover screen 360x374 checked per mode (25 modes: Stockfish, SCP-096, Boiled One, Backrooms, Shotgun King, 4 Player
     Team, Chaturaji, Labyrinth 82, Chessformer final, 50 Puzzles, Nuke vs Pawn Ocean, Nuke vs 100 Pawns, Jupiter 2011,
     Pac-Man, Soko, Duolingo, Dice, Spell, Duck, Fog of War, Atomic, Wizard, Gun King, 5D, Chess Arena). Found + fixed:
     b8a81a21 the board (300 px floor) was taller than the band between the sticky game bar (52) and the fixed action bar
     (58), so a rank was always hidden and big boards' zoom row was covered (now <= H-116, min 200; taller phones unchanged);
     dea6b85f player bars/HUD sized to the narrower board overflowed (Spell Chess bottom bar -> page 370 px wide, Chrome
     zoomed out), now full width on phones; 3ab5486e 5D Chess canvas pills "Undo Move"/"Submit Moves" overlapped and the
     caption ran under the zoom pills, now shrink to fit; 416fc620 qa_mobile_sweep dismisses the real `.tapstart`.
     Checked: every mode's board/game frame fits the visible band, 0 document overflow, Chess Arena champion list scrolls
     inside (g4ar-pick overflow auto), npm test 13, lint 0 errors, qa_ui 43/43. Shots: sandbox /workspace/work/t3a-shots/.
   LEFT: Gun King canvas HUD text wraps to 2 lines over the arena's top row at 360 (canvas-drawn,
   minor); horror VHS/trailer title card covers the lower board for its ~4 s run (by design); owner should judge on the phone.
   **Leftovers part B (Hark t3b, 2026-11-26 ~7 PM ET)**, checked at 390x844 + 412x915 touch, shots in sandbox /workspace/work/t3b-shots/:
   - [x] b2ca8b67 3D/FPS buttons inventoried: `tools/qa_button_inventory.py OUT --set 3d [--size 412x915] [--base URL]`
     (14 screens: FPS Chess + Bongcloud, Battle Chess 3D, Chess Arena, Table Tactics, Chess Ultimate, Roblox, Beyond the
     Board, Who Takes the Crown, Hyper, The Fly, Luxury, 3D Glasses, Petrified Pawns). Each row is tagged themed / nav /
     ok and the run ends with an OFF-SYSTEM list: 28 before, 0 after. Run it alone (heavy, ~3 min).
   - [x] 4da61b4e 3D/FPS buttons on the system (block "3D / FPS modes" in css/balatro.css): Battle Chess Skip / 1x pill,
     BtB camera rotate, WTTC climb pad (super jump keeps its orange) and stack picks (pressed = green), Table Tactics
     toolbar (36 px plate + 44 px hit area so it covers less of the diorama; aria-pressed replaces inline styles in
     js/games/g6_table_tactics.js), FPS 2D duel Block/Sprint/Ability, Chess Ultimate Tutorials/Draft/CPU bar. Kept on
     purpose (copy the game's UI): FPS duel ability tiles + round FIRE/JUMP/BLOCK thumb pad (tools/qa_fps3d.py checks
     them), Chess Arena champion select, Petrified Pawns spell/item slots, BtB wall symbols, CU draft roster cards.
   - [x] b4795f42 footer links 30 -> 44 px tap height (line-height on the link row; same text, wrap and colour).
   - [x] Soko level bar: decided NO hard edge. Its buttons are bare white glyphs (prev / undo / restart / next) on the
     dark panel, copying the Soko game's own flat icon row; there is no plate for an edge to sit under, and they are
     already 48 px tall. Left as is (themed).

7. **[critic] Critic playtest 2026-11-27** (research/critic_report.md, score 5/10). Top 5, open:
   Done (cm_cfa, 2026-11-27; drop from here when read):
   - Critic leftovers (cm_pol, 2026-11-27, tools/qa_pol.py --base): Shotgun King duplicate stats line FIXED (status = prompt only; HUD floor reads 1/12). Lobby FIXED: row meta wraps before the date (0 cut at 390/360); duplicate titles / card names get a year (or month, or date) subtitle (lobby.js init `dupT`/`dupN`). Fog of War FIXED: series modes nXpanP8v3pg / xt4blnOS3m8 / nFY-Hn6xiOI name the player "You" (handle in player.handle) and the win boxes carry a "Wins" label (spec-game seriesPaint). SCP-4975 FIXED: crawler drawn at 0.88 of its square (css/board.css, src$= selector). Spell Chess FIXED: .g6-frozen is a 40 % tint under the piece with a corner snowflake (no orange box); Ag3KKsIrax4 board + grass textures desaturated. Still open from this list: Shotgun King pixel-skinned player bars (critic asked for both; only the duplicate line was done).
   - Duck Chess: duck.png on the board (a blocker type with `img` draws its art, not the `.blk--duck` coin), neutral drops no longer counted as captures (spec-game commit), status always set ("Move a piece, then place the duck" / "Place the duck on any empty square"). Commit 0f6bf693.
   - Game-over reasons are sentences (critic #6, not in the top 5): `UI.reasonSentence(why, result, oppName)` in js/ui/game-ui.js turns every short cause into one sentence ("You won by checkmate.", "Bob gave 3 checks.", "Draw by stalemate."), and multi-player knockouts use `_knockoutLine` in spec-game ("Red captured your king."). Commit 64f296d4.
   - Soko Chess level title (critic #7): shown only when a new level opens (not on restart), centred on a scrim over the whole board, gone after 1.1 s + 0.3 s fade, and the board takes no taps until then; the name stays in the status line. Commit 77a6ab4a.
   - 4P Team status pill (critic #8, phone half): always "Checkmate Blue or Green · <whose> turn"; Croissant's chat toasts dropped (they replaced the goal). Commit a6f59930.
   - Engine fallback (critic #5): spec-game listens to CM.bus 'stockfish'/'fairy' 'failed' (and checks at each new game); when the bot's planned engine (CM.bot.engineFor) is down, an engine-named opponent becomes "Built-in bot (~1500)" (persona names keep their name, rating ~1500) and a quiet line under the status reads "Stockfish offline: built-in bot (~1500)" (#engine-note, css/game.css). No toast. Commit 2b22eaea.
   - 4-player boards on phones (critic #4 + desktop half of #8): boards with 12+ files/ranks open zoomed to 36 px squares on the player's own king (board-view initial camera now uses the home square, like zoomReset); the existing Fit button toggles the whole board. Coordinates on those boards are smaller and hidden on occupied squares (`.is-big`, css/board.css). Multi-player move lists (desktop panel + strip) are one row per round with a colour dot per move and the player's name as tooltip (`UI._setMovesMulti`). Commit 8418ca27.
   - Lobby tabs (cm_cfb, commit 6430990b): one strip of 7 (All, Horror, Variants, Bots, Challenges, Rule Twists =
     Powerups + Drawback + Dice, Other); the 22 video types and the 3D tag moved to a Type picker beside Sort (filters
     inside the tab). tools/qa_cfb_tabs.py: tab counts sum to the 563 total, every mode in exactly one tab, every type reachable.
   - Avatars (cm_cfb, commit 3ce69ccc): no grey silhouette left. Shared fallback in js/ui/game-ui.js UI.avatarChip: a calm
     hue-per-name initial chip with a stripe-flag SVG (p.flag ISO-2, a trailing code like "Vlad26ru", else a stable pick;
     none for You/colour seats); any avatar <img> that fails to load swaps to the chip. Per-mode art: Shotgun King's White
     Army = the game's white king sprite, FPS Chess opponent = the mode's black knight model. tools/qa_cfb_avatars.py.
     Open: per-persona art for the online-human opponents (Atomic 2025ramr, Duck Turb0Trash, Battle Chess ladder) from
     i.ytimg.com frames (blocked in the sandbox).
   - Bot pacing (cm_cfb, commit 4f1471ea): one setting, js/bot/bot.js `PACE` (human: [600, 1800] ms; null = off). Bots
     posing as humans take a random 0.6-1.8 s, longer with many legal moves / captures / check, quicker in the first plies;
     engine-named opponents, Puzzle / Real-time kinds, 3D-tagged modes and bot.pace 'instant' keep min_ms (380 default).
     test/bot-pace.test.mjs; tools/qa_cfb_pace.py (Atomic 0.88-0.99 s, Spell 0.9-1.4 s at 390/360).
   - Result card art (cm_cfb, commit 35d685e2): the key-art <img> falls back on error to the mode's local thumb, then to
     a quiet band in the category hue with the mode name (no broken icon, no empty band). tools/qa_cfb_gokey.py.
   - Move list notation (cm_cfb, commit 677c0ef0): drops read "Duck on e6" / "Pawn on e5", moves on boards beyond 8x8
     read "Bishop → o10" / "Rook × c12" (spec-game readableMove, SAN kept as the tooltip); normal chess stays SAN; any
     other unreadable token is tidied ('*@' -> '@') or shown as a muted dot with the raw token in the tooltip
     (UI.cleanSan / UI.moveLabel). tools/qa_cfb_san.py.
   - Battle Chess fights (cm_cfb, commit a3c2da00): each pair of piece types fights in full once per game; a repeat
     pair fast-forwards (~1 s, js/fx/battle3d.js sequence, B.seen). Setting: a "New fights" / "All fights" pill beside
     the 1x pill (localStorage cm.battle3d.fights). tools/qa_cfb_fights.py. Not measured: a full game's time saved.

### Bad sprites pass (open; cm_s5 2026-11-27 did part)
- [x] despair (U67wZoy-1fE) 14ff2fca: crisp re-trace of the video silhouette (tools/art_s5_despair.py). No web original found.
- [ ] scp2774 (JUlTxosCXuk): the video art IS charcoalman's "SCP-2774 Fear The Sloth" (DeviantArt 752011689, 1024x778 GIF via
  DeviantArt oEmbed; face ~320 px). A clean cut needs a hand mask: the ink outline touches the black ground, so flood keys
  leak into the eye mask, and the hood runs on into the body at the lower left. Current composite (flat left hood edge) kept.
- [ ] queen_face (rf2HSTXTehE, _RFXN1Ye3sY) and oldman (_Kx4ChHuCgI): already from tier-1 sources (Ouroboros King press-kit
  ouroS3.png; creator's own containment-breach/oldman-new.png, matches research/frames/sprites/_Kx4ChHuCgI_scp106.png).
  Not changed; Steam page not checked yet. research/BLURRY_SPRITES.md has no unticked mode-used lines left (3 LEFT photo avatars).

### Copilot review backlog
- [ ] Owner pasted a Copilot repo review (2026-11-26 6:34 PM): triaged list in research/copilot_review.md (what's already done,
  what conflicts with owner rules, 12 worth-doing items in order). Work it after the current batches.

### Still open from owner requests (done items removed 2026-11-26 6:20 PM ET; history in research/history/HANDOFF_2026-11-26.md)
- Soko Chess rebuilt: [ ] owner phone playtest; [ ] real layouts for L1-3, 5-8, 10 if anyone owns the Steam game (none published).
- Gravity Sword King: [ ] owner to judge the swing.
- Mirror dropped: [ ] the owner deletes the chessmaster-game repo/org on GitHub.
- Look: [ ] owner still finds parts "vibecoded": next passes remove decoration, match chess.com spacing/type side by side.
- README (store page, made longer in the OG card's look): [ ] owner to judge.
- Duolingo Chess (eCzxOgc4fTY) (Hark duo, 2026-11-26 ~8 PM ET, a1ab843f + fd4cc4a0): owner 6:22 PM "Duolingo isn't accurate in
  art or animation". [x] Opens on a course path (SECTION 4, UNIT 1 Checkmate practice, round 3D lesson nodes, START bubble,
  streak/XP/hearts chips, "Play chess: 20-minute matches with Oscar" card). [x] Lesson = the video's 7 mates in its order
  (Qxf7, back rank, mate in 2 "your queen can seal the deal", Qg7 with knight, Qh7, 2 back-rank mates; all verified with
  python-chess): progress bar, 5 hearts, coach speech bubble, green/red footer + CONTINUE, SKIP, board shake + heart pop,
  coach happy/sad, result screen (XP / time / accuracy count-up), 1-day streak screen, gold node pop back on the path.
  [x] Matches: light app chrome, coach speech bubbles (video lines), BACK TO COURSE. [x] Pieces TRACED from Duolingo's real set (owner 2026-11-27
  "Just trace", tools/duo_pieces.py; board #fdfdfd/#e9eaec, no coords). Coach is original (tools/duo_art.py, CC0): a purple rook-tower coach. Deliberately NOT a copy of Oscar or Duo (trademarked/copyrighted
  characters); the name "Oscar" stays as the video's opponent name. Nunito font (OFL) for the rounded type. LICENSES rows added.
  Checked at 390x844 + 360x740 + 360x374 touch: full scripted run (wrong move, all 7 puzzles, done, streak, path, match),
  0 page errors, 0 horizontal overflow; npm test, lint 0 errors, validate 0 errors, sweep OK. Shots: sandbox /workspace/work/duo-shots/.
  LEFT: [ ] only thumbnail stills exist for this video (app home with owl, ad, icon), no lesson/board frames, so board colours,
  piece look and lesson layout are inferred from the transcript ("white on white", "pieces kind of cute"); owner to judge on
  the phone. [ ] 360x374 cover: lesson footer sits over the bottom rank until you scroll (minor). [ ] Matches are still
  8x8 (the video's matches were 8x8 too; the 4x4 is only the card art).
- MirrorFish (eCC-U9w9RvQ, the only `pick: 'mirror'` mode; js/modes/g2_fish.js + byte-identical g2_elofish.js), Hark cm_mirror 2026-11-26 9 PM ET:
  - Mirror rule = iwantcheckmate.com (live site main JS bundle, jt() + mirrorfish branch): after your move Stockfish MultiPV 5 at
    movetime 700 on the position before it gives your rank n; M = n in 0..3 ? n+1 : 5; the fish plays rankedMoves(fen, M, 700)[M-1]
    (else last line, else bestMove 350 ms). Engine: Stockfish 18 lite single (js/bot/stockfish.js version '18', the build the
    site runs, unpkg), then vendored Fairy-Stockfish, then CM.Search. New engine API: CM.stockfish.analyse / CM.fairy.analyse.
  - Review badges + square colours are OUR ADD-ON (the site shows no grades): chess.com Classification V2, expected points lost
    (Best 0.00 / Excellent <=0.02 / Good <=0.05 / Inaccuracy <=0.10 / Mistake <=0.20 / Blunder; Great = only good move,
    Brilliant = sound piece sac, Miss = did not punish the opponent's error, Book = opening table in g2_fish.js), Stockfish 18
    at depth 16 (MultiPV 2 + searchmoves for the played move), both your move and the fish's reply, graded independently of
    the rank. Badge: board-level overlay #board-ovl (hooks.boardOverlay, js/ui/game-ui.js setBoardOverlay), centred on the
    destination square's top-right corner, 22-44 px (~60% of a square), up 1 s then 300 ms fade; from/to squares in the class
    colour until the next move (css/board.css .mq-q-*); 14 px phone gutter (controller.boardGutter) so h-file badges fit.
    The fish's reply waits until your badge has had its 1 s + fade (~2-4 s per round with Stockfish 18). Live-checked on Pages
    2026-11-26 9:40 PM ET (headless 390x844): 1.e4 Book, rank toast + copied rank, fish = plan, both toggles.
  - Options sheet "MirrorFish" section (only in that mode): Show move rank (rank toast) / Show move quality badges (badges +
    colours; off = normal yellow last move); settings mqRank / mqBadges, persisted; rank is always computed.
  - Validation (tools/mirror_validate/README.md): 207 plies of 4 classic games vs native Stockfish 17 depth 18, same grade():
    80.7% exact class, 96.1% within one, 0 severe (good move vs Mistake/Miss/Blunder). The owner's 90% exact target is not
    reachable: native Stockfish 17 at depth 14 agrees with itself at depth 18 only 77.8% (many moves sit on a band edge).
    Fairy-Stockfish classical (fallback) only 64.6%.
  - QA: `python3 tools/qa_mirror_badges.py --sf-dir <npm pack stockfish@18.0.8>/bin [--size 360x374]` (OK at 390x844 and 360x374).
    [ ] owner to judge on the phone.
- MORE MODE SFX: [ ] owner listen test.
- [ ] Modes that don't match their videos: owner named Duolingo (remade again by duo, see above). Next: research/accuracy_audit.md rows
      RDl-EmbTRWc, M0rsyuvaTrk + WEYUcaJTBso (DONE t2b), NK4Upb_s8Ok, boaA9_TjXeU, xg_djfCrRes, then playable:false specs. Ask
      the owner which other modes look wrong to them.
- [ ] Older open items: qa_all sweep (qa3d rerunning; 3D QA reruns + Chess Arena / Table Tactics camera DONE, see
      research/polish_report.md `## qa3d`).

### Decisions (owner, binding)
- **No Chess.com piece sets or board art** (2026-11-26 4:02 PM ET). The Neo question is closed; don't add them.
- **One repo only**: csardas223/ChessMaster and its GitHub Pages site. The chessmaster-game mirror is dropped
  (2026-11-26 4:14 PM ET); don't link to it or rely on it.
- **Never waste promo art** (owner 2026-11-26 6:26 PM ET): before replacing or deleting any README, social-card or promo
  image, copy the old file to `docs/promo-archive/<date>_<commit>/<original path>` and add a row to its README.md.
- Main branch only, small commits, `git pull --no-rebase` before every push, never force-push.

## What this is
Chess Master is a static web game that recreates the chess modes from the iwantcheckmate YouTube videos and
iwantcheckmate.com (503 mode files, `data/modes/<youtubeId>.js`, index generated into `data/modes/index.js`).
- Repo: `csardas223/ChessMaster` (public). Live site: https://csardas223.github.io/ChessMaster/ (GitHub Pages from `main`, root).
- No mirror: the chessmaster-game mirror was dropped by the owner (2026-11-26). Vercel is disconnected and stale: ignore it.
- The owner plays on a Samsung Galaxy Z Flip6 (Android Chrome). Test at 390x844 touch.

## Workflow: main only (since 2026-11-26 11:45 AM ET)
- **`main` is the only branch.** On 2026-11-26 every other branch (rebuild, qa/playtest-fixes, wip/3d-polish, wip/fps-3d,
  wip/game-fx, wip/horror-cine, wip/icm-coverage, wip/jupiter, wip/lobby, wip/sfx-guns, wip/sfx-v5) was merged into main
  and deleted. Their history is all in main. There is no rebuild branch any more, no `rebuild/app`, no patch syncing,
  and no `merge_to_main.sh` (deleted: it wiped main-only commits).
- The app lives at the repo root. Research lives in `research/` (was `rebuild/research/`): per-mode specs
  `research/modes/<id>.json`, frame notes `research/frames/*.jsonl`, the **681 reference sprites cut from the videos in
  `research/frames/sprites/`**, video stills `research/frames/video_thumbs/`, reports (`impl_1..6_report.md`,
  `polish_report.md`, `BLURRY_SPRITES.md`, `qa_full_report.md`), evidence `research/ref/<section>/`. Old one-off rebuild
  scripts: `research/rebuild_tools/`. App-side art/QA scripts: `tools/`. Old notes that say `rebuild/research/X` mean
  `research/X`; `rebuild/app/X` means `X` at the repo root.
- Work in a fresh clone, small commits straight to main (or a short-lived branch merged the same session and deleted).
  Commit identity: `git -c user.name=csardas223 -c user.email=232940379+csardas223@users.noreply.github.com`.
  `git fetch` + `git pull --no-rebase` before every push. Never force-push. Several agents push at once.
- **Commit and push often** (at least every ~15 min of work), with a RESUME line in `research/polish_report.md` under
  your section, so nothing lives only on one machine. Before you stop: commit, push, and update this file.

### Checks before pushing (baseline on main e85974ff, 2026-11-29)
| check | expected |
|---|---|
| `npm test` | 24 pass |
| `npm run lint` | 0 errors (~90 warnings tolerated) |
| `npm run sweep` | 513 ok, 0 failed (3 expected warnings: 1-legal-move Kzt9ItpGtYg + sO-lD2On610, 3Sr5lJbHKKU setup `root.style.removeProperty` in node) |
| `node qa/validate-modes.mjs` | 0 errors (~160 warnings: missing titles / default opponent) |
| `python3 tools/qa_ui.py` | 43/43 |
| `python3 tools/qa_motion.py` | 14 ok (slide `mid_frames` checks are flaky under heavy CPU load: compare against main) |
| feature QA | `tools/qa_mirror_badges.py --sf-dir DIR` (MirrorFish rank rule + badges), `node test/mirror-review.test.mjs` via npm test, `tools/qa_battle3d.py --slow`, `tools/qa_fps3d.py --only phone`, `tools/qa_cine/cine.py <ids>`, `tools/sfx/qa_sound.py` |
`node tools/build-data.mjs --check` rewrites `data/modes/index.js`; run `node tools/build-data.mjs` after adding/removing
modes and commit the regenerated data. Headless Chromium here: `pip install playwright && python3 -m playwright install chromium`;
on Debian trixie arm64 also unpack libatk1.0-0t64, libxcomposite1, libxdamage1, libatspi2.0-0t64, libxres1 (from
deb.debian.org pool, `dpkg-deb -x`) into /tmp/libs/root and export
`LD_LIBRARY_PATH=/tmp/libs/root/usr/lib/aarch64-linux-gnu:/tmp/libs/root/lib/aarch64-linux-gnu`. CDN engines (Stockfish,
Maia from unpkg/jsDelivr) fail from the sandbox with 407 / ERR_TUNNEL: that is the environment, not an app error.

## Owner's standing rules
- **Faithful to the videos and iwantcheckmate.com.** Every mode on the site exists here (coverage table in STATUS.md,
  34/34). Rules, setup, board, opponent name/rating/avatar, mode card and effects match the video.
- **Art and effects are copied directly from the iwantcheckmate videos**, using the reference sprites in
  `research/frames/sprites/` (and stills in `research/frames/video_thumbs/`). Where no sprite exists, recreate it exactly
  from the frames. Copy chess.com art only where a video shows it, as a clean original (owner 2026-11-26 11:48 AM ET). Bad sprites (blurry upscale, jaggy crop, halo/box, half-coloured, clipped):
  find the same image online, else the best alternate, else a clean composite; never faded edges; transparent PNG at
  least 512 px (2x square), centred at about 90%; source in the mode folder's `source.notes`. The creator's own art on
  iwantcheckmate.com (`/challenges/<name>/<name>.png`, list in the site's main JS) is checked first.
- **Standard pieces:** open-licensed sets only, each with its licence in `LICENSES.md`. Default is Staunty (lichess,
  CC BY-NC-SA 4.0, non-commercial); cburnett/merida/etc. stay selectable.
- **Motion:** pieces slide (~200 ms ease-out), never teleport (board motion engine: `board.motion`, `board.quietNext`,
  `board.settle`). `prefers-reduced-motion` = instant/calm. Ability effects are one-shot pulses, never permanent danger
  rings (`js/fx/ability-fx.js`, layer `#board-abl`).
- **Promotion:** chess.com-style picker Q/R/B/N unless the mode's video says otherwise.
- **Branding:** keep the title "Chess Master", the "iwantcheckmate fan remake" subtitle and the footer credit.
- **UI:** chess.com Android look, not "vibecoded" (no gradient blobs, glass, emoji icons, pill overload); Lucide icons.
- **Zoom:** limited-view modes (Backrooms, Petrified Pawns, SCP Containment Breach) have no zoom; big maps get phone zoom.
- **Sound:** modern, cinematic, premium game-UI sound with trailer weight; each event its own design. Never clone the
  owner's reference clip (`intro_sfx_v3`, sandbox only, never in git): genre reference only, every big event must stay
  < 0.6 Pearson envelope correlation (`tools/sfx/similarity.py`; do not change that test without asking the owner), no
  near-duplicate pairs, `tools/sfx/ring_check.py` 0 struck rings. No bells, chimes, dings, glass pings, synth leads,
  chiptune, cartoon brass. CC0 sources only (`tools/sfx/sources.md`). No audio extracted from the videos; loader.to,
  cobalt and y2mate are banned (cnvmp3.com is the only allowed converter if video audio is ever needed again).
  Regenerate with `tools/sfx/make_sfx.py` (> 2 min in full: regenerate single recipes). Agents can't listen: say so.
- **3D modes** must be video-accurate. Battle Chess (`IbRrzKtieqs`) looks like the original game in original/CC0
  low-poly characters; FPS Chess is a real three.js first-person shooter (WASD + mouse; phone joystick, look-drag, fire).
- **Infinite Pawns** (`D8rD3rTwgjc`, `iAwhIiexojg`): place a pawn on any empty square. **Catapult** (`Ugw05nktuDM`):
  slingshot physics.
- **New videos:** the daily Hark maintainer (docs/MAINTAINER.md) reads the channel feed. A new variant video goes into
  `data/videos.json` with `coming_soon: true`, a transcript-based `teaser` and a `build` list (templates/under-construction/);
  a coming-soon video newer than `FEATURED.date` in `js/lobby/hype.js` takes the lobby hero slot until its mode ships,
  then `FEATURED` points at the new mode (currently `3eP9gACPu-E`, Brilliant Move Hunt; before it Sovereigns, SCP-4000, SCP-956, SCP-4975).

## Haptics (2026-11-27, owner: "add mobile haptics crispy", Z Flip6 / Android Chrome)
`js/ui/haptics.js` = `CM.haptics` (tap 8, start 10, select 6, move 12, longPress 18, capture [14,30,18], check [20,40,20],
illegal [10,30,10,30,10], win [15,60,15,60,40], loss [60], draw [12,50,12] ms). Settings > Play > "Haptics" (key `haptics`,
default ON on touch devices, stored in cm.settings). Never fires before a real pointer/key event; 40 ms throttle where only a
stronger event cuts in (so the checkmate capture never eats the win figure). iOS Safari: no Vibration API, silent no-op (the iOS 18
`<input switch>` trick was not added). Wired: js/ui/press.js (every pressed button, Tap to start), board-view drag pick-up and
long-press, spec-game select + `P.sound` (`fromMove`: own moves; bot/remote moves only on capture of your piece or check),
`CM.sound.play('illegal')` (wrapped, so every frame), `UI.showOver` (every frame). Not wired: per-move buzz in legacy glue and
game-frame (video-game) modes, only their buttons, illegal cues and result modal. QA: `tools/qa_haptics.py` (390 touch, stubbed vibrate).

## Remaining work (older backlog; done items removed)
1. **Full QA (qa3d): DONE 2026-11-26 9:10 PM ET.** `tools/qa_all.py --widths 390,360 --par 1` over all 510 modes
   (1020 runs) + redo of the fails: **510/510 pass at 390 and at 360** (research/qa_full_report.md, header has the
   details). Real fail fixed: SCP-966 `mwv48BWl2DY` page 393 px wide at 390 during the horror-cine capture shake +
   dilate scale (c05a34ac: `.board-col.cine-clip { overflow-x: clip }` only while a cine runs; qa_all measures the
   board box at rest, 1f33f508). Battle Chess IbRrzKtieqs 35 s timeout = box load (passes on redo; qa_battle3d is its
   check). Open: generic `fx_shake` can still make the page 1 px wider for ~0.4 s at 390 (shared vfx.js, left alone).
   DONE by qa3d too: qa_fps3d desk1/desk2/phone green, qa_cine rmcheck + cine on all 24 horror ids clean, qa_battle3d
   desktop + phone --slow PASS. Owner: listen test of SFX v5; on the Flip6, take a queen in SCP-966 (no sideways wobble).
3. **3D video-accuracy audit: batch 2 DONE** (m-3d: robloxTable/Sky, luxury, fly, abyss, dungeon; screenshots in
   research/ref/m-3d; Chess Arena + Table Tactics now three.js 3D; staunton3d rendered, validate 0 errors; s5-3d: Hyper
   matches). Abyss `SMOXF1bSsDk` "tap selects but won't move": DONE (s5-3d; level 2 was unwinnable, fixed 6232e68d; both
   levels now clear through real 3D taps, `tools/qa_abyss3d.py`; scene3d taps fall back to the board plane). Table Tactics
   castle sat under the two-row phone toolbar: FIXED (qa3d, camera aims by the toolbar's share of the view); Chess Arena +
   TT pass m3d_canvas3d_qa. Left: owner phone look at Chess Arena / Table Tactics fps + taps (Arena: the champion portrait
   HUD covers your corner pawns at the start, camera clamps to the map edge).
4. **Battle Chess characters:** roster/fights + pass 2 + m3-fps details + s5-3d queen bolt fx (charge-up, comet trail,
   impact burst; look INFERRED, no video frame of the bolt) + golem moss are in; still code-built. qa3d: `qa_battle3d.py
   --slow` desktop + phone PASS after the bolt/moss change (every capture fights, characters match the engine). Left:
   real-phone fps check.
5. **FPS Chess:** duel matches the videos' weapons/HUD/room (`docs/fps3d-wip.md`); qa3d: qa_fps3d phone, desk1 (Space jump
   included) and desk2 ALL GREEN. Still inferred: rook hop / queen dash effects and all numbers; props code-built, sounds
   synthesised, tile icons are HTML entities.
8. **Art still invented or weak:** (s5-art 2026-11-26 re-check) DONE: bot avatars AaHmMC3HA0E Trash Bot 1999/The Master, D8olpXjblQ0 Level 20, tfPyy36nwc4 Wendy/Miguel/Li, 9pHhqAbQS0s post-Azeez ladder (all chess.com originals at 512 px, earlier m-art/art-audit-b; no mode uses bot.svg any more, only the generic fallbacks in js/legacy/glue.js + js/modes/g6_ladder.js); Seirawan Hawk/Elephant (chess.com S-Chess art, deduped to assets/img/fairy for all 4 S-Chess modes, s5-art); Chaturanga elephant/counselor/chariot GuyllCIRcQI (chess.com, m-art); trout inm7KvllVu0 (site stockfish-profile.jpeg, fin-art-b); WLmt62Ll9Hs/laura.png = chess.com laura-bot (m-art); Kzt9ItpGtYg hero (press kit), 4XV3SBMQgXE mask (site art), WXcmWG7Eczs Q/Iq, vzNwF2BH8jg impostor, 06OeGk5Iu-s reptile (site lizard) (s5-art). LEFT: 3 photo avatars t8VWAr2UicA opp1/opp2, xAFkE7-Jp88 opp1 (no source); Chess Arena piece models; Gun King biomes; optional WXcmWG7Eczs set re-trace (tools/art_s5_wxcm.py works but drops the light-grey shading and thickens U_w's outline: add a shade colour per piece before applying); art passes art1/art2/art3 (m-art2 RESUME).
11. **Known issues:** Boiled One (`xvibqyL-CqQ`) freeze not reproduced (root cause unconfirmed); Gabriel's glitch can
    briefly draw above pieces;
    `assets/sounds/lichess/` (AGPLv3) unused; Fairy-Stockfish is a custom single-thread WASM (no SharedArrayBuffer on Pages).
13. **m3-salvage (2026-11-26) leftovers:** old rebuild clones agent-lowconf/agent-g5/agent-g4 are fully triaged (ported or
    rejected with reasons in research/polish_report.md "m3-salvage"); do not port from them again. Chess Ultimate P1 pair
    xRximnDlQtI / 4FRsSJoxMkE: DONE (m-accuracy 2, js/modes/cu_mage.js; see research/accuracy_audit.md); vcMhd5Vd1mM times out in tools/qa_all.py (35 s) though a
    direct 390x844 probe loads it with 0 errors; qqvbb2r2k5I closed in research/recheck_low_confidence.json (s5-accuracy: it was rechecked by recheck4, smoke 0 errors).

## Questions still open with the owner
- Staunty is non-commercial: switch to a free-licence default?
- Sound peak standard: older rule -6 dBFS peaks vs current builds at <= -1.2 dBTP true peak.
- Speedrunner vs 3 Hunters (`UZ79sKLa6z4`): lock zoom too?
- Add the flat Minecraft and Roblox Survive modes to the 3D tab?



## Button press QA follow-up (2026-11-27)
- The "33 FAIL" report on main (featured/hero/random Play + Roll "face +0 on touch, +2 forced :active") was a stale server: port 8765 was
  already held by another checkout's `http.server` (older balatro.css, 262 lines, no PRESS block), so QA measured old CSS. Check
  `curl -s 127.0.0.1:PORT/css/balatro.css | grep -c PRESS` first, or serve on a free port and pass `--base http://127.0.0.1:PORT/index.html`.
- Against this checkout (port 8791) f6c78370 already passed every lobby/game/gover/gunking button; the only FAIL was "Tap to start"
  in motion no-preference ("bottom moved +2.2"): the judge compared the held bottom with the plate's mid-bob (translate + rotate) bottom.
  qa_button_press.py now reads a bobbing plate's still bottom (animation off for one read), the same rule as its face baseline.
  CSS: `.tapstart__plate:active` also gets the PRESS rule (forced :active on the plate itself used to show no press).
- Result: touch390 26 PASS/16 n/a, touch360 26/16, mouse1280 22/20, 0 FAIL, motion no-preference + reduce. n/a rows are variants
  the QA flow never puts on screen (intro, game .btn, gctl, 3D pad; Table Tactics bar covered at its centre): still unverified.
