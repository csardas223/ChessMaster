/* How Much is a Sergeant Worth?: 59-second explainer Short on the sergeant (a pawn that moves AND captures one step
   straight forward or diagonally forward: the pawn plus its mirror, the Berolina pawn; or a soldier, forward only, plus a
   stone general, diagonal forward only). It can capture the piece blocking its promotion, steps round its own pieces,
   forks three squares at once and strings into a wall. No game in the video, so the playable mode is a normal game where
   all sixteen pawns are sergeants. Sources: research/modes/q5YUvZH0_60.json, the video's thumbnail and still frames. */
CM.mode({
  id: 'q5YUvZH0_60',
  title: 'How Much is a Sergeant Worth?',
  name: 'Sergeant Chess',
  category: 'Challenges & Odds',
  description: 'Every pawn is a sergeant. A sergeant moves and captures one square straight ahead or diagonally ahead, so it can take a piece that blocks its way and slip round its own, and it still makes a double step from its start square. It promotes on the last rank.',
  how_to_win: 'Checkmate the bot. Chain your sergeants into a wall, and watch the three squares in front of each one.',
  player_side: 'white',
  player: { name: 'You', rating: null, avatar: 'assets/modes/uUXev8TPVak/iwantcheckmate.png' },
  opponent: { name: 'Sergeant Bot', rating: 1500, avatar: 'assets/img/fairy/sergeant_b.png', tagline: 'explainer Short: no opponent in the video' },
  board: { files: 8, ranks: 8 },
  theme: { light: '#f2dab7', dark: '#b38a69' },
  pieces: {
    P: { name: 'Sergeant', moves: 'fWfFifmnD', pawn: true, promote: true, enPassant: false, value: 130, glyph: 'P', badge: null,
      img: { w: 'assets/img/fairy/sergeant_w.png', b: 'assets/img/fairy/sergeant_b.png' } }
  },
  setup: { fen: 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR' },
  rules: {},
  bot: { engine: 'search', elo: 1500, depth: 3 },
  sounds: { 'game-start': 'assets/modes/q5YUvZH0_60/sgt_start.mp3', 'move-self': 'assets/modes/q5YUvZH0_60/sgt_move.mp3', 'move-opponent': 'assets/modes/q5YUvZH0_60/sgt_move_opp.mp3', 'capture': 'assets/modes/q5YUvZH0_60/sgt_capture.mp3', 'move-check': 'assets/modes/q5YUvZH0_60/sgt_check.mp3', 'castle': 'assets/modes/q5YUvZH0_60/sgt_castle.mp3', 'promote': 'assets/modes/q5YUvZH0_60/sgt_promote.mp3', 'victory': 'assets/modes/q5YUvZH0_60/sgt_victory.mp3', 'defeat': 'assets/modes/q5YUvZH0_60/sgt_defeat.mp3', 'draw': 'assets/modes/q5YUvZH0_60/sgt_draw.mp3' },
  source: {
    research: 'research/modes/q5YUvZH0_60.json',
    confidence: 'medium',
    notes: 'Explainer only (no game): all-sergeant pawns, bot, the double step and promotion are inferred (the double step is the standard sergeant of chessvariants.org). Sergeant art is chess.com\'s Sergeant, the drawing the video shows (assets/img/fairy/source.notes).'
  }
});
