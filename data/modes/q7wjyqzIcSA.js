/* How Much is an Alfil Worth?: 23-second explainer Short on the alfil (a (2,2) leaper: it jumps exactly two squares along a
   diagonal, over anything, so it reaches only a quarter of the squares of its colour, an eighth of the board; in
   Chaturanga/Chaturaji, where it takes the form of an elephant, some call it worth less than a pawn). No game in the video,
   so the playable mode is a normal game where both bishops of each side are alfils (the video weighs the alfil against the
   bishop's 3 points). Sources: research/modes/q7wjyqzIcSA.json, the video's thumbnail and still frames. */
CM.mode({
  id: 'q7wjyqzIcSA',
  title: 'How Much is an Alfil Worth?',
  name: 'Alfil Chess',
  category: 'Challenges & Odds',
  description: 'Every bishop is replaced by an alfil. An alfil jumps exactly two squares along a diagonal, over anything, so it can only ever land on an eighth of the board. It cannot be blocked, but it is slow and easy to run from.',
  how_to_win: 'Checkmate the bot. Without bishops, the queen and rooks do the long-range work.',
  player_side: 'white',
  player: { name: 'You', rating: null, avatar: 'assets/modes/uUXev8TPVak/iwantcheckmate.png' },
  opponent: { name: 'Alfil Bot', rating: 1500, avatar: 'assets/img/fairy/alfil_b.png', tagline: 'explainer Short: no opponent in the video' },
  board: { files: 8, ranks: 8 },
  theme: { light: '#f2dab7', dark: '#b38a69' },
  pieces: {
    V: { name: 'Alfil', moves: 'A', value: 150, glyph: 'B', badge: null,
      img: { w: 'assets/img/fairy/alfil_w.png', b: 'assets/img/fairy/alfil_b.png' } }
  },
  setup: { fen: 'rnvqkvnr/pppppppp/8/8/8/8/PPPPPPPP/RNVQKVNR' },
  rules: { promotion: { choices: ['Q', 'R', 'N', 'V'] } },
  bot: { engine: 'search', elo: 1500, depth: 3 },
  sounds: { 'game-start': 'assets/modes/q7wjyqzIcSA/alf_start.mp3', 'move-self': 'assets/modes/q7wjyqzIcSA/alf_move.mp3', 'move-opponent': 'assets/modes/q7wjyqzIcSA/alf_move_opp.mp3', 'capture': 'assets/modes/q7wjyqzIcSA/alf_capture.mp3', 'move-check': 'assets/modes/q7wjyqzIcSA/alf_check.mp3', 'castle': 'assets/modes/q7wjyqzIcSA/alf_castle.mp3', 'promote': 'assets/modes/q7wjyqzIcSA/alf_promote.mp3', 'victory': 'assets/modes/q7wjyqzIcSA/alf_victory.mp3', 'defeat': 'assets/modes/q7wjyqzIcSA/alf_defeat.mp3', 'draw': 'assets/modes/q7wjyqzIcSA/alf_draw.mp3' },
  source: {
    research: 'research/modes/q7wjyqzIcSA.json',
    confidence: 'medium',
    notes: 'Explainer only (no game): bishops-as-alfils setup, bot and promotion to alfil are inferred. Alfil art is chess.com\'s Alfil, the drawing the video shows (assets/img/fairy/source.notes).'
  }
});
