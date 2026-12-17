"""'trk' sound set (2026-12-17, Hark): Chess.com Made a NEW Move Type... (P5shB13fkR8), the Tricky move hunt.

Theme: a puzzle box. Board cues are dry and hollow: a woodblock-and-plank knock over a small latch click (a lock tumbler
turning), a cool airy top and a slightly nasal midrange (TONE 'trk'). The big moments hold the Tricky's question mark: a
bowed chord built of stacked fourths (suspended, no third), which sits open and never settles. The reveal is a latch
releasing under a rising quartal chord. CC0 sources from tools/sfx/sources only, nothing new added. No bells, chimes,
dings, glass, synth leads, chiptune or cartoon brass. Nobody has listened to these yet (agents can't): the owner should
judge them.
Imported by modes_v9.py: BOARD in SETS, EXTRA as the extra cue trk_reveal."""
import numpy as np
from synth import SR
from samples import S, pitch, rev, cut
from cine import smix, widen, pan, fade, air, thump, click, mbcomp, plate, room, master, peq, shelf, sub
from core import UI_LUFS, pad, transient, body
from events import clip, contour, LP, HP, BP, hall, drumhit, lead
from modes_v6 import noise, swell_rev, ST_LUFS
import modes_v9 as V9

V9.TONE['trk'] = lambda x: shelf(shelf(peq(peq(peq(x, 130, 3.0, 0.8), 1500, 4.5, 1.2), 3300, -4.0, 1.0), 8800, 2.5, 'high'), 60, -3.0, 'low')   # hollow, nasal, cool air on top


def _t(x):
    return V9.TONE['trk'](x)


def trk_tap(src='v_woodblock_pp', s=0, latch='k_metal_latch', ls=-6, low='skin', f0=190, f1=104, seed=0, airy=-24):
    tr = smix((0, transient(src, s, 240, 11000, 6, -8, 0.07)), (0.003, LP(transient(latch, ls, 200, 9000, 5, -9, 0.05), 5200), -9),
              (0, click(0.003, 4200, 15000, 1600 + seed), -18))
    x = smix((0, widen(tr, 0.25)), (0.001, body(low, f0, f1, 0.1, 0.028), -11), (0.004, air(0.08, 9500, 4200, 0.03, 2600, 1600 + seed), airy))
    return room(x, 0.05, 0.22, 1600 + seed)


def trk_move_self():
    return V9.cue(trk_tap('v_woodblock_pp', 0, 'k_metal_latch', -6, 'skin', 190, 104, 1), UI_LUFS, 0.28)


def trk_move_opponent():
    x = trk_tap('v_woodblock_mp', -2, 'k_ui_click_3', -4, 'skin', 150, 82, 2, -22)
    x = smix((0, LP(x, 3600)), (0.001, body('felt', 120, 70, 0.1, 0.03), -6))
    return V9.cue(x, UI_LUFS - 0.5, 0.28)


def trk_capture():
    """a heavier take: plank and woodblock together, then a small latch-click as the piece is set aside."""
    tr = smix((0, transient('k_plank_1', 0, 220, 10500, 7, -6, 0.1)), (0, transient('v_woodblock_mp', 2, 200, 9500, 6, -7, 0.08), -5),
              (0, click(0.004, 3600, 14000, 1603), -14))
    aside = pan(HP(LP(transient('k_metal_latch', -4, 180, 8000, 5, -9, 0.05), 6000), 700), 0.4)
    x = smix((0, widen(tr, 0.4)), (0.001, body('skin', 130, 66, 0.18, 0.04), -3), (0.09, aside, -9))
    x = shelf(peq(peq(x, 420, -4.0, 0.8), 1700, -5.0, 1.0), 3400, 7.0, 'high')
    return V9.cue(room(x, 0.07, 0.3, 1603), UI_LUFS + 0.5, 0.34)


def trk_move_check():
    """the knock, then a thin rising pull of air and a low wooden tick: the question is put to the king."""
    pull = contour(HP(swell_rev('fs60027_swosh', -4, 0.26), 1100), [(0, -32), (0.22, -2), (0.26, -40)])
    x = smix((0, trk_tap('v_woodblock_pp', 2, 'k_metal_latch', -3, 'skin', 200, 108, 4)), (0.04, widen(pull, 0.6), -11),
             (0.28, transient('v_woodblock_mp', -4, 140, 5800, 6, -6, 0.07), -4))
    return V9.cue(room(x, 0.07, 0.3, 1604), UI_LUFS + 0.5, 0.45)


def trk_castle():
    return V9.cue(V9.castle_of(trk_tap('v_woodblock_pp', 0, 'k_metal_latch', -7, 'skin', 186, 100, 5),
                               trk_tap('v_woodblock_mp', 1, 'k_ui_click_3', -5, 'skin', 160, 88, 6), 'k_cloth_3', -17), UI_LUFS, 0.4)


def _q(base=45, d=1.6, att=0.3, lpf=4600, close=3000, gains=None, sec=None):
    """the Tricky chord: stacked fourths, a bowed root, fourth, seventh and tenth with no third (suspended, unsettled)."""
    notes = [base, base + 5, base + 10, base + 15, base + 20]
    return pad(notes, d, attack=att, lpf=lpf, close=close, width=1.0, gains=gains or [0, -2, -3, -4, -6],
               section=sec or ['cello', 'cello', 'viola', 'viola', 'violin'])


def trk_promote():
    hit_ = trk_tap('v_woodblock_pp', 3, 'k_metal_latch', -2, 'skin', 210, 116, 7, -21)
    rise = contour(pad([60, 65, 70, 75], 0.5, attack=0.1, lpf=5000, width=0.8, gains=[-2, -3, 0, -4], section=['viola', 'viola', 'violin', 'violin']),
                   [(0, -26), (0.3, 0), (0.5, -30)])
    return V9.cue(plate(smix((0, hit_), (0.06, rise, -3)), 0.08, 0.6, 6500, 0.01, 300, 1607), UI_LUFS + 0.5, 0.58)


def trk_start():
    """the intro disc (0:04): a latch clicks open, air is drawn in as the board blurs, a hollow woodblock-and-skin hit as
    the disc lands, the quartal chord swells under it and a last small tick as it settles. ~2.6 s."""
    latch = smix((0, transient('k_metal_latch', 0, 220, 9500, 6, -6, 0.1)), (0, click(0.004, 3600, 14000, 1610), -12))
    pull = contour(HP(swell_rev('fs60013_whoosh', 0, 0.5), 800), [(0, -30), (0.46, -2), (0.5, -40)])
    land = smix((0, drumhit('v_framedrum_muted', 2, 0.9, 900, 4, -3)), (0, transient('v_woodblock_mp', 1, 160, 8000, 6, -5, 0.1), -4),
                (0, thump(112, 58, 0.26, 0.08), -6))
    chord = contour(_q(45, 2.0, 0.22, 4200, 2600), [(0, -16), (0.2, -2), (0.7, -8), (1.1, 0), (1.5, -7), (2.0, -20)])
    tick = pan(HP(transient('k_card_place_1', 6, 800, 13000, 6, -11, 0.03), 1600), 0.3)
    x = smix((0, latch, -4), (0.18, widen(pull, 0.8), -4), (0.68, widen(land, 0.3), 1), (0.68, sub(55, 40, 0.2, 1.4, 0.5), -3), (0.7, chord, -6), (1.9, tick, -5))
    x = hall(x, 0.22, 2.0, 5600, 0.02, 200, 1611)
    x = _t(mbcomp(x, thr=(-16.0, -22.0, -26.0), ratio=(1.8, 2.0, 2.0)))
    return master(lead(x), ST_LUFS, 's', max_len=2.7)


def trk_victory():
    knock = trk_tap('k_wood_heavy_3', -3, 'k_metal_latch', -4, 'timp', 130, 66, 8)
    return V9.result([38, 43, 48, 53, 60, 65], 0.8, 2.3, 4800, 3400, ['cello', 'cello', 'cello', 'viola', 'violin', 'violin'],
                     [0, -1, -2, -3, -5, -5], knock, lufs=ST_LUFS, att=0.4, seed=1612)


def trk_defeat():
    """a question left unanswered: two low woodblock knocks apart, then a bowed fourth that sinks slowly under a late
    cloth drag (a different shape from the other defeats: two events and a long late tail)."""
    k1 = pan(trk_tap('v_woodblock_mp', -3, 'k_metal_latch', -5, 'skin', 120, 64, 12), -0.3)
    k2 = pan(trk_tap('k_wood_heavy_1', -6, 'k_metal_latch', -6, 'felt', 96, 52, 13), 0.3)
    sink = contour(pad([40, 45, 50], 1.6, attack=0.7, lpf=1500, close=500, width=0.8, gains=[0, -2, -4], section=['cello', 'cello', 'viola'], glide_=-2.0),
                   [(0, -40), (0.5, -8), (0.9, 0), (1.6, -40)])
    drag = HP(LP(cut(S('k_cloth_3'), 0.4, 0.6), 1500), 300)
    x = smix((0, k1), (0.55, k2, -2), (0.5, sink, -6), (1.7, drag, -14))
    x = hall(x, 0.2, 2.0, 2600, 0.02, 160, 1615)
    x = _t(mbcomp(x, thr=(-15.0, -22.0, -26.0), ratio=(1.7, 2.0, 2.0)))
    return master(lead(x), ST_LUFS - 1, 's', max_len=3.0)


def trk_draw():
    two = smix((0, pan(trk_tap('v_woodblock_pp', -2, 'k_metal_latch', -6, 'felt', 140, 76, 10), -0.5)),
               (0.8, pan(trk_tap('v_woodblock_mp', -4, 'k_ui_click_3', -5, 'felt', 126, 70, 11), 0.5), -3))
    return V9.result([47, 52, 57, 62], 1.3, 2.4, 2400, 1300, ['cello', 'viola', 'viola', 'violin'], [0, -3, -5, -7], two,
                     lufs=ST_LUFS - 1.5, att=0.9, pad_db=-8, hall_=(0.2, 1.8, 3300), seed=1614)


def trk_reveal():
    """the Tricky row lights on the Game Review: a latch releases (metal click, a short slide), then a bowed quartal
    chord opens slowly upward over a muted frame-drum pulse, a held breath that ends on one soft wooden knock. ~2.2 s."""
    rel = smix((0, transient('k_metal_latch', 1, 240, 10000, 6, -5, 0.1)), (0.05, pan(HP(LP(cut(S('k_card_slide_2'), 0.14, 0.05), 7000), 900), -0.3), -12),
               (0, click(0.004, 3800, 14000, 1620), -12))
    pulse = smix((0, drumhit('v_framedrum_muted', 1, 0.7, 700, 4, -4)), (0.34, drumhit('v_framedrum_muted', 2, 0.6, 700, 4, -6), -3))
    chord = contour(_q(52, 1.9, 0.55, 5600, 3800, [-2, -3, -2, -3, 0], ['cello', 'viola', 'viola', 'violin', 'violin']),
                    [(0, -34), (0.5, -8), (1.1, 0), (1.5, -3), (1.9, -30)])
    knock = transient('v_woodblock_pp', 0, 160, 7000, 6, -6, 0.08)
    x = smix((0, rel, -3), (0.2, widen(pulse, 0.3), -4), (0.22, chord, -5), (1.62, knock, -5))
    x = hall(x, 0.18, 1.8, 5400, 0.02, 200, 1621)
    x = _t(mbcomp(x, thr=(-15.0, -22.0, -26.0), ratio=(1.7, 2.0, 2.0)))
    return master(lead(x), ST_LUFS, 's', max_len=2.3)


BOARD = {'game-start': trk_start, 'move-self': trk_move_self, 'move-opponent': trk_move_opponent, 'capture': trk_capture,
         'move-check': trk_move_check, 'castle': trk_castle, 'promote': trk_promote, 'victory': trk_victory,
         'defeat': trk_defeat, 'draw': trk_draw}
EXTRA = (('trk_reveal', trk_reveal),)
