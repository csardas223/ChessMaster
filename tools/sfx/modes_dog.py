"""'dog' sound set (2026-12-12, Hark): Chess, But Talking Dog John Has a Request (0fDt_06T5Y4).

Theme: a calm, polite interruption. The board cues are close, warm and a little leathery (a felt-lined wooden click on a
short round body, a presence around 1.1 kHz like a voice in the next room). The request is a permission sheet sliding up
over the board: a soft breath of air, a low bowed fifth that leans up a step and waits (a question, never a chime), a
paper-and-felt tap when you answer. Allowing is a firm low knock; refusing is a dry latch. A removed piece is a long
reversed breath into a felt thud. Results are bowed strings (cello / viola) under a leather knock. CC0 sources from
tools/sfx/sources only; no bells, chimes, dings, glass, synth leads, chiptune or cartoon brass. Nobody has listened to
these (agents can't): the owner should judge them.
Imported by modes_v9.py (uses its helpers and TONE table): BOARD in SETS, EXTRA as extra cues dog_ask / dog_allow / dog_deny / dog_gone."""
import numpy as np
from synth import SR
from samples import S, pitch, rev, cut
from cine import smix, widen, pan, fade, air, thump, click, mbcomp, plate, room, master, peq, shelf, sub
from core import UI_LUFS, pad, transient, body
from events import clip, contour, LP, HP, BP, hall, drumhit, lead
from modes_v6 import noise, swell_rev, ST_LUFS
import modes_v9 as V9

V9.TONE['dog'] = lambda x: shelf(shelf(peq(peq(peq(x, 130, 4.0, 0.8), 1100, 5.0, 0.9), 3400, -4.0, 1.0), 8200, -9.0, 'high'), 60, -2.0, 'low')


def dog_tap(src='k_wood_medium_2', s=0, soft='k_leather_drop', cs=-4, low='felt', f0=135, f1=70, seed=0, airy=-24):
    tr = smix((0, transient(src, s, 260, 9500, 6, -8, 0.09)), (0.002, transient(soft, cs, 240, 7000, 5, -9, 0.07), -7),
              (0, click(0.003, 2600, 11000, 1500 + seed), -19))
    x = smix((0, widen(tr, 0.25)), (0.001, body(low, f0, f1, 0.15, 0.036), -9), (0.004, air(0.1, 6500, 2600, 0.03, 1800, 1500 + seed), airy))
    return room(x, 0.08, 0.3, 1500 + seed)


def dog_move_self():
    """the click and, 70 ms later, the piece settling with a small second tap (a shorter, lower echo of the first)."""
    x = smix((0, dog_tap('k_wood_medium_2', 0, 'k_leather_drop', -4, 'felt', 135, 70, 1)), (0.115, LP(dog_tap('k_wood_light_2', -3, 'k_cloth_3', -3, 'felt', 98, 54, 12), 2400), -6), (0.2, LP(dog_tap('k_wood_light_2', -8, 'k_cloth_3', -4, 'felt', 90, 50, 14), 1900), -14))
    return V9.cue(x, UI_LUFS, 0.5)


def dog_move_opponent():
    x = dog_tap('k_wood_medium_0', 2, 'k_cloth_3', -2, 'skin', 110, 58, 2, -22)
    x = smix((0, LP(x, 2600)), (0.001, body('felt', 138, 74, 0.13, 0.032), -4), (0.0, HP(LP(cut(S('k_cloth_2'), 0.14, 0.05), 3600), 500), -13))   # rounder and lower than your own, a cloth brush leading in
    x = smix((0, HP(LP(cut(S('k_cloth_4'), 0.3, 0.1), 3000), 400), -9), (0.085, x))   # the piece is slid across the felt first, then set down
    return V9.cue(x, UI_LUFS - 0.5, 0.42)


def dog_capture():
    tr = smix((0, transient('k_wood_heavy_1', 1, 220, 9500, 7, -6, 0.12)), (0, transient('k_book_place_1', -1, 180, 8000, 6, -8, 0.09), -8))
    paw = pan(HP(LP(cut(S('k_cloth_4'), 0.2, 0.08), 5200), 500), 0.4)   # the taken piece dragged off, like a paw on cloth
    x = smix((0, widen(tr, 0.4)), (0.001, body('felt', 125, 62, 0.22, 0.045), -2), (0.13, paw, -8), (0.2, thump(88, 48, 0.12, 0.05), -10), (0, click(0.004, 2600, 12000, 1503), -15))
    x = shelf(peq(peq(x, 420, -3.0, 0.8), 1250, 4.0, 0.9), 3200, 3.0, 'high')
    return V9.cue(room(x, 0.1, 0.38, 1503), UI_LUFS + 0.5, 0.4)


def dog_move_check():
    """the click, then two short low pats a step apart (a nudge): your move, now."""
    pat = lambda f, d: smix((0, transient('k_soft_medium_1', -2, 140, 5200, 6, -7, 0.09)), (0.001, body('felt', f, f * 0.52, 0.18, 0.05), -4))
    x = smix((0, dog_tap('k_wood_medium_2', 1, 'k_leather_drop', -3, 'felt', 140, 72, 4)), (0.17, pat(104, 0), -5), (0.27, pat(124, 0), -6))
    return V9.cue(room(x, 0.1, 0.4, 1504), UI_LUFS + 0.5, 0.5)


def dog_castle():
    x = V9.castle_of(dog_tap('k_wood_medium_2', 0, 'k_leather_drop', -4, 'felt', 128, 68, 5),
                     dog_tap('k_wood_medium_0', 1, 'k_cloth_3', -2, 'skin', 118, 62, 6), 'k_cloth_2', -15, 0.2)
    return V9.cue(smix((0, x), (0.36, LP(dog_tap('k_plank_1', -6, 'k_leather_drop', -4, 'felt', 90, 48, 13), 2200), -10)), UI_LUFS, 0.6)


def _ask_chord(base=45, d=1.5, att=0.28, lpf=3800, close=2400, gains=None, sec=None):
    """a bowed root and fifth that lean up a whole step on top and wait there, unresolved."""
    notes = [base, base + 7, base + 12, base + 14, base + 19]
    return pad(notes, d, attack=att, lpf=lpf, close=close, width=1.0, gains=gains or [0, -2, -3, -5, -7],
               section=sec or ['cello', 'cello', 'viola', 'viola', 'violin'])


def dog_promote():
    hit_ = dog_tap('k_wood_medium_2', 2, 'k_leather_drop', -2, 'skin', 160, 82, 7, -21)
    rise = contour(pad([60, 67, 72, 76], 0.55, attack=0.14, lpf=4600, width=0.8, gains=[-2, -3, 0, -5], section=['viola', 'viola', 'violin', 'violin']),
                   [(0, -26), (0.34, 0), (0.55, -30)])
    return V9.cue(plate(smix((0, hit_), (0.06, rise, -3)), 0.08, 0.6, 6500, 0.01, 300, 1507), UI_LUFS + 0.5, 0.6)


def dog_start():
    """two games begin: a breath of air, a low felt thud as the board settles, and the polite chord rising once over it,
    with two small card-on-felt taps like a phone laid down. ~2.4 s."""
    pull = contour(HP(swell_rev('fs683101_whoosh', 0, 0.5), 700), [(0, -30), (0.46, -2), (0.5, -40)])
    land = smix((0, drumhit('v_framedrum_muted', 2, 1.0, 700, 4, -3)), (0, thump(98, 52, 0.3, 0.1), -4),
                (0, transient('k_leather_drop', -1, 140, 5500, 6, -5, 0.12), -6), (0, click(0.004, 2600, 11000, 1510), -16))
    chord = contour(_ask_chord(45, 2.0, 0.2, 3600, 2300), [(0, -16), (0.2, -2), (0.7, -7), (1.2, 0), (1.6, -6), (2.0, -20)])
    taps = smix((0, pan(HP(transient('k_card_place_1', 4, 900, 13000, 6, -11, 0.03), 1500), -0.3)), (0.14, pan(HP(transient('k_card_place_1', 6, 900, 13000, 6, -12, 0.03), 1500), 0.35), -2))
    x = smix((0, widen(pull, 0.8), -4), (0.5, widen(land, 0.3), 1), (0.5, sub(48, 36, 0.2, 1.4, 0.5), -3), (0.52, chord, -6), (1.35, taps, -3))
    x = hall(x, 0.22, 2.0, 5400, 0.02, 200, 1511)
    x = V9.TONE['dog'](mbcomp(x, thr=(-16.0, -22.0, -26.0), ratio=(1.8, 2.0, 2.0)))
    return master(lead(x), ST_LUFS, 's', max_len=2.6)


def dog_victory():
    knock = dog_tap('k_wood_heavy_3', -2, 'k_leather_drop', -3, 'timp', 118, 60, 8)
    return V9.result([40, 47, 52, 56, 59, 64], 0.9, 2.2, 4800, 3200, ['cello', 'cello', 'cello', 'viola', 'viola', 'violin'],
                     [0, -1, -2, -3, -4, -5], knock, lufs=ST_LUFS, att=0.5, seed=1512)


def dog_defeat():
    fold = LP(cut(S('k_wood_heavy_1'), 0.4, 0.1), 1800)
    return V9.result([31, 38, 43, 49], 1.1, 2.6, 1000, 340, 'cello', [0, -1, -3, -4], fold, LP(HP(noise(1.6, 600.0, 4000.0, 1515), 800), 3800), -6,
                     lufs=ST_LUFS - 1, glide_=-2.5, att=0.6, seed=1513)


def dog_draw():
    two = smix((0, pan(dog_tap('k_plank_1', -2, 'k_leather_drop', -3, 'felt', 108, 56, 10), -0.5)),
               (0.8, pan(dog_tap('k_plank_3', -4, 'k_cloth_3', -3, 'felt', 100, 52, 11), 0.5), -3))
    return V9.result([43, 50, 55, 59], 1.3, 2.4, 2300, 1300, ['cello', 'cello', 'viola', 'viola'], [0, -3, -5, -7], two,
                     lufs=ST_LUFS - 1.5, att=0.9, pad_db=-8, hall_=(0.2, 1.8, 3300), seed=1514)


def dog_ask():
    """the permission sheet slides up: a short breath of air, a paper-and-felt settle, and the question chord (a bowed fifth
    leaning up a step, waiting). ~1.5 s."""
    breath = contour(HP(swell_rev('fs60027_swosh', -2, 0.2), 800), [(0, -30), (0.18, -4), (0.2, -40)])
    settle = smix((0, transient('k_book_flip_2', -1, 200, 9000, 6, -7, 0.1)), (0, body('felt', 110, 58, 0.2, 0.05), -5), (0, click(0.004, 2600, 12000, 1520), -16))
    q = contour(_ask_chord(52, 1.2, 0.16, 3800, 2600, [-1, -3, -3, 0, -6], ['cello', 'viola', 'viola', 'violin', 'violin']), [(0, -18), (0.16, 0), (0.7, -3), (1.2, -22)])
    x = smix((0, widen(breath, 0.8), -6), (0.2, widen(settle, 0.4)), (0.22, q, -5))
    x = hall(x, 0.22, 1.8, 5200, 0.02, 200, 1521)
    x = V9.TONE['dog'](mbcomp(x, thr=(-15.0, -22.0, -26.0), ratio=(1.7, 2.0, 2.0)))
    return master(lead(x), ST_LUFS - 1, 's', max_len=1.55)


def dog_allow():
    """Allow: a firm low knock on felt and a short settling breath (the answer given, the sheet leaves)."""
    k = smix((0, transient('k_wood_heavy_3', -3, 200, 7500, 6, -6, 0.1)), (0.001, body('timp', 105, 54, 0.22, 0.05), -3), (0, click(0.004, 2400, 11000, 1530), -16))
    gone = contour(HP(swell_rev('fs60013_whoosh', 2, 0.16), 900), [(0, -34), (0.12, -9), (0.16, -40)])
    x = smix((0, widen(k, 0.3)), (0.05, widen(gone, 0.6), -12))
    return V9.cue(room(x, 0.08, 0.3, 1531), UI_LUFS, 0.42)


def dog_deny():
    """Don't Allow: a dry latch and a small soft knock, lighter and higher than Allow."""
    x = smix((0, transient('k_metal_latch', -4, 200, 6500, 5, -8, 0.06)), (0.012, transient('k_wood_light_2', 1, 220, 8000, 6, -7, 0.07), -3),
             (0.013, body('skin', 190, 100, 0.1, 0.03), -8), (0, click(0.003, 3200, 12000, 1540), -17))
    x = LP(x, 5200)
    return V9.cue(room(x, 0.06, 0.24, 1541), UI_LUFS - 1, 0.3)


def dog_gone():
    """a removed piece: the piece shrinks away on a reversed breath, then a soft felt thud where it stood."""
    pull = contour(HP(swell_rev('fs446010_backwoosh', 3, 0.3), 700), [(0, -34), (0.28, -2), (0.3, -40)])
    thud = smix((0, transient('k_soft_heavy_0', -3, 140, 5000, 6, -6, 0.12)), (0, body('felt', 96, 50, 0.22, 0.06), -2))
    x = smix((0, widen(pull, 0.8), -4), (0.3, thud))
    return V9.cue(room(x, 0.08, 0.3, 1550), UI_LUFS, 0.7)


BOARD = {'game-start': dog_start, 'move-self': dog_move_self, 'move-opponent': dog_move_opponent, 'capture': dog_capture,
         'move-check': dog_move_check, 'castle': dog_castle, 'promote': dog_promote, 'victory': dog_victory,
         'defeat': dog_defeat, 'draw': dog_draw}
EXTRA = (('dog_ask', dog_ask), ('dog_allow', dog_allow), ('dog_deny', dog_deny), ('dog_gone', dog_gone))
