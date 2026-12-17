# Video accuracy ledger

One row per mode file. The daily maintainer picks the oldest-checked rows first (never-checked first, most-viewed first),
compares rules, board, art, characters and pacing with the video (transcript + frames), fixes what differs, and sets
`last checked` + a short result. Seeded 2026-11-26: rows dated 2026-11-26 were named in that day's accuracy audit,
HANDOFF or STATUS work (not necessarily a full check); everything else starts as `never`.

| id | video | uploaded | last checked | result |
|---|---|---|---|---|
| P5shB13fkR8 | Chess.com Made a NEW Move Type... | 2026-12-16 | 2026-12-17 | BUILT from the transcript + thumbnail / maxres1-3 + 1080p player stills (0:00-11:20, notes in research/modes/P5shB13fkR8.json): two 3\|0 games (Black vs V-chess11 2120 Egypt, White vs h1tman44 2101 Nigeria), Chess.com Brown + Neo, the '!?' intro disc, Game Review rows in the video's order (Tricky between Great and Book). INFERRED: the Tricky test (sacrifice by the Brilliant test, loss <= 0.10, not Brilliant), bot books, your-column-only panel. Opponent column and the 11:06 coach bubble not built |
| bAH8qYUsPrE | Can I BEAT Evil Mittens? | 2026-12-14 | 2026-12-14 | BUILT from the transcript + 1080p stills (0:03-16:00) + thumbnail / maxres1-3: Evil Mittens (3600) card + cat, the purple crown 'evil Gotham' button (once per game, random black piece incl. king), olive/cream board, grey avatar after use. INFERRED: uniform pick, dimmed button after use, Mittens' strength, standard check rules (video's king-capture rule not applied to White). Cat/avatar art is a 4x crop of a 52 px frame (soft) |
| 0fDt_06T5Y4 | Chess, But Talking Dog John Has a Request | 2026-12-12 | 2026-12-12 | BUILT from the transcript + 1080p stills (0:16-7:58) + thumbnail / maxres2-3: card wording and buttons, turn rule, every-second-move and within-five limits, end card. INFERRED: odds, forced cards, king target, John's strength. maxres1's 'take all your pieces' card not in the final cut |
| Rx3xiYu9mTI | Can YOU Get a Blorne Move? (Blorne Move Challenge) | 2026-12-11 | 2026-12-11 | BUILT from the Short's 1080p stills (maxres1-3, 0:04/0:30/1:10) + full storyboard + the creator's lewylessons.com (the QR target): position = page puzzle 6 (all 30 pieces), UI/colours/bubble/modal/QR matched side by side at 390 and 360. OPEN: the Short calls its position puzzle one (mode keeps the page's order), the counter only ever shows 0/6 in the Short, its two lines are timed (inferred), no flags/diamond by the names |
| Wxicoona1IY | Chess, But I Try to Get a Blorne Move | 2026-12-10 | 2026-12-11 | REBUILT AS A MODE (was data-only, wrongly "normal chess"): 1080p60 frames 0:05/0:11/0:30/1:59/2:25/3:20/3:28/3:41/3:49 + storyboard + transcript: Chess.com 3\|0 vs AlexSleptsov04 1972 (Swiss), Brown + Neo, yellow last move, no grades during play, title card, resign/winner pills + white confetti, result card chips Blorne/Best/Brilliant, black + breathing + Lewy call. INFERRED: the Blorne test (sacrifice by the Brilliant test, loss 0.02-0.20; the video's Bxg6 grades Blorne under it), bot resign rule, call buttons; the live-action night clip is not reproduced (research/modes/Wxicoona1IY.json) |
| zOxwjTm3cB4 | Chess, But █████ █████ ██ ████████ (SCP-2521) | 2026-12-06 | 2026-12-09 | LOOK FIXED from 1080p60 frames (2:15, 2:38, 3:32, 4:41, 5:18, 5:24, 5:48) + the creator's game.css/game.js: no aura drawn (the faint pink zone is removed; pink 3x3 = explainer graphic only); erase = piece lands, then 300 ms linear shrink; hop = ~100 ms glide, new neighbours gone at once; attacked king on red; lost king's square red + the site's confetti; olive last move, magenta selected square, 22 % grey dots, capture ring inside the square; squares #ecd3b2/#b58466; horror cinema layer off (the video has none). Rules unchanged (creator's page). OPEN: the video's game ends on a back-rank mate (king vanishes on a8), the page has no mate; the red+burst on a captured/erased king is inferred (research/modes/zOxwjTm3cB4.json look) |
| q5YUvZH0_60 | How Much is a Sergeant Worth? | 2026-12-06 | 2026-12-06 | OK: 59 s explainer, transcript 0:00-0:57 (cut off after 'So even though'); sergeant art identical to the video's (chess.com Sergeant); no game in the video, so all-sergeant pawns, the double step and the bot are inferred |
| q7wjyqzIcSA | How Much is an Alfil Worth? | 2026-12-05 | 2026-12-06 | OK: 23 s explainer, transcript 0:00-0:22 (cut off after 'So even though'); alfil art identical to the video's (chess.com Alfil); no game in the video, so bishops-as-alfils and the bot are inferred |
| v_RumEOi10w | Stockfish, But It Loses 100 ELO For Every 1 Point of Material I Lose | 2026-12-09 | 2026-12-09 | BUILT FROM THE TRANSCRIPT + STILLS (no creator page): drop = value of the piece Stockfish takes (checked against 3600->3100->2600, 2300/2000/1700, 1700->800), even trades not counted; the 'unfavourable trade' test, floor and sub-1320 strength are INFERRED (research/modes/v_RumEOi10w.json) |
| pZMbnxzzCus | Chess, But the Man Is Dreaming About Your Death (SCP-990) | 2026-12-08 | 2026-12-09 | LOOK FIXED from 1080p frames (0:05/0:28/1:01/1:15/1:20/9:17) + full storyboard: dream man = head-and-shoulders photo cutout filling the square (was a round face chip in a ring); vision = faded piece under a full-size see-through ghost (0:28; was pink squares + corner ghost: the pink is the creator's annotation pen); landing = ordinary slide with last-move highlight (1:01). Rules still from the transcript (creator's page not published); OPEN: the man is on e4 at 0:00-0:25 and on e5 from 0:28 on (mode keeps e4), timing/type choice/non-adjacent squares inferred (research/modes/pZMbnxzzCus.json) |
| 3YnsJ9oG6Ds | Chess, But SCP-1875 Is a 4000 ELO Engine | 2026-12-07 | 2026-12-07 | BUILT FROM THE TRANSCRIPT ONLY (creator's page not published): the Elo roll and the rook jump follow the narration and stills; how often and which piece is INFERRED; re-check the site daily (research/modes/3YnsJ9oG6Ds.json) |
| OMs99DNAEHg | Chess, But SCP-2852 is Everybody and Nobody at Once | 2026-12-05 | 2026-12-05 | BUILT FROM THE TRANSCRIPT ONLY (creator's page not published): rules checked against the 5 games; the per-square form table is INFERRED (only ~15 squares are named in the video; the rest are knights, as the narrator says); re-check the site daily (research/modes/OMs99DNAEHg.json) |
| lbGTc1ZP9kI | How Much is a Camel Worth? | 2026-12-04 | 2026-12-04 | OK: 23 s explainer, transcript 0:01-0:22 (cut off after 'So, so'); camel art identical to the video's (chess.com Camel); no game in the video, so knights-as-camels, bot and promotion are inferred (research/modes/lbGTc1ZP9kI.json) |
| SG_N0fW1YO8 | Can I LOSE to DrawFish? | 2026-08-18 | 2026-11-26 | OK: transcript 0:01-12:01; DrawFish plays the move closest to 0.00, reversed goal, stalemate ending; video DrawFish is Stockfish, ours scores with the built-in search (same as mUmTeprNjzU) |
| F5y72_MVsMA | How Many Pawns to BEAT Martin? | 2025-01-08 | 2026-11-26 | OK: transcript 0:02-13:15; K + one pawn (he picks the h-file, h4 first), same setup every round until a win |
| AdbO98Fa7cY | How Many Bots Can I BEAT with 1 Queen? | 2026-08-27 | 2026-11-26 | OK: transcript; ladder Zach 1, Pepe 100, 150 bot, Martin 250, Juan 400 (lost, then won after retries), Noel 550 (lost); queen square d1 still inferred |
| LK1gJhFKgwU | Can I BEAT 4 Player Chess? | 2025-02-19 | never |  |
| 34iAKIAMKb8 | Can I MASTER Mini Chess? (Rare Variant) | 2025-03-11 | never |  |
| RhncYQJA-FQ | Can I BEAT Magnus with 1 Piece? | 2026-08-28 | never |  |
| cR6r8NZz-CA | How Many Dragons to BEAT a Grandmaster? | 2026-05-20 | never |  |
| LUftxgw75lA | How Many Queens To BEAT Stockfish? | 2024-11-30 | never |  |
| U6J7XjR_5Ik | Stockfish, But It Loses 100 ELO If I Play The BEST Move | 2026-07-22 | never |  |
| rsI_92dNd9M | Chess, But My Knights Can MATE | 2026-10-13 | never |  |
| Ev0RO3V2_uE | Can I BEAT Martin with 1 Piece? | 2026-03-27 | never |  |
| nXpanP8v3pg | Can I MASTER Fog of War Chess? | 2025-03-16 | never |  |
| YrxMDVnjri8 | 1 Nuke vs 250,000 Pawns | 2026-07-06 | never |  |
| UuuPPo3lBnY | 1 Nuke vs 100 Pawns | 2026-06-02 | never |  |
| L_6xy4JxrKA | How Much is a Grasshopper Worth? | 2026-10-16 | never |  |
| VVuAgqLzD_o | 1 Variant, 18 New Pieces | 2026-06-01 | never |  |
| mFa35aLmhbQ | How Many Rooks to BEAT Martin? | 2025-01-05 | never |  |
| D1xzjaq6swA | How Many Rooks to BEAT Magnus? | 2025-01-11 | never |  |
| CRrPXR1WuDo | Can I LOSE to Worstfish? | 2024-12-25 | never |  |
| amA3ARfEoU8 | Chess, But SCP-173 Is Coming For You | 2026-10-20 | never |  |
| nFY-Hn6xiOI | Can I MASTER Setup Chess? | 2025-03-22 | never |  |
| SbPYufgaG-I | Stockfish, But It Loses 500 ELO If I Play the WORST Move | 2026-07-24 | never |  |
| mymJwfSPeFA | Chess, But He Knows You Are Alone | 2026-11-08 | never |  |
| xp6Pr-rB4JA | Backrooms Chess | 2026-07-07 | never |  |
| FBrM-CLBZDA | How Many Dragons to BEAT a Chess YouTuber? (feat. Croissant) | 2025-10-09 | never |  |
| A0mFldyCgfw | Can I LOSE to Zach? | 2026-07-11 | never |  |
| 5m6UP0ghvdA | 1 Nuke vs. 1 Queen | 2026-03-22 | never |  |
| XxsQ7s3UYAc | Can I BEAT Infinite Chess? | 2025-06-19 | never |  |
| o5yiE_GHcrQ | Chess vs Chaturanga | 2026-04-18 | never |  |
| rbfC90ZzPW8 | Can I BEAT Drawback Chess? | 2025-03-04 | never |  |
| xu4yhPGGjTg | How Many Dragons to BEAT a Chess YouTuber? (feat. Alexandra Botez) | 2025-10-24 | never |  |
| SsOtn3iDkv8 | WorstFish vs Zach | 2026-07-11 | never |  |
| OVM-2QJ2NFQ | Can I BEAT Chaturaji Chess? | 2025-02-28 | never |  |
| wD9UssXbCqA | 2 Moves vs 1 Move Against Stockfish | 2026-05-30 | never |  |
| GGvpHVEgqwY | Chinese Chess vs Modern Chess | 2026-09-24 | never |  |
| jXOg1Py4EoA | Can I BEAT Roblox Chess? | 2025-02-26 | never |  |
| GQ6MT1m78Yo | Can I BEAT Martin's Family? | 2025-03-02 | never |  |
| wTudFnunSL0 | Can I BEAT Atomic Chess? | 2025-02-13 | never |  |
| I_TbJqRHtf4 | Can I BEAT Secret Queen Chess? | 2026-09-03 | never |  |
| lX407_vwgaA | How Many Queens to BEAT A Chess YouTuber? (feat. Croissant) | 2025-02-04 | never |  |
| NbMW2bOMO5k | Can I BEAT Killer King? | 2025-04-23 | never |  |
| 2i9QlDwuZZ4 | Drawback Chess, But I Can SEE My Drawback | 2026-10-08 | never |  |
| 49AZVEzA7zU | How Many ROOOOKS To BEAT GothamChess? | 2024-12-08 | never |  |
| patgvfwk5gA | How Many Nukes to BEAT Gotham Baby? | 2026-03-05 | never |  |
| n-sYPJVwaXs | Can I BEAT XXL Chess? | 2025-02-16 | never |  |
| MSNUaDps49U | I Gave 1 Dragon to Stockfish Until I LOSE | 2025-07-24 | never |  |
| 4oJgefAYN4k | Can I BEAT Torpedo Chess? | 2025-03-05 | never |  |
| U67wZoy-1fE | Chess, But He Brings You Despair | 2026-11-10 | never |  |
| epzU65ZEdcs | Chess, But SPC-096 Hides In the Fog | 2026-10-23 | never |  |
| oHVIMc067J4 | How Many Queens to BEAT Martin? | 2025-01-04 | never |  |
| S1TqgKwVgus | How Many Queens to BEAT Magnus? | 2025-01-10 | never |  |
| Yp7AnbFcgHI | 1 Nuke vs 100 Pawns | 2026-03-14 | never |  |
| E9HD9Sc6tzM | playing a chess variant until i am unstoppable (100% losing my mind) | 2025-09-27 | never |  |
| nmG8MDaqYTk | Can I SURVIVE Drawback Chess? | 2025-03-31 | never |  |
| H_5UviR2nTU | Snake vs Chess | 2026-06-04 | never |  |
| yjXcBxP6uyI | Can I BEAT Martin with 1 Copycat? | 2026-03-07 | never |  |
| f4O--Ai7B9A | Can I BEAT Setup Chess? | 2025-02-21 | never |  |
| hv_NHWqysZE | Can I BEAT King of the Bridge? (Rules Ending) | 2025-06-18 | never |  |
| 88CgS9anXJs | Can I MASTER Horde Chess? | 2025-03-19 | never |  |
| 7LBERB7y2hs | 1 Bazooka vs 1 Granny | 2026-03-30 | never |  |
| jHtJ8zYDF8M | I Upgraded Pawns to BEAT Stockfish | 2026-03-31 | never |  |
| hgU5hVwLlHo | Chess, But Anish Giri GRABS Pieces Off the Board | 2026-10-01 | never |  |
| qgHutnHSyXI | How Many Pawns to BEAT Magnus? | 2024-12-30 | never |  |
| pGVRaaLnMAY | Can I BEAT Ambush? | 2025-11-28 | never |  |
| 7REcDCBnXZ8 | losing my mind over a niche chess variant is 100% free | 2025-09-21 | never |  |
| LPuSaBYVAUI | Can I SURVIVE MORE Drawback Chess? | 2025-05-01 | never |  |
| vm0JynHlzys | Can I BEAT Dice Chess? | 2025-03-07 | never |  |
| sv3DeeGsB2E | I Gave a Chess YouTuber 1 Dragon Until I LOSE | 2026-02-23 | never |  |
| QHykgd_HEtg | 3 Martins vs 1 Move | 2026-05-13 | never |  |
| rtoo4ojjxHU | Can I BEAT Rainbow Chess? | 2026-05-31 | never |  |
| xt4blnOS3m8 | Can I BEAT Fog of War Chess? | 2025-02-14 | never |  |
| tVAelwglnH8 | Can I SURVIVE Capture Anything? | 2025-08-06 | never |  |
| admcKjJDGDg | How Many Bishops to BEAT Martin? | 2025-01-06 | never |  |
| -tZIjiXx6H0 | How Many Bishops To BEAT Magnus? | 2025-01-12 | never |  |
| A7gdM2GD1b0 | 1 Transforming Piece vs Martin | 2026-06-11 | never |  |
| IwbWTK5_1nY | Chess, But I Can't Break the Laws of Islam | 2026-05-12 | never |  |
| oWZa73IODRU | I Upgraded Knights to BEAT Stockfish | 2026-04-01 | never |  |
| 0gnWnkyg6VA | Martin, But He Gains 1000 ELO If He Captures or Checks | 2026-07-25 | never |  |
| TX8zxTIeby4 | Can I BEAT Duck Chess? | 2025-02-12 | never |  |
| C4KUaT_EmRQ | Can I Survive MORE Drawback Chess? | 2025-04-12 | never |  |
| X1aDgLuvLMU | Can I BEAT Martin with 1 Move on 2 Boards? | 2026-05-06 | never |  |
| onv0NOspxH8 | How Many Amazons to BEAT Stockfish? | 2026-02-27 | never |  |
| H34VPnGT8tA | How Many Bots Can I BEAT with 1 Pawn? | 2026-09-21 | never |  |
| s-BcakLUV4A | Can I BEAT Stockfih? | 2026-06-26 | never |  |
| hN-WkBw_PRs | Can I BEAT the OLDEST Chess Website? | 2026-10-02 | never |  |
| TTimDDC4Cwc | Can I MASTER Seirawan Chess? | 2025-03-13 | never |  |
| dR76717W3JM | How Many Snakes to BEAT Stockfish? | 2025-07-17 | never |  |
| mLDlK5HlUiY | Can I DEFEAT Drawback Chess? | 2025-05-19 | never |  |
| vHVSgesfZ0o | How Many Bots Can I BEAT with No Queen? | 2026-08-30 | never |  |
| j5na3lPhw7g | How Many Fish to BEAT Stockfish? | 2026-02-25 | never |  |
| v2QhfoGAp_I | Can I BEAT Mini Chess? (Rare Variant) | 2025-02-09 | never |  |
| k_OvayYKZYI | I Upgraded Rooks to BEAT Stockfish | 2026-05-25 | never |  |
| Ex0PeXfb39I | How Many Dragons to BEAT Stockfish? | 2025-07-13 | never |  |
| g1i9Bp0WbJs | Stockfish, But If It Can Sacrifice a Rook, It Must | 2026-07-30 | never |  |
| XfDeP9FjZ7w | Can I BEAT Ancient Chess? (Chaturanga) | 2025-02-10 | never |  |
| xlErokL2-4c | Can I BEAT Beyond the Board? | 2025-06-24 | never |  |
| 8CtX9G07bMU | Can I MASTER Spell Chess? | 2025-03-21 | never |  |
| Nz2A-g73_iM | Can I MASTER FPS Chess? | 2025-06-14 | never |  |
| id4UXy5PmV8 | Can I Beat the HARDEST Drawback? | 2025-09-11 | never |  |
| cvMXLpdwWsc | Can I MASTER Drawback Chess? | 2025-03-20 | never |  |
| O44sHRw-89k | Can I BEAT Petrified Chess? | 2025-02-25 | never |  |
| 6YEM7m8owJ4 | Can I BEAT Martin with a Spinner Wheel? | 2026-06-03 | never |  |
| 1FKa1LnTDeQ | Can I BEAT King of the Bridge? (Overkill Ending) | 2025-06-30 | never |  |
| o8Hm32z3gQU | Can I SILENCE Drawback Chess? | 2025-10-28 | never |  |
| ucGhD2hC_6s | Chess But You Can't Go Offside | 2026-07-04 | never |  |
| mm11vzcLPhk | I Played a BANNED Chess Opening | 2025-09-08 | never |  |
| zJZKdeIq1Dw | Giving Martin 1 Extra Pawn Until I LOSE | 2025-01-20 | never |  |
| eHMLdUzYvzo | Drawback Chess, But My Paranoia is All-Consuming | 2026-09-27 | never |  |
| 2xysVDt8Qzs | Can I BEAT 1D Chess? | 2026-05-17 | never |  |
| I9n4kXe3A-I | Can I Survive MORE Drawback Chess? | 2025-03-25 | never |  |
| fRoyaduwh5I | How Many Dragons to BEAT a Chess YouTuber? (feat. Chess Vibes) | 2025-10-29 | never |  |
| qDkxrnZfeXw | Can I BEAT Anarchy Chess? | 2026-04-25 | never |  |
| gOtyz9YEBC4 | Can I FIRMLY GRASP Drawback Chess? | 2026-03-19 | never |  |
| -cQ58zhZrSo | How Many Queens to BEAT Stockfish 17? | 2024-12-15 | never |  |
| Fs4G5lQTuuE | Drawback Chess, But I KNOW My Drawbacks | 2026-11-03 | never |  |
| 3Sr5lJbHKKU | Chess vs Checkers | 2026-04-20 | never |  |
| vwJw6aaggn8 | They Replaced Martin... | 2026-07-10 | never |  |
| E_qu3om4oY0 | Giving Martin 1 Extra Queen Every Game Until I LOSE | 2024-12-07 | never |  |
| HQYOJZgscus | Can I DOMINATE Drawback Chess? | 2025-06-20 | never |  |
| 4KetMbEVvhI | Can I BEAT King of the Bridge? (Showdown Ending) | 2025-06-23 | never |  |
| Swv1fEVI_CM | Is Tinyhouse Chess Solvable? | 2026-08-21 | never |  |
| uUXev8TPVak | 3 check is NOT a joke jim. millions of kings suffer EVERY year. | 2025-09-26 | never |  |
| wPaOpQw4FoY | Chess, But My Pawns Can Reproduce | 2026-10-11 | never |  |
| w15Ev7q2HmI | Chess, but there are landmines... | 2026-04-24 | never |  |
| 8rqN9o9lZOM | Chess vs Shogi | 2026-04-21 | never |  |
| 0i5a9jD1e5Y | Can I BEAT  Drawback Chess? | 2026-08-09 | never |  |
| 923YDOJyITE | Can I Beat EVEN MORE Drawback Chess? | 2025-04-25 | never |  |
| aSc3Cs0eo7g | Chess, But Pieces Fall Through Breaking Squares | 2026-10-15 | never |  |
| nick8PeAXLA | Spinner Wheel Chess  The REMATCH | 2024-11-20 | never |  |
| hymgaszLxnw | Evil Martin Just Got WORSE | 2025-01-29 | never |  |
| PQAWp964-b4 | Can I SURVIVE MORE Drawback Chess? | 2025-05-25 | never |  |
| rcFGwuREQFY | Can I BEAT DougDoug's Chess Variant? (Choice Chess) | 2026-05-08 | never |  |
| dKZfe4uB_RM | How Many Martins to BEAT Stockfish? | 2026-03-02 | never |  |
| TsA-ro0GZ0I | Can I BEAT 10,000 Player Chess? | 2025-04-14 | never |  |
| IjUqZLgF_xM | Can I BEAT 4 Player Chess? (again) | 2026-06-28 | never |  |
| dsIfLYPsTTg | How Many Pawns to BEAT Magnus? | 2025-01-15 | never |  |
| 1aRADMMeFbo | How Many Knights to BEAT Magnus? | 2025-01-14 | never |  |
| MHt-q7r8hBc | Drawback Chess, But YOU Don't Know MY Drawback | 2026-09-17 | never |  |
| 2Sud5_YAp84 | Can I Beat a GOOSE at Chess? | 2025-02-06 | never |  |
| G3Helsp7ytI | How Many Amazons to BEAT Magnus? | 2026-06-20 | never |  |
| p6W3yDU-v88 | Can I CONQUER Chess... with Gravity? | 2025-06-02 | never |  |
| riHSnaWRQlY | Chess, But My Pieces Can Time Travel | 2026-10-14 | never |  |
| 8XmhGMnypjc | Can I BEAT 4 Player Team Chess? | 2025-02-27 | never |  |
| UECeBEOHoy0 | Can I BEAT MORE Drawback Chess? | 2025-05-08 | never |  |
| ZoSm2Wxlhvo | How Many Elephants to BEAT Stockfish? | 2025-07-15 | never |  |
| ZP5cnusxKgA | Can I MASTER Racing Kings Chess? | 2025-03-17 | never |  |
| ioA1tvVO1qA | I Upgraded Bishops to BEAT Stockfish | 2026-04-04 | never |  |
| R2e56aLNWR4 | 1 Knight vs 100 Pawns | 2026-06-18 | never |  |
| bu31Ps0hhao | How Many Knights to BEAT Martin? | 2025-01-07 | never |  |
| 9bvch-UHQhg | Can I BEAT Horde Chess? | 2025-02-18 | never |  |
| B5LGzOEZSyo | Can I CRUSH Dice Chess? (I can't stop) | 2025-08-26 | never |  |
| Re3c-3qomgQ | Chess, But I Can Use Minecraft Blocks | 2026-09-05 | never |  |
| ePpFGTNs5sE | Can I BEAT Circular Chess? | 2025-05-20 | 2026-11-27 | FIXED: was an unrolled 8x8 with mirror-rank wrap and no extra knights. Now the video board drawn round (js/modes/circular.js): 20 files a-t x 8 rings, 152 squares (i/j/s/t missing ranks 1-2), a1 dark, Deckmate colours/labels/seams; extra knights W j8 s8 / B i8 t8; pawns move inward and promote on rank 8 to R/B/N; castling; ring moves slide along the arc; cburnett pieces; Circular Chess Bot Level 1 avatar. Sources: transcript, stills maxres2/3, dev rules video 2lIS76dOB2Q. Inferred: files stop at the hole, en passant |
| 0M7t8YiSyiM | How Many Pawns to BEAT Martin? | 2024-11-26 | never |  |
| pbtCSkxUg9Y | Can I BEAT Martin with NO Pieces? | 2024-12-31 | never |  |
| cigOpktP92s | Can I MASTER Gothic Chess? | 2025-03-18 | never |  |
| Y1WHtLBLloY | I got EXPOSED in Drawback Chess? | 2025-05-31 | never |  |
| d-4NWgCwzco | 3 Bombs vs. Stockfish | 2026-05-07 | never |  |
| 3PfBlaosAmY | Can I MASTER Sideways Pawns Chess? | 2025-04-09 | never |  |
| OFtVdbxJI2Y | Can I BEAT a Fly at Chess? | 2026-09-13 | never |  |
| DKicZI66j6k | You're Not Ready for Martinfish | 2024-12-17 | never |  |
| AtBtzQUjAIE | Can I IGNORE Drawback Chess? | 2025-10-19 | never |  |
| xim3ocTGn4E | Can I BEAT 3 Check Chess? | 2025-02-23 | never |  |
| MvVT7xDW4ow | Can I BEAT ChatGPT in Chess? | 2026-02-01 | never |  |
| sPNWgAzFzxM | I Turned LaPeace into a Chess.com Bot | 2026-09-01 | never |  |
| bhFqAdqNkrk | Can I MASTER MORE Drawback Chess? | 2025-05-12 | never |  |
| 5K72RRDBN5U | Can I BEAT Crazyhouse Chess? | 2025-03-01 | never |  |
| YP-PIQhyGwE | Can I MASTER 4 Player Chess? | 2025-03-26 | never |  |
| vQ3hLgU6jLA | Chess, But I Can Place Mines On the Board | 2026-10-25 | never |  |
| E2x-QTgBD5k | Can I MASTER Duck Chess? | 2025-03-14 | never |  |
| Ag3KKsIrax4 | Can I BEAT Spell Chess? | 2025-02-20 | never |  |
| PPvPTwZg0JQ | Martin, But He Gains 100 ELO Every Move | 2026-07-21 | never |  |
| iUUoeJL1FvY | Can I BEAT Infinite Chess? (vs Pjschess) | 2025-07-01 | never |  |
| 6qVgF1OO_cw | Can I En Passant Checkmate? | 2026-05-15 | never |  |
| OcWzHqqeLNg | Can I Beat EVEN MORE Dice Chess? | 2025-05-15 | never |  |
| q9-mIuPLroo | Chess, But Each Piece Gets Only 5 Moves | 2026-06-05 | never |  |
| vEk6QGmqLdA | How Many Rooks to BEAT Stockfish? | 2024-12-28 | never |  |
| Iy-Vr5-3VpY | Giving Martin 1 Extra Queen Until I LOSE | 2025-01-16 | never |  |
| oqbNs-QtgaU | Can I DISMANTLE Drawback Chess? | 2025-11-18 | never |  |
| tsqxjK8GP10 | Can I SURVIVE Chaturaji Chess? | 2026-01-27 | never |  |
| yXE14E0QKNI | Can I BEAT Gothic Chess? | 2025-02-17 | never |  |
| cWvs-sIvktw | Can I BEAT Checkers Chess? | 2025-03-08 | never |  |
| XhtzHTEsh9Q | Can I BEAT Martin with 0% Damage? | 2026-07-17 | never |  |
| fUQXSj5jVUk | Chess Player Tries Xianqi (Chinese Chess) | 2026-08-03 | never |  |
| goDcorwxJnA | How Many Minions to STEAL the Moon? | 2026-04-10 | never |  |
| QZuydaTUCGE | Drawback Chess, But I Don't Know My Own Drawback | 2026-09-12 | never |  |
| GawuFHUIj6o | Can I BEAT Phantom Rooks? | 2025-11-06 | never |  |
| COBnLrfJVpE | How Many Queens to BEAT Stockfish 10? (NOT Komodo) | 2024-12-13 | never |  |
| cFV76CnbFQk | size doesn't matter, tinyhouse chess is actually fun | 2025-09-24 | never |  |
| bLwXpCK_h4k | Can I BEAT Racing Kings Chess? | 2025-02-15 | never |  |
| mQFYJQtKR0U | Can I ENDURE Drawback Chess? | 2025-06-06 | never |  |
| 3pcGt9f6yLs | How Many Knights and Bishops to BEAT Martin? | 2025-01-09 | never |  |
| vg3CybHYuIc | Can I BEAT Martin with No Captures? | 2026-04-30 | never |  |
| cxUz0IjYQMQ | Can I SURVIVE Setup Chess? | 2026-02-08 | never |  |
| b0peFhZs4yU | Can I MASTER Atomic Chess? | 2025-03-15 | never |  |
| JW9VnzQocLk | 1 Nuke vs. 1 Dragon | 2026-09-02 | never |  |
| VV9Wb6egokU | Can I MASTER Capture Anything Chess? | 2025-03-30 | never |  |
| SaLxG36hldw | Can I MASTER Crazyhouse Chess? | 2025-04-03 | never |  |
| CEkC0TINhm8 | Can I MASTER Dice Chess? | 2025-04-15 | never |  |
| evpcydnu8To | Can I DEVOUR Drawback Chess? | 2026-01-31 | never |  |
| QArt8jaaUsA | Can I BEAT HARD Drawback Chess? | 2025-08-13 | never |  |
| ZlQHLtMma54 | Can I SURVIVE MORE Drawback Chess? | 2025-07-11 | never |  |
| XuvZCCFk42k | How Many Pawns to BEAT Martin? | 2024-12-27 | never |  |
| oejsLcLHwoA | Can I BEAT 4 Player Giveaway Chess? | 2025-04-19 | never |  |
| 8bnedvYyipA | Can I BEAT Clobber? | 2025-11-19 | never |  |
| fRZmYTwLE54 | Chess, But My Pieces Have Magnets | 2026-10-07 | never |  |
| y4jUrlwAPlA | Can I MASTER King of the Hill Chess? | 2025-03-23 | never |  |
| WNAxheS0e7E | Can I MASTER Chess960? | 2025-03-28 | never |  |
| DoImibR93tA | I Played With Myself (in chess) | 2025-09-09 | never |  |
| D1hAji3BgJw | Can I BEAT the Unicorn Attack? | 2026-09-22 | never |  |
| VWbwjNCAJtE | Giving Magnus 1 Extra Queen Until I LOSE | 2025-01-21 | never |  |
| exMFzra96vo | Can I WIN MORE Dice Chess? | 2025-05-02 | never |  |
| JPDYufARCQU | Chess, But One of My Pawns is Secretly a Queen | 2026-09-15 | never |  |
| V3oH98OLYfU | Can I SLAY Drawback Chess? | 2025-09-01 | never |  |
| W_RqmvTVTNs | Can I OUTSMART Drawback Chess? | 2025-12-07 | never |  |
| MQAC6oSeQzk | Can I SURVIVE Duck Chess? | 2025-07-21 | never |  |
| q8dteqd_2YY | 1. h4 vs. 2000 ELO Players on Chess.com | 2026-09-18 | never |  |
| 9M2Mj2WFFys | Can I BEAT Kung Fu Chess? | 2025-04-17 | never |  |
| Rtee8TRU0vg | Can I DEFEAT Dice Chess? | 2025-06-17 | never |  |
| tpXg3mxSfY0 | Can I BEAT Stockfish by Castling? | 2026-04-23 | never |  |
| ZOcZ-pkPuYQ | Drawback Chess, But I Don't Know My Drawback | 2026-08-20 | never |  |
| 8v-HhpkySYA | How Many Queens to BEAT Magnus? | 2024-11-19 | never |  |
| aK1cIhZDzkI | Can I BEAT Sideways Pawns Chess? | 2025-03-06 | never |  |
| Vr3WOIRAXoI | Can I BEAT Stockfish in a Maze? | 2026-05-29 | never |  |
| rBh7IIhTbw4 | Can I MASTER Giveaway Chess? | 2025-04-10 | never |  |
| 1_FSHqyc904 | Can I BEAT the NEW Chess Ultimate Pieces? | 2026-03-17 | never |  |
| R8gZYKtr-C4 | Can I MASTER Dragon Bishop Chess? | 2025-03-10 | never |  |
| NKNYOJWVln8 | Can I DEMOLISH Drawback Chess? | 2025-06-13 | never |  |
| U_irVoLjtNI | Can I BEAT Stockfish with a Secret Queen? | 2026-03-03 | never |  |
| c-_Th-jjfyM | Can I BEAT War for Throne? | 2025-11-01 | never |  |
| t61xLLQbotM | Giving Magnus 1 Extra Rook Until I LOSE | 2025-01-22 | never |  |
| EggsUiFTAwI | I Gave Zach 1 Queen Each Game Until I LOSE | 2026-07-12 | never |  |
| Bzbzs0K5IBs | Can I SURVIVE Duck Chess? | 2026-02-19 | never |  |
| nK5WQNSbFfE | How Many Bots Can I BEAT with 1 Rook? | 2026-09-09 | never |  |
| RnMKtGgKknQ | Can I MASTER Torpedo Chess? | 2025-04-04 | never |  |
| 136U_QTxBSw | Can I CRUSH Drawback Chess? | 2025-06-26 | never |  |
| SJrOiyN2-HA | Can I PODIUM in Cross Derby? (and become a knightmare) | 2025-10-06 | never |  |
| qUROR6pcKKw | Giving Martin 1 Extra Rook Until I LOSE | 2025-01-18 | never |  |
| qTXES0F1MVQ | Can I MASTER 3 Check Chess? | 2025-03-24 | never |  |
| 75lmLixPkCQ | Can I OUTPLAY Drawback Chess? | 2025-07-02 | never |  |
| qJLOLAKx6Fo | Stockfish, But It Randomly Picks 1 of 3 Top Moves | 2026-07-15 | never |  |
| haNXJMir3Zk | Can I GAMBLE Dice Chess? | 2025-06-04 | never |  |
| RqXorBCKAdA | How Many Knibis to BEAT Stockfish? | 2025-07-16 | never |  |
| HkeZayq10p8 | Can I CONQUER Dice Chess? | 2025-04-21 | never |  |
| fqfCh3CsTJk | Can I MASTER Infinite Chess? | 2025-06-27 | never |  |
| qSwTtgUWqUw | Can I BEAT TINY 5D Chess? | 2025-04-28 | never |  |
| 2r5tef-Qdyg | Can I SMASH Drawback Chess? | 2025-10-04 | never |  |
| Y3Jneu7zoq0 | I Gave Stockfish 1 Knibis Until I LOSE | 2025-07-26 | never |  |
| 753ZN9F-mzU | Can I BEAT Chess960? (Freestyle Chess) | 2025-02-24 | never |  |
| vqxA5bBUoVA | Can I SURVIVE Setup Chess? | 2025-07-30 | never |  |
| PSSEOUxNTrE | You Can't Stop Martinfish 3.0... | 2024-12-22 | never |  |
| mvPXhAMcT7I | 1 Nuke vs 10 Knights | 2026-06-10 | never |  |
| NWxiv9k1yrQ | Can I MASTER Petrified Chess? | 2025-03-29 | never |  |
| nWEiDXSnEwc | 1 Amazon vs 50 Pawns | 2026-03-16 | never |  |
| p49nLVPVmws | Chess, But I Lose Half My Time Every Move | 2026-06-21 | never |  |
| Erv3pR1bWnE | investigating opponents to climb the minihouse leaderboard is actually | 2025-09-25 | never |  |
| Hz1J81D8rP4 | Can I BEAT Martin with Castling Checkmate? | 2024-12-14 | never |  |
| 92d9wLU4g8U | Can I SURVIVE 3 Check Chess? | 2025-08-01 | never |  |
| LpfXLa5v9Zk | Can I BEAT Blindfold Chess? | 2025-03-03 | never |  |
| HtNZ9DTxHUs | Can I BEAT The Dragon Bishop? (Rare Variant) | 2025-02-08 | never |  |
| lDlOC8KH0Zc | I Gave Stockfish 1 Snake Until I LOSE | 2025-07-27 | never |  |
| iZQGpWbIwWI | Can I DESTROY Cross Derby? | 2025-09-10 | never |  |
| 7XDtMA4WPSU | How Many Bishops to BEAT GothamChess? | 2024-11-24 | never |  |
| DGlqJG6kzn8 | Can I BEAT Seirawan Chess? | 2025-02-11 | never |  |
| Y0LOmrRicgw | Martinfish Just Got WORSE | 2025-01-31 | never |  |
| hVOA_oScEBQ | Can I SURVIVE Horde Chess? | 2025-07-28 | never |  |
| XrS4pFAd56c | Can I SURVIVE Crazyhouse Chess? | 2026-02-02 | never |  |
| YmAkTgcRUsY | Can I En Passant Checkmate Martin? | 2024-12-11 | never |  |
| q_153NJxO1M | Can I SURVIVE Spell Chess? | 2025-07-29 | never |  |
| KJYUsRlj_34 | Can I DESTROY Dice Chess? | 2025-05-28 | never |  |
| qfHZlae8XVU | Can I BEAT Cloister? | 2025-11-02 | never |  |
| dz81n87sILE | Can I MASTER Earth Day Bots? | 2025-04-02 | never |  |
| LjehdkzmCho | I Tried to Qualify for the 2025 Seirawan Chess Championship | 2025-10-05 | never |  |
| B2kYQGiuZZk | 2 Moves vs 3200 Engine | 2026-05-16 | never |  |
| 2cYI0ddgmrA | Can I POUND Drawback Chess? | 2025-10-13 | never |  |
| ul-ZFraZdkc | Can I UNSEE Drawback Chess? | 2025-12-01 | never |  |
| SmCty_pVF7A | Can I MASTER the Rosen Score? | 2025-06-21 | never |  |
| 9S2QuAHo24c | Can I Get the RAREST Checkmate? | 2026-05-18 | never |  |
| FxQ-A3nbBzU | I Gave 1 Elephant to Stockfish Until I LOSE | 2025-07-25 | never |  |
| 3_eutZExN2c | Can I BEAT Giveaway Chess? | 2025-08-27 | never |  |
| LfzNhUjl3qE | You're Not Ready for Evil Martin (feat. wintrcat) | 2025-01-23 | never |  |
| zDFsnRE_Gig | Can I MASTER Who Takes the Crown? | 2025-06-10 | never |  |
| cYVauucyLyQ | Can I BEAT Chess Roulette? | 2026-05-14 | never |  |
| Obcl5GCtNHc | Can I BEAT 1 Million Chessboards? | 2025-05-04 | never |  |
| ypac0SBFqb8 | Can I SURVIVE Drawback Chess? | 2025-08-02 | never |  |
| mgXpcH_bWcY | Can I BEAT Blindfold Hikaru? | 2025-04-05 | never |  |
| mf238p7c3bc | Can I BEAT Infinite Chess? (vs @TwoNiche ) | 2025-07-06 | never |  |
| YjXV6gL8SsA | Can I CRUSH Mini Chess? | 2025-10-25 | never |  |
| RcpgDq_LNlk | How Many Knooks to BEAT Stockfish? | 2026-06-24 | never |  |
| ioUPg_z2KpA | GTE... but it's DUCK Chess? | 2025-06-03 | never |  |
| Xlke-qcgZlo | Can I BEAT Dangerous Intersection? | 2025-05-30 | never |  |
| PPe7vscru0o | Can I SURVIVE King of the Hill? | 2025-07-31 | never |  |
| RVEM3CatpHM | Giving Martin 1 Extra Knight Until I LOSE | 2025-01-19 | never |  |
| smg98qv_xa0 | Can I SURVIVE Horde Chess? | 2026-02-12 | never |  |
| mZUViBNWt6E | Can I MASTER Chaturaji Chess? | 2025-04-06 | never |  |
| Jg-oNqDOXtg | Can I DESTROY MORE Dice Chess? | 2025-06-25 | never |  |
| 3Ie8fj1-9TY | Removing 1 Piece Until I BEAT Komodo | 2024-12-06 | never |  |
| ppwoznHliD8 | Can I SURVIVE Petrified Chess? | 2025-08-05 | never |  |
| GH9tTFMWEUg | 2 eggs are better than 1 (probably) | 2025-09-22 | never |  |
| EifHtpJlv7g | Can I SURVIVE Fog of War? | 2025-07-20 | never |  |
| Oj5rYPqpldg | Can I SURVIVE Mini Chess? (Rare Variant) | 2025-07-07 | never |  |
| Fbk0Xbcz728 | Can I WIN 3 Check Chess? (Tournament) | 2025-05-21 | never |  |
| Zdkiyvn1iLA | Can I BEAT 3 Check on Lichess? | 2025-10-14 | never |  |
| 1Q4rfOd0al8 | Can I BEAT the Rosen Score? | 2025-06-09 | never |  |
| CHde4g8Jpuk | Can I BEAT the December Bots? (2025) | 2025-12-04 | never |  |
| Cr3j7jf5xXk | Can I BAMBOOZLE Dice Chess? | 2025-07-10 | never |  |
| pHItplJMih0 | Can I SURVIVE the Egg Opening? | 2025-08-10 | never |  |
| U0WKImOhG0s | Can I WIN 3+ Chess Tournament? | 2025-05-24 | never |  |
| hxwi9DwDUKU | Can I SURVIVE Chaturanga? | 2025-07-09 | never |  |
| X5kLXAJeAQI | Can I BEAT No Castling? | 2025-12-02 | never |  |
| 134MBhzRN2c | Can I BEAT Bughouse? (feat. Will Taylor Chess) | 2025-07-14 | never |  |
| ZZMXaJ0vbgQ | How Many Dragons to BEAT a Chess YouTuber? (feat. sadisticTushi) | 2025-10-17 | never |  |
| DStCmEElxW0 | Can I BEAT Leela Piece Odds? | 2026-02-04 | never |  |
| tH7eOK3Lr1A | Can I BEAT the BeachCafe Opening? | 2025-10-11 | never |  |
| PhcIDwTqQKA | Can I SURVIVE Atomic Chess? | 2026-01-26 | never |  |
| X-aULHXsAaI | Can I SURVIVE Racing Kings? | 2025-07-22 | never |  |
| uQ0kzL0-taQ | Can I SURVIVE Atomic Chess? | 2025-07-19 | never |  |
| 4EIPARnGSSU | Can I SURVIVE Fog of War? | 2026-01-25 | never |  |
| 7lEglazTlo8 | Can I BEAT Soko Chess? | 2026-02-03 | never |  |
| 9npKP-fqq9U | Can I SURVIVE Giveaway Chess? | 2026-01-30 | never |  |
| lfxkP2cWADg | 1 Move vs 5 Moves | 2026-04-22 | never |  |
| V_3rvGDzv_U | How Many Queens to BEAT Ding Liren? | 2024-11-28 | never |  |
| Pp4r8PFPW2w | Can Magnus Play BULLET? | 2025-01-01 | never |  |
| eKAOw0yaqyA | Can I SURVIVE Dice Chess? | 2025-06-11 | never |  |
| Y02OtzEgkRk | Giving Martin 1 Extra Bishop Until I LOSE | 2025-01-17 | never |  |
| TyOcZ--ICSc | Can I SURVIVE Paradigm Chess? | 2025-07-05 | never |  |
| D2B85mhGtT0 | How Many Knights to BEAT Hikaru? | 2024-11-22 | never |  |
| ymIg80xvKVE | Can I SURVIVE Bughouse? | 2026-02-15 | never |  |
| OWbQgMUwgBQ | Can I SURVIVE Torpedo Chess? | 2025-08-16 | never |  |
| wqaQeZHJKhk | Can I CRUSH Cross Derby? | 2025-10-27 | never |  |
| fnDkGF-EF44 | Can I BEAT Martin with 3 PAWNS? | 2024-12-09 | never |  |
| sEXa38X1bhY | 5 Dragons vs 1 Chess YouTuber | 2026-04-08 | never |  |
| 8uamUF9_3is | Can I SURVIVE Chess960? | 2025-08-04 | never |  |
| CuwO5ygTGCM | Can I DECIMATE Dice Chess? | 2025-10-26 | never |  |
| dwiAKx06Q9E | Can I SURVIVE MORE Dice Chess? | 2025-08-09 | never |  |
| G4zH8iKfIi0 | Can I BEAT RuneScape Chess Bots? | 2025-11-07 | never |  |
| rQQKF0ZZQfg | Spinner Wheel Chess  Can I Beat Martin? | 2024-11-20 | never |  |
| AtmctmxLq58 | Beat Every Intermediate Bot With BONGCLOUD? | 2024-12-16 | never |  |
| KCQ75vB5Jzw | 1 Move vs 2 Martins | 2026-05-28 | never |  |
| fXNw2uIWqgY | Can I MASTER Blindfold Chess? | 2025-04-11 | never |  |
| 4tDIBl14AX8 | Can I BEAT Martin in Chess960? | 2026-05-27 | never |  |
| h7UFq4r59tM | Can I SURVIVE 4 Player Chess? | 2025-08-03 | never |  |
| iqfHW2_sMmc | Can I BEAT Who Takes the Crown? (Influencer Levels) | 2025-06-15 | never |  |
| oGP4TUDjSVk | Can I SURVIVE Chaturaji Chess? | 2025-08-08 | never |  |
| hk85bBLSi7Q | Can I SURVIVE Seirawan Chess? | 2025-07-12 | never |  |
| MwXcULBxA_s | Can I BEAT Martinfish? | 2025-02-07 | never |  |
| hMC2ZvGkDEQ | How Many Dragons to BEAT a Chess YouTuber? (feat. ViperKing) | 2025-10-12 | never |  |
| ew6NU1Z_G4k | Martinfish is BACK (feat. wintrcat) | 2025-01-27 | never |  |
| 2L2yE15BdMg | Martinfish 2.0 Adopted Me | 2024-12-20 | never |  |
| 8HlUpu8x8ik | Removing 1 Piece Until I BEAT Magnus | 2024-12-04 | never |  |
| prd7LxnJtL4 | Can I GOBBLE Dice Chess? | 2025-11-27 | never |  |
| wMdAOirSvQQ | Can I BEAT Every Christmas Bot? | 2024-12-29 | never |  |
| hTTtJIdPVrc | Can I SURVIVE Spell Chess? | 2026-01-24 | never |  |
| Pz5ZWCrUQyY | Can 50 Puzzles Cure My Blunders? | 2024-12-26 | never |  |
| VBsA2Z6ijkg | Beat Every Beginner Bot but NO QUEEN | 2024-12-05 | never |  |
| 0VbTOk8X1TY | Can I BEAT Chess Roulette? (feat. Stockfish) | 2026-05-19 | never |  |
| _qxqjb3DseA | Can I BEAT the Bad Egg? | 2025-08-25 | never |  |
| amZRnocbNr8 | Can I BEAT the Judit Polgar Bots? | 2026-02-14 | never |  |
| DZYjyPOvGho | Can I BEAT 4 Player Giveaway Chess? | 2025-11-17 | never |  |
| 30CbSsx8ixM | Martin Explodes My Pieces | 2026-07-04 | never |  |
| eJsNNi7rBro | How Many Dragons to BEAT a Chess YouTuber? (feat. jacksark) | 2025-10-20 | never |  |
| WciUSfeqGgs | Manuel Bot Is Terrifying | 2024-12-21 | never |  |
| k0EOBEhh85w | I Added 1 Dragon Each Game Until I LOSE (feat. jacksark) | 2026-04-09 | never |  |
| h4FZjGSccFg | Can I Beat GothamChess? TIEBREAKER | 2025-01-02 | never |  |
| XbCdL3oL_18 | Can I CRUSH Dragon Bishop Chess? (Paradigm30) | 2025-10-23 | never |  |
| WGuczpW2zds | Can I SURVIVE 4 Player Chess? | 2026-01-23 | never |  |
| SC1loYlAJRE | Can I BEAT GothamChess? | 2024-12-23 | never |  |
| QXSrAkEF744 | Can I Beat The SINTA Bot? | 2024-12-03 | never |  |
| DB81BuB6CdM | How Fast Can I BEAT Beginner Bots? | 2024-12-02 | never |  |
| vvCAEWKttT4 | I Played with Myself COMPETITIVELY (in chess) | 2025-10-01 | never |  |
| 98Fzc7uQ7Ns | Can My Viewers BEAT Me with Odds? [VOD 1] | 2025-01-13 | never |  |
| uKy9Lb98G3E | How Many Bishops to BEAT Magnus? | 2024-12-18 | never |  |
| -fax07t_o5s | Chess, But You Can't Look at SCP-096 | 2026-10-21 | 2026-11-26 | seeded from earlier audit |
| vIvVdaTQi3s | Stockfish, But It Loses 300 ELO When I Give Check | 2026-07-23 | 2026-11-26 | seeded from earlier audit |
| IbRrzKtieqs | Can I BEAT Battle Chess? | 2025-07-03 | 2026-11-26 | seeded from earlier audit |
| WEYUcaJTBso | Can I BEAT King of the Bridge? | 2025-04-26 | 2026-11-26 | seeded from earlier audit |
| iAwhIiexojg | 1 Magnus vs ∞ Pawns | 2026-10-05 | 2026-11-26 | seeded from earlier audit |
| RDl-EmbTRWc | Can I BEAT Chessformer? | 2025-05-23 | 2026-11-27 | FIXED (cm_h5): transcript re-read; promotion was off but Level 12 is a promotion puzzle (7:04-7:26) and all pawns double-step (3:41-3:44): both on, pawn climbs the c9-c11 ledges and queens (tools/qa_cf12.py). Left: levels 1-11, 13-20 (no stills; 19-20 have keys) |
| PDCuJf3SdRY | Chess, But the Locust Is In Your Computer | 2026-11-04 | 2026-11-26 | seeded from earlier audit |
| AvZiSnngZjA | Can I BEAT Shotgun King? | 2025-05-09 | 2026-11-26 | seeded from earlier audit |
| nx6jkHl2k_Y | Martin, But He Gains 200 ELO If I DON'T Make the Best Move | 2026-07-29 | 2026-11-26 | seeded from earlier audit |
| Uccowk6xbFc | Stockfish, But It Loses 50 ELO Every Move | 2026-07-20 | 2026-11-26 | seeded from earlier audit |
| OvQYI_S5IZg | Chess, But My Knights Are Trojan Horses... | 2026-09-04 | 2026-11-26 | seeded from earlier audit |
| 0LO0D0rOif0 | Can I BEAT King of the Bridge? (Good Ending) | 2025-05-07 | 2026-11-26 | seeded from earlier audit |
| ulE3YPZI9Sc | Can I BEAT King of the Bridge? (Ascension Ending) | 2025-05-17 | 2026-11-26 | seeded from earlier audit |
| mUmTeprNjzU | Stockfish, But It Plays for 0.00 Evaluation | 2026-07-14 | 2026-11-26 | seeded from earlier audit |
| xAFkE7-Jp88 | Can I BEAT Giveaway Chess? (Antichess) | 2025-03-09 | 2026-11-26 | seeded from earlier audit |
| jmdkuvE2ApQ | Can I Find Myself in Infinite Craft? | 2025-09-07 | 2026-11-26 | seeded from earlier audit |
| UZ79sKLa6z4 | 1 Chess Speedrunner vs 3 Hunters | 2026-11-18 | 2026-11-26 | seeded from earlier audit |
| xvibqyL-CqQ | Chess, But the Boiled One Paralyzes You | 2026-11-05 | 2026-11-26 | seeded from earlier audit |
| AoREbapF7y0 | Chess, But My Bishops Are Snipers | 2026-09-16 | 2026-11-26 | seeded from earlier audit |
| ROkJSsMOfu0 | Stockfish, But 5% Chance of Blundering Every Move | 2026-07-19 | 2026-11-26 | seeded from earlier audit |
| Ji7frCIfmAQ | Chess, But with 10 SCPs: CONTAINMENT BREACH | 2026-11-02 | 2026-11-26 | seeded from earlier audit |
| eCC-U9w9RvQ | Stockfish, But It Copies Your Last Move Quality... | 2026-08-05 | 2026-11-26 | seeded from earlier audit |
| byhq5v6BUWg | Chess, But SCP-049 Cures Your Pieces | 2026-10-24 | 2026-11-26 | seeded from earlier audit |
| oAoik9Dj2qQ | Can I MASTER Chessformer? | 2025-05-29 | 2026-11-26 | seeded from earlier audit |
| TQR5zCSzrqw | Stockfish, But It Plays the 2nd Best Move... | 2026-07-13 | 2026-11-26 | seeded from earlier audit |
| Zc8ljpWtYWQ | Can I BEAT Behind the Mirror? | 2025-11-05 | 2026-11-26 | seeded from earlier audit |
| Y7KKKTTkwNk | Can I BEAT King of the Bridge? (Goose Ending) | 2025-05-11 | 2026-11-26 | seeded from earlier audit |
| AaHmMC3HA0E | Can I BEAT Trash Talking Chess Bots? | 2025-01-03 | 2026-11-26 | seeded from earlier audit |
| xjEz7bCQxho | Can I BEAT Myself as a Chess Bot? | 2026-07-31 | 2026-11-26 | seeded from earlier audit |
| d9oDfmcMJvA | Chess, But Archangel Gabriel Knows What You Are | 2026-11-09 | 2026-11-26 | seeded from earlier audit |
| s2WDIfvefEk | Chess, But SCP-939 Hears You Coming... | 2026-10-30 | 2026-11-26 | seeded from earlier audit |
| rx-HCGCNuDo | Chess, But My Pieces Have Gravity | 2026-09-23 | 2026-11-26 | seeded from earlier audit |
| tfPyy36nwc4 | Can I Beat Every Advanced Bot? | 2024-12-19 | 2026-11-26 | seeded from earlier audit |
| lpqVYTH9U-A | Chess, But SCP-426 Makes Every Piece Think They're Toasters | 2026-10-22 | 2026-11-26 | seeded from earlier audit |
| puKYAUl9x9s | Can I BEAT King of the Bridge? (Bullet Ending) | 2025-06-12 | 2026-11-26 | seeded from earlier audit |
| eCzxOgc4fTY | Can I BEAT Duolingo Chess? | 2025-05-13 | 2026-11-26 | seeded from earlier audit |
| boaA9_TjXeU | Can I BEAT Thermopylae? | 2025-10-30 | 2026-11-27 | FIXED (cm_h5): transcript 0:01-31:18 re-read; rules/setup/72-73-999 counters match; added the missing 2:00 clock with 5 s delay (16:35, 16:47, 25:47), flag = loss; tools/qa_thermo.py --flag |
| BbgwPj-u_gs | Can I BEAT 5D Chess? | 2025-04-22 | 2026-11-26 | seeded from earlier audit |
| 4XV3SBMQgXE | Chess, But SCP-035 Mind Controls Your Pieces | 2026-10-27 | 2026-11-26 | seeded from earlier audit |
| UzoZVdmGpyc | Can I BEAT Who Takes the Crown? | 2025-06-05 | 2026-11-26 | seeded from earlier audit |
| LiXg0nHrjxg | Chess, But I Have King Midas' Touch | 2026-09-14 | 2026-11-26 | seeded from earlier audit |
| gHAmif0TenY | Chess, But Waldo Finds YOU | 2026-11-21 | 2026-11-26 | seeded from earlier audit |
| d8pJkdxtXAA | Can I BEAT Hyper Chess? | 2025-08-14 | 2026-11-26 | seeded from earlier audit |
| D8rD3rTwgjc | Stockfish vs ∞ Pawns | 2026-11-06 | 2026-11-26 | seeded from earlier audit |
| Cs6knoD0INQ | Can I BEAT YouTube Chess? | 2025-04-08 | 2026-11-26 | seeded from earlier audit |
| t8VWAr2UicA | Can I BEAT King of the Hill Chess? | 2025-02-22 | 2026-11-26 | seeded from earlier audit |
| M0Nr98Axpo8 | Can I BEAT Chess Ultimate? | 2025-08-21 | 2026-11-26 | seeded from earlier audit |
| D8olpXjblQ0 | Level 1 vs Level 25 Blindfolded Bots | 2026-07-18 | 2026-11-26 | seeded from earlier audit |
| _Kx4ChHuCgI | Chess, But SCP-106 Traps You In His Pocket Dimension | 2026-10-26 | 2026-11-26 | seeded from earlier audit |
| Ugw05nktuDM | Chess, But I Can LAUNCH My Pawns | 2026-09-06 | 2026-11-26 | seeded from earlier audit |
| piiE6JB8pWw | Can I BEAT Tiny Chess? | 2025-04-18 | 2026-11-26 | seeded from earlier audit |
| IU9a1RB1KJw | Chess, But You Can't Capture Pieces... | 2026-06-06 | 2026-11-26 | seeded from earlier audit |
| ndbf05-bvgQ | Chess, But SCP-409 FREEZES Your Pieces | 2026-10-29 | 2026-11-26 | seeded from earlier audit |
| 06OeGk5Iu-s | Chess, But SCP-682 HATES Your Existence | 2026-10-28 | 2026-11-26 | seeded from earlier audit |
| PszkLYudcws | Can I BEAT FPS Chess? | 2025-04-29 | 2026-11-26 | seeded from earlier audit |
| FxpWhTj2Cv4 | Can I BREAK Chess Ultimate? (OP Strategy) | 2025-08-22 | 2026-11-26 | seeded from earlier audit |
| dztzDlPfqSI | Can I CONQUER Passant? | 2025-06-01 | 2026-11-26 | seeded from earlier audit |
| zxRM5dD5b7w | Can I BEAT Chess Knightmare? | 2026-01-29 | 2026-11-26 | seeded from earlier audit |
| 2er3r0JGeNg | Can I BEAT a 2000 ELO with 1 Pawn? | 2026-06-09 | 2026-11-26 | seeded from earlier audit |
| 3eP9gACPu-E | Chess, But It's BIG NEWS | 2026-12-01 | 2026-12-01 | BUILT as Brilliant Move Hunt from the full transcript + 4 stills: normal chess 3+0, Chess.com Green + Neo, game 1 Black / game 2 White vs ASBEL27 2079 with the video's ...c5 ...Qb6 ...Nc6 ...d6 ...e5, live Brilliant grading (MirrorFish review, unchanged), !! disc traced from maxres1 (research/modes/3eP9gACPu-E.json); inferred: game 1 opponent + London order, Stockfish bots, live grading |
| Qkj02_53ZBk | Chinese Chess vs Regular Chess... on Chess.com? | 2026-11-29 | 2026-11-29 | BUILT from Chess.com's Sovereigns rules (Variants Wiki FEN4 + variants.world header) + full transcript + 4 stills: setup, 5 piece types, Wazir drop on ranks 5-8, 7 lives, stalemate loss, rank-7 =BNR promotion, 5+10 delay all sourced (research/modes/Qkj02_53ZBk.json); inferred: bot (built-in search), draw rules, drop-check allowed |
| b2QHgQAQTp0 | Chess, But SCP-4000 Steals Your Identity | 2026-11-28 | 2026-11-28 | BUILT from the creator's own page iwantcheckmate.com/challenges/scp-4000 (rules, rabbit art, timings) + full transcript + 4 stills (no gameplay frames): every rule matches 0:01-12:58; nothing inferred except toasts/status line/sounds |
| agJbUnr6PCQ | Chess, But SCP-956 Is After the Children | 2026-11-27 | 2026-11-27 | BUILT from the full transcript + 4 stills (no gameplay frames): rules match 0:01-9:37; inferred: spawn squares (hidden, never next to a pawn), cascade order, bat/knock staging |
| HuZlhHnES7M | Chess, But SCP-4975 Is Trying to Crack You | 2026-11-26 | 2026-11-26 | seeded from earlier audit |
| 9pHhqAbQS0s | Chess, But Captures are Permanent Between Games... | 2026-08-31 | 2026-11-26 | seeded from earlier audit |
| ehlf0_asIKo | I Tried WEIRD Chess Ultimate Setups... | 2025-08-30 | 2026-11-26 | seeded from earlier audit |
| Y0zYxMYDDWQ | Stockfish, But It Plays nth Best Move Where P(n) = (1/2)^n | 2026-07-27 | 2026-11-26 | seeded from earlier audit |
| w4L_Obw74dE | I Tried INSANE Chess Ultimate Setups | 2025-09-06 | 2026-11-26 | seeded from earlier audit |
| pzxXxIsKRRo | Can I BEAT Shotgun King? [RANK 2] | 2025-05-14 | 2026-11-26 | seeded from earlier audit |
| mwv48BWl2DY | Chess, But SCP-966 Is Disturbed at Night... | 2026-10-31 | 2026-11-26 | seeded from earlier audit |
| xg_djfCrRes | Can I BEAT Labyrinth 82? | 2025-10-31 | 2026-11-27 | FIXED (cm_h5): transcript re-read; 8 checks, 2nd-rank promotion, 1 min + 5 s, names match; added the resigned/timed-out player's king playing on as a bot (4:45, 14:19, 25:42, 32:33), trigger inferred; tools/qa_lab82.py --zombie |
| qqvbb2r2k5I | Can I BEAT Gambonanza? | 2026-05-10 | 2026-11-26 | seeded from earlier audit |
| PGBHL6Nc4X0 | Chess, But SCP-2845 Alters Your Reality | 2026-11-20 | 2026-11-26 | seeded from earlier audit |
| vDzojyJO3sI | Stockfish, But It Takes 31 Pieces Before Checkmating You | 2026-08-19 | 2026-11-26 | seeded from earlier audit |
| dKBSZUzVQ1E | Can I BEAT Chess Ultimate with a Normal Chess Setup? | 2025-09-28 | 2026-11-26 | seeded from earlier audit |
| tNgzqWiYDFk | Stockfish, But If It Can Give Check, It Must | 2026-08-14 | 2026-11-26 | seeded from earlier audit |
| M0rsyuvaTrk | Can I BEAT King of the Bridge? (Impatience Award) | 2025-07-23 | 2026-11-26 | seeded from earlier audit |
| tm24Uq9nlBc | Can I Beat LUXURY Chess? | 2025-04-13 | 2026-11-26 | seeded from earlier audit |
| vPEVQgvjoL4 | Chess, But Mal0 Is Always Stalking You | 2026-11-19 | 2026-11-26 | seeded from earlier audit |
| GuyllCIRcQI | Can I MASTER Chaturanga? | 2025-03-12 | 2026-11-26 | seeded from earlier audit |
| y5MBC8OCYlI | Can I BEAT Cornered Kings? | 2025-11-22 | 2026-11-26 | seeded from earlier audit |
| lmmKhSrRn_c | Can I BEAT Explosive Magic? | 2025-11-04 | 2026-11-26 | seeded from earlier audit |
| sO-lD2On610 | Can I BEAT Pac-Man Chess? | 2025-11-12 | 2026-11-26 | seeded from earlier audit |
| onr_ABfEMGk | I Played Only WEIRD Chess Ultimate Pieces... | 2025-10-10 | 2026-11-26 | seeded from earlier audit |
| vzNwF2BH8jg | 1 Queen vs 1 Impostor | 2026-04-02 | 2026-11-26 | seeded from earlier audit |
| My1sUnkiNfU | Stockfish, But It Wants to Capture Your Queen... | 2026-08-13 | 2026-11-26 | seeded from earlier audit |
| Q6sj5N3oQjI | Stockfish, But It Alternates 250 ELO to 3600 ELO Every Capture | 2026-07-28 | 2026-11-26 | seeded from earlier audit |
| wwVvGHfEfPI | Is the BEST Strategy Nerfed? (Chess Ultimate) | 2025-09-03 | 2026-11-26 | seeded from earlier audit |
| ls3U1YKj9As | Can I CONQUER Roblox Chess? | 2025-04-16 | 2026-11-26 | seeded from earlier audit |
| Mg2Upjjo2yg | Can I BEAT Jupiter 2011 Chess? | 2026-11-25 | 2026-11-26 | seeded from earlier audit |
| BYg7rV53WrM | Chess, But the Darkness is All-Consuming | 2026-11-22 | 2026-11-26 | seeded from earlier audit |
| -TKJGtBKK8U | Can I BEAT Infinite Craft? | 2025-07-04 | 2026-11-26 | seeded from earlier audit |
| 0rlkE-CYRoc | Stockfish, But It Gains 3600 ELO in 5 Seconds | 2026-08-04 | 2026-11-26 | seeded from earlier audit |
| I07GcHQtY2o | Can I BEAT Chess Ultimate? (Ninja Method REFUTED) | 2025-08-23 | 2026-11-26 | seeded from earlier audit |
| gY9DNg9xDUM | Can I MASTER Tiny Chess? | 2025-04-27 | 2026-11-26 | seeded from earlier audit |
| NK4Upb_s8Ok | Can I BEAT Shotgun King? [RANK 3] | 2025-05-18 | 2026-11-27 | PARTLY (cm_h5 transcript re-read, nothing changed yet): 'intends to move' telegraphs, -1 speed per 10 turns, Divine Healing bishops, Tag Team swaps, Piercing Truth 30% are in the video and still missing (timestamps in research/modes/NK4Upb_s8Ok.json) |
| 9j7h5kF4X9s | Can I BEAT Shotgun King? [RANK 4] | 2025-05-26 | 2026-11-26 | seeded from earlier audit |
| JcpCAs1a2gc | Can I BEAT Anarchy Chess? | 2025-05-06 | 2026-11-26 | seeded from earlier audit |
| rMSar6g_2HY | Can I BEAT Passant? | 2025-05-22 | 2026-11-26 | seeded from earlier audit |
| djfYBXvvaYI | Can I BEAT Villagers Chess? | 2025-11-23 | 2026-11-26 | seeded from earlier audit |
| x-ISu_8MDvY | Can I BEAT GM Ben Finegold? | 2025-03-27 | 2026-11-26 | seeded from earlier audit |
| CxtttdnwNWk | I Entered a Chess Ultimate Tournament... | 2025-10-21 | 2026-11-26 | seeded from earlier audit |
| qZyNuiVbGMI | Can I MASTER Passant? | 2025-05-27 | 2026-11-26 | seeded from earlier audit |
| pPQDMtvu5rk | I Played RANKED Chess Ultimate... | 2025-10-16 | 2026-11-26 | seeded from earlier audit |
| QrKIKcYN5m4 | Can I BEAT Stone Gravitation? | 2025-11-20 | 2026-11-26 | seeded from earlier audit |
| xRximnDlQtI | The New Mage is Terrifying (and he wants checkmate) | 2025-11-30 | 2026-11-26 | seeded from earlier audit |
| F0nfkeR-QEg | The END of Ninja + Angel  Chess Ultimate UPDATE | 2025-10-02 | 2026-11-26 | seeded from earlier audit |
| C9v7G3dJl7E | Can I BEAT Once a Pawn a King? | 2025-11-26 | 2026-11-26 | seeded from earlier audit |
| YZjdissxTyA | Can I BEAT Cross Derby? (NEW Variant) | 2025-07-08 | 2026-11-26 | seeded from earlier audit |
| WXcmWG7Eczs | I Challenge a Dev to their OWN Chess Variant (Anarchy Chess) | 2026-05-22 | 2026-11-26 | seeded from earlier audit |
| oJu13RUrGl4 | Stockfish, But It Alternates Playing Light and Dark Squares | 2026-08-06 | 2026-11-26 | seeded from earlier audit |
| WLmt62Ll9Hs | Beating Intermediate Bots with NO QUEEN | 2024-12-12 | 2026-11-26 | seeded from earlier audit |
| 7csbf0L-uio | Chess, But I Can Use Portals | 2026-08-23 | 2026-11-26 | seeded from earlier audit |
| CSjh4NrnxLE | How Many Dragons to BEAT My Chess Bot? | 2026-08-17 | 2026-11-26 | seeded from earlier audit |
| CONozr99agQ | Chess... but it's Battle Royale | 2025-10-15 | 2026-11-26 | seeded from earlier audit |
| Cv28-UoZseg | Can I BEAT Sergeant's Checkers? | 2025-12-05 | 2026-11-26 | seeded from earlier audit |
| OO3XlFQ32i0 | Can I BEAT Passant? [Full Release] | 2025-08-17 | 2026-11-26 | seeded from earlier audit |
| hZf3G9Pr1UU | Can I BEAT 3D Glasses? | 2025-06-16 | 2026-11-26 | seeded from earlier audit |
| nWdjqATRp5k | 1 Amazon vs. 1 Queen | 2026-06-23 | 2026-11-26 | seeded from earlier audit |
| u0hl8g63mUg | Can I BEAT the 12 Pawns Opening? | 2025-11-25 | 2026-11-26 | seeded from earlier audit |
| rf2HSTXTehE | Can I BEAT Ouroboros King? | 2025-09-15 | 2026-11-26 | seeded from earlier audit |
| Kzt9ItpGtYg | Can I BEAT Pawnbarian? | 2025-09-19 | 2026-11-26 | seeded from earlier audit |
| inm7KvllVu0 | I Added Portals to Chess | 2026-08-26 | 2026-11-26 | seeded from earlier audit |
| 4FRsSJoxMkE | RETURN of the iwantcheckmage... | 2025-12-06 | 2026-11-26 | seeded from earlier audit |
| JUlTxosCXuk | Chess, But SCP-2774 Is Inside Your Head | 2026-11-24 | 2026-11-26 | seeded from earlier audit |
| SMOXF1bSsDk | Can I BEAT Beyond the Board? (Abyss Ending) | 2025-06-29 | 2026-11-26 | seeded from earlier audit |
| EqOwqolOZOo | Can I MASTER Roblox Chess? | 2025-04-07 | 2026-11-26 | seeded from earlier audit |
| AWFB4EzGtDc | Can I BEAT Gun King? | 2025-08-28 | 2026-11-26 | seeded from earlier audit |
| dDtGI5U0HQk | Can I COMEBACK Roblox Chess? | 2025-04-20 | 2026-11-26 | seeded from earlier audit |
| B3wErwlKytA | How Many Dragons to BEAT a Chess YouTuber? (feat. two niche) | 2025-11-03 | 2026-11-26 | seeded from earlier audit |
| _RFXN1Ye3sY | Can I MASTER Ouroboros King? | 2025-09-16 | 2026-11-26 | seeded from earlier audit |
| xvlHij1tgk8 | Can I BEAT Table Tactics? | 2025-09-18 | 2026-11-26 | seeded from earlier audit |
| JAz_qMQpI1o | Can I DEFEAT Ouroboros King? | 2025-09-17 | 2026-11-26 | seeded from earlier audit |
| o8XcmMCIhIk | How Many Dragons to BEAT Stockfish? | 2026-06-27 | 2026-11-26 | seeded from earlier audit |
| dkCMhNcZezM | Can I BEAT Passant? [Full Release - Part 2] | 2025-08-18 | 2026-11-26 | seeded from earlier audit |
| vcMhd5Vd1mM | Can I SURVIVE Roblox Chess? | 2025-08-15 | 2026-11-26 | seeded from earlier audit |
| DMtaRFMpCWc | Can I BEAT Wizard Chess? | 2025-10-18 | 2026-11-26 | seeded from earlier audit |
| sGXmiyvZDE4 | Can I BEAT Petrified Pawns? | 2025-09-05 | 2026-11-26 | seeded from earlier audit |
| 1L_sxGgxX9M | Can I BEAT Passant? [Conclusion] | 2025-08-19 | 2026-11-26 | seeded from earlier audit |
| spJibM5qaNQ | Can I BEAT Chess Survivors? | 2025-09-14 | 2026-11-26 | seeded from earlier audit |
| zP9TzlgA-W0 | Can I MASTER Pawnbarian? | 2025-09-20 | 2026-11-26 | seeded from earlier audit |
| icm-scaredfish | (app-only) |  | 2026-11-26 | seeded from earlier audit |
| stockfish | (app-only) |  | 2026-11-26 | seeded from earlier audit |

## Qkj02_53ZBk (Sovereigns), rule by rule (2026-11-29)

Rules page: Chess.com Variants Wiki "Sovereigns" (FEN4 + text, copy in research/ref/Qkj02_53ZBk/chesscom-variants-wiki-sovereigns.txt),
variants.world/posts/2057 (public header). Video times from research/ref/Qkj02_53ZBk/transcript.md. GUESS = not stated anywhere.

| rule | as built | source |
|---|---|---|
| White army | R N B k K B N R + 8 pawns; d1 king not royal, e1 royal | FEN4 row + royal h4; 0:06; still maxres1 |
| Black army | R H Y k K Y H R; Dabbaba-riders b6 g6; Wazirs b5 c5 f5 g5; e8 royal | FEN4 rows + royal h11; 1:21 |
| Bank | Black has 1 Wazir, dropped instead of a move on an empty square of ranks 5-8; captures never go to a bank | FEN4 bank yW; wiki "first 4 ranks"; 0:57, 2:18, 15:35 |
| Wazir ("Bob") | one square orthogonally | 2:24 |
| Alibaba | leaps exactly 2 in any of 8 directions (DA) | 1:30, 5:14, 16:47 |
| Dabbaba-rider | repeated 2-square orthogonal leaps, jumping the odd squares (DD) | 1:43, 5:10, 16:51, 21:06 |
| Xiangqi horse | knight blocked on its first orthogonal step (nN) | 3:09, 14:58, 17:32 |
| Non-royal king | king step, never in check, capturable | 5:57, 6:16, 8:19 |
| Win | checkmate, or 7 checks on the royal king; lives counter on the king | 0:06, 10:54, 10:57; FEN4 lives 7; stills maxres1/2 |
| Stalemate | stalemated side loses | 12:09; variants.world "Stalemate loss"; wiki |
| Promotion | White pawn on rank 7 -> R, B or N | wiki; variants.world "=BNR", "10th" (14x14 coords); not shown in the video |
| Castling | as in chess for the royal king | FEN4 castling flags 1,1,1,1; 1:43 |
| Clock | 5 min + 10 s delay | 4:20-4:36 |
| Opponent | boing1234 1738 (game 1, you White) / 1759 (game 2, you Black) | 0:26, 12:28; stills maxres2/3 |
| Bot strength | built-in search, depth 3 | GUESS (a human in the video) |
| Draws | 100-ply no-capture rule, no repetition rule | GUESS (not stated) |
| Drop giving check | allowed | GUESS (not stated) |
| Promotion picker order | N, R, B | GUESS |


## 3eP9gACPu-E (Brilliant Move Hunt), fact by fact (2026-12-01)

Video times from research/ref/3eP9gACPu-E/transcript.md; stills research/ref/3eP9gACPu-E/. GUESS = not shown or stated.

| fact | as built | source |
|---|---|---|
| Rules | normal chess, standard start | still maxres1; whole video |
| Goal | play a Brilliant (!!) move; it needs a sacrifice | 0:19, 0:42, 1:49, 1:56-2:00, 3:05 |
| Clock | 3 min, no increment | still maxres1 (3:00 / 3:00); 6:32 |
| Board / pieces | Chess.com Green, Neo | stills maxres1, maxres2 |
| Game 1 | you Black vs a London (bishop retracted) | 0:32, 0:40 |
| Game 1 opponent | "Opponent", Stockfish ~2000 | GUESS (not shown; maxres1 placeholder) |
| Game 1 London order | d4 Nf3 e3 Bd3 b3 Bb2 | GUESS (0:40 "bishop retracted", 1:49 "bishop to D3", 2:05 "Bishop C3 ... G7") |
| Game 2 | you White (London) vs ASBEL27 2079, Venezuela flag | still maxres2; 3:22-3:31 |
| Game 2 Black moves | ...c5 ...Qb6 ...Nc6 ...d6 ...e5 (...g6 ...Bg7) | 3:31, 3:42, 3:51, 3:57, 4:09; still maxres2 |
| Grading | chess.com Classification V2 (MirrorFish review, Stockfish 18 depth 16), live after each move | ours (the video reviews after the game, 3:02-3:12) |
| Celebration | !! disc pops over the board centre + burst from the square + Brilliant sting, once per game | disc: still maxres1; burst and timing GUESS |
| Opponents' play | Stockfish at their rating after the book moves | GUESS (humans in the video) |
| Player | iwantcheckmate's purple king avatar | stills maxres1/2 |
