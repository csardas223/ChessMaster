"""'blq' sound set (2026-12-11, Hark): Can YOU Get a Blorne Move? (Rx3xiYu9mTI), the Blorne Move Challenge.

Theme: Lewy's lesson. "You are walking when you should be running." A schoolroom after hours: a lesson book set down,
a single footstep on a wooden floor for every move (the walking), quick running steps for check, and a long run of
footsteps that speeds up into wind for the start and the win. The board cues share one tonal signature: warm and
close, a dry wooden room with a soft 1.2 kHz presence (TONE 'blq', registered in modes_v9.py's table below). Results
are the mode's footsteps under a bowed string chord (swelled, never struck). The Short has no audible correct/wrong
stings that we know of, so none are added.

Imported by modes_v9.py (it uses that file's helpers and its TONE table); the board set is registered there in SETS.
CC0 sources from tools/sfx/sources only, nothing new added. No bells, chimes, dings, glass, synth leads, chiptune or
cartoon brass. Nobody has listened to these yet (agents can't): the owner should judge them."""
from samples import S, cut
from cine import smix, widen, pan, air, thump, click, mbcomp, plate, room, master, peq, shelf
from core import UI_LUFS, pad, transient, body
from events import contour, LP, HP, BP, hall, lead
from modes_v6 import ST_LUFS
import modes_v9 as V9

V9.TONE['blq'] = lambda x: shelf(shelf(peq(peq(x, 1200, 5.0, 0.9), 320, -3.5, 0.8), 6400, -4.5, 'high'), 85, -4.0, 'low')   # warm, close, a wooden schoolroom


def _t(x):
    return V9.TONE['blq'](x)


def blq_step(src='k_footstep_wood_1', s=0, book='k_book_place_1', bs=-2, f0=128, f1=66, seed=0, airy=-25, book_db=-7):
    """one footstep on a wooden floor with a lesson book set down under it: the mode's move."""
    tr = smix((0, transient(src, s, 170, 9000, 6, -7, 0.1)), (0.003, transient(book, bs, 220, 8500, 5, -8, 0.08), book_db),
              (0, click(0.003, 2600, 9500, 2400 + seed), -18))
    x = smix((0, widen(tr, 0.25)), (0.001, body('felt', f0, f1, 0.14, 0.035), -9), (0.004, air(0.08, 5200, 2600, 0.03, 1700, 2400 + seed), airy))
    return room(x, 0.07, 0.3, 2400 + seed)


def blq_run(n=6, gap0=0.16, shrink=0.86, s0=-2, seed=0, g0=0.0, lo=118):
    """running steps: n footsteps, each gap a little shorter, left and right."""
    t, g, ev = 0.0, gap0, []
    for i in range(n):
        ev.append((t, pan(blq_step('k_footstep_wood_1' if i % 2 == 0 else 'k_footstep_carpet_0', s0 + (i % 3), 'k_cloth_2', 0, lo + 6 * i, lo * 0.55, seed + i, -30, -14), -0.35 if i % 2 == 0 else 0.35), g0 - 0.4 * i))
        t += g; g *= shrink
    return smix(*ev)


def blq_wind(d, lo=380, hi=4200):
    return BP(cut(S('fs146932_wind', onset=False), d, d * 0.3), lo, hi)


def blq_move_self():
    return V9.cue(blq_step('k_footstep_wood_1', 0, 'k_book_place_1', -2, 128, 66, 1), UI_LUFS, 0.3)


def blq_move_opponent():
    """Black's reply: a lighter heel on the boards, a page turned over it."""
    page = HP(LP(cut(S('k_book_flip_2'), 0.22, 0.1), 7000), 1100)
    x = smix((0, blq_step('k_wood_light_3', 3, 'k_book_flip_1', 0, 158, 88, 2, -24, -6)), (0.03, pan(page, 0.45), -3))
    return V9.cue(room(x, 0.06, 0.26, 2420), UI_LUFS - 0.5, 0.34)


def blq_capture():
    """taken: the lesson book shut hard on the piece, a heel strike, a breath of the room."""
    tr = smix((0, transient('k_book_close', -1, 160, 9000, 7, -5, 0.12)), (0, transient('k_footstep_wood_1', -3, 150, 7500, 6, -6, 0.1), -6),
              (0.002, transient('k_punch_medium_0', -2, 140, 6500, 6, -7, 0.09), -8))
    flick = pan(HP(cut(S('k_book_flip_3'), 0.16, 0.06), 1200), -0.45)
    x = smix((0, widen(tr, 0.35)), (0.001, body('felt', 108, 52, 0.22, 0.05), -4), (0.05, flick, -7), (0, click(0.004, 2400, 9000, 2421), -15))
    return V9.cue(room(x, 0.09, 0.38, 2421), UI_LUFS + 0.5, 0.42)


def blq_move_check():
    """check: two quick running steps, the second one harder, a short gust behind them."""
    a = blq_step('k_footstep_wood_1', 1, 'k_cloth_3', 0, 140, 72, 6, -28, -12)
    b = blq_step('k_footstep_wood_1', 3, 'k_book_place_1', 0, 152, 78, 7, -26, -9)
    gust = contour(blq_wind(0.32), [(0, -36), (0.12, -4), (0.32, -40)])
    x = smix((0, pan(a, -0.3)), (0.11, pan(b, 0.3), 1), (0.04, gust, 2))
    return V9.cue(room(x, 0.08, 0.36, 2422), UI_LUFS + 0.5, 0.5)


def blq_castle():
    return V9.cue(V9.castle_of(blq_step('k_footstep_wood_1', 1, 'k_book_place_1', -1, 120, 62, 8), blq_step('k_footstep_carpet_2', -2, 'k_book_place_1', -4, 104, 56, 9), 'k_card_slide_2', -14), UI_LUFS, 0.38)


def blq_promote():
    """set down, then a short bowed rise (cellos and a viola), swelled in and cut off."""
    hit_ = blq_step('k_footstep_wood_1', 2, 'k_book_place_1', 0, 140, 72, 10, -24)
    rise = contour(pad([50, 57, 62], 0.5, attack=0.12, lpf=3600, width=0.7, gains=[-1, 0, -3], section=['cello', 'cello', 'viola']), [(0, -26), (0.3, 0), (0.5, -30)])
    return V9.cue(plate(smix((0, hit_), (0.06, rise, -2)), 0.07, 0.5, 6000, 0.01, 300, 2423), UI_LUFS + 0.5, 0.6)


def blq_start():
    """the lesson begins: a book set down, footsteps that start walking and break into a run, wind opening, a low
    bowed chord swelling under them. ~2.6 s."""
    book = smix((0, transient('k_book_place_1', -3, 160, 8000, 6, -5, 0.12)), (0, thump(84, 50, 0.16, 0.05), -8))
    walk = smix((0.32, pan(blq_step('k_footstep_wood_1', -2, 'k_cloth_2', 0, 116, 60, 40, -30, -14), -0.3), -2),
                (0.78, pan(blq_step('k_footstep_carpet_0', -1, 'k_cloth_2', 0, 118, 62, 41, -30, -14), 0.3), -2))
    run = blq_run(6, 0.17, 0.84, -1, 50, -1.0)
    wind = contour(blq_wind(1.8), [(0, -42), (0.7, -11), (1.4, -9), (1.8, -40)])
    chord = pad([38, 45, 50, 57, 62], 1.5, attack=0.45, lpf=3400, close=2600, width=1.0, gains=[0, -1, -2, -4, -6], section=['cello', 'cello', 'cello', 'viola', 'viola'])
    chord = contour(chord, [(0, -26), (0.5, -4), (1.0, 0), (1.5, -18)])
    x = smix((0, widen(book, 0.4), -2), (0, walk), (1.12, run, -1), (0.9, wind, -5), (1.05, chord, -4))
    x = hall(x, 0.2, 1.8, 3600, 0.02, 160, 2431)
    x = _t(mbcomp(x, thr=(-16.0, -22.0, -26.0), ratio=(1.8, 2.0, 2.0)))
    return master(lead(x), ST_LUFS, 's', max_len=2.8)


def blq_victory():
    """running: a long run of steps that speeds up, the wind lifts, a wide bowed chord opens over it."""
    run = blq_run(8, 0.15, 0.88, 0, 70, 0.0, 124)
    chord = pad([38, 45, 50, 57, 62, 66, 69], 2.0, attack=0.55, lpf=4600, close=3600, width=1.2, gains=[0, -1, -2, -3, -4, -5, -7],
                section=['cello', 'cello', 'cello', 'viola', 'viola', 'violin', 'violin'])
    chord = contour(chord, [(0, -34), (1.3, 0), (1.7, -3), (2.0, -18)])
    wind = contour(blq_wind(1.9, 500, 5200), [(0, -36), (0.8, -12), (1.9, -40)])
    x = smix((0, run, -1), (0.3, wind, -5), (0.6, chord, -2))
    x = hall(x, 0.22, 2.1, 4200, 0.02, 160, 2432)
    x = _t(mbcomp(x, thr=(-15.0, -22.0, -26.0), ratio=(1.7, 2.0, 2.0)))
    return master(lead(x), ST_LUFS, 's', max_len=2.8)


def blq_defeat():
    """walking again: three steps that slow down and stop, a low chord that falls."""
    steps = smix((0, blq_step('k_footstep_wood_1', -2, 'k_book_place_1', -4, 112, 58, 80), 0), (0.34, blq_step('k_footstep_wood_1', -4, 'k_cloth_2', 0, 104, 54, 81, -30, -14), -2),
                 (0.78, blq_step('k_footstep_carpet_2', -5, 'k_book_close', -6, 96, 50, 82, -30, -6), -3))
    return V9.result([33, 40, 45, 48], 1.0, 2.5, 1100, 360, ['cello', 'cello', 'cello', 'viola'], [0, -1, -3, -6], steps,
                     contour(blq_wind(1.8, 160, 1600), [(0, -42), (1.0, -18), (1.8, -44)]), -15, lufs=ST_LUFS - 1, att=0.8, glide_=-2.5, seed=2433)


def blq_draw():
    """standing still: two even steps, no run, an open fifth that just stops."""
    ev = smix((0, pan(blq_step('k_footstep_wood_1', -1, 'k_book_place_1', -4, 116, 60, 12), -0.35)), (0.42, pan(blq_step('k_footstep_wood_1', -1, 'k_book_place_1', -4, 116, 60, 13), 0.35), -1))
    return V9.result([43, 50, 55, 62], 1.1, 2.1, 2600, 1600, ['cello', 'cello', 'viola', 'violin'], [0, -2, -5, -8], ev,
                     lufs=ST_LUFS - 1, att=0.6, pad_db=-12, hall_=(0.12, 1.0, 4200), seed=2434)


BOARD = {'game-start': blq_start, 'move-self': blq_move_self, 'move-opponent': blq_move_opponent, 'capture': blq_capture,
         'move-check': blq_move_check, 'castle': blq_castle, 'promote': blq_promote, 'victory': blq_victory,
         'defeat': blq_defeat, 'draw': blq_draw}
