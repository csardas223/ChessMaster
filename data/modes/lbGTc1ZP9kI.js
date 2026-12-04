/* How Much is a Camel Worth?: 23-second explainer Short on the camel (a (3,1) leaper: eight long-L jumps, stuck on one
   square colour, worse than a knight when cramped, better in open positions because it escapes corners). No game in
   the video, so the playable mode is a normal game where all four knights are camels (the video weighs the camel against
   the knight's 3 points). Sources: research/modes/lbGTc1ZP9kI.json, the video's thumbnail and still frames. */
CM.mode({
  id: 'lbGTc1ZP9kI',
  title: 'How Much is a Camel Worth?',
  name: 'Camel Chess',
  category: 'Challenges & Odds',
  description: 'Every knight is replaced by a camel. A camel leaps three squares one way and one the other (eight jumps, over anything), so it only ever lands on squares of its own colour. It is clumsy in crowded positions but hard to trap in open ones.',
  how_to_win: 'Checkmate the bot.',
  player_side: 'white',
  player: { name: 'You', rating: null, avatar: 'assets/modes/uUXev8TPVak/iwantcheckmate.png' },
  opponent: { name: 'Camel Bot', rating: 1500, avatar: 'assets/img/fairy/camel_b.png', tagline: 'explainer Short: no opponent in the video' },
  board: { files: 8, ranks: 8 },
  theme: { light: '#f2dab7', dark: '#b38a69' },
  pieces: {
    I: { name: 'Camel', moves: 'C', value: 270, glyph: 'N', badge: null,
      img: { w: 'assets/img/fairy/camel_w.png', b: 'assets/img/fairy/camel_b.png' } }
  },
  setup: { fen: 'ribqkbir/pppppppp/8/8/8/8/PPPPPPPP/RIBQKBIR' },
  rules: { promotion: { choices: ['Q', 'I', 'R', 'B'] } },
  bot: { engine: 'search', elo: 1500, depth: 3 },
  sounds: { 'game-start': 'assets/modes/lbGTc1ZP9kI/cml_start.mp3', 'move-self': 'assets/modes/lbGTc1ZP9kI/cml_move.mp3', 'move-opponent': 'assets/modes/lbGTc1ZP9kI/cml_move_opp.mp3', 'capture': 'assets/modes/lbGTc1ZP9kI/cml_capture.mp3', 'move-check': 'assets/modes/lbGTc1ZP9kI/cml_check.mp3', 'castle': 'assets/modes/lbGTc1ZP9kI/cml_castle.mp3', 'promote': 'assets/modes/lbGTc1ZP9kI/cml_promote.mp3', 'victory': 'assets/modes/lbGTc1ZP9kI/cml_victory.mp3', 'defeat': 'assets/modes/lbGTc1ZP9kI/cml_defeat.mp3', 'draw': 'assets/modes/lbGTc1ZP9kI/cml_draw.mp3' },   /* v9 per-mode sound set (tools/sfx/modes_v9.py, wire_v9.py) */
  source: {
    research: 'research/modes/lbGTc1ZP9kI.json',
    confidence: 'medium',
    notes: 'Explainer only (no game): knights-as-camels setup, bot and promotion to camel are inferred. Camel art is chess.com\'s Camel, the same drawing the video shows (assets/img/fairy/source.notes).'
  }
});
