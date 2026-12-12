"""'bln' sound set (2026-12-11, Hark): Chess, But I Try to Get a Blorne Move (Wxicoona1IY).

Theme: a Chess.com blitz game under a strange new grade. The board cues stay Chess.com-crisp (a clean wooden click on a
short dark body) with one tonal signature of their own: velvety, a little dark, a soft violet presence around 2.4 kHz
(TONE 'bln' in modes_v9.py). The big moments carry the Blorne's ambiguity, neither the Brilliant's major swell nor the
Blunder's fall: a bowed chord with a raised fourth that never resolves. The ending is the video's horror turn: breathing
in the dark and a phone rattling on wet concrete.

Imported by modes_v9.py (it uses that file's helpers and its TONE table); recipes are registered there in SETS (the
board set) and as extra cues (bln_reveal / bln_breath / bln_buzz). CC0 sources from tools/sfx/sources only, nothing new
added; band-limited noise is shaped for the breaths (no synth tones). No bells, chimes, dings, glass, synth leads,
chiptune or cartoon brass. Nobody has listened to these yet (agents can't): the owner should judge them."""
import numpy as np
from synth import SR
from samples import S, pitch, rev, cut
from cine import smix, widen, pan, fade, air, thump, click, mbcomp, plate, room, master, peq, shelf, sub
from core import UI_LUFS, pad, transient, body
from events import clip, contour, LP, HP, BP, hall, drumhit, lead
from modes_v6 import noise, swell_rev, ST_LUFS
import modes_v9 as V9

V9.TONE['bln'] = lambda x: shelf(shelf(peq(peq(peq(x, 170, 5.0, 0.8), 2400, 7.0, 1.0), 900, -4.0, 0.9), 7600, -8.0, 'high'), 70, -3.0, 'low')   # velvet, dark, a violet presence


def _t(x):
    return V9.TONE['bln'](x)


def bln_tap(src='k_wood_light_1', s=0, chip='k_chip_lay_1', cs=-2, low='sine', f0=150, f1=76, seed=0, airy=-23):
    tr = smix((0, transient(src, s, 280, 12500, 6, -8, 0.08)), (0.002, transient(chip, cs, 300, 11000, 5, -7, 0.06), -6),
              (0, click(0.003, 3500, 14000, 1400 + seed), -17))
    x = smix((0, widen(tr, 0.3)), (0.001, body(low, f0, f1, 0.13, 0.032), -10), (0.004, air(0.09, 8000, 3200, 0.03, 2200, 1400 + seed), airy))
    return room(x, 0.07, 0.28, 1400 + seed)


def bln_move_self():
    return V9.cue(bln_tap('k_wood_light_1', 0, 'k_chip_lay_1', -2, 'sine', 150, 76, 1), UI_LUFS, 0.3)


def bln_move_opponent():
    x = bln_tap('k_chip_lay_3', 2, 'k_wood_light_4', -5, 'skin', 118, 60, 2, -21)
    x = smix((0, LP(x, 3200)), (0.001, body('skin', 150, 80, 0.12, 0.03), -4))   # rounder and lower than your own move
    return V9.cue(x, UI_LUFS - 0.5, 0.3)


def bln_capture():
    """a heavier wooden take, the taken piece knocked aside onto the felt."""
    tr = smix((0, transient('k_plank_3', 1, 220, 11000, 7, -6, 0.11)), (0, transient('k_punch_medium_0', -2, 180, 9000, 6, -8, 0.08), -9))
    aside = pan(HP(LP(cut(S('k_card_slide_2'), 0.16, 0.06), 7000), 600), -0.45)
    x = smix((0, widen(tr, 0.4)), (0.001, body('skin', 140, 70, 0.2, 0.04), -2), (0.06, aside, -12), (0, click(0.004, 3000, 14000, 1403), -14))
    x = shelf(peq(peq(x, 500, -5.0, 0.8), 1400, -7.0, 0.9), 3000, 9.0, 'high')   # a bright, dry wooden take (its own spectrum)
    return V9.cue(room(x, 0.09, 0.36, 1403), UI_LUFS + 0.5, 0.38)


def bln_move_check():
    """the click, then a short drawn breath of air and a low felt knock: the position just got strange."""
    pull = contour(HP(swell_rev('fs60027_swosh', -3, 0.22), 900), [(0, -30), (0.18, -2), (0.22, -40)])
    x = smix((0, bln_tap('k_wood_light_1', 1, 'k_chip_lay_1', 0, 'sine', 160, 80, 4)), (0.05, widen(pull, 0.6), -10),
             (0.24, transient('k_soft_medium_1', -3, 150, 6000, 6, -6, 0.1), -4), (0.242, body('felt', 110, 56, 0.2, 0.05), -5))
    return V9.cue(room(x, 0.1, 0.4, 1404), UI_LUFS + 0.5, 0.45)


def bln_castle():
    return V9.cue(V9.castle_of(bln_tap('k_wood_light_1', 0, 'k_chip_lay_1', -2, 'sine', 148, 74, 5),
                               bln_tap('k_wood_light_3', 1, 'k_chip_lay_3', -1, 'skin', 136, 70, 6), 'k_card_slide_2', -16), UI_LUFS, 0.4)


def _lyd(base=50, d=1.6, att=0.3, lpf=4800, close=3200, gains=None, sec=None):
    """the Blorne chord: a bowed root, fifth and raised fourth (a lydian colour that never resolves)."""
    notes = [base, base + 7, base + 12, base + 18, base + 19, base + 24]
    return pad(notes, d, attack=att, lpf=lpf, close=close, width=1.1, gains=gains or [0, -2, -2, -4, -6, -6],
               section=sec or ['cello', 'cello', 'cello', 'viola', 'viola', 'violin'])


def bln_promote():
    hit_ = bln_tap('k_wood_light_1', 2, 'k_chip_lay_1', 1, 'skin', 170, 86, 7, -20)
    rise = contour(pad([62, 69, 74, 80], 0.55, attack=0.12, lpf=5200, width=0.8, gains=[-2, -3, 0, -4], section=['viola', 'viola', 'violin', 'violin']),
                   [(0, -26), (0.32, 0), (0.55, -30)])
    return V9.cue(plate(smix((0, hit_), (0.06, rise, -3)), 0.08, 0.6, 7000, 0.01, 300, 1407), UI_LUFS + 0.5, 0.6)


def _ticks(n=6, gap=0.075, seed=0):
    """the wordmark's letters arriving one by one: tiny high card ticks, panned across."""
    parts = []
    for i in range(n):
        p = -0.6 + 1.2 * i / max(1, n - 1)
        parts.append((i * gap, pan(HP(transient('k_card_place_1', 6 + (i % 3), 1500, 15000, 6, -12, 0.03), 1800), p), -2 - (i % 2)))
    return smix(*parts)


def bln_start():
    """the title card (video 0:01.5-0:06): air is sucked in as the board blurs, the magenta disc lands on a soft low hit
    (timpani + felt), the Blorne chord swells under it, and six tiny ticks place the letters of the word. ~2.8 s."""
    pull = contour(HP(swell_rev('fs446010_backwoosh', 1, 0.62), 600), [(0, -30), (0.55, -1), (0.62, -40)])
    land = smix((0, drumhit('vs_timpani_lo', 3, 1.0, 800, 4, -3)), (0, thump(120, 60, 0.3, 0.09), -5),
                (0, transient('k_soft_heavy_0', -2, 120, 6000, 6, -5, 0.12), -6), (0, click(0.004, 3000, 13000, 1410), -16))
    chord = contour(_lyd(50, 2.2, 0.2, 4200, 2600), [(0, -16), (0.2, -2), (0.7, -8), (1.25, 0), (1.7, -6), (2.2, -20)])
    x = smix((0, widen(pull, 0.8), -4), (0.62, widen(land, 0.3), 1), (0.62, sub(52, 38, 0.2, 1.4, 0.5), -2), (0.64, chord, -6), (1.55, _ticks(6, 0.09, 1), -4))
    x = hall(x, 0.24, 2.2, 6000, 0.02, 200, 1411)
    x = _t(mbcomp(x, thr=(-16.0, -22.0, -26.0), ratio=(1.8, 2.0, 2.0)))
    return master(lead(x), ST_LUFS, 's', max_len=2.9)


def bln_victory():
    knock = bln_tap('k_wood_heavy_3', -2, 'k_chip_lay_3', -3, 'timp', 120, 62, 8)
    return V9.result([43, 50, 55, 59, 61, 67], 0.9, 2.2, 5200, 3600, ['cello', 'cello', 'cello', 'viola', 'viola', 'violin'],
                     [0, -1, -2, -3, -5, -5], knock, lufs=ST_LUFS, att=0.45, seed=1412)


def bln_defeat():
    fold = LP(cut(S('k_wood_heavy_1'), 0.4, 0.1), 2000)
    return V9.result([33, 40, 45, 51], 1.1, 2.6, 1100, 380, 'cello', [0, -1, -3, -4], fold, LP(HP(noise(1.6, 700.0, 4500.0, 1415), 900), 4200), -6,
                     lufs=ST_LUFS - 1, glide_=-3.0, att=0.55, seed=1413)


def bln_draw():
    two = smix((0, pan(bln_tap('k_plank_1', -2, 'k_chip_lay_1', -2, 'felt', 110, 58, 10), -0.5)),
               (0.8, pan(bln_tap('k_plank_3', -4, 'k_chip_lay_3', -3, 'felt', 104, 54, 11), 0.5), -3))
    return V9.result([45, 52, 57, 63], 1.3, 2.4, 2600, 1400, ['cello', 'cello', 'viola', 'viola'], [0, -3, -5, -7], two,
                     lufs=ST_LUFS - 1.5, att=0.9, pad_db=-8, hall_=(0.2, 1.8, 3500), seed=1414)


def bln_reveal():
    """the Blorne chip on the review card: a reversed swosh pulls in, a soft paper-and-felt hit, and the Blorne chord
    blooms high and wide, held open. ~1.9 s."""
    pull = contour(HP(swell_rev('fs60013_whoosh', -2, 0.36), 900), [(0, -30), (0.32, 0), (0.36, -40)])
    hit_ = smix((0, transient('k_book_close', -2, 220, 12000, 7, -5, 0.11)), (0, body('felt', 120, 60, 0.25, 0.06), -4),
                (0, thump(105, 54, 0.24, 0.08), -8), (0, click(0.005, 3000, 14000, 1420), -14))
    chord = contour(_lyd(57, 1.5, 0.12, 6200, 4400, [-2, -3, -2, -2, -5, 0], ['cello', 'viola', 'viola', 'violin', 'violin', 'violin']),
                    [(0, -16), (0.12, 0), (0.9, -2), (1.5, -18)])
    x = smix((0, widen(pull, 0.8), -6), (0.36, widen(hit_, 0.4)), (0.38, chord, -4))
    x = hall(x, 0.26, 2.4, 6500, 0.02, 200, 1421)
    x = _t(mbcomp(x, thr=(-15.0, -22.0, -26.0), ratio=(1.7, 2.0, 2.0)))
    return master(lead(x), ST_LUFS, 's', max_len=2.0)


def _breath(d, inhale, seed):
    """one breath: band-limited noise through a mouth-like formant pair, inhale rising and brighter, exhale falling."""
    n = noise(d, 300.0, 6000.0, seed)
    n = peq(peq(n, 1100 if inhale else 850, 7.0, 1.4), 2300 if inhale else 1700, 4.0, 1.2)
    n = shelf(n, 5000, -6.0 if inhale else -9.0, 'high')
    pts = [(0, -40), (d * 0.7, -2), (d, -40)] if inhale else [(0, -40), (d * 0.12, 0), (d * 0.55, -5), (d, -40)]
    return contour(n, pts)


def bln_breath():
    """the black screen (video 3:34-3:47, '[panting]'): heavy, fast breathing close to the mic in a dead room, four and
    a half breaths speeding up a little, with a low room rumble under it. ~2.7 s."""
    t, parts, i = 0.0, [], 0
    for k in range(9):
        inh = k % 2 == 0
        d = (0.30 if inh else 0.36) * (1.0 - 0.035 * k)
        parts.append((t, pan(_breath(d, inh, 1430 + k), -0.08 if inh else 0.08), -1.5 if inh else 0.0))
        t += d + (0.03 if inh else 0.07); i += 1
    rumble = contour(LP(noise(t + 0.3, 30.0, 220.0, 1439), 160), [(0, -40), (0.3, -24), (t, -26), (t + 0.3, -40)])
    x = smix(*parts, (0, rumble, -8))
    x = room(x, 0.05, 0.25, 1431)
    return master(lead(x), ST_LUFS - 2, 's', max_len=t + 0.4)


def bln_buzz():
    """the phone on wet concrete (video 3:43-3:49): two long vibrate pulses rattling the case against stone. ~1.7 s."""
    rng = np.random.default_rng(1440)
    def pulse(d):
        parts, t = [], 0.0
        while t < d:
            g = -4 - rng.random() * 5
            parts.append((t, LP(transient('k_chip_lay_1', -14 + rng.random() * 2, 120, 3200, 4, -10, 0.025), 2600), g))
            t += 1.0 / 31 + rng.random() * 0.004
        hum = contour(BP(noise(d, 120.0, 900.0, int(rng.integers(1, 9999))), 140, 520), [(0, -40), (0.04, -14), (d - 0.05, -14), (d, -40)])
        return smix(*parts, (0, hum))
    x = smix((0, pulse(0.62)), (0.95, pulse(0.62)))
    x = room(x, 0.06, 0.2, 1441)
    return master(lead(x), UI_LUFS - 1, 'm', max_len=1.75)


BOARD = {'game-start': bln_start, 'move-self': bln_move_self, 'move-opponent': bln_move_opponent, 'capture': bln_capture,
         'move-check': bln_move_check, 'castle': bln_castle, 'promote': bln_promote, 'victory': bln_victory,
         'defeat': bln_defeat, 'draw': bln_draw}
EXTRA = (('bln_reveal', bln_reveal), ('bln_breath', bln_breath), ('bln_buzz', bln_buzz))
