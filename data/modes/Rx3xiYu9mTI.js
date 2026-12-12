/* Can YOU Get a Blorne Move? (video Rx3xiYu9mTI, 1:12 Short, 2026-12-11), by iwantcheckmate.
   Sources: research/modes/Rx3xiYu9mTI.json (observed vs inferred, transcript times), frames research/ref/Rx3xiYu9mTI/,
   and the creator's own puzzle page lewylessons.com (the QR code the Short ends on, 1:10), read 2026-12-11.
   What the Short does: a Chess.com-style "Blorne Move Challenge" from "Gotham Chess (2500)": Join Challenge, then a puzzle
   screen ("0/6 puzzles solved") where Lewy says "You are walking when you should be running." (0:29) and "STOP. You are
   still walking. Run, my child, run." (0:54) over the position that is puzzle 6 on lewylessons.com; iwantcheckmate goes
   for Nxd7 (1:03) and the board turns into a QR code to lewylessons.com (1:10).
   The mode plays the challenge: the creator's six puzzles (positions, offered moves, answers, lines and badges from
   lewylessons.com) in the Short's look. js/games/blorne-lessons.js. Art: assets/modes/Rx3xiYu9mTI/ (source.notes). */
CM.mode({
  id: 'Rx3xiYu9mTI',
  title: 'Can YOU Get a Blorne Move?',
  name: 'Blorne Move Challenge',
  category: 'Challenges & Odds',
  frame: 'game',
  description: 'Lewy (Gotham Chess, 2500) challenges you to play a Blorne move: six puzzles where the normal move is "walking" and the answer is something chess does not allow. Move a Black pawn, lift a board tile, fuse two knights, run a pawn the whole file. A wrong move gets scolded and slides back. The last puzzle is the Short\'s position, and it plays on to checkmate.',
  how_to_win: 'Solve all six puzzles (6/6 puzzles solved).',
  player_side: 'white',
  /* names and ratings as the Short shows them (maxres2, 0:30): "Gotham Chess (2500)" top, "iwantcheckmate (2401)" bottom */
  player: { name: 'iwantcheckmate', rating: 2401, avatar: 'assets/avatars/iwantcheckmate.png' },
  opponent: { name: 'Gotham Chess', rating: 2500, avatar: 'assets/modes/Rx3xiYu9mTI/gotham_ava.png', tagline: 'You are walking when you should be running.' },
  theme: { background: '#302e2b' },
  game: { module: 'blorne-lessons', aspect: 0.775, controls: [] },
  assets: { lewy: 'assets/modes/Rx3xiYu9mTI/lewy.png', blorne: 'assets/modes/Rx3xiYu9mTI/blorne.png', qr: 'assets/modes/Rx3xiYu9mTI/qr.svg' },
  sounds: { 'game-start': 'assets/modes/Rx3xiYu9mTI/blq_start.mp3', 'move-self': 'assets/modes/Rx3xiYu9mTI/blq_move.mp3', 'move-opponent': 'assets/modes/Rx3xiYu9mTI/blq_move_opp.mp3', 'capture': 'assets/modes/Rx3xiYu9mTI/blq_capture.mp3', 'move-check': 'assets/modes/Rx3xiYu9mTI/blq_check.mp3', 'castle': 'assets/modes/Rx3xiYu9mTI/blq_castle.mp3', 'promote': 'assets/modes/Rx3xiYu9mTI/blq_promote.mp3', 'victory': 'assets/modes/Rx3xiYu9mTI/blq_victory.mp3', 'defeat': 'assets/modes/Rx3xiYu9mTI/blq_defeat.mp3', 'draw': 'assets/modes/Rx3xiYu9mTI/blq_draw.mp3' },
  source: { research: 'research/modes/Rx3xiYu9mTI.json', confidence: 'high', notes: 'Puzzles, offered moves, answers, Lewy\'s lines and badges are the creator\'s (lewylessons.com, the Short\'s QR target). Inferred: the counter counting up as puzzles are solved (the Short only shows 0/6), the Short\'s two lines being said on a timer while the position is unplayed, the QR code coming after the last puzzle (in the Short it follows Nxd7), the knightrider drawn as two knights of the chosen piece set.' }
});
