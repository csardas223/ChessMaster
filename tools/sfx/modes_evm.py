"""'evm' sound set (2026-12-14, Hark): Can I BEAT Evil Mittens? (bAH8qYUsPrE).

Theme: a cold, patient menace (3600-rated cat, and a one-use 'evil Gotham' button). Board cues are lower and drier than
the dog set: a hard plank knock on a heavy book-cloth body, a thin dark air layer, minor-leaning bowed chords (cello and
viola, a minor third in them) that stay low. Pressing Evil Gotham is a held breath of air that sucks inward, then one
heavy felt-and-timpani blow with a long sub drop (evm_zap); the piece is simply gone. CC0 sources from tools/sfx/sources
only; no bells, chimes, dings, glass, synth leads, chiptune or cartoon brass. Nobody has listened to these (agents can't):
the owner should judge them.
Imported by modes_v9.py: BOARD in SETS, EXTRA as extra cues evm_arm / evm_zap / evm_gone."""
import numpy as np
from synth import SR
from samples import S, pitch, rev, cut
from cine import smix, widen, pan, fade, air, thump, click, mbcomp, plate, room, master, peq, shelf, sub
from core import UI_LUFS, pad, transient, body
from events import clip, contour, LP, HP, BP, hall, drumhit, lead
from modes_v6 import noise, swell_rev, ST_LUFS
import modes_v9 as V9

V9.TONE['evm'] = lambda x: shelf(shelf(peq(peq(peq(x, 95, 5.0, 0.8), 780, 3.0, 0.9), 2600, -5.5, 1.0), 6800, -11.0, 'high'), 50, -1.0, 'low')


def evm_tap(src='k_plank_1', s=-2, soft='k_book_place_1', cs=-3, low='felt', f0=96, f1=52, seed=0, airy=-24):
    tr = smix((0, transient(src, s, 260, 9500, 6, -8, 0.09)), (0.002, transient(soft, cs, 240, 7000, 5, -9, 0.07), -7),
              (0, click(0.003, 2600, 11000, 1500 + seed), -19))
    x = smix((0, widen(tr, 0.25)), (0.001, body(low, f0, f1, 0.15, 0.036), -9), (0.004, air(0.1, 6500, 2600, 0.03, 1800, 1500 + seed), airy))
    return room(x, 0.08, 0.3, 1500 + seed)


def evm_move_self():
    """one hard knock, no echo: a plank on a book, a low felt body and a short cold air tick (the cat's own move is quieter)."""
    x = smix((0, evm_tap('k_plank_3', -5, 'k_book_place_1', -5, 'felt', 78, 44, 21, -27)), (0.03, thump(70, 44, 0.14, 0.04), -9))
    return V9.cue(room(HP(x, 90), 0.05, 0.22, 1521), UI_LUFS, 0.34)


def evm_move_opponent():
    """a slow drag first (cloth on wood, 120 ms) and then a very dry, higher tick: he slides, he does not hurry."""
    drag = HP(LP(cut(S('k_cloth_3'), 0.5, 0.08), 1700), 500)
    tick = smix((0, transient('k_wood_medium_0', -1, 160, 7000, 6, -7, 0.05)), (0.001, body('skin', 150, 84, 0.09, 0.03), -7))
    x = smix((0, drag, -8), (0.09, LP(tick, 3400)))
    return V9.cue(room(x, 0.04, 0.18, 1522), UI_LUFS - 1, 0.32)


def evm_capture():
    """a reversed rush into a heavy double blow (wood, then a low drum a beat later) and a long dark sub tail."""
    rush = contour(HP(swell_rev('fs60027_swosh', -4, 0.16), 900), [(0, -32), (0.12, -6), (0.16, -40)])
    hit1 = transient('k_wood_heavy_1', -4, 220, 8000, 7, -6, 0.12)
    hit2 = smix((0, drumhit('v_framedrum_muted', 3, 0.8, 600, 4, -3)), (0, thump(74, 40, 0.3, 0.09), -3))
    x = smix((0, widen(rush, 0.5), -6), (0.15, widen(hit1, 0.3)), (0.23, hit2, -3), (0.2, sub(52, 34, 0.35, 1.3, 0.4), -6))
    return V9.cue(room(x, 0.1, 0.5, 1523), UI_LUFS + 0.5, 0.62)


def evm_move_check():
    """a low plank knock and one long falling bowed note under it (a dropped minor second): the king is hunted."""
    fall = contour(pad([40, 39], 0.5, attack=0.08, lpf=2000, close=1000, width=0.5, gains=[0, -3], section=['cello', 'cello'], glide_=-1.2), [(0, -24), (0.1, 0), (0.5, -26)])
    x = smix((0, evm_tap('k_plank_3', -3, 'k_book_place_1', -2, 'felt', 86, 46, 24)), (0.02, fall, -9))
    return V9.cue(room(x, 0.08, 0.34, 1524), UI_LUFS + 0.5, 0.58)


def evm_castle():
    """three beats this time: a soft felt tap, a long cloth shove across the board, a final plank knock."""
    a = evm_tap('k_plank_1', -4, 'k_book_place_1', -4, 'felt', 84, 46, 25, -26)
    shove = HP(LP(cut(S('k_cloth_2'), 0.3, 0.12), 3200), 300)
    b = evm_tap('k_plank_3', -6, 'k_leather_drop', -4, 'felt', 76, 42, 26, -26)
    return V9.cue(smix((0, a), (0.08, shove, -9), (0.4, b, -2)), UI_LUFS - 0.5, 0.68)


def _ask_chord(base=45, d=1.5, att=0.28, lpf=3800, close=2400, gains=None, sec=None):
    """a bowed root and fifth that lean up a whole step on top and wait there, unresolved."""
    notes = [base, base + 7, base + 12, base + 15, base + 19]
    return pad(notes, d, attack=att, lpf=lpf, close=close, width=1.0, gains=gains or [0, -2, -3, -5, -7],
               section=sec or ['cello', 'cello', 'viola', 'viola', 'violin'])



def evm_promote():
    """a low blow, then a bowed minor figure climbing a sixth and held: a new queen for him to hunt."""
    hit_ = evm_tap('k_plank_3', -1, 'k_book_place_1', -1, 'timp', 100, 52, 27, -22)
    rise = contour(pad([52, 55, 58, 64], 0.8, attack=0.2, lpf=2600, close=1500, width=0.7, gains=[0, -2, -3, -4], section=['cello', 'viola', 'viola', 'violin'], glide_=1.0),
                   [(0, -28), (0.45, 0), (0.8, -30)])
    return V9.cue(plate(smix((0, hit_), (0.12, rise, -4)), 0.1, 0.7, 5200, 0.01, 300, 1527), UI_LUFS + 0.5, 0.85)


def evm_start():
    """two games begin: a breath of air, a low felt thud as the board settles, and the polite chord rising once over it,
    with two small card-on-felt taps like a phone laid down. ~2.4 s."""
    pull = contour(HP(swell_rev('fs683101_whoosh', 0, 0.5), 700), [(0, -30), (0.46, -2), (0.5, -40)])
    land = smix((0, drumhit('v_framedrum_muted', 2, 1.0, 700, 4, -3)), (0, thump(98, 52, 0.3, 0.1), -4),
                (0, transient('k_leather_drop', -1, 140, 5500, 6, -5, 0.12), -6), (0, click(0.004, 2600, 11000, 1510), -16))
    chord = contour(_ask_chord(38, 2.4, 0.3, 3000, 1800), [(0, -16), (0.2, -2), (0.7, -7), (1.2, 0), (1.6, -6), (2.0, -20)])
    taps = smix((0, pan(HP(transient('k_card_place_1', 4, 900, 13000, 6, -11, 0.03), 1500), -0.3)), (0.14, pan(HP(transient('k_card_place_1', 6, 900, 13000, 6, -12, 0.03), 1500), 0.35), -2))
    x = smix((0, widen(pull, 0.8), -4), (0.5, widen(land, 0.3), 1), (0.5, sub(48, 36, 0.2, 1.4, 0.5), -3), (0.52, chord, -6), (1.35, taps, -3))
    x = hall(x, 0.22, 2.0, 5400, 0.02, 200, 1511)
    x = V9.TONE['evm'](mbcomp(x, thr=(-16.0, -22.0, -26.0), ratio=(1.8, 2.0, 2.0)))
    return master(lead(x), ST_LUFS, 's', max_len=2.6)


def evm_victory():
    """cat beaten: no knock; a bowed low chord opens wide (a minor sixth gives way to a raised third) and one last felt blow."""
    knock = evm_tap('k_wood_heavy_3', -6, 'k_book_place_1', -4, 'timp', 92, 48, 28, -24)
    return V9.result([33, 40, 45, 49, 57, 64], 0.5, 2.7, 4200, 3400, ['cello', 'cello', 'cello', 'violin', 'violin', 'violin'],
                     [0, -1, -2, -6, -4, -3], knock, tail=LP(HP(noise(1.2, 900.0, 5000.0, 1532), 700), 4200), tail_db=-14, lufs=ST_LUFS, att=0.35, glide_=2.2, pad_db=-2, hall_=(0.3, 3.2, 5000), seed=1528)


def evm_defeat():
    """the cat wins: a long falling cello cluster and a closing door of wood and breath."""
    fold = LP(cut(S('k_wood_heavy_1'), 0.3, 0.12), 1400)
    return V9.result([28, 35, 40, 46], 1.5, 3.4, 800, 260, 'cello', [0, -1, -3, -5], fold, LP(HP(noise(2.0, 400.0, 2600.0, 1529), 600), 3000), -7,
                     lufs=ST_LUFS - 1, glide_=-4.0, att=1.0, seed=1530)


def evm_draw():
    """two plank knocks far apart over a single bowed viola fifth that fades in late and is cut off, never resolving."""
    two = smix((0, pan(evm_tap('k_plank_3', -6, 'k_leather_drop', -3, 'felt', 80, 44, 29), 0.5)),
               (0.95, pan(evm_tap('k_plank_1', -8, 'k_book_place_1', -4, 'felt', 74, 40, 30), -0.5), -4))
    fifth = contour(pad([52, 59], 1.6, attack=0.9, lpf=1700, close=900, width=0.6, gains=[0, -3], section=['viola', 'viola']), [(0, -40), (1.1, -4), (1.35, 0), (1.45, -50)])
    x = hall(smix((0, two), (0.7, fifth, -6)), 0.2, 2.0, 2600, 0.02, 160, 1531)
    x = V9.TONE['evm'](mbcomp(x, thr=(-15.0, -22.0, -26.0), ratio=(1.7, 2.0, 2.0)))
    return master(lead(x), ST_LUFS - 1.5, 's', max_len=2.4)


def evm_arm():
    """pressing Evil Gotham: air drawn inward for a moment and a low held cello note under it (the charge). ~0.9 s."""
    inhale = contour(HP(swell_rev('fs683101_whoosh', -2, 0.7), 500), [(0, -34), (0.62, -2), (0.7, -40)])
    note = contour(pad([33, 40], 0.8, attack=0.35, lpf=1400, close=800, width=0.6, gains=[0, -4], section=['cello', 'cello']), [(0, -30), (0.5, -2), (0.8, -30)])
    x = smix((0, widen(inhale, 0.7), -3), (0.1, note, -5), (0.66, transient('k_soft_medium_1', -3, 140, 4200, 6, -8, 0.08), -9))
    return V9.cue(room(x, 0.08, 0.3, 1560), UI_LUFS - 0.5, 0.9)


def evm_zap():
    """the elimination: one heavy blow (timpani under a plank), a sub drop that falls away, and a reversed breath that
    pulls the piece out of the square. ~1.4 s."""
    blow = smix((0, transient('k_wood_heavy_3', -4, 240, 6500, 6, -5, 0.14)), (0.001, body('timp', 82, 38, 0.5, 0.08), -1), (0, click(0.004, 2000, 9000, 1570), -15))
    pull = contour(HP(swell_rev('fs446010_backwoosh', 1, 0.34), 600), [(0, -34), (0.3, -3), (0.34, -42)])
    x = smix((0, widen(pull, 0.8), -5), (0.3, widen(blow, 0.3)), (0.3, sub(44, 27, 0.6, 1.4, 0.7), -2),
             (0.34, LP(HP(noise(0.9, 400.0, 2600.0, 1571), 300), 2400), -22))
    return V9.cue(room(x, 0.1, 0.5, 1572), UI_LUFS + 0.5, 1.4)


def evm_gone():
    """the piece after the blow: a soft felt settle where it stood, and a low pat (the square is empty). ~0.5 s."""
    thud = smix((0, transient('k_soft_heavy_0', -5, 140, 4200, 6, -6, 0.12)), (0, body('felt', 74, 42, 0.24, 0.07), -2))
    return V9.cue(room(thud, 0.08, 0.3, 1580), UI_LUFS - 1, 0.5)


BOARD = {'game-start': evm_start, 'move-self': evm_move_self, 'move-opponent': evm_move_opponent, 'capture': evm_capture,
         'move-check': evm_move_check, 'castle': evm_castle, 'promote': evm_promote, 'victory': evm_victory,
         'defeat': evm_defeat, 'draw': evm_draw}
EXTRA = (('evm_arm', evm_arm), ('evm_zap', evm_zap), ('evm_gone', evm_gone))
