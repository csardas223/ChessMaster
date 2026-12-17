"""v9 (2026-11-29, Hark): a sound identity of its own for each featured-era mode.

Owner (2026-11-29): "the last few modes you made, I noticed you kept using the same starting match sound and in
general all the sounds. Fix that."

Before v9 the newest modes (Sovereigns, SCP-4000, SCP-956) played the shared core set for everything, SCP-4975 and
All-Consuming Darkness played the shared horror family start/capture, and every mode played the same move / check /
castle / promote / result sounds. The horror cinema layer (js/fx/horror-cine.js) also put the same 'cine-hit' (the
shared explosion) under every horror intro and the same jumpscare under every loss scare.

v9 gives each featured-era mode (data/videos.json date >= FEATURED_ERA in test/mode-sounds.test.mjs) its own:
game start (bespoke; the three that already had a unique one keep it), move-self, move-opponent, capture,
move-check, castle, promote, victory, defeat, draw, and for the horror modes 'cine-hit' (the intro / key-capture
sting) and, where the mode has a loss scare, 'jumpscare'. Mode ability sounds are kept.

Rules (binding, same as v5-v8): modern cinematic; no bells, chimes, dings, glass, synth leads, chiptune or cartoon
brass; CC0 sources from tools/sfx/sources only (nothing new added; provenance in tools/sfx/sources.md), Sonniss GDC
and the Lichess sounds unused. Frequent cues stay crisp and short (<= ~0.4 s, UI_LUFS like the core set), starts and
results sit at ST_LUFS like the v6 mode starts, cine-hit / jumpscare at the shared explosion / jumpscare level
(they are played at reduced volume by horror-cine.js). True peak <= -1.5 dBTP via make_sfx.check + master().
Build: python3 tools/sfx/make_v9.py [name ...]  ->  OUT[name] (mp3, 160 kbps)
Gate:  python3 tools/sfx/v9_gate.py  (true peak, struck ring, near-duplicates vs every built sound)
Nobody has listened to these yet (agents can't): the owner should judge them.
"""
import numpy as np
from synth import SR, lp, hp, bp
from samples import S, pitch, glide, rev, cut
from cine import (smix, widen, pan, fade, trim, air, sub, subdrop, thump, click, shape, mbcomp, peq, shelf, sat,
                  sweep_lp, plate, room, master, riser)
from core import UI_LUFS, EV_LUFS, pad, transient, ui_hit, impact, body
from events import clip, contour, LP, HP, BP, hall, drumhit, lead, gap, bpsweep, panmove
from modes_v6 import noise, gate_stutter, creak, swell_rev, ST_LUFS

HIT_LUFS = EV_LUFS          # cine-hit: played at 0.22-0.45 volume by horror-cine.js, like the explosion it replaces
SCARE_LUFS = EV_LUFS        # jumpscare, like assets/sounds/jumpscare.wav


# each mode's tonal signature, applied to its board cues and result stings so a mode's set reads as one family and
# differs from every other set (and from the core set) by more than the near-duplicate spectrum margin (v9_gate.py)
TONE = {
    'sov': lambda x: shelf(shelf(peq(peq(x, 300, 4.0, 0.9), 2500, 4.0, 1.0), 6000, -6.0, 'high'), 90, -6.0, 'low'),  # lacquered wood, present
    's4k': lambda x: shelf(peq(x, 400, 4.0, 0.8), 3000, -7.0, 'high'),                                            # soft, woody, dull
    'pin': lambda x: shelf(shelf(peq(x, 700, 6.0, 0.8), 150, -6.0, 'low'), 5000, -6.0, 'high'),                    # hollow, boxy
    'crk': lambda x: peq(peq(shelf(x, 6000, 6.0, 'high'), 300, -5.0, 0.8), 1000, -3.0, 0.9),                       # gritty, thin
    'j11': lambda x: shelf(peq(peq(x, 1500, 3.0, 1.2), 4000, 6.0, 1.0), 250, -8.0, 'low'),                         # metallic, thin
    'sl': lambda x: shelf(shelf(peq(x, 250, 6.0, 0.8), 3000, -4.0, 'high'), 60, -6.0, 'low'),                      # muffled, close
    'dk': lambda x: shelf(peq(shelf(x, 70, 8.0, 'low'), 350, -6.0, 0.8), 700, -10.0, 'high'),                      # sub, black
    'wd': lambda x: shelf(shelf(peq(x, 1000, 5.0, 0.7), 120, -3.0, 'low'), 8000, -3.0, 'high'),                    # floorboards
    'bmh': lambda x: shelf(shelf(peq(peq(x, 3400, 6.5, 0.8), 450, -3.0, 0.8), 220, -8.0, 'low'), 9500, 4.0, 'high'),   # paper, bright, airy
    'jd': lambda x: shelf(shelf(peq(peq(x, 220, 3.0, 0.8), 2400, -4.5, 0.9), 5200, -9.0, 'high'), 55, -3.0, 'low'),      # flat, airless, beige room
    'nn': lambda x: shelf(shelf(peq(peq(x, 90, 5.0, 0.8), 1800, -5.0, 0.9), 4800, -10.0, 'high'), 40, 2.0, 'low'),      # a hollow chest, close, dark
    'alf': lambda x: shelf(shelf(peq(peq(x, 120, 7.0, 0.8), 900, -3.0, 0.9), 4200, -9.0, 'high'), 55, 1.0, 'low'),     # stone, heavy, slow
    'sgt': lambda x: shelf(shelf(peq(peq(x, 2200, 5.0, 0.9), 320, -6.0, 0.8), 7500, 3.0, 'high'), 100, -7.0, 'low'),    # dry, drilled, upright
    'si': lambda x: shelf(shelf(peq(peq(x, 1900, 5.0, 1.2), 650, -6.0, 0.8), 9000, 2.0, 'high'), 90, -5.0, 'low'),      # cold, exact, a little nasal
    'dm': lambda x: shelf(shelf(peq(peq(x, 130, 6.0, 0.8), 1100, -4.0, 0.8), 3600, -8.0, 'high'), 45, 0.0, 'low'),      # warm, pillowed, breath
    'sfe': lambda x: shelf(shelf(peq(peq(x, 2800, 4.0, 1.1), 480, -5.0, 0.9), 7000, -2.0, 'high'), 110, 2.0, 'low'),      # a counting machine: clipped, dry, a little metal
    'cml': lambda x: shelf(shelf(peq(peq(x, 150, 8.0, 0.8), 1400, -6.0, 0.9), 3800, -11.0, 'high'), 60, -2.0, 'low'),     # dry, sandy, warm hide
}


def _tone(x, depth=2):
    import sys
    name = sys._getframe(depth).f_code.co_name
    f = TONE.get(name.split('_')[0])
    return f(x) if f else x


def cue(x, lufs=UI_LUFS, d=0.4):
    return master(trim(_tone(x), d), lufs)


def hit2(src, semis, f0, f1, low, weight=0.0, bright=0.0, airy=0.0, d=0.15, seed=0, wide=0.35):
    return ui_hit(src, semis, f0, f1, weight, bright, airy, d, seed=seed, wide=wide, low=low)


def castle_of(a, b, slide_src='k_card_shove_2', slide_db=-14, gap_s=0.13):
    """two placements (king, then rook) with a short slide between them, built from the mode's own two move hits."""
    slide = hp(lp(cut(S(slide_src), 0.14, 0.06), 6000), 400)
    return smix((0, a), (0.03, pan(slide, 0.2), slide_db), (gap_s, b, -0.5))


def result(chord, up, d, lpf, close, sections, gains, knock, tail=None, tail_db=-12, lufs=ST_LUFS, att=0.3, glide_=0.0,
           seed=900, hall_=(0.22, 2.0, 4000), pad_db=-2):
    """a result sting: the mode's own knock, then a bowed string chord (swell, never struck) and an optional texture."""
    p = pad(chord, d, attack=att, lpf=lpf, close=close, width=1.0, gains=gains, section=sections, glide_=glide_)
    p = contour(p, [(0, -24), (up, 0), (d * 0.75, -2), (d, -16)])
    parts = [(0, knock), (0.12, p, pad_db)]
    if tail is not None:
        parts.append((0.05, tail, tail_db))
    x = hall(smix(*parts), hall_[0], hall_[1], hall_[2], 0.02, 160, seed)
    x = _tone(mbcomp(x, thr=(-15.0, -22.0, -26.0), ratio=(1.7, 2.0, 2.0)))
    return master(lead(x), lufs, 's', max_len=d + 0.5)


# ======================================================================= Sovereigns (Qkj02_53ZBk): Chess.com Xiangqi
# vs chess, a court of two kingdoms. Xiangqi discs are lacquered wooden discs: crisp clay-and-wood clacks on a tight
# bright room; the big moments are ceremonial (a staff struck on a stone floor, timpani, a bowed open-fifth swell).
def sov_disc(src='k_chip_lay_3', semis=-3, wood='k_wood_light_1', ws=0, f0=165, f1=82, low='sine', seed=0, bright=0.5):
    d = smix((0, transient(src, semis, 300, 13000, 6, -8, 0.07)), (0.002, transient(wood, ws, 250, 12000, 5, -6, 0.09), -3),
             (0, click(0.003, 4000, 15000, 300 + seed), -15))
    x = smix((0, widen(d, 0.35)), (0.001, body(low, f0, f1, 0.14, 0.03), -12), (0.004, air(0.1, 9500, 4000, 0.03, 2500, 300 + seed), -21))
    x = shelf(peq(x, 2400, 2.0, 0.9), 9000, bright, 'high')
    return plate(x, 0.07, 0.35, 8000, 0.006, 300, 300 + seed)


def sov_move_self():
    return cue(sov_disc('k_chip_lay_3', -3, 'k_wood_light_1', 0, 165, 82, 'sine', 1), UI_LUFS, 0.3)


def sov_move_opponent():
    return cue(sov_disc('k_chip_lay_1', -5, 'k_wood_light_3', -2, 140, 70, 'felt', 2, -0.5), UI_LUFS - 0.5, 0.3)


def sov_capture():
    """the taking disc lands hard, the taken one skids off the board to one side."""
    tr = smix((0, transient('k_chips_collide_2', -5, 400, 12000, 7, -6, 0.1)), (0.001, transient('k_wood_heavy_3', 2, 220, 11000, 6, -4, 0.14), -2),
              (0, transient('k_punch_medium_0', 0, 150, 8000, 6, -6, 0.1), -7))
    skid = pan(hp(lp(cut(S('k_card_slide_2'), 0.12, 0.05), 7000), 900), 0.55)
    knock = pan(transient('k_chip_lay_1', 4, 900, 14000, 5, -8, 0.06), 0.6)
    x = smix((0, widen(tr, 0.4)), (0.001, body('timp', d=0.28), -4), (0.03, skid, -12), (0.07, knock, -9),
             (0, click(0.004, 3000, 14000, 303), -13))
    x = plate(peq(x, 2600, 1.5, 0.9), 0.09, 0.45, 8000, 0.006, 300, 303)
    return cue(x, UI_LUFS + 0.5, 0.38)


def sov_move_check():
    """the herald: a short timpani roll snapped off on a disc strike, with a bowed open fifth that cuts (no brass)."""
    roll = contour(LP(clip('vs_timp_roll_hi', 0.2, 2), 2200), [(0, -16), (0.12, 0), (0.2, -30)])
    strike = smix((0, transient('k_chip_lay_3', -6, 250, 11000, 7, -5, 0.1)), (0.001, transient('fs348243_punch', 1, 150, 7000, 6, -6, 0.1), -6))
    fifth = shape(pad([50, 57, 62], 0.28, attack=0.015, lpf=3000, width=0.7, gains=[0, -2, -5]), 5.0, -2.0)
    x = smix((0, roll, -6), (0.06, widen(strike, 0.4)), (0.061, body('timp', d=0.25), -4), (0.064, fifth, -8))
    x = plate(shelf(x, 8000, -1.0, 'high'), 0.1, 0.5, 7000, 0.008, 250, 304)
    return cue(x, UI_LUFS + 0.5, 0.42)


def sov_castle():
    return cue(castle_of(sov_disc('k_chip_lay_3', -2, 'k_wood_light_1', 0, 160, 80, 'sine', 5), sov_disc('k_chip_lay_1', -1, 'k_wood_light_0', 1, 150, 76, 'skin', 6), 'k_card_slide_2'), UI_LUFS, 0.4)


def sov_promote():
    """a disc set down and raised in rank: the strike, then a quick bowed rise on a fifth (swelled, not struck)."""
    hit_ = sov_disc('k_chip_lay_3', -1, 'k_wood_light_0', 2, 175, 88, 'skin', 7, 1.0)
    rise = contour(pad([57, 64, 69], 0.32, attack=0.06, lpf=4200, width=0.8, gains=[0, -2, -4], section=['cello', 'cello', 'viola']), [(0, -20), (0.14, 0), (0.32, -30)])
    x = smix((0, hit_), (0.04, rise, -3))
    return cue(plate(x, 0.08, 0.6, 7000, 0.01, 300, 307), UI_LUFS + 0.5, 0.5)


def sov_staff(semis=-6, seed=0):
    """a ceremonial staff struck on a stone floor."""
    return smix((0, shape(clip('k_wood_heavy_1', 0.5, semis), 5, -2)), (0, LP(clip('fs743246_stone', 0.25, -4), 3000), -8),
                (0, drumhit('v_bassdrum', 0, 0.8, 350), -5), (0, click(0.005, 2000, 11000, 310 + seed), -14))


def sov_start():
    """the court assembles: the herald's staff strikes the stone floor three times (slowing), a timpani roll swells,
    and a bowed D open-fifth chord blooms into a major third under a wide hall. ~2.7 s."""
    staffs = smix((0, pan(sov_staff(-6, 1), -0.25)), (0.42, pan(sov_staff(-6.5, 2), 0.2), -1), (0.9, sov_staff(-7.5, 3), 1))
    roll = contour(LP(clip('vs_timp_roll_lo', 1.6, 0), 1400), [(0, -40), (0.6, -14), (1.15, -3), (1.3, -40)])
    chord = pad([38, 45, 50, 57, 62, 66], 1.9, attack=0.35, lpf=3200, close=2400, width=1.1, gains=[0, -1, -2, -3, -5, -8],
                section=['cello', 'cello', 'cello', 'cello', 'viola', 'viola'])
    chord = contour(chord, [(0, -22), (0.4, -3), (0.9, 0), (1.5, -2), (1.9, -14)])
    x = smix((0, staffs), (0.25, roll, -4), (1.25, chord, -3), (1.25, drumhit('vs_timpani_lo', 0, 1.4, 600, 4, -3), -4))
    x = hall(x, 0.24, 2.2, 5000, 0.02, 180, 311)
    x = mbcomp(x, thr=(-16.0, -22.0, -26.0), ratio=(1.8, 2.0, 2.0))
    return master(lead(x), ST_LUFS, 's', max_len=2.9)


def sov_victory():
    return result([43, 50, 55, 59, 62, 67], 1.0, 2.2, 3600, 5200, ['cello', 'cello', 'cello', 'cello', 'viola', 'viola'],
                  [0, -1, -2, -3, -4, -6], sov_staff(-5, 4), LP(clip('vs_timp_roll_hi', 1.2, 0), 2000), -9, att=0.25, seed=312)


def sov_defeat():
    return result([38, 45, 50, 53], 0.7, 2.4, 1500, 450, 'cello', [0, -2, -3, -5], LP(sov_staff(-9, 5), 1400),
                  LP(clip('vs_bassdrum_rub', 2.0), 300), -12, lufs=ST_LUFS - 1, glide_=-2.0, seed=313)


def sov_draw():
    knocks = smix((0, pan(sov_disc('k_chip_lay_3', -4, 'k_wood_heavy_3', 0, 140, 70, 'skin', 8), -0.45)),
                  (0.45, pan(sov_disc('k_chip_lay_3', -4, 'k_wood_heavy_3', 0, 140, 70, 'skin', 9), 0.45)))
    return result([50, 62, 69], 1.0, 2.0, 3400, 2400, ['cello', 'viola', 'viola'], [0, -2, -4], knocks,
                  lufs=ST_LUFS - 1, att=0.5, pad_db=-15, hall_=(0.1, 0.9, 5000), seed=314)


# ======================================================================= SCP-4000 (b2QHgQAQTp0): the nameless rabbit
# in the woods that steals identities. Soft padded footfalls, twigs, wind in the trees, whispery reversed breaths.
def s4k_step(src='k_footstep_carpet_2', s=-2, twig='k_wood_light_0', ts=3, low='felt', f0=120, f1=64, seed=0, wind=-20):
    tr = smix((0, transient(src, s, 160, 8000, 5, -6, 0.1)), (0.008, transient(twig, ts, 900, 12000, 6, -10, 0.04), -9))
    gust = contour(BP(cut(S('fs146932_wind', onset=False), 0.25, 0.1), 800, 6000), [(0, -30), (0.03, 0), (0.25, -40)])
    x = smix((0, widen(tr, 0.3)), (0.001, body(low, f0, f1, 0.14, 0.04), -8), (0.01, widen(gust, 0.8), wind))
    return room(shelf(x, 7000, -2.5, 'high'), 0.1, 0.45, 400 + seed)


def s4k_move_self():
    return cue(s4k_step('k_footstep_carpet_2', -2, 'k_wood_light_0', 3, 'sine', 130, 66, 1), UI_LUFS, 0.32)


def s4k_move_opponent():
    return cue(s4k_step('k_soft_medium_1', -3, 'k_wood_light_4', 1, 'felt', 110, 58, 2), UI_LUFS - 0.5, 0.32)


def s4k_capture():
    """something small is taken in the undergrowth: a heavy padded thump, a fur-and-leaf rustle, a gust."""
    tr = smix((0, transient('k_soft_heavy_0', -2, 120, 7000, 7, -5, 0.14)), (0, transient('k_punch_medium_0', -3, 150, 7000, 6, -6, 0.1), -5))
    rustle = HP(cut(S('k_cloth_2'), 0.2, 0.08), 1200)
    gust = contour(BP(cut(S('fs146932_wind', onset=False), 0.35, 0.15), 500, 5000), [(0, -30), (0.05, -2), (0.35, -40)])
    x = smix((0, widen(tr, 0.4)), (0.001, body('felt', d=0.25), -4), (0.03, pan(widen(rustle, 0.6), -0.3), -9), (0.04, widen(gust, 0.9), -12))
    return cue(room(shelf(x, 7000, -2, 'high'), 0.12, 0.5, 403), UI_LUFS + 0.5, 0.42)


def s4k_move_check():
    """it knows your name: a breath drawn in backwards into two low heartbeat thumps and a very low minor-second
    cello pinch, cut off."""
    breath = contour(HP(swell_rev('fs683101_whoosh', -4, 0.14), 1500), [(0, -24), (0.12, 0), (0.14, -40)])
    beat = smix((0, thump(78, 46, 0.14, 0.05, 2.0)), (0, transient('v_framedrum_muted', -4, 120, 3000, 5, -4, 0.1), -4))
    pinch = shape(pad([38, 39], 0.26, attack=0.015, lpf=1600, width=0.6), 5.0, -2.0)
    x = smix((0, widen(breath, 0.8), -10), (0.1, beat), (0.27, beat, -4), (0.1, pinch, -9))
    return cue(room(x, 0.12, 0.4, 404), UI_LUFS + 0.5, 0.45)


def s4k_castle():
    return cue(castle_of(s4k_step('k_footstep_carpet_2', -2, 'k_wood_light_0', 3, 'sine', 125, 64, 5), s4k_step('k_soft_medium_1', -1, 'k_wood_light_2', 2, 'felt', 115, 60, 6), 'k_cloth_4'), UI_LUFS, 0.4)


def s4k_promote():
    hit_ = s4k_step('k_footstep_carpet_2', 0, 'k_wood_light_0', 5, 'skin', 150, 80, 7, -16)
    lift = contour(BP(swell_rev('fs60013_whoosh', 2, 0.25), 1500, 9000), [(0, -30), (0.2, 0), (0.25, -40)])
    return cue(smix((0, hit_), (0.06, widen(lift, 0.9), -12)), UI_LUFS + 0.5, 0.42)


def s4k_whisper(d=1.0, seed=0):
    """breathy, syllable-like air (no voice): high-passed reversed whoosh chopped into irregular grains."""
    w = HP(swell_rev('fs683101_whoosh', -2, d), 1800)
    return gate_stutter(w, 7.0, 0.6, 0.45, 410 + seed, -26.0)


def s4k_start():
    """night in the woods: wind moves through the trees, a whisper passes from one ear to the other, one padded hop
    lands close, and a low cello cluster settles in. ~2.5 s."""
    wind = contour(BP(cut(S('fs146932_wind', onset=False), 2.5, 0.4), 250, 5000), [(0, -40), (0.6, -6), (1.6, -8), (2.5, -40)])
    wh = panmove(s4k_whisper(1.1, 1), -0.7, 0.7)
    hop = smix((0, transient('k_footstep_carpet_2', -4, 120, 6000, 6, -4, 0.14)), (0, thump(90, 50, 0.2, 0.06), -4))
    cl = contour(pad([36, 43, 44], 1.4, attack=0.3, lpf=900, width=0.8, gains=[0, -2, -4]), [(0, -24), (0.4, -2), (1.4, -22)])
    x = smix((0, widen(wind, 1.0), -4), (0.25, wh, -8), (1.15, hop, -2), (1.18, cl, -3))
    x = hall(x, 0.2, 1.9, 3200, 0.03, 150, 411)
    return master(lead(mbcomp(x)), ST_LUFS - 1, 's', max_len=2.6)


def s4k_victory():
    wind_out = contour(BP(cut(S('fs146932_wind', onset=False), 1.6, 0.5), 300, 4000), [(0, -6), (1.6, -40)])
    return result([41, 53, 60, 65, 69], 1.1, 2.2, 2800, 4200, ['cello', 'cello', 'cello', 'viola', 'viola'], [0, -1, -2, -4, -6],
                  s4k_step('k_soft_heavy_0', -2, 'k_wood_light_0', 2, 'felt', 110, 60, 8, -30), wind_out, -12, att=0.35, seed=412)


def s4k_defeat():
    return result([36, 43, 44, 48], 0.6, 2.4, 1300, 420, 'cello', [0, -2, -3, -6],
                  smix((0, thump(70, 40, 0.3, 0.1)), (0, transient('k_soft_heavy_0', -6, 100, 4000, 5, -2, 0.2), -2)),
                  s4k_whisper(1.6, 2), -10, lufs=ST_LUFS - 1, glide_=-2.0, seed=413)


def s4k_draw():
    two = smix((0, pan(s4k_step('k_soft_heavy_0', -3, 'k_wood_light_0', 1, 'felt', 110, 60, 9, -30), -0.45)),
               (0.5, pan(s4k_step('k_soft_heavy_0', -3, 'k_wood_light_0', 1, 'felt', 110, 60, 10, -30), 0.45)))
    return result([41, 48, 53], 1.0, 2.3, 1800, 1100, 'cello', [0, -2, -4], two,
                  BP(cut(S('fs146932_wind', onset=False), 1.8, 0.6), 300, 3000), -14, lufs=ST_LUFS - 1, att=0.5, pad_db=-9, hall_=(0.14, 1.2, 3000), seed=414)


def s4k_cine_hit():
    """the dossier sting: a reversed breath sucked in, then a heavy padded blow and a gust through the trees."""
    suck = contour(HP(swell_rev('fs683101_whoosh', -5, 0.3), 600), [(0, -30), (0.28, 0), (0.3, -40)])
    blow = smix((0, transient('k_soft_heavy_0', -5, 80, 6000, 7, -3, 0.3)), (0, impact(0.2, -0.5, True, 415, 0.9), -4))
    gust = contour(BP(cut(S('fs146932_wind', onset=False), 0.9, 0.4), 300, 5000), [(0, -20), (0.1, 0), (0.9, -40)])
    x = smix((0, widen(suck, 0.7), -6), (0.3, blow), (0.31, sub(58, 40, 0.15, 1.0, 0.4), -8), (0.33, widen(gust, 1.0), -10))
    return master(lead(hall(x, 0.18, 1.6, 3000, 0.02, 150, 415)), HIT_LUFS, 's', max_len=1.5)


def s4k_jumpscare():
    """it wears your face: a dry slap of air and fur, a choked gust and a low drop."""
    stab = smix((0, transient('k_punch_heavy_1', -3, 120, 9000, 8, -2, 0.25)), (0, BP(noise(0.35, 600, 7000, 416), 600, 7000), -6),
                (0, click(0.006, 1500, 9000, 416), -8))
    stab = contour(stab, [(0, 0), (0.18, -3), (0.35, -40)])
    gust = gate_stutter(BP(cut(S('fs146932_wind', onset=False), 0.8, 0.3), 400, 6000), 18, 0.55, 0.4, 417)
    x = smix((0, widen(stab, 0.8)), (0.05, gust, -4), (0.0, subdrop(70, 34, 1.0, 0.5), -5))
    return master(lead(hall(x, 0.12, 1.2, 3000, 0.01, 150, 416)), SCARE_LUFS, 's', max_len=1.3)


# ======================================================================= SCP-956 (agJbUnr6PCQ): the Pinata. A party
# gone wrong: papier-mache, crepe paper, a wooden bat; hollow knocks, never cartoonish (no squeaks, no toy sounds).
def pin_tap(src='k_card_place_1', s=0, wood='k_wood_light_2', ws=1, low='sine', f0=170, f1=88, seed=0, crinkle=-15):
    tr = smix((0, transient(src, s, 400, 12000, 6, -8, 0.06)), (0.002, transient(wood, ws, 250, 11000, 5, -6, 0.09), -2))
    cr = HP(cut(S('k_card_fan_1'), 0.09, 0.04), 3000)
    x = smix((0, widen(tr, 0.35)), (0.001, body(low, f0, f1, 0.13, 0.03), -10), (0.012, pan(cr, 0.25), crinkle))
    x = BP(x, 140, 11000)
    return room(peq(x, 900, 2.0, 1.0), 0.09, 0.32, 500 + seed)


def pin_move_self():
    return cue(pin_tap('k_card_place_1', 0, 'k_wood_light_2', 1, 'sine', 170, 88, 1), UI_LUFS, 0.3)


def pin_move_opponent():
    return cue(pin_tap('k_card_slide_2', -2, 'k_wood_light_4', -2, 'felt', 140, 72, 2, -18), UI_LUFS - 0.5, 0.3)


def pin_hollow(semis=-3, seed=0):
    """a hollow papier-mache knock: a heavy wooden hit band-passed into a boxy, hollow body."""
    return BP(smix((0, transient('k_wood_heavy_1', semis, 200, 8000, 7, -4, 0.2)), (0, transient('k_punch_medium_0', semis, 150, 7000, 6, -6, 0.1), -5)), 180, 3200)


def pin_capture():
    """the bat connects: a hollow papier-mache crack and a burst of crepe paper."""
    paper = HP(cut(S('k_book_flip_1'), 0.22, 0.1), 1500)
    x = smix((0, widen(pin_hollow(-3, 3), 0.4)), (0, click(0.004, 2500, 13000, 503), -12), (0.001, body('timp', d=0.25), -6),
             (0.02, pan(widen(paper, 0.7), 0.3), -9))
    return cue(room(peq(x, 600, 2.5, 1.0), 0.12, 0.4, 503), UI_LUFS + 0.5, 0.4)


def pin_move_check():
    """knock, knock: two hollow bat taps on the board, the second lower, over a dark felt thump."""
    a = pin_hollow(-4, 4)
    b = pin_hollow(-7, 5)
    x = smix((0, a), (0.13, b, -1), (0.13, thump(85, 50, 0.18, 0.06), -6), (0.13, LP(clip('vs_bassdrum_rub', 0.3, -2), 400), -10))
    return cue(room(x, 0.12, 0.45, 504), UI_LUFS + 0.5, 0.42)


def pin_castle():
    return cue(castle_of(pin_tap('k_card_place_1', 0, 'k_wood_light_2', 1, 'sine', 165, 85, 5), pin_tap('k_card_place_1', 1, 'k_wood_light_0', 2, 'skin', 150, 78, 6), 'k_card_shove_2'), UI_LUFS, 0.4)


def pin_promote():
    hit_ = pin_tap('k_card_place_1', 2, 'k_wood_light_0', 3, 'skin', 180, 92, 7, -12)
    flutter = gate_stutter(HP(cut(S('k_book_flip_3'), 0.3, 0.12), 1500), 22, 0.55, 0.4, 507)
    return cue(smix((0, hit_), (0.04, widen(flutter, 0.8), -12)), UI_LUFS + 0.5, 0.42)


def pin_start():
    """after the party: crepe paper stirs, the pinata's rope creaks as it turns, a wooden bat is dragged and tapped
    three times on the floor, then a hollow thud and a dark low swell. ~2.5 s."""
    rustle = contour(HP(cut(S('k_card_fan_1'), 0.6, 0.2), 1000), [(0, -30), (0.1, -4), (0.6, -40)])
    rope = creak(0.9, -4, 520)
    drag = contour(BP(cut(pitch(S('fs743246_stone'), -5), 0.5, 0.2), 300, 3000), [(0, -30), (0.15, -6), (0.5, -40)])
    taps = smix((0, pin_hollow(-6, 6)), (0.3, pin_hollow(-6.5, 7), -2), (0.52, pin_hollow(-7, 8), -3))
    low = contour(pad([38, 45, 46], 1.3, attack=0.3, lpf=900, width=0.8, gains=[0, -2, -5]), [(0, -24), (0.4, -2), (1.3, -22)])
    thud = smix((0, pin_hollow(-10, 9)), (0, thump(70, 42, 0.3, 0.1), -3))
    x = smix((0, widen(rustle, 0.7), -10), (0.15, pan(rope, -0.4), -8), (0.45, pan(drag, 0.3), -9), (0.6, taps, -4),
             (1.3, thud, -1), (1.32, low, -3))
    x = hall(x, 0.2, 1.8, 3500, 0.025, 160, 511)
    return master(lead(mbcomp(x)), ST_LUFS - 1, 's', max_len=2.6)


def pin_victory():
    confetti = HP(cut(S('k_book_flip_2'), 0.4, 0.2), 1500)
    return result([45, 52, 57, 61, 64], 1.0, 2.1, 3000, 4500, ['cello', 'cello', 'cello', 'cello', 'cello'], [0, -1, -2, -4, -5],
                  pin_hollow(-4, 10), widen(confetti, 0.9), -12, att=0.3, seed=512)


def pin_defeat():
    return result([40, 47, 48, 52], 0.6, 2.3, 1400, 420, 'cello', [0, -2, -4, -6], smix((0, pin_hollow(-11, 11)), (0, thump(65, 38, 0.3, 0.1), -3)),
                  creak(1.6, -8, 513), -12, lufs=ST_LUFS - 1, glide_=-2.0, seed=513)


def pin_draw():
    two = smix((0, pan(pin_hollow(-6, 12), -0.45)), (0.5, pan(pin_hollow(-6, 13), 0.45)))
    return result([45, 52, 57], 1.0, 2.2, 1900, 1200, 'cello', [0, -2, -4], two, lufs=ST_LUFS - 1, att=0.5, pad_db=-9, hall_=(0.14, 1.2, 3000), seed=514)


def pin_cine_hit():
    """the dossier sting: the bat comes down on papier-mache, paper bursts, a low body."""
    paper = HP(cut(S('k_book_flip_2'), 0.5, 0.2), 1200)
    x = smix((0, pin_hollow(-5, 14)), (0, impact(0.2, 0.0, True, 515, 0.9), -5), (0.01, widen(paper, 0.9), -9),
             (0.0, sub(60, 42, 0.12, 1.0, 0.35), -8))
    return master(lead(hall(x, 0.16, 1.4, 3500, 0.02, 150, 515)), HIT_LUFS, 's', max_len=1.3)


def pin_jumpscare():
    """the pinata swings in: a whoosh, a huge hollow crack and an explosion of paper, choked short."""
    sw = BP(cut(S('fs60027_swosh'), 0.18, 0.03), 400, 8000)
    crack = smix((0, pin_hollow(-2, 15)), (0, transient('k_punch_heavy_1', -2, 150, 9000, 8, -2, 0.2), -2), (0, click(0.006, 1500, 10000, 516), -8))
    paper = gate_stutter(HP(cut(S('k_book_flip_1'), 0.6, 0.2), 1200), 20, 0.6, 0.4, 516)
    x = smix((0, widen(sw, 0.6), -4), (0.15, widen(crack, 0.6)), (0.16, widen(paper, 0.9), -5), (0.15, subdrop(66, 34, 0.9, 0.45), -5))
    return master(lead(hall(x, 0.1, 1.0, 3500, 0.01, 150, 516)), SCARE_LUFS, 's', max_len=1.2)


# ======================================================================= SCP-4975 (HuZlhHnES7M): it is trying to crack
# you. Stone and fired clay (not glass): taps on stone, fractures, grit and debris trickling.
def crk_tap(s=3, wood='k_wood_light_1', ws=0, low='sine', f0=180, f1=90, seed=0, grit=-17):
    tr = smix((0, transient('fs743246_stone', s, 400, 12000, 7, -8, 0.06)), (0.002, transient(wood, ws, 300, 11000, 5, -6, 0.08), -4))
    gr = HP(cut(S('fs569746_gravel', onset=False), 0.1, 0.05), 2500)
    x = smix((0, widen(tr, 0.35)), (0.001, body(low, f0, f1, 0.13, 0.03), -17), (0.01, pan(gr, -0.2), grit + 3))
    return room(peq(x, 3500, 2.0, 1.0), 0.08, 0.3, 600 + seed)


def crk_move_self():
    return cue(crk_tap(3, 'k_wood_light_1', 0, 'sine', 180, 90, 1), UI_LUFS, 0.3)


def crk_move_opponent():
    return cue(crk_tap(-1, 'k_wood_light_3', -3, 'felt', 145, 72, 2, -19), UI_LUFS - 0.5, 0.3)


def crk_crack(s=0, d=0.18, seed=0):
    return smix((0, transient('fs743232_carve', s, 500, 12000, 8, -4, d)), (0, transient('k_mining_4', s - 2, 300, 10000, 6, -6, 0.1), -4),
                (0, click(0.004, 2500, 13000, 610 + seed), -12))


def crk_capture():
    """the piece cracks apart: a dry fracture, the low body of the stone, a trickle of debris."""
    deb = contour(HP(cut(S('fs560510_debris_b', onset=False), 0.3, 0.15), 1200), [(0, -30), (0.03, -4), (0.3, -40)])
    x = smix((0, widen(crk_crack(0, 0.2, 3), 0.4)), (0.001, body('timp', d=0.25), -13), (0.04, pan(widen(deb, 0.7), 0.3), -7))
    return cue(room(x, 0.1, 0.4, 603), UI_LUFS + 0.5, 0.42)


def crk_move_check():
    """a hairline crack runs under your king: a sharp split, a short stone groan, a dark skin thump."""
    groan = contour(BP(cut(pitch(S('fs743246_stone'), -9), 0.3, 0.12), 350, 2600), [(0, -20), (0.06, 0), (0.3, -40)])
    x = smix((0, widen(crk_crack(3, 0.12, 4), 0.4)), (0.001, thump(260, 150, 0.1, 0.03), -10), (0.03, groan, -5))
    x = shelf(x, 120, -8.0, 'low')
    return cue(room(x, 0.11, 0.4, 604), UI_LUFS + 0.5, 0.4)


def crk_castle():
    return cue(castle_of(crk_tap(3, 'k_wood_light_1', 0, 'sine', 175, 88, 5), crk_tap(4, 'k_wood_light_0', 1, 'skin', 160, 80, 6), 'fs569746_gravel', -4), UI_LUFS, 0.4)


def crk_promote():
    hit_ = crk_tap(5, 'k_wood_light_0', 2, 'skin', 190, 95, 7, -14)
    dust = contour(HP(cut(S('fs569746_gravel', onset=False), 0.3, 0.12), 3000), [(0, -30), (0.05, -4), (0.3, -40)])
    return cue(smix((0, hit_), (0.03, widen(dust, 0.8), -9)), UI_LUFS + 0.5, 0.42)


def crk_start():
    """the stone wakes: a slow structural groan, cracks spreading faster and faster across it, then one deep split
    with debris raining down and a low swell. ~2.5 s."""
    groan = creak(1.4, -11, 620)
    cracks = smix(*[(t, pan(crk_crack(-2 + i * 0.6, 0.1, 20 + i), (i % 3 - 1) * 0.5), -14 + i * 1.5)
                    for i, t in enumerate([0.25, 0.6, 0.85, 1.02, 1.13, 1.2])])
    split = smix((0, crk_crack(-5, 0.3, 30)), (0, impact(0.4, -0.3, True, 621, 1.0), -4), (0, subdrop(56, 34, 1.2, 0.6), -6))
    deb = contour(HP(cut(S('fs560510_debris_a', onset=False), 1.0, 0.4), 700), [(0, -30), (0.05, -4), (1.0, -40)])
    low = contour(pad([36, 43], 1.2, attack=0.3, lpf=800, width=0.7), [(0, -24), (0.4, -4), (1.2, -24)])
    x = smix((0, groan, -6), (0, cracks), (1.32, split, -1), (1.36, widen(deb, 0.9), -9), (1.4, low, -6))
    x = hall(x, 0.2, 1.8, 3500, 0.02, 150, 622)
    return master(lead(mbcomp(gap(x, 1.32, 0.04))), ST_LUFS - 1, 's', max_len=2.6)


def crk_victory():
    dust = HP(cut(S('fs569746_gravel', onset=False), 1.2, 0.5), 2500)
    return result([52, 59, 64, 68, 71, 76], 1.0, 2.2, 4500, 6500, ['cello', 'cello', 'cello', 'viola', 'viola', 'violin'], [0, -1, -2, -3, -4, -6],
                  crk_tap(0, 'k_wood_heavy_3', 0, 'timp', 150, 75, 8, -14), widen(dust, 0.9), -14, seed=623)


def crk_defeat():
    deb = HP(cut(S('fs560510_debris_b', onset=False), 1.2, 0.5), 800)
    return result([36, 43, 44, 48], 0.6, 2.3, 1300, 400, 'cello', [0, -2, -3, -6], smix((0, crk_crack(-6, 0.3, 9)), (0, thump(68, 38, 0.3, 0.1), -3)),
                  widen(deb, 0.9), -10, lufs=ST_LUFS - 1, glide_=-2.0, seed=624)


def crk_draw():
    two = smix((0, pan(crk_tap(-2, 'k_wood_heavy_3', 0, 'skin', 140, 70, 10), -0.45)), (0.5, pan(crk_tap(-2, 'k_wood_heavy_3', 0, 'skin', 140, 70, 11), 0.45)))
    return result([40, 47, 52], 1.0, 2.0, 1900, 1200, 'cello', [0, -2, -4], two, lufs=ST_LUFS - 1, att=0.5, pad_db=-15, hall_=(0.1, 0.9, 5000), seed=625)


def crk_cine_hit():
    """the dossier sting: a deep stone split with a rain of grit."""
    deb = HP(cut(S('fs560510_debris_a', onset=False), 0.7, 0.3), 800)
    x = smix((0, crk_crack(-4, 0.3, 12)), (0.03, crk_crack(-1, 0.2, 16), -4), (0, LP(impact(0.0, 0.5, False, 626, 0.6), 6000), -9),
             (0.03, widen(deb, 0.9), -5), (0, sub(55, 38, 0.12, 0.8, 0.3), -10))
    x = peq(peq(x, 5000, 4.0, 0.8), 350, -3.0, 0.8)
    return master(lead(hall(x, 0.16, 1.4, 3500, 0.02, 150, 626)), HIT_LUFS, 's', max_len=1.3)


def crk_jumpscare():
    """you crack: a violent multi-part fracture all at once, a burst of debris and a low drop, choked short."""
    burst = smix((0, crk_crack(-1, 0.25, 13)), (0.02, crk_crack(1, 0.2, 14), -2), (0.05, crk_crack(-3, 0.25, 15), -3),
                 (0, transient('k_punch_heavy_1', -2, 150, 9000, 8, -2, 0.2), -4))
    deb = gate_stutter(HP(cut(S('fs560510_debris_a', onset=False), 0.7, 0.3), 700), 20, 0.6, 0.4, 627)
    x = smix((0, widen(burst, 0.7)), (0.04, widen(deb, 0.9), -4), (0, subdrop(64, 32, 1.0, 0.5), -5))
    return master(lead(hall(x, 0.1, 1.0, 3500, 0.01, 150, 627)), SCARE_LUFS, 's', max_len=1.2)


# ======================================================================= Jupiter 2011 (Mg2Upjjo2yg): a spaceship hunt.
# Start / victory / defeat already are its own (j11_start / j11_launch / j11_lost). Board: latches, metal decking,
# a breath of pneumatic hiss; check is a hull clunk with two pressure pulses (no alarm tone).
def j11_hit(src='k_metal_click', s=-2, wood='k_wood_light_2', ws=-2, low='sine', f0=140, f1=70, seed=0, hiss=-18):
    tr = smix((0, transient(src, s, 500, 11000, 6, -10, 0.05)), (0.001, transient(wood, ws, 220, 10000, 5, -6, 0.09), -3))
    hs = contour(HP(noise(0.09, 3500, 12000, 700 + seed), 3500), [(0, -30), (0.01, 0), (0.09, -40)])
    x = smix((0, widen(tr, 0.35)), (0.001, body(low, f0 * 1.6, f1 * 1.6, 0.12, 0.025), -9), (0.02, widen(hs, 0.8), hiss))
    return room(shelf(x, 3000, 1.0, 'high'), 0.07, 0.22, 700 + seed)


def j11_move_self():
    return cue(j11_hit('k_metal_click', -2, 'k_wood_light_2', -2, 'sine', 140, 70, 1, -13), UI_LUFS, 0.3)


def j11_move_opponent():
    return cue(j11_hit('k_metal_latch', -7, 'k_wood_light_4', -4, 'felt', 120, 62, 2, -20), UI_LUFS - 0.5, 0.3)


def j11_capture():
    """caught: a heavy latch slams on metal decking with a pressure hiss venting."""
    tr = smix((0, transient('k_metal_latch', -4, 200, 10000, 7, -5, 0.15)), (0, transient('k_punch_heavy_1', -2, 120, 8000, 6, -5, 0.12), -4))
    vent = contour(HP(noise(0.3, 2000, 12000, 703), 2000), [(0, -30), (0.02, -2), (0.3, -40)])
    x = smix((0, widen(tr, 0.4)), (0.001, body('timp', d=0.25), -5), (0.03, widen(vent, 0.9), -13), (0, click(0.004, 3000, 13000, 703), -13))
    return cue(room(x, 0.1, 0.3, 703), UI_LUFS + 0.5, 0.4)


def j11_move_check():
    """spotted: a hull clunk with two quick pressure pulses of filtered air (no alarm tone)."""
    clunk = smix((0, transient('k_metal_latch', -8, 300, 9000, 7, -4, 0.15)), (0.001, body('skin', d=0.25), -10))
    def pulse(seed):
        return contour(BP(noise(0.08, 600, 5000, seed), 700, 4000), [(0, -30), (0.01, 0), (0.08, -40)])
    x = smix((0, widen(clunk, 0.35)), (0.08, pulse(704), -6), (0.19, pulse(705), -8), (0.01, thump(190, 120, 0.12, 0.04), -9))
    return cue(room(x, 0.1, 0.3, 704), UI_LUFS + 0.5, 0.4)


def j11_castle():
    return cue(castle_of(j11_hit('k_metal_click', -2, 'k_wood_light_2', -2, 'sine', 140, 70, 5, -10), j11_hit('k_metal_click', 0, 'k_wood_light_0', 0, 'felt', 130, 66, 6, -10), 'k_draw_knife_1', -5), UI_LUFS, 0.4)


def j11_promote():
    hit_ = j11_hit('k_metal_click', 1, 'k_wood_light_0', 1, 'skin', 160, 80, 7, -9)
    servo = contour(BP(riser(0.25, 800, 5000, 1.5, -40, 0.6, 0.6, 0, 707), 600, 6000), [(0, -30), (0.2, 0), (0.25, -40)])
    return cue(smix((0, hit_), (0.04, servo, -7)), UI_LUFS + 0.5, 0.4)


def j11_draw():
    two = smix((0, pan(j11_hit('k_soft_heavy_0', -4, 'k_soft_medium_1', 0, 'felt', 120, 60, 8, -8), -0.45)),
               (0.5, pan(j11_hit('k_soft_heavy_0', -4, 'k_soft_medium_1', 0, 'felt', 120, 60, 9, -8), 0.45)))
    hum = contour(LP(noise(2.0, 30, 300, 708), 180), [(0, -40), (0.5, -8), (1.6, -8), (2.0, -40)])
    return result([38, 45, 50], 1.0, 2.2, 1800, 1100, 'cello', [0, -2, -4], two, hum, -6, lufs=ST_LUFS - 1, att=0.5, pad_db=-12, hall_=(0.14, 1.2, 3000), seed=708)


# ======================================================================= SCP-2774 (JUlTxosCXuk): inside your head.
# Start already its own (s2774_start). Board: muffled and close, as if heard from inside the skull; heartbeat check.
def sl_tap(src='k_soft_medium_1', s=-1, wood='k_wood_light_2', ws=-4, low='sine', f0=110, f1=58, seed=0, lpf=3200):
    tr = smix((0, transient(src, s, 140, 8000, 6, -6, 0.1)), (0.002, transient(wood, ws, 200, 9000, 5, -6, 0.08), -4))
    x = smix((0, widen(tr, 0.2)), (0.001, body(low, f0, f1, 0.16, 0.045), -7))
    x = LP(x, lpf)
    return room(peq(x, 250, 2.0, 0.9), 0.14, 0.15, 800 + seed)


def sl_move_self():
    return cue(sl_tap('k_soft_medium_1', -1, 'k_wood_light_2', -4, 'sine', 110, 58, 1, 3400), UI_LUFS, 0.3)


def sl_move_opponent():
    return cue(sl_tap('k_soft_heavy_0', -3, 'k_wood_light_4', -6, 'felt', 95, 52, 2, 2600), UI_LUFS - 0.5, 0.3)


def sl_capture():
    """taken from inside: a short inward pull of air, then a heavy muffled thud close to the ear."""
    pull = contour(LP(swell_rev('fs60013_whoosh', -8, 0.07), 3000), [(0, -24), (0.06, 0), (0.07, -40)])
    thud = smix((0, transient('k_soft_heavy_0', -4, 90, 6000, 7, -4, 0.2)), (0, transient('k_punch_medium_0', -5, 100, 5000, 6, -6, 0.1), -5))
    x = smix((0, widen(pull, 0.6), -8), (0.04, LP(thud, 3200)), (0.041, body('felt', d=0.28), -3), (0.041, thump(70, 42, 0.22, 0.07), -6))
    return cue(room(x, 0.15, 0.18, 803), UI_LUFS + 0.5, 0.42)


def sl_move_check():
    """your pulse, heard from inside: lub-dub, low-passed, with a faint low cello pressure under it."""
    def beat(f0, seed):
        return LP(smix((0, thump(f0, f0 * 0.6, 0.14, 0.05, 2.2)), (0, transient('v_framedrum_muted', -6, 80, 2000, 5, -4, 0.1), -6)), 1500)
    press = contour(pad([36, 37], 0.4, attack=0.06, lpf=700, width=0.5), [(0, -20), (0.15, 0), (0.4, -30)])
    x = smix((0, beat(72, 804)), (0.17, beat(62, 805), -3), (0, press, -12))
    return cue(room(x, 0.12, 0.15, 804), UI_LUFS + 0.5, 0.42)


def sl_castle():
    return cue(castle_of(sl_tap('k_soft_medium_1', -1, 'k_wood_light_2', -4, 'sine', 110, 58, 5), sl_tap('k_soft_medium_1', 0, 'k_wood_light_0', -3, 'skin', 105, 56, 6), 'k_cloth_3', -16), UI_LUFS, 0.4)


def sl_promote():
    hit_ = sl_tap('k_soft_medium_1', 1, 'k_wood_light_0', -2, 'skin', 125, 64, 7, 4000)
    swell = contour(LP(swell_rev('fs683101_whoosh', -3, 0.3), 4500), [(0, -30), (0.25, 0), (0.3, -40)])
    return cue(smix((0, hit_), (0.02, widen(swell, 0.7), -12)), UI_LUFS + 0.5, 0.42)


def sl_victory():
    clear = widen(air(1.2, 9000, 4000, 0.4, 3000, 812, 1.0), 1.0)
    return result([41, 48, 53, 57, 60, 65], 1.1, 2.2, 1800, 5200, ['cello', 'cello', 'cello', 'cello', 'cello', 'viola'],
                  [0, -1, -2, -3, -5, -7], LP(sl_tap('k_soft_heavy_0', -2, 'k_wood_heavy_3', 0, 'timp', 100, 55, 8, 3000), 3000),
                  clear, -16, att=0.35, seed=812)


def sl_defeat():
    hb = smix(*[(i * 0.55, LP(thump(66 - i * 3, 40, 0.16, 0.05, 2.2), 900), -i * 3) for i in range(4)])
    return result([36, 37, 43, 44], 0.5, 2.4, 900, 300, 'cello', [0, -2, -3, -6], LP(sl_tap('k_soft_heavy_0', -6, 'k_wood_heavy_3', -4, 'felt', 80, 45, 9, 1500), 1500),
                  hb, -6, lufs=ST_LUFS - 1, glide_=-1.0, seed=813)


def sl_draw():
    two = smix((0, pan(sl_tap('k_soft_heavy_0', -3, 'k_wood_heavy_3', -2, 'skin', 95, 52, 10), -0.4)), (0.5, pan(sl_tap('k_soft_heavy_0', -3, 'k_wood_heavy_3', -2, 'skin', 95, 52, 11), 0.4)))
    return result([36, 43, 48], 1.0, 2.2, 1300, 900, 'cello', [0, -2, -4], two, lufs=ST_LUFS - 1, att=0.5, pad_db=-9, hall_=(0.14, 1.2, 3000), seed=814)


def sl_cine_hit():
    """the dossier sting: pressure builds inside the head and releases on a heavy muffled blow."""
    pr = contour(LP(swell_rev('fs60013_whoosh', -9, 0.35), 2500), [(0, -30), (0.33, 0), (0.35, -40)])
    blow = LP(smix((0, transient('k_soft_heavy_0', -6, 70, 5000, 7, -3, 0.3)), (0, impact(0.3, -0.6, True, 815, 0.9), -4)), 3000)
    x = smix((0, widen(pr, 0.5), -5), (0.35, blow), (0.35, sub(52, 36, 0.15, 1.1, 0.45), -7))
    return master(lead(hall(x, 0.14, 1.4, 2500, 0.02, 150, 815)), HIT_LUFS, 's', max_len=1.5)


def sl_jumpscare():
    """it takes over: a snap inside the skull, a smear of broken static and a low drop."""
    snap = smix((0, transient('k_punch_heavy_1', -4, 100, 7000, 8, -2, 0.2)), (0, click(0.006, 1200, 8000, 816), -6))
    stat = gate_stutter(BP(noise(0.7, 500, 6000, 816), 500, 6000), 30, 0.5, 0.5, 817)
    x = smix((0, widen(LP(snap, 5000), 0.6)), (0.02, widen(contour(stat, [(0, 0), (0.7, -30)]), 0.9), -3), (0, subdrop(62, 30, 1.0, 0.5), -8))
    x = shelf(peq(x, 1500, 4.0, 0.8), 80, -3.0, 'low')
    return master(lead(hall(x, 0.1, 1.0, 3000, 0.01, 150, 816)), SCARE_LUFS, 's', max_len=1.2)


# ======================================================================= All-Consuming Darkness (BYg7rV53WrM): the
# void. Start is its own dark_start.wav (built in v6, unwired by the 2026-11-26 site-accuracy pass; wired again here).
# Board: dark and hollow, every placement sinks into a long low tail; the consume (capture) is swallowed.
def dk_tap(src='k_wood_light_0', s=-5, low='sine', f0=100, f1=50, seed=0, lpf=2600, tail=-14):
    tr = transient(src, s, 150, 9000, 6, -6, 0.1)
    dark = contour(LP(noise(0.3, 30, 400, 900 + seed), 250), [(0, -30), (0.02, 0), (0.3, -40)])
    x = smix((0, widen(LP(tr, lpf), 0.4)), (0.001, body(low, f0, f1, 0.18, 0.05), -7), (0.01, widen(dark, 0.9), tail))
    return plate(x, 0.12, 0.9, 2500, 0.01, 150, 900 + seed)


def dk_move_self():
    return cue(dk_tap('k_wood_light_0', -5, 'sine', 100, 50, 1, 2800), UI_LUFS, 0.38)


def dk_move_opponent():
    return cue(dk_tap('k_wood_medium_0', -6, 'felt', 90, 46, 2, 2200), UI_LUFS - 0.5, 0.38)


def dk_capture():
    """swallowed: a soft heavy blow, and the sound is pulled down into the dark (a closing filter, a sub)."""
    hit_ = smix((0, transient('k_soft_heavy_0', -6, 90, 7000, 7, -4, 0.18)), (0, transient('k_wood_heavy_3', -5, 150, 6000, 6, -6, 0.1), -4))
    down = sweep_lp(widen(noise(0.35, 60, 4000, 903), 0.9), 3000, 120, 0.8)
    down = contour(down, [(0, -30), (0.02, 0), (0.35, -40)])
    x = smix((0, widen(hit_, 0.4)), (0.001, thump(80, 38, 0.3, 0.09), -5), (0.01, down, -10))
    return cue(plate(x, 0.12, 0.9, 2500, 0.01, 150, 903), UI_LUFS + 0.5, 0.42)


def dk_move_check():
    """the dark leans in: a deep sub pulse under a muffled frame drum, then nothing."""
    x = smix((0, LP(transient('v_framedrum_muted', -5, 80, 2500, 6, -4, 0.12), 2000)), (0, subdrop(64, 36, 0.4, 0.15), -4),
             (0.02, contour(LP(swell_rev('fs60013_whoosh', -11, 0.3), 1200), [(0, -30), (0.25, -6), (0.3, -40)]), -10))
    return cue(plate(x, 0.12, 0.9, 2200, 0.01, 150, 904), UI_LUFS + 0.5, 0.42)


def dk_castle():
    return cue(castle_of(dk_tap('k_wood_light_0', -5, 'sine', 100, 50, 5, 2800, -18), dk_tap('k_wood_light_0', -4, 'skin', 95, 48, 6, 2800), 'k_cloth_2', -16), UI_LUFS, 0.45)


def dk_promote():
    hit_ = dk_tap('k_wood_light_0', -3, 'skin', 115, 58, 7, 3400, -18)
    glow = contour(BP(riser(0.3, 300, 3000, 1.6, -40, 0.7, 0.5, 0, 907), 200, 3500), [(0, -30), (0.25, 0), (0.3, -40)])
    return cue(smix((0, hit_), (0.03, glow, -12)), UI_LUFS + 0.5, 0.45)


def dk_victory():
    dawn = widen(air(1.2, 10000, 5000, 0.5, 3500, 912, 1.0), 1.0)
    return result([40, 47, 52, 59, 64], 1.3, 2.3, 1500, 5000, ['cello', 'cello', 'cello', 'cello', 'cello'], [0, -1, -2, -4, -6],
                  dk_tap('k_wood_heavy_3', -4, 'timp', 100, 50, 8, 3500, -16), dawn, -14, att=0.45, seed=912)


def dk_defeat():
    return result([33, 40, 41], 0.5, 2.5, 700, 200, 'cello', [0, -2, -4], smix((0, subdrop(56, 28, 1.6, 0.8)), (0, LP(clip('vs_bassdrum_rub', 1.5, -5), 300), -2)),
                  LP(noise(2.4, 30, 300, 913), 200), -6, lufs=ST_LUFS - 1, glide_=-3.0, seed=913)


def dk_draw():
    two = smix((0, pan(dk_tap('k_wood_heavy_3', -6, 'skin', 90, 46, 10, 2200), -0.45)), (0.5, pan(dk_tap('k_wood_heavy_3', -6, 'skin', 90, 46, 11, 2200), 0.45)))
    return result([33, 40, 45], 1.0, 2.3, 1000, 700, 'cello', [0, -2, -4], two, lufs=ST_LUFS - 1, att=0.5, pad_db=-9, hall_=(0.14, 1.2, 3000), seed=914)


def dk_cine_hit():
    """the trailer sting: the dark breathes in and lands on a deep, swallowed boom."""
    br = contour(LP(swell_rev('fs60013_whoosh', -12, 0.4), 1500), [(0, -30), (0.38, 0), (0.4, -40)])
    boom = smix((0, LP(impact(0.5, -0.8, True, 915, 1.1), 2200)), (0, subdrop(58, 30, 1.3, 0.7), -2))
    x = smix((0, widen(br, 0.7), -5), (0.4, boom))
    return master(lead(hall(x, 0.2, 2.0, 1800, 0.03, 120, 915)), HIT_LUFS, 's', max_len=1.7)


def dk_jumpscare():
    """the void opens: a wide black roar of filtered noise and sub that slams in and closes."""
    roar = contour(sweep_lp(widen(noise(1.0, 40, 6000, 916), 1.0), 5000, 150, 0.7), [(0, 0), (0.15, -2), (1.0, -40)])
    slam = smix((0, transient('k_punch_heavy_1', -6, 80, 6000, 8, -2, 0.25)), (0, click(0.006, 800, 6000, 916), -8))
    x = smix((0, widen(slam, 0.6)), (0, roar, -3), (0, subdrop(58, 26, 1.1, 0.6), -2))
    return master(lead(hall(x, 0.14, 1.4, 2000, 0.01, 120, 916)), SCARE_LUFS, 's', max_len=1.3)


# ======================================================================= Waldo (gHAmif0TenY): hide and seek in a
# creaking house. Start is its own (waldo_start); its loss scare is its own (waldo_found = 'jumpscare').
def wd_step(src='k_footstep_wood_1', s=1, wood='k_wood_light_1', ws=0, low='sine', f0=150, f1=74, seed=0, creak_db=None):
    tr = smix((0, transient(src, s, 200, 10000, 6, -6, 0.09)), (0.002, transient(wood, ws, 250, 11000, 5, -6, 0.08), -5))
    parts = [(0, widen(tr, 0.35)), (0.001, body(low, f0 * 1.4, f1 * 1.4, 0.13, 0.03), -10)]
    if creak_db is not None:
        parts.append((0.03, BP(cut(pitch(S('k_plank_1'), -3), 0.18, 0.08), 300, 4000), creak_db))
    return room(smix(*parts), 0.1, 0.38, 1000 + seed)


def wd_move_self():
    return cue(wd_step('k_footstep_wood_1', 1, 'k_wood_light_1', 0, 'sine', 150, 74, 1), UI_LUFS, 0.3)


def wd_move_opponent():
    return cue(wd_step('k_footstep_wood_1', -2, 'k_wood_light_4', -2, 'felt', 125, 64, 2, -15), UI_LUFS - 0.5, 0.34)


def wd_capture():
    """found one: a door slammed short with a floorboard knock."""
    door = shape(clip('k_door_close_1', 0.25, 0), 7, -6)
    x = smix((0, widen(door, 0.4)), (0, transient('k_plank_3', 0, 200, 9000, 6, -6, 0.12), -4), (0.001, body('timp', d=0.25), -6),
             (0, click(0.004, 2500, 12000, 1003), -13))
    return cue(room(x, 0.12, 0.42, 1003), UI_LUFS + 0.5, 0.4)


def wd_move_check():
    """he's close: two quick running steps on boards and a creak, over a low skin thump."""
    x = smix((0, wd_step('k_footstep_wood_1', 0, 'k_wood_light_2', 0, 'skin', 120, 62, 4)), (0.1, wd_step('k_footstep_wood_1', -1.5, 'k_wood_light_4', 0, 'skin', 110, 58, 5), -1),
             (0.14, BP(cut(pitch(S('k_plank_1'), -5), 0.22, 0.1), 250, 3000), -6), (0.1, thump(78, 46, 0.2, 0.07), -7))
    return cue(room(x, 0.1, 0.4, 1004), UI_LUFS + 0.5, 0.42)


def wd_castle():
    return cue(castle_of(wd_step('k_footstep_wood_1', 1, 'k_wood_light_1', 0, 'sine', 148, 74, 5), wd_step('k_footstep_wood_1', 2, 'k_wood_light_0', 1, 'skin', 140, 70, 6), 'k_plank_3', -16), UI_LUFS, 0.4)


def wd_promote():
    hit_ = wd_step('k_footstep_wood_1', 3, 'k_wood_light_0', 2, 'felt', 165, 84, 7, -9)
    latch = transient('k_metal_latch', 2, 800, 10000, 5, -10, 0.05)
    creak_up = BP(cut(pitch(S('k_plank_1'), 2), 0.2, 0.08), 400, 5000)
    return cue(smix((0, hit_), (0.06, pan(latch, 0.3), -12), (0.08, creak_up, -7)), UI_LUFS + 0.5, 0.42)


def wd_victory():
    return result([43, 50, 55, 59, 62], 1.0, 2.1, 3000, 4500, ['cello', 'cello', 'cello', 'cello', 'viola'], [0, -1, -2, -4, -6],
                  wd_step('k_footstep_wood_1', -1, 'k_wood_heavy_3', 0, 'timp', 130, 66, 8), seed=1012)


def wd_defeat():
    door = LP(clip('k_door_close_1', 0.6, -4), 2500)
    steps = smix(*[(i * 0.16, pan(LP(transient('k_footstep_wood_1', -2, 200, 6000, 3, -4, 0.1), 3000), 0.5 - i * 0.25), -4 - i * 3) for i in range(4)])
    return result([38, 45, 46, 50], 0.6, 2.3, 1400, 420, 'cello', [0, -2, -4, -6], door, steps, -6, lufs=ST_LUFS - 1, glide_=-2.0, seed=1013)


def wd_draw():
    two = smix((0, pan(wd_step('k_footstep_wood_1', -2, 'k_wood_heavy_3', 0, 'skin', 120, 60, 10), -0.45)), (0.5, pan(wd_step('k_footstep_wood_1', -2, 'k_wood_heavy_3', 0, 'skin', 120, 60, 11), 0.45)))
    return result([43, 50, 55], 1.0, 2.2, 1900, 1200, 'cello', [0, -2, -4], two, lufs=ST_LUFS - 1, att=0.5, pad_db=-9, hall_=(0.14, 1.2, 3000), seed=1014)


def wd_cine_hit():
    """the trailer sting: a door slams somewhere in the house, a low boom rolls through the floor."""
    door = shape(clip('k_door_close_1', 0.6, -3), 6, -3)
    boards = BP(cut(pitch(S('k_plank_1'), -6), 0.5, 0.2), 200, 3000)
    x = smix((0, widen(door, 0.5)), (0, transient('k_wood_heavy_3', -4, 150, 8000, 6, -3, 0.25), -4), (0.05, boards, -8),
             (0, thump(150, 90, 0.2, 0.06), -10))
    x = shelf(peq(x, 1200, 5.0, 0.9), 100, -6.0, 'low')
    return master(lead(hall(x, 0.22, 1.6, 4000, 0.02, 150, 1015)), HIT_LUFS, 's', max_len=1.4)


# ======================================================================= Brilliant Move Hunt (3eP9gACPu-E): "Chess, But
# It's BIG NEWS" - an announcement on a birthday. A bright press room: crisp paper (a newspaper snapped open, cards set
# down), camera shutter clicks, a burst of paper confetti; the big moments are a bowed major swell with violins on top
# (swelled, never struck) over a timpani. Board cues stay Chess.com-crisp.
def bmh_tap(src='k_card_place_1', s=0, paper='k_book_place_1', ps=2, low='sine', f0=170, f1=86, seed=0, airy=-20):
    tr = smix((0, transient(src, s, 300, 13000, 6, -8, 0.07)), (0.002, transient(paper, ps, 250, 12000, 5, -6, 0.08), -5),
              (0, click(0.003, 4500, 15000, 1100 + seed), -16))
    x = smix((0, widen(tr, 0.35)), (0.001, body(low, f0, f1, 0.13, 0.03), -11), (0.004, air(0.1, 9500, 4000, 0.03, 2500, 1100 + seed), airy))
    return room(x, 0.08, 0.32, 1100 + seed)


def bmh_move_self():
    return cue(bmh_tap('k_card_place_1', 0, 'k_book_place_1', 2, 'sine', 170, 86, 1), UI_LUFS, 0.3)


def bmh_move_opponent():
    return cue(bmh_tap('k_book_place_1', -2, 'k_card_place_1', -3, 'felt', 140, 72, 2, -24), UI_LUFS - 0.5, 0.3)


def bmh_capture():
    """a page slapped shut on the taken piece, a paper flick off to the side."""
    tr = smix((0, transient('k_book_close', -1, 280, 12000, 7, -6, 0.12)), (0, transient('k_punch_medium_0', 1, 150, 8000, 6, -6, 0.1), -8))
    flick = pan(hp(lp(cut(S('k_card_shove_2'), 0.12, 0.05), 8000), 1200), -0.5)
    x = smix((0, widen(tr, 0.4)), (0.001, body('skin', 150, 74, 0.2, 0.04), -6), (0.1, flick, -3),
             (0.1, transient('k_card_place_1', 5, 900, 15000, 6, -10, 0.05), -6), (0, click(0.004, 3500, 15000, 1103), -14))
    return cue(room(x, 0.1, 0.4, 1103), UI_LUFS + 0.5, 0.38)


def bmh_move_check():
    """breaking news: two quick shutter clicks and a newspaper snapped open over a low frame-drum hit."""
    shut = smix((0, transient('k_metal_click', 3, 900, 15000, 6, -10, 0.04)), (0.075, transient('k_metal_click', 1, 900, 15000, 6, -10, 0.04), -2))
    snap = HP(cut(S('k_book_flip_1'), 0.18, 0.06), 600)
    x = smix((0, widen(shut, 0.5), -3), (0.11, widen(snap, 0.6), -4), (0.11, transient('k_card_place_1', -4, 250, 11000, 7, -6, 0.08), -2),
             (0.112, body('skin', 120, 62, 0.22, 0.05), -5))
    return cue(room(x, 0.1, 0.42, 1104), UI_LUFS + 0.5, 0.42)


def bmh_castle():
    return cue(castle_of(bmh_tap('k_card_place_1', 0, 'k_book_place_1', 2, 'sine', 165, 84, 5), bmh_tap('k_book_place_1', 1, 'k_card_place_1', 2, 'skin', 150, 76, 6), 'k_card_slide_2', -15), UI_LUFS, 0.4)


def bmh_promote():
    """set down, then a quick bowed rise to a violin third (swelled in)."""
    hit_ = bmh_tap('k_card_place_1', 2, 'k_book_place_1', 3, 'skin', 180, 92, 7, -18)
    shut = transient('k_metal_click', 4, 900, 15000, 6, -10, 0.04)
    rise = contour(pad([67, 72, 76], 0.5, attack=0.12, lpf=5200, width=0.8, gains=[-2, 0, -3], section=['viola', 'violin', 'violin']), [(0, -26), (0.3, 0), (0.5, -30)])
    return cue(plate(smix((0, hit_), (0.12, pan(shut, 0.4), -8), (0.06, rise, -2)), 0.08, 0.6, 7500, 0.01, 300, 1107), UI_LUFS + 0.5, 0.6)


def bmh_confetti(d=0.9, seed=0):
    """a burst of paper confetti: card fan + cloth + paper flips, sprayed wide and falling off."""
    a = HP(cut(S('k_card_fan_1'), d, 0.25), 900)
    b = HP(cut(S('k_cloth_3'), d * 0.8, 0.2), 1500)
    c = HP(cut(pitch(S('k_book_flip_2'), 3), d * 0.6, 0.15), 1200)
    x = smix((0, pan(widen(a, 0.9), -0.3)), (0.03, pan(widen(b, 0.9), 0.35), -3), (0.06, widen(c, 1.0), -5))
    return contour(x, [(0, 0), (d * 0.4, -4), (d, -30)])


def bmh_start():
    """the announcement: a newspaper is snapped open, three press-camera shutters fire around the room, a soft timpani
    roll swells and a bowed G major chord (violins on top) blooms in a bright hall. ~2.5 s."""
    snap = HP(cut(S('k_book_flip_3'), 0.3, 0.08), 500)
    shots = smix(*[(t, pan(transient('k_metal_click', s_, 900, 15000, 6, -10, 0.05), p), g) for t, s_, p, g in
                   ((0.32, 3, -0.6, 0), (0.47, 1, 0.55, -2), (0.66, 4, -0.1, -3))])
    roll = contour(LP(clip('vs_timp_roll_lo', 1.4, 2), 1800), [(0, -40), (0.5, -14), (0.95, -4), (1.1, -40)])
    chord = pad([43, 50, 55, 59, 62, 67, 71, 74], 1.7, attack=0.3, lpf=5200, close=3600, width=1.1, gains=[0, -1, -2, -3, -3, -4, -5, -7],
                section=['cello', 'cello', 'cello', 'cello', 'cello', 'viola', 'violin', 'violin'])
    chord = contour(chord, [(0, -22), (0.35, -3), (0.8, 0), (1.3, -2), (1.7, -14)])
    x = smix((0, widen(snap, 0.6), -4), (0, transient('k_card_place_1', -3, 250, 11000, 7, -5, 0.08), -6), (0.3, shots, -6), (0.4, roll, -5),
             (1.05, chord, -3), (1.05, drumhit('vs_timpani_lo', 2, 1.3, 700, 4, -3), -5), (1.08, bmh_confetti(0.8, 1), -16))
    x = hall(x, 0.22, 2.0, 6500, 0.02, 200, 1111)
    x = _tone(mbcomp(x, thr=(-16.0, -22.0, -26.0), ratio=(1.8, 2.0, 2.0)), 1)
    return master(lead(x), ST_LUFS, 's', max_len=2.7)


def bmh_brilliant():
    """the !! moment: a reversed air swell pulls in, a big soft hit (timpani + low skin + a paper slap), the confetti
    bursts wide, and a bowed D major chord with violins swells over it. ~2.3 s; once per game."""
    pull = contour(HP(swell_rev('fs446010_backwoosh', 2, 0.32), 900), [(0, -30), (0.28, 0), (0.32, -40)])
    hit_ = smix((0, transient('k_book_close', -3, 200, 12000, 7, -4, 0.12)), (0, drumhit('vs_timpani_lo', 4, 1.0, 900, 4, -2), -2),
                (0, thump(110, 58, 0.25, 0.08), -6), (0, click(0.005, 3000, 15000, 1120), -12))
    chord = pad([50, 57, 62, 66, 69, 74, 78], 1.8, attack=0.12, lpf=6200, close=4200, width=1.2, gains=[-1, -2, -2, -3, -3, 0, -3],
                section=['cello', 'cello', 'cello', 'viola', 'viola', 'violin', 'violin'])
    chord = contour(chord, [(0, -14), (0.12, 0), (1.0, -2), (1.8, -16)])
    x = smix((0, widen(pull, 0.8), -6), (0.32, widen(hit_, 0.4)), (0.34, bmh_confetti(1.0, 2), -7), (0.36, chord, -3))
    x = hall(x, 0.24, 2.2, 7000, 0.02, 200, 1121)
    x = _tone(mbcomp(x, thr=(-15.0, -22.0, -26.0), ratio=(1.7, 2.0, 2.0)), 1)
    return master(lead(x), ST_LUFS, 's', max_len=2.6)


def bmh_victory():
    """the win: a cheer of camera shutters around the room, the paper confetti falls, and a bowed G major chord with
    violins swells late and wide (no struck tones)."""
    shots = smix(*[(t, pan(transient('k_metal_click', s_, 900, 15000, 6, -10, 0.05), p), g) for t, s_, p, g in
                   ((0.0, 4, -0.5, 0), (0.09, 2, 0.6, -1), (0.2, 5, -0.15, -2), (0.33, 3, 0.35, -4))])
    chord = pad([43, 50, 55, 59, 62, 67, 71, 74], 1.9, attack=0.6, lpf=5600, close=3800, width=1.2, gains=[0, -1, -2, -3, -4, -4, -5, -7],
                section=['cello', 'cello', 'cello', 'cello', 'cello', 'viola', 'violin', 'violin'])
    chord = contour(chord, [(0, -34), (1.25, 0), (1.6, -3), (1.9, -18)])
    x = smix((0, widen(shots, 0.5), -1), (0.36, bmh_tap('k_book_close', -2, 'k_card_place_1', 0, 'timp', 130, 66, 8), -2),
             (0.4, bmh_confetti(1.3, 3), -8), (0.42, chord, -2))
    x = hall(x, 0.24, 2.2, 6500, 0.02, 200, 1112)
    x = _tone(mbcomp(x, thr=(-15.0, -22.0, -26.0), ratio=(1.7, 2.0, 2.0)), 1)
    return master(lead(x), ST_LUFS, 's', max_len=2.8)


def bmh_defeat():
    fold = LP(cut(S('k_book_close'), 0.4, 0.1), 2200)
    return result([38, 45, 50, 53], 0.7, 2.3, 1500, 450, 'cello', [0, -2, -3, -5], fold,
                  LP(HP(cut(pitch(S('k_book_flip_2'), -4), 0.6, 0.3), 400), 2500), -14, lufs=ST_LUFS - 1, glide_=-2.0, seed=1113)


def bmh_draw():
    two = smix((0, pan(bmh_tap('k_card_place_1', -3, 'k_book_place_1', -1, 'skin', 130, 66, 10), -0.45)),
               (0.45, pan(bmh_tap('k_card_place_1', -3, 'k_book_place_1', -1, 'skin', 130, 66, 11), 0.45)))
    return result([55, 62, 67], 1.0, 2.0, 3800, 2600, ['cello', 'cello', 'violin'], [0, -2, -5], two,
                  lufs=ST_LUFS - 1, att=0.5, pad_db=-12, hall_=(0.12, 1.0, 5000), seed=1114)


# Chess, But I Try to Get a Blorne Move (Wxicoona1IY): the 'bln' set lives in modes_bln.py (it registers TONE['bln'])
import modes_bln as BLN  # noqa: E402
import modes_dog as DOG  # noqa: E402   # Chess, But Talking Dog John Has a Request (0fDt_06T5Y4): the 'dog' set
import modes_evm as EVM  # noqa: E402   # Can I BEAT Evil Mittens? (bAH8qYUsPrE): the 'evm' set
import modes_trk as TRK  # noqa: E402   # Chess.com Made a NEW Move Type... (P5shB13fkR8): the 'trk' set


# ======================================================================= How Much is a Camel Worth? (lbGTc1ZP9kI): a
# 23-second Short about the camel's value. Desert caravan: dry leather and hide, a muted frame drum, sand and cloth
# on a gust of wind, an open cello fifth (bowed, never struck) for the big moments. No bells, no synth.
def cml_tap(src='k_leather_drop', s=0, wood='k_wood_light_2', ws=-2, low='skin', f0=120, f1=62, seed=0, airy=-24):
    tr = smix((0, transient(src, s, 200, 9000, 6, -8, 0.09)), (0.002, transient(wood, ws, 220, 8000, 5, -7, 0.08), -6),
              (0, click(0.003, 2500, 9000, 1300 + seed), -17))
    x = smix((0, widen(tr, 0.3)), (0.001, body(low, f0, f1, 0.16, 0.035), -9), (0.004, air(0.1, 5000, 2500, 0.03, 1800, 1300 + seed), airy))
    return room(x, 0.07, 0.3, 1300 + seed)


def cml_move_self():
    return cue(cml_tap('v_framedrum_muted', -1, 'k_soft_heavy_0', 3, 'skin', 98, 52, 1), UI_LUFS, 0.3)


def cml_move_opponent():
    rustle = HP(cut(S('k_cloth_2'), 0.16, 0.08), 700)
    return cue(smix((0, cml_tap('v_handdrum', 2, 'k_leather_drop', 3, 'felt', 130, 70, 2, -22)), (0.05, rustle, -1)), UI_LUFS - 0.5, 0.34)


def cml_capture():
    """a hoof-heavy thump on the taken piece, a little sand and cloth scattered off to one side."""
    tr = smix((0, transient('k_leather_drop', -3, 180, 8500, 7, -6, 0.13)), (0, transient('k_punch_medium_0', -1, 140, 7000, 6, -6, 0.1), -7),
              (0.001, transient('k_wood_heavy_1', 0, 200, 8000, 6, -8, 0.1), -5))
    sand = pan(BP(cut(S('fs569746_gravel'), 0.3, 0.12), 1200, 6500), 0.5)
    drag = pan(HP(LP(cut(S('k_cloth_4'), 0.2, 0.08), 5000), 500), -0.45)
    x = smix((0, widen(tr, 0.35)), (0.001, body('skin', 115, 56, 0.24, 0.05), -4), (0.04, sand, 3), (0.08, drag, -3),
             (0, click(0.004, 2500, 9000, 1303), -14))
    return cue(room(x, 0.09, 0.4, 1303), UI_LUFS + 0.5, 0.4)


def cml_move_check():
    """the caravan horn-less warning: two close frame-drum beats over a short dry gust."""
    beat1 = smix((0, transient('v_handdrum', -4, 300, 6000, 5, -4, 0.1)), (0, thump(110, 70, 0.12, 0.04), -14))
    beat2 = smix((0, transient('v_handdrum', 0, 300, 6000, 5, -4, 0.1)), (0, thump(125, 76, 0.12, 0.04), -14))
    gust = contour(BP(cut(S('fs146932_wind', onset=False), 0.3, 0.1), 600, 4500), [(0, -34), (0.12, -2), (0.3, -40)])
    x = smix((0, widen(beat1, 0.4)), (0.12, widen(beat2, 0.5), 1), (0.26, widen(beat2, 0.5), -3), (0.05, gust, 4), (0.1, HP(cut(S('k_cloth_3'), 0.3, 0.1), 1500), -6))
    return cue(room(x, 0.09, 0.4, 1304), UI_LUFS + 0.5, 0.6)


def cml_castle():
    return cue(castle_of(cml_tap('v_framedrum_muted', 1, 'k_soft_heavy_0', 2, 'skin', 92, 50, 5), cml_tap('v_handdrum', -2, 'k_leather_drop', -1, 'skin', 84, 46, 6), 'k_cloth_2', -14), UI_LUFS, 0.4)


def cml_promote():
    """set down, then a short bowed rise on an open fifth (cellos, a viola on top), swelled in."""
    hit_ = cml_tap('k_leather_drop', 2, 'k_wood_light_1', 0, 'skin', 135, 70, 7, -22)
    rise = contour(pad([55, 62, 67], 0.5, attack=0.14, lpf=3800, width=0.7, gains=[-1, 0, -3], section=['cello', 'cello', 'viola']), [(0, -26), (0.3, 0), (0.5, -30)])
    return cue(plate(smix((0, hit_), (0.07, rise, -2)), 0.07, 0.55, 6500, 0.01, 300, 1307), UI_LUFS + 0.5, 0.6)


def cml_wind(d, seed_off=0, lo=300, hi=3500):
    return BP(cut(S('fs146932_wind', onset=False), d, d * 0.3), lo, hi)


def cml_start():
    """the caravan sets out: wind over sand, a muted frame drum walking two slow beats, a low open-fifth cello drone
    swells in a dry hall, cloth and leather settle. ~2.5 s."""
    wind = contour(cml_wind(2.1), [(0, -40), (0.5, -10), (1.3, -8), (2.1, -40)])
    walk = smix(*[(t, pan(smix((0, transient('v_framedrum_muted', s_, 120, 3500, 5, -4, 0.12)), (0, thump(f0, f0 * 0.55, 0.2, 0.06), -5)), p), g)
                  for t, s_, f0, p, g in ((0.35, -3, 92, -0.3, 0), (0.85, -1, 104, 0.3, -2))])
    gear = smix((0, HP(cut(S('k_cloth_3'), 0.4, 0.1), 500), -6), (0.12, transient('k_leather_drop', -2, 200, 8000, 6, -8, 0.1), -8))
    drone = pad([36, 43, 48, 55, 60, 64], 1.7, attack=0.4, lpf=3600, close=2800, width=1.0, gains=[0, -1, -2, -3, -4, -6],
                section=['cello', 'cello', 'cello', 'cello', 'viola', 'viola'])
    drone = contour(drone, [(0, -24), (0.45, -4), (0.9, 0), (1.4, -2), (1.7, -16)])
    x = smix((0, widen(gear, 0.5), -3), (0, wind, -4), (0.1, walk, -4), (0.95, drone, -3), (0.95, drumhit('vs_timpani_lo', -2, 1.2, 500, 4, -3), -7))
    x = hall(x, 0.2, 1.9, 3800, 0.02, 160, 1311)
    x = _tone(mbcomp(x, thr=(-16.0, -22.0, -26.0), ratio=(1.8, 2.0, 2.0)), 1)
    return master(lead(x), ST_LUFS, 's', max_len=2.7)


def cml_victory():
    """the camel makes it across: the frame drum walks three beats, wind clears, a bowed open fifth rises wide."""
    walk = smix(*[(t, pan(smix((0, transient('v_framedrum_muted', s_, 120, 3500, 5, -4, 0.1)), (0, thump(f0, f0 * 0.55, 0.2, 0.06), -5)), p), g)
                  for t, s_, f0, p, g in ((0.0, -2, 100, -0.4, 0), (0.22, 0, 108, 0.4, -1), (0.46, 2, 118, 0.0, -2))])
    chord = pad([36, 43, 48, 55, 60, 64, 67], 2.0, attack=0.6, lpf=4200, close=3000, width=1.2, gains=[0, -1, -2, -3, -3, -5, -6],
                section=['cello', 'cello', 'cello', 'cello', 'viola', 'viola', 'violin'])
    chord = contour(chord, [(0, -34), (1.3, 0), (1.7, -3), (2.0, -18)])
    wind = contour(cml_wind(1.8), [(0, -34), (0.7, -14), (1.8, -40)])
    x = smix((0, widen(walk, 0.4), -1), (0.2, wind, -4), (0.5, chord, -2))
    x = hall(x, 0.22, 2.1, 4000, 0.02, 160, 1312)
    x = _tone(mbcomp(x, thr=(-15.0, -22.0, -26.0), ratio=(1.7, 2.0, 2.0)), 1)
    return master(lead(x), ST_LUFS, 's', max_len=2.8)


def cml_defeat():
    thud = LP(cut(S('k_leather_drop'), 0.4, 0.1), 1800)
    return result([36, 43, 48, 51], 0.7, 2.3, 1400, 400, 'cello', [0, -2, -3, -5], thud,
                  cml_wind(1.8), -12, lufs=ST_LUFS - 1, glide_=-2.0, seed=1313)


def cml_draw():
    two = smix((0, pan(cml_tap('k_leather_drop', -2, 'k_wood_light_2', -3, 'skin', 108, 56, 10), -0.4)),
               (0.5, pan(cml_tap('k_soft_medium_1', -3, 'k_wood_light_4', -4, 'skin', 108, 56, 11), 0.4)))
    return result([48, 55, 60], 1.0, 2.0, 3400, 2400, ['cello', 'cello', 'viola'], [0, -2, -5], two,
                  lufs=ST_LUFS - 1, att=0.5, pad_db=-12, hall_=(0.12, 1.0, 4500), seed=1314)

# ======================================================================= SCP-2852 (OMs99DNAEHg): John Doe. A beige room
# Mundane and wrong: carpet steps, a dull wood tap, room tone with a ventilation hum, an organ-pipe low C under a
# bowed minor second that never resolves cleanly. Nothing ringing; the voice is a held breath (reversed air).
def jd_tap(src='k_footstep_carpet_2', s=0, wood='k_wood_light_3', ws=-3, low='felt', f0=110, f1=60, seed=0, airy=-24):
    tr = smix((0, transient(src, s, 160, 7000, 6, -6, 0.12)), (0.003, transient(wood, ws, 200, 6500, 5, -8, 0.08), -7),
              (0, click(0.003, 2200, 7000, 1500 + seed), -18))
    x = smix((0, widen(tr, 0.25)), (0.001, body(low, f0, f1, 0.15, 0.035), -8), (0.004, air(0.1, 4000, 2000, 0.03, 1500, 1500 + seed), airy))
    return room(x, 0.08, 0.35, 1500 + seed)


def jd_move_self():
    return cue(jd_tap('k_footstep_carpet_2', -1, 'k_wood_light_3', -3, 'felt', 104, 56, 1), UI_LUFS, 0.3)


def jd_move_opponent():
    """the same step, answered a hair later by a second, quieter one a minor third lower: someone else in the room."""
    a = jd_tap('k_footstep_carpet_0', 1, 'k_wood_light_4', -2, 'felt', 126, 66, 2, -22)
    b = jd_tap('k_footstep_carpet_0', -2, 'k_wood_light_4', -5, 'felt', 98, 54, 3, -26)
    return cue(smix((0, a), (0.055, b, -10)), UI_LUFS - 0.5, 0.34)


def jd_capture():
    """a dull, close thump on the taken piece, cloth dragged, a short low drop."""
    tr = smix((0, transient('k_punch_medium_0', -4, 140, 5500, 7, -6, 0.13)), (0, transient('k_leather_drop', -2, 160, 6500, 6, -6, 0.1), -6),
              (0.002, transient('k_wood_heavy_3', -1, 180, 6000, 6, -8, 0.1), -5))
    drag = pan(HP(LP(cut(S('k_cloth_4'), 0.22, 0.08), 4200), 400), -0.4)
    x = smix((0, widen(tr, 0.3)), (0.001, body('felt', 96, 48, 0.26, 0.05), -4), (0.07, drag, -3), (0, click(0.004, 2000, 7000, 1503), -15))
    return cue(room(x, 0.09, 0.4, 1503), UI_LUFS + 0.5, 0.4)


def jd_move_check():
    """two soft low pulses, a breath drawn in."""
    p1 = smix((0, transient('k_soft_heavy_0', -5, 90, 4500, 6, -3, 0.12)), (0, thump(84, 54, 0.14, 0.04), -8))
    p2 = smix((0, transient('k_soft_heavy_0', -2, 90, 4500, 6, -3, 0.12)), (0, thump(96, 60, 0.14, 0.04), -8))
    breath = contour(HP(swell_rev('fs683101_whoosh', -4, 0.3), 900), [(0, -34), (0.26, -6), (0.3, -40)])
    x = smix((0, widen(p1, 0.4)), (0.13, widen(p2, 0.5), 1), (0.0, breath, -6))
    return cue(room(x, 0.09, 0.4, 1504), UI_LUFS + 0.5, 0.6)


def jd_castle():
    return cue(castle_of(jd_tap('k_footstep_carpet_2', 1, 'k_wood_light_3', -2, 'felt', 90, 50, 5), jd_tap('k_footstep_carpet_0', -2, 'k_wood_light_4', -4, 'felt', 82, 46, 6), 'k_cloth_2', -14), UI_LUFS, 0.4)


def jd_promote():
    """set down, then a short bowed rise on a close pair of notes (a seventh that does not settle), swelled in."""
    hit_ = jd_tap('k_footstep_carpet_2', 2, 'k_wood_light_2', 0, 'felt', 130, 68, 7, -22)
    rise = contour(pad([55, 62, 66], 0.5, attack=0.14, lpf=3200, width=0.7, gains=[-1, 0, -3], section=['cello', 'cello', 'viola']), [(0, -26), (0.3, 0), (0.5, -30)])
    return cue(plate(smix((0, hit_), (0.07, rise, -2)), 0.07, 0.55, 5500, 0.01, 300, 1507), UI_LUFS + 0.5, 0.6)


def jd_hum(d):
    """a ventilation / fluorescent hum: a low organ-pipe C and its fifth, filtered, with a thread of air."""
    h = smix((0, LP(cut(S('v_organ_C2'), d, 0.2), 700)), (0, LP(cut(S('v_organ_C3'), d, 0.2), 500), -9))
    return contour(h, [(0, -40), (0.5, -14), (d - 0.8, -14), (d, -40)])


def jd_start():
    """a beige room: the vent hum rises, three slow carpet steps cross it, a door shuts far away, and a bowed minor
    second (two cellos a semitone apart) swells and does not settle. ~2.6 s."""
    air_ = contour(BP(cut(S('fs146932_wind', onset=False), 2.4, 0.4), 200, 2500), [(0, -40), (0.5, -14), (1.6, -14), (2.4, -40)])
    steps = smix(*[(t, pan(jd_tap('k_footstep_carpet_2', s_, 'k_wood_light_3', -3, 'felt', f0, f0 * 0.55, 20 + i, -26), p), g)
                   for i, (t, s_, f0, p, g) in enumerate(((0.3, -3, 90, -0.3, 0), (0.78, -1, 98, 0.3, -2), (1.26, -2, 94, 0.0, -3)))])
    door = LP(cut(S('k_door_close_1'), 0.5, 0.2), 1800)
    cl = contour(pad([36, 37, 43, 48], 1.5, attack=0.45, lpf=1400, width=0.9, gains=[0, -1, -3, -5], section=['cello', 'cello', 'cello', 'viola']),
                 [(0, -26), (0.5, -2), (1.0, 0), (1.5, -18)])
    x = smix((0, jd_hum(2.5), -2), (0, widen(air_, 0.6), -7), (0.1, steps, -3), (1.55, door, -9), (1.05, cl, -3))
    x = hall(x, 0.2, 1.8, 3000, 0.02, 160, 1511)
    x = _tone(mbcomp(x, thr=(-16.0, -22.0, -26.0), ratio=(1.8, 2.0, 2.0)), 1)
    return master(lead(x), ST_LUFS - 1, 's', max_len=2.8)


def jd_victory():
    """somebody after all: steps walk out, the hum clears and a wide open chord rises on the cellos and violas."""
    walk = smix(*[(t, pan(jd_tap('k_footstep_carpet_2', s_, 'k_wood_light_3', -2, 'felt', f0, f0 * 0.55, 30 + i, -26), p), g)
                  for i, (t, s_, f0, p, g) in enumerate(((0.0, -2, 96, -0.4, 0), (0.24, 0, 104, 0.4, -1), (0.48, 1, 112, 0.0, -2)))])
    chord = pad([36, 43, 48, 55, 60, 64, 67], 2.0, attack=0.6, lpf=3800, close=2800, width=1.2, gains=[0, -1, -2, -3, -3, -5, -6],
                section=['cello', 'cello', 'cello', 'cello', 'viola', 'viola', 'violin'])
    chord = contour(chord, [(0, -34), (1.3, 0), (1.7, -3), (2.0, -18)])
    x = smix((0, widen(walk, 0.4), -1), (0.1, jd_hum(1.6), -9), (0.5, chord, -2))
    x = hall(x, 0.22, 2.0, 3800, 0.02, 160, 1512)
    x = _tone(mbcomp(x, thr=(-15.0, -22.0, -26.0), ratio=(1.7, 2.0, 2.0)), 1)
    return master(lead(x), ST_LUFS, 's', max_len=2.8)


def jd_defeat():
    thud = LP(cut(S('k_soft_heavy_0'), 0.4, 0.1), 1500)
    return result([36, 37, 48, 49], 0.7, 2.4, 1200, 380, 'cello', [0, -1, -3, -4], thud,
                  BP(cut(S('fs146932_wind', onset=False), 1.8, 0.5), 200, 1800), -12, lufs=ST_LUFS - 1, glide_=-2.0, seed=1513)


def jd_draw():
    two = smix((0, pan(jd_tap('k_footstep_carpet_0', -4, 'k_wood_light_0', -3, 'felt', 86, 48, 10), -0.5)),
               (0.62, pan(jd_tap('k_footstep_carpet_2', -2, 'k_wood_light_4', -5, 'felt', 118, 62, 11), 0.5)))
    return result([43, 50, 55, 62], 1.2, 2.3, 2200, 1500, ['viola', 'cello', 'viola', 'violin'], [0, -3, -4, -8], two,
                  jd_hum(1.8), -16, lufs=ST_LUFS - 1, att=0.7, pad_db=-12, hall_=(0.12, 1.0, 3600), seed=1514)


def jd_cine_hit():
    """the dossier sting: cloth pulled taut in reverse, a hollow wooden blow with a chest-deep body, a low organ drop."""
    taut = contour(HP(swell_rev('k_cloth_3', -2, 0.34), 500), [(0, -30), (0.3, 0), (0.34, -40)])
    blow = smix((0, transient('k_wood_heavy_3', -7, 90, 4800, 7, -3, 0.3)), (0, LP(cut(S('fs202092_chest'), 0.5, 0.1), 900), -3))
    low = LP(cut(S('v_organ_C2'), 1.0, 0.2), 500)
    x = smix((0, widen(taut, 0.8), -5), (0.33, blow), (0.34, sub(49, 34, 0.16, 1.0, 0.4), -8), (0.36, contour(low, [(0, -6), (1.0, -40)]), -10))
    return master(lead(hall(x, 0.2, 1.7, 2500, 0.02, 150, 1518)), HIT_LUFS, 's', max_len=1.6)


def jd_jumpscare():
    """the face turns to you: a dry chest-deep slam, a held silence, a reversed rush that climbs and is cut off by a second knock."""
    slam = smix((0, LP(cut(S('fs202092_chest'), 0.3, 0.1), 1400)), (0, transient('k_wood_heavy_1', -4, 110, 6500, 8, -2, 0.18), -3),
                (0, click(0.006, 1400, 7000, 1519), -10))
    slam = contour(slam, [(0, 0), (0.14, -6), (0.28, -40)])
    rush = contour(BP(swell_rev('fs446010_backwoosh', -3, 0.55), 400, 6000), [(0, -34), (0.5, -2), (0.55, -40)])
    knock = smix((0, transient('k_wood_heavy_3', -3, 120, 6000, 8, -2, 0.12)), (0, thump(70, 44, 0.16, 0.05), -4))
    x = smix((0, widen(slam, 0.8)), (0, subdrop(46, 25, 0.7, 0.5), -8), (0.42, rush, -3), (0.96, widen(knock, 0.6), -2))
    return master(lead(hall(x, 0.1, 0.8, 2600, 0.01, 150, 1519)), SCARE_LUFS, 's', max_len=1.5)


def jd_step():
    """it crosses the board: one soft carpet step and a rustle."""
    x = smix((0, jd_tap('k_footstep_carpet_0', -2, 'k_wood_light_4', -5, 'felt', 90, 52, 40, -24)), (0.02, HP(cut(S('k_cloth_3'), 0.22, 0.08), 800), -9))
    return cue(x, UI_LUFS - 0.5, 0.36)


def jd_morph():
    """it blends in: reversed cloth swelling, a low organ note that settles a fourth lower, nothing ringing."""
    sw = contour(HP(swell_rev('k_cloth_2', -3, 0.5), 500), [(0, -34), (0.42, -4), (0.5, -40)])
    low = contour(LP(cut(S('v_organ_C2'), 0.7, 0.1), 420), [(0, -40), (0.2, -10), (0.7, -40)])
    x = smix((0, widen(sw, 0.5), -2), (0.1, low, -3))
    return cue(room(x, 0.08, 0.4, 1520), UI_LUFS - 0.5, 0.7)


def jd_take():
    """it takes a piece: a heavy dull blow, wood on bone-dry cloth, gravel dragged, a low drop."""
    tr = smix((0, transient('k_punch_heavy_1', -5, 110, 5000, 7, -5, 0.14)), (0.002, transient('k_wood_heavy_3', -2, 170, 5500, 6, -8, 0.1), -5))
    gr = pan(BP(cut(S('fs569746_gravel'), 0.3, 0.12), 400, 3500), 0.4)
    x = smix((0, widen(tr, 0.3)), (0.001, body('felt', 88, 44, 0.3, 0.06), -3), (0.05, gr, -2), (0, subdrop(60, 36, 0.6, 0.3), -9))
    return cue(room(x, 0.1, 0.45, 1521), UI_LUFS + 1.0, 0.55)


# ======================================================================= SCP-2521 (zOxwjTm3cB4): Noname. A heartbeat in
# a silhouette. Everything is close and hollow: a chest-deep double beat for the figure's own cues, dry felt and wood
# taps for the pieces, reversed cloth drawn inward and cut to nothing for what it erases, an organ-pipe low D# under a
# bowed minor second for the big moments. Nothing rings; the voice is the heart.
def nn_tap(src='k_footstep_carpet_0', s=0, wood='k_wood_light_0', ws=-3, f0=84, f1=46, seed=0, airy=-26):
    tr = smix((0, transient(src, s, 150, 6000, 6, -7, 0.1)), (0.002, transient(wood, ws, 180, 5200, 5, -9, 0.08), -8),
              (0, click(0.003, 1800, 6500, 1600 + seed), -19))
    x = smix((0, widen(tr, 0.2)), (0.001, body('sine', f0, f1, 0.17, 0.05), -6), (0.004, air(0.1, 3500, 1800, 0.03, 1200, 1600 + seed), airy))
    return room(x, 0.07, 0.3, 1600 + seed)


def nn_beat(f0=64, f1=38, g=0, soft=-2):
    """one heartbeat: a lub (tuned thump + a soft padded knock) and a dub a fifth of a second later, a little lighter."""
    lub = smix((0, thump(f0, f1, 0.26, 0.08, 1.6)), (0, transient('k_soft_heavy_0', soft, 90, 1800, 5, -4, 0.12), -4))
    dub = smix((0, thump(f0 * 1.12, f1 * 1.1, 0.2, 0.06, 1.5), -3), (0, transient('k_soft_medium_1', soft + 1, 90, 1800, 5, -4, 0.1), -7))
    return smix((0, lub, g), (0.2, dub, g - 2))


def nn_move_self():
    return cue(nn_tap('k_footstep_carpet_0', -2, 'k_wood_light_0', -3, 84, 46, 1), UI_LUFS, 0.3)


def nn_move_opponent():
    a = nn_tap('k_footstep_carpet_2', 2, 'k_wood_light_4', -2, 110, 60, 2, -24)
    return cue(smix((0, a), (0.075, thump(52, 34, 0.18, 0.05), -10)), UI_LUFS - 0.5, 0.36)


def nn_capture():
    """the taken piece is erased in a breath: reversed cloth drawn inward, a dull blow, a short chest-deep drop."""
    pull = contour(HP(swell_rev('k_cloth_3', -3, 0.22), 400), [(0, -30), (0.2, -2), (0.22, -40)])
    tr = smix((0, transient('k_punch_medium_0', -3, 120, 4800, 7, -6, 0.12)), (0.002, transient('k_wood_heavy_1', -1, 160, 5200, 6, -8, 0.1), -6))
    x = smix((0, widen(pull, 0.4), -2), (0.2, widen(tr, 0.3)), (0.2, body('sine', 80, 40, 0.28, 0.07), -3), (0.21, click(0.004, 1800, 6500, 1603), -16))
    return cue(room(x, 0.09, 0.4, 1603), UI_LUFS + 0.5, 0.5)


def nn_move_check():
    """a lub-dub, then a held breath: the king's heart in the throat."""
    hb = nn_beat(70, 42, 0, 0)
    breath = contour(HP(swell_rev('fs683101_whoosh', -5, 0.26), 800), [(0, -34), (0.22, -8), (0.26, -40)])
    return cue(room(smix((0, widen(hb, 0.2)), (0.36, breath, -4)), 0.09, 0.4, 1604), UI_LUFS + 0.5, 0.64)


def nn_castle():
    return cue(castle_of(nn_tap('k_footstep_carpet_2', 1, 'k_wood_light_3', -2, 90, 50, 5), nn_tap('k_footstep_carpet_0', -3, 'k_wood_light_0', -4, 76, 42, 6), 'k_cloth_4', -14), UI_LUFS, 0.4)


def nn_promote():
    """set down, then a short bowed rise on a close pair (a minor second that leans up), under a single heartbeat."""
    hit_ = nn_tap('k_footstep_carpet_2', 3, 'k_wood_light_2', -1, 120, 64, 7, -24)
    rise = contour(pad([51, 52, 58], 0.5, attack=0.14, lpf=3000, width=0.7, gains=[-1, 0, -4], section=['cello', 'cello', 'viola']), [(0, -26), (0.3, 0), (0.5, -30)])
    return cue(plate(smix((0, hit_), (0.06, rise, -2), (0.08, thump(60, 38, 0.2, 0.06), -9)), 0.07, 0.55, 5000, 0.01, 300, 1607), UI_LUFS + 0.5, 0.62)


def nn_hum(d):
    h = smix((0, LP(cut(S('v_organ_D#2'), d, 0.2), 600)), (0, LP(cut(S('v_organ_A3'), d, 0.2), 420), -12))
    return contour(h, [(0, -42), (0.6, -16), (d - 0.8, -16), (d, -42)])


def nn_start():
    """a silhouette on the centre square: a low organ D# swells in, a heartbeat slows (two beats, the second further apart),
    a bowed minor second (cellos) swells under it and does not settle. ~2.7 s."""
    air_ = contour(BP(cut(S('fs146932_wind', onset=False), 2.4, 0.4), 150, 1800), [(0, -42), (0.6, -16), (1.7, -14), (2.4, -42)])
    beats = smix((0.06, nn_beat(62, 38, 0), 0), (1.15, nn_beat(56, 34, -3), -2))
    cl = contour(pad([39, 40, 46, 51], 1.5, attack=0.5, lpf=1500, width=0.9, gains=[0, -1, -3, -5], section=['cello', 'cello', 'cello', 'viola']),
                 [(0, -28), (0.5, -3), (1.0, 0), (1.5, -18)])
    x = smix((0, nn_hum(2.6), -8), (0, widen(air_, 0.5), -9), (0, beats, -1), (1.0, cl, -3))
    x = hall(x, 0.2, 1.9, 2800, 0.02, 160, 1611)
    x = _tone(mbcomp(x, thr=(-16.0, -22.0, -26.0), ratio=(1.8, 2.0, 2.0)), 1)
    return master(lead(x), ST_LUFS - 1, 's', max_len=2.9)


def nn_victory():
    """still here: the heartbeat steadies, the hum clears and a wide chord opens on cellos and violas."""
    chord = pad([39, 46, 51, 58, 63, 67, 70], 2.0, attack=0.6, lpf=3800, close=2800, width=1.2, gains=[0, -1, -2, -3, -3, -5, -6],
                section=['cello', 'cello', 'cello', 'cello', 'viola', 'viola', 'violin'])
    chord = contour(chord, [(0, -34), (1.3, 0), (1.7, -3), (2.0, -18)])
    x = smix((0, nn_beat(66, 40, 0), 0), (0.5, nn_beat(66, 40, -2), -3), (0.2, nn_hum(1.6), -9), (0.55, chord, -2))
    x = hall(x, 0.22, 2.0, 3800, 0.02, 160, 1612)
    x = _tone(mbcomp(x, thr=(-15.0, -22.0, -26.0), ratio=(1.7, 2.0, 2.0)), 1)
    return master(lead(x), ST_LUFS, 's', max_len=2.8)


def nn_defeat():
    """erased: one heartbeat on its own, a long gap, then a low bowed fall (a seventh, no hum) that is cut off."""
    beat = nn_beat(56, 33, -2)
    return result([34, 35, 44, 45], 1.1, 2.7, 900, 300, ['cello', 'cello', 'cello', 'viola'], [0, -1, -4, -6], beat,
                  contour(BP(cut(S('fs146932_wind', onset=False), 2.0, 0.5), 120, 1100), [(0, -40), (1.0, -16), (2.0, -42)]), -16, lufs=ST_LUFS - 1, att=0.8, glide_=-3.0, seed=1613)


def nn_draw():
    two = smix((0, pan(nn_tap('k_footstep_carpet_0', -4, 'k_wood_light_0', -3, 80, 44, 10), -0.5)),
               (0.62, pan(nn_tap('k_footstep_carpet_2', -2, 'k_wood_light_4', -5, 104, 58, 11), 0.5)))
    return result([44, 51, 56, 63], 1.5, 2.3, 1600, 1100, ['cello', 'cello', 'viola', 'viola'], [0, -3, -4, -8], two,
                  nn_hum(1.4), -20, lufs=ST_LUFS - 1, att=1.2, pad_db=-12, hall_=(0.1, 0.8, 2800), seed=1614)


def nn_cine_hit():
    """the dossier sting: a lub-dub as hard as a slammed door right on the first frame, a low organ drop under it, and the
    cloth drawn inward AFTER the blow, into silence."""
    taut = contour(HP(swell_rev('k_cloth_2', -4, 0.7), 400), [(0, -40), (0.66, -6), (0.7, -42)])
    x = smix((0.02, nn_beat(60, 36, 4, -3)), (0.03, sub(46, 32, 0.16, 1.2, 0.5), -8), (0.05, contour(LP(cut(S('v_organ_D#2'), 1.2, 0.2), 500), [(0, -6), (1.2, -40)]), -10),
             (0.5, widen(taut, 0.8), -9))
    return master(lead(hall(x, 0.2, 1.7, 2500, 0.02, 150, 1618)), HIT_LUFS, 's', max_len=1.7)


def nn_jumpscare():
    """the heart stops: a loud lub, the dub never comes, a reversed rush climbs and is cut by a knock."""
    lub = smix((0, thump(70, 40, 0.3, 0.1, 1.8)), (0, transient('k_wood_heavy_3', -5, 110, 5200, 8, -2, 0.16), -4), (0, click(0.006, 1400, 6500, 1619), -10))
    lub = contour(lub, [(0, 0), (0.18, -6), (0.3, -40)])
    rush = contour(BP(swell_rev('fs446010_backwoosh', -2, 0.6), 400, 5500), [(0, -34), (0.55, -2), (0.6, -40)])
    knock = smix((0, transient('k_wood_heavy_1', -4, 120, 5600, 8, -2, 0.12)), (0, thump(66, 42, 0.16, 0.05), -4))
    x = smix((0, widen(lub, 0.7)), (0, subdrop(44, 24, 0.8, 0.5), -8), (0.5, rush, -3), (1.08, widen(knock, 0.6), -2))
    return master(lead(hall(x, 0.1, 0.8, 2600, 0.01, 150, 1620)), SCARE_LUFS, 's', max_len=1.6)


def nn_step():
    """it steps: one soft chest thump and a slow low breath of air."""
    x = smix((0, thump(62, 40, 0.22, 0.07, 1.5)), (0, transient('k_soft_heavy_0', -3, 90, 1800, 5, -4, 0.12), -4),
             (0.02, contour(BP(cut(S('fs146932_wind', onset=False), 0.3, 0.1), 200, 1500), [(0, -36), (0.12, -14), (0.3, -42)]), -4))
    return cue(room(x, 0.08, 0.4, 1621), UI_LUFS - 0.5, 0.34)


def nn_vanish():
    """pieces erased: reversed cloth drawn inward to a point and cut off, one faint padded tick, nothing after."""
    pull = contour(HP(swell_rev('k_cloth_4', -2, 0.3), 700), [(0, -32), (0.27, -2), (0.3, -42)])
    tick = transient('k_soft_medium_1', 1, 120, 2600, 6, -6, 0.06)
    x = smix((0, widen(pull, 0.6), -1), (0.29, tick, -6), (0.285, thump(90, 48, 0.12, 0.04), -10))
    return cue(room(x, 0.06, 0.3, 1622), UI_LUFS - 1.0, 0.36)


# ======================================================================= How Much is an Alfil Worth? (q7wjyqzIcSA): the
# elephant that jumps exactly two squares. Heavy and slow: timpani and log-drum footfalls on stone, a low organ-pipe
# C under bowed cellos in open fifths, gravel and dust kicked up. The board cues are a stepping skip: a heavy tap, then a
# lighter one a breath later. Nothing struck rings.
def alf_tap(src='k_wood_heavy_1', s=0, stone='k_plank_1', ss=-3, low='log', f0=96, f1=50, seed=0, airy=-24):
    tr = smix((0, transient(src, s, 130, 5600, 6, -8, 0.1)), (0.002, transient(stone, ss, 160, 5000, 5, -8, 0.08), -7),
              (0, click(0.003, 1500, 6000, 1700 + seed), -18))
    x = smix((0, widen(tr, 0.3)), (0.001, body(low, f0, f1, 0.2, 0.045), -6), (0.004, air(0.1, 3200, 1600, 0.03, 1000, 1700 + seed), airy))
    return room(x, 0.08, 0.34, 1700 + seed)


def alf_skip(a, b, gap_s=0.085, db_=-6):
    """two beats, the second lighter and higher: the jump over the square in between."""
    return smix((0, a), (gap_s, b, db_))


def alf_move_self():
    return cue(alf_skip(alf_tap('k_wood_heavy_1', -3, 'k_plank_1', -3, 'log', 92, 50, 1), alf_tap('k_wood_medium_0', 1, 'k_plank_3', 0, 'log', 118, 64, 2, -26)), UI_LUFS, 0.34)


def alf_move_opponent():
    return cue(alf_skip(alf_tap('k_wood_heavy_3', -5, 'k_plank_3', -4, 'timp', 78, 44, 3, -22), alf_tap('k_wood_medium_2', -1, 'k_plank_1', -2, 'log', 100, 56, 4, -26), 0.095, -7), UI_LUFS - 0.5, 0.38)


def alf_capture():
    """a footfall that lands on the piece and a second, heavier one right behind it; stone grinds, gravel is thrown aside."""
    one = smix((0, transient('k_wood_heavy_3', -5, 110, 4800, 7, -6, 0.12)), (0, thump(84, 46, 0.22, 0.06), -3))
    two = smix((0, transient('k_punch_heavy_1', -7, 100, 4400, 7, -6, 0.16)), (0.001, transient('k_plank_1', -4, 140, 4800, 6, -8, 0.1), -6),
               (0, body('timp', 74, 38, 0.36, 0.08), -1))
    grit = pan(BP(cut(S('fs743246_stone'), 0.34, 0.14), 250, 2600), 0.45)
    gr = pan(BP(cut(S('fs569746_gravel'), 0.3, 0.12), 400, 3600), -0.4)
    pre = contour(BP(swell_rev('fs569746_gravel', -2, 0.16), 400, 3600), [(0, -36), (0.14, -4), (0.16, -42)])
    x = smix((0, pre, -3), (0.15, widen(one, 0.3), -4), (0.27, widen(two, 0.3)), (0.33, grit, -5), (0.36, gr, -4), (0.27, subdrop(54, 32, 0.5, 0.3), -9),
             (0.15, click(0.004, 1500, 6000, 1703), -17))
    return cue(room(x, 0.1, 0.45, 1703), UI_LUFS + 0.5, 0.74)


def alf_move_check():
    """two heavy footfalls close together, a low breath of dust between."""
    a = smix((0, transient('k_wood_heavy_1', -5, 110, 4600, 6, -4, 0.14)), (0, thump(78, 46, 0.2, 0.06), -5))
    b = smix((0, transient('k_wood_heavy_1', -2, 110, 4600, 6, -4, 0.14)), (0, thump(92, 52, 0.2, 0.06), -5))
    dust = contour(BP(cut(S('fs569746_gravel'), 0.3, 0.1), 500, 3500), [(0, -36), (0.12, -8), (0.3, -42)])
    return cue(room(smix((0, widen(a, 0.3)), (0.17, widen(b, 0.4)), (0.04, dust, -2)), 0.09, 0.42, 1704), UI_LUFS + 0.5, 0.58)


def alf_castle():
    return cue(castle_of(alf_tap('k_wood_heavy_1', -2, 'k_plank_1', -2, 'log', 90, 50, 5), alf_tap('k_wood_medium_0', -3, 'k_plank_3', -3, 'log', 80, 44, 6), 'k_cloth_4', -14, 0.14), UI_LUFS, 0.42)


def alf_promote():
    """set down, then a bowed open fifth rises on cellos over one timpani step."""
    hit_ = alf_tap('k_wood_medium_2', 1, 'k_plank_1', 0, 'timp', 120, 62, 7, -22)
    rise = contour(pad([48, 55, 62], 0.5, attack=0.14, lpf=3300, width=0.7, gains=[-1, 0, -3], section=['cello', 'cello', 'viola']), [(0, -26), (0.3, 0), (0.5, -30)])
    return cue(plate(smix((0, hit_), (0.07, rise, -2)), 0.07, 0.55, 5000, 0.01, 300, 1707), UI_LUFS + 0.5, 0.6)


def alf_dust(d, lo=250, hi=3000):
    return BP(cut(S('fs569746_gravel'), d, d * 0.3), lo, hi)


def alf_start():
    """an elephant sets out: dust drifts, two slow timpani footfalls with a log-drum skip after each, a low organ C and an
    open-fifth cello drone swell under them. ~2.6 s."""
    dust = contour(alf_dust(2.2), [(0, -42), (0.5, -16), (1.3, -14), (2.2, -42)])
    step = lambda t, f0, p, g: (t, pan(smix((0, transient('vs_timpani_lo', -4, 80, 2600, 5, -4, 0.2)), (0, thump(f0, f0 * 0.55, 0.3, 0.08), -4),
                                          (0.14, transient('v_logdrum', 2, 120, 3200, 5, -4, 0.1), -7)), p), g)
    steps = smix(step(0.3, 70, -0.3, 0), step(1.05, 76, 0.3, -2))
    drone = contour(pad([36, 43, 48, 55], 1.6, attack=0.45, lpf=3000, close=2400, width=1.0, gains=[0, -1, -2, -4],
                        section=['cello', 'cello', 'cello', 'viola']), [(0, -26), (0.5, -3), (1.0, 0), (1.6, -18)])
    org = contour(LP(cut(S('v_organ_C2'), 2.0, 0.3), 520), [(0, -42), (0.6, -14), (1.6, -14), (2.0, -42)])
    x = smix((0, dust, -3), (0.05, steps, -2), (0.9, drone, -3), (0.6, org, -4))
    x = hall(x, 0.2, 1.9, 3400, 0.02, 160, 1711)
    x = _tone(mbcomp(x, thr=(-16.0, -22.0, -26.0), ratio=(1.8, 2.0, 2.0)), 1)
    return master(lead(x), ST_LUFS, 's', max_len=2.8)


def alf_victory():
    """it reaches the far side: three timpani steps, the dust settles, a wide open fifth rises on the strings."""
    walk = smix(*[(t, pan(smix((0, transient('vs_timpani_lo', s_, 80, 2600, 5, -4, 0.18)), (0, thump(f0, f0 * 0.55, 0.26, 0.07), -5)), p), g)
                  for t, s_, f0, p, g in ((0.0, -4, 72, -0.4, 0), (0.28, -2, 80, 0.4, -1), (0.56, 0, 90, 0.0, -2))])
    chord = pad([36, 43, 48, 55, 60, 64, 67], 2.0, attack=0.6, lpf=4000, close=3000, width=1.2, gains=[0, -1, -2, -3, -3, -5, -6],
                section=['cello', 'cello', 'cello', 'cello', 'viola', 'viola', 'violin'])
    chord = contour(chord, [(0, -34), (1.3, 0), (1.7, -3), (2.0, -18)])
    x = smix((0, widen(walk, 0.4), -1), (0.2, contour(alf_dust(1.8), [(0, -34), (0.7, -14), (1.8, -42)]), -4), (0.55, chord, -2))
    x = hall(x, 0.22, 2.1, 4000, 0.02, 160, 1712)
    x = _tone(mbcomp(x, thr=(-15.0, -22.0, -26.0), ratio=(1.7, 2.0, 2.0)), 1)
    return master(lead(x), ST_LUFS, 's', max_len=2.9)


def alf_defeat():
    thud = LP(cut(S('k_punch_heavy_1'), 0.4, 0.1), 1500)
    return result([36, 43, 46, 51], 0.7, 2.4, 1300, 380, 'cello', [0, -2, -3, -5], thud,
                  alf_dust(1.8), -12, lufs=ST_LUFS - 1, glide_=-2.0, seed=1713)


def alf_draw():
    two = smix((0, pan(alf_tap('k_wood_heavy_3', -4, 'k_plank_1', -3, 'timp', 84, 48, 10), -0.4)),
               (0.56, pan(alf_tap('k_wood_medium_2', -2, 'k_plank_3', -4, 'log', 100, 56, 11), 0.4)))
    return result([48, 55, 60], 1.0, 2.1, 3000, 2200, ['cello', 'cello', 'viola'], [0, -2, -5], two,
                  contour(alf_dust(1.8), [(0, -34), (0.8, -14), (1.8, -42)]), -16, lufs=ST_LUFS - 1, att=0.6, pad_db=-12, hall_=(0.12, 1.0, 3400), seed=1714)


# ======================================================================= How Much is a Sergeant Worth? (q5YUvZH0_60): the
# pawn's drilled cousin. Upright and dry: marching footsteps on boards, a muted snare made of noise and a leather slap,
# card-flick and clicks for the pieces, a timpani step and violas in a rising fourth for the big moments. A drill
# square, not a battle: no brass, nothing rings.
def sgt_snare(d=0.1, seed=0, db_=0.0, lo=1800, hi=9000):
    x = smix((0, contour(noise(d, lo, hi, 1800 + seed), [(0, 0), (d * 0.5, -10), (d, -40)])), (0, transient('k_leather_drop', 3, 500, 9000, 7, -8, 0.05), -4))
    return x * (10 ** (db_ / 20))


def sgt_tap(src='k_footstep_wood_1', s=0, wood='k_wood_light_1', ws=2, f0=130, f1=76, seed=0, airy=-26):
    tr = smix((0, transient(src, s, 250, 9500, 7, -8, 0.08)), (0.001, transient(wood, ws, 500, 9000, 6, -8, 0.07), -4),
              (0, click(0.002, 3500, 10000, 1800 + seed), -13))
    x = smix((0, widen(tr, 0.25)), (0.001, body('log', f0, f1, 0.11, 0.03), -11), (0.003, air(0.08, 6500, 3200, 0.025, 2200, 1800 + seed), airy))
    return room(x, 0.06, 0.26, 1800 + seed)


def sgt_move_self():
    return cue(sgt_tap('k_footstep_wood_1', -2, 'k_wood_light_1', 3, 132, 78, 1), UI_LUFS, 0.28)


def sgt_move_opponent():
    """a drill answer: a light snare tap, then a boot set down a beat later, dry wood under both."""
    tick = transient('k_wood_light_4', 2, 700, 9000, 7, -8, 0.05)
    boot = smix((0, transient('k_footstep_wood_1', -5, 140, 5000, 6, -6, 0.1)), (0, body('log', 104, 60, 0.2, 0.05), -6))
    return cue(smix((0, tick, -4), (0, sgt_snare(0.06, 2, -5)), (0.1, boot, -1)), UI_LUFS - 0.5, 0.3)


def sgt_capture():
    """a sergeant takes: a sharp rim-less snare crack, a boot stamp and a leather slap, a short low drop."""
    tr = smix((0, transient('k_punch_medium_0', 1, 200, 8000, 7, -6, 0.1)), (0, sgt_snare(0.14, 5, -2), -1), (0.001, transient('k_leather_drop', -1, 220, 8000, 6, -8, 0.1), -4))
    stamp = smix((0, transient('k_footstep_wood_1', -5, 120, 4800, 6, -6, 0.12)), (0, thump(90, 48, 0.2, 0.05), -3))
    x = smix((0, widen(tr, 0.35)), (0.01, stamp, -2), (0, click(0.004, 3000, 11000, 1803), -13))
    return cue(room(x, 0.08, 0.38, 1803), UI_LUFS + 0.5, 0.42)


def sgt_move_check():
    """a two-tap drill call: two crisp snare taps, a boot stamp."""
    a = smix((0, sgt_snare(0.08, 6, 0)), (0, transient('k_wood_light_3', 2, 600, 9000, 7, -8, 0.05), -4))
    st = smix((0, transient('k_footstep_wood_1', -4, 120, 5200, 6, -6, 0.1)), (0, thump(98, 56, 0.16, 0.05), -4))
    return cue(room(smix((0, a), (0.09, a, -2), (0.19, widen(st, 0.3), 1)), 0.08, 0.38, 1804), UI_LUFS + 0.5, 0.42)


def sgt_castle():
    return cue(castle_of(sgt_tap('k_footstep_wood_1', -1, 'k_wood_light_1', 3, 118, 70, 5), sgt_tap('k_footstep_wood_1', -4, 'k_wood_light_3', 1, 104, 62, 6), 'k_card_slide_2', -12), UI_LUFS, 0.36)


def sgt_promote():
    """set down, then a short bowed rise on a fourth (violas over a cello) swelled in, with a snare tap on the way."""
    hit_ = sgt_tap('k_footstep_wood_1', 2, 'k_wood_light_2', 4, 150, 86, 7, -24)
    rise = contour(pad([53, 58, 65], 0.5, attack=0.14, lpf=4200, width=0.7, gains=[-1, 0, -3], section=['cello', 'viola', 'viola']), [(0, -26), (0.3, 0), (0.5, -30)])
    return cue(plate(smix((0, hit_), (0.01, sgt_snare(0.09, 8, -8)), (0.07, rise, -2)), 0.07, 0.55, 7000, 0.01, 300, 1807), UI_LUFS + 0.5, 0.58)


def sgt_start():
    """drill: three marching steps on boards with a muted snare ruffle between, a timpani step under a fourth held in
    the violas and cellos. ~2.4 s."""
    step = lambda t, s_, f0, p, g: (t, pan(smix((0, transient('k_footstep_wood_1', s_, 150, 6000, 6, -6, 0.14)), (0, thump(f0, f0 * 0.58, 0.18, 0.05), -6)), p), g)
    march = smix(step(0.25, -3, 96, -0.3, 0), step(0.68, -1, 104, 0.3, -1), step(1.11, -2, 100, -0.1, -2), step(1.54, 0, 110, 0.3, -2))
    ruffle = smix(*[(0.43 + k * 0.045, sgt_snare(0.05, 20 + k, -10 - k), 0) for k in range(5)])
    pad_ = contour(pad([41, 48, 53, 60], 1.5, attack=0.4, lpf=4000, close=3000, width=1.0, gains=[0, -1, -2, -4],
                       section=['cello', 'cello', 'viola', 'viola']), [(0, -26), (0.5, -3), (0.9, 0), (1.5, -18)])
    timp = drumhit('vs_timpani_lo', -2, 1.0, 500, 4, -3)
    x = smix((0, march, -1), (0, widen(ruffle, 0.4), -6), (0.85, pad_, -3), (1.0, timp, -7))
    x = hall(x, 0.18, 1.6, 4800, 0.02, 160, 1811)
    x = _tone(mbcomp(x, thr=(-16.0, -22.0, -26.0), ratio=(1.8, 2.0, 2.0)), 1)
    return master(lead(x), ST_LUFS, 's', max_len=2.6)


def sgt_victory():
    """the line holds: four steps in time, a snare ruffle that resolves, a wide chord rises on violas and cellos."""
    step = lambda t, f0, p, g: (t, pan(smix((0, transient('k_footstep_wood_1', -2, 150, 6000, 6, -6, 0.12)), (0, thump(f0, f0 * 0.58, 0.16, 0.05), -6)), p), g)
    march = smix(step(0.0, 100, -0.4, 0), step(0.22, 108, 0.4, -1), step(0.44, 116, -0.2, -2), step(0.66, 124, 0.3, -2))
    chord = pad([41, 48, 53, 60, 65, 69, 72], 2.0, attack=0.55, lpf=4600, close=3400, width=1.2, gains=[0, -1, -2, -3, -3, -5, -6],
                section=['cello', 'cello', 'cello', 'viola', 'viola', 'violin', 'violin'])
    chord = contour(chord, [(0, -34), (1.3, 0), (1.7, -3), (2.0, -18)])
    x = smix((0, widen(march, 0.4), -1), (0.5, chord, -2), (0.7, smix(*[(k * 0.04, sgt_snare(0.05, 40 + k, -10 - k), 0) for k in range(4)]), -5))
    x = hall(x, 0.22, 2.0, 4600, 0.02, 160, 1812)
    x = _tone(mbcomp(x, thr=(-15.0, -22.0, -26.0), ratio=(1.7, 2.0, 2.0)), 1)
    return master(lead(x), ST_LUFS, 's', max_len=2.8)


def sgt_defeat():
    thud = LP(cut(S('k_footstep_wood_1'), 0.4, 0.1), 1400)
    return result([41, 48, 51, 56], 0.7, 2.3, 1500, 420, ['cello', 'cello', 'viola', 'viola'], [0, -2, -3, -5], thud,
                  contour(sgt_snare(0.5, 60, 0, 900, 4500), [(0, -18), (0.5, -42)]), -14, lufs=ST_LUFS - 1, glide_=-2.0, seed=1813)


def sgt_draw():
    two = smix((0, pan(sgt_tap('k_footstep_wood_1', -4, 'k_wood_light_0', 1, 112, 66, 10), -0.4)),
               (0.5, pan(sgt_tap('k_footstep_wood_1', -3, 'k_wood_light_4', 0, 112, 66, 11), 0.4)))
    return result([53, 60, 65], 1.0, 2.0, 3600, 2600, ['cello', 'viola', 'viola'], [0, -2, -5], two,
                  contour(sgt_snare(0.5, 70, 0, 900, 4500), [(0, -22), (0.5, -42)]), -14, lufs=ST_LUFS - 1, att=0.6, pad_db=-12, hall_=(0.12, 1.0, 3800), seed=1814)



# ======================================================================= table

# ======================================================================= SCP-1875 (3YnsJ9oG6Ds): an engine that plays at
# a random strength and sometimes cheats. Cold and exact: dry knocks on stone and paper, a thin high string pair a tritone apart
# that never resolves (the engine "between" ratings), and a STUTTER: one short knock repeated with the gaps shrinking,
# the way the glitch move repeats itself before it lands. Nothing rings.
def si_tap(src='k_book_place_1', s=0, stone='fs743246_stone', ss=-6, f0=150, f1=88, seed=0, airy=-27):
    tr = smix((0, transient(src, s, 220, 7500, 6, -7, 0.09)), (0.002, transient('k_wood_light_2', ss + 3, 260, 6500, 5, -9, 0.07), -9),
              (0, click(0.002, 2600, 7500, 1700 + seed), -17))
    x = smix((0, widen(tr, 0.15)), (0.001, body('sine', f0, f1, 0.12, 0.04), -8), (0.003, air(0.08, 4200, 2400, 0.02, 1300, 1700 + seed), airy))
    return room(x, 0.05, 0.25, 1700 + seed)


def si_stutter(n=5, gap0=0.11, shrink=0.72, f0=140, seed=0, g0=0):
    """one knock repeated n times, the gaps shrinking and every repeat a little lower: a sample that will not let go."""
    t, gap, ev = 0.0, gap0, []
    for i in range(n):
        ev.append((t, si_tap('k_book_place_1', -2 - i, 'fs743246_stone', -6, f0 * (0.93 ** i), f0 * 0.55 * (0.93 ** i), seed + i, -30), g0 - 1.4 * i))
        t += gap; gap *= shrink
    return smix(*ev)


def si_move_self():
    return cue(si_tap('k_book_place_1', -1, 'fs743246_stone', -6, 160, 92, 1), UI_LUFS, 0.28)


def si_move_opponent():
    a = si_tap('k_book_place_1', 1, 'fs743246_stone', -5, 128, 74, 2, -25)
    return cue(smix((0, a), (0.06, si_tap('k_card_place_1', -4, 'fs743246_stone', -9, 104, 60, 3, -30), -9)), UI_LUFS - 0.5, 0.34)


def si_capture():
    """taken: a dry slap, the stone dragged a short way, and a two-step stutter on the way down."""
    tr = smix((0, transient('k_punch_medium_0', -2, 140, 5200, 7, -6, 0.1)), (0.002, transient('fs743246_stone', 0, 200, 5600, 6, -8, 0.09), -6))
    gr = pan(BP(cut(S('fs569746_gravel'), 0.22, 0.1), 600, 4200), -0.4)
    x = smix((0, widen(tr, 0.3)), (0.001, body('sine', 96, 46, 0.2, 0.06), -4), (0.03, gr, -4), (0.14, si_tap('k_book_place_1', -3, 'fs743246_stone', -7, 120, 64, 5, -28), -8))
    return cue(room(x, 0.07, 0.35, 1721), UI_LUFS + 0.5, 0.46)


def si_move_check():
    """check: the pair of knocks, then the stutter starts and is cut dead."""
    x = smix((0, si_tap('k_book_place_1', 0, 'fs743246_stone', -4, 170, 100, 6)), (0.17, si_stutter(3, 0.09, 0.7, 130, 20), -3))
    return cue(room(x, 0.07, 0.35, 1722), UI_LUFS + 0.5, 0.58)


def si_castle():
    return cue(castle_of(si_tap('k_book_place_1', 1, 'fs743246_stone', -5, 140, 80, 8), si_tap('k_card_place_1', -2, 'fs743246_stone', -8, 118, 70, 9), 'k_card_slide_2', -13), UI_LUFS, 0.38)


def si_promote():
    """set down, then a thin string pair a tritone apart leaning upward and stopping short."""
    hit_ = si_tap('k_book_place_1', 2, 'fs743246_stone', -4, 190, 100, 10, -25)
    rise = contour(pad([62, 68], 0.46, attack=0.12, lpf=4200, width=0.6, gains=[0, -2], section=['violin', 'viola']), [(0, -28), (0.3, 0), (0.46, -32)])
    return cue(plate(smix((0, hit_), (0.05, rise, -3), (0.06, si_stutter(2, 0.1, 0.7, 150, 30), -8)), 0.06, 0.5, 5200, 0.01, 280, 1723), UI_LUFS + 0.5, 0.58)


def si_drone(d):
    h = smix((0, LP(cut(S('v_organ_F#2'), d, 0.2), 700)), (0, LP(cut(S('v_organ_C3'), d, 0.2), 520), -9))
    return contour(h, [(0, -42), (0.5, -17), (d - 0.7, -17), (d, -42)])


def si_start():
    """a rating that will not settle: a low organ F# with a C on top (a tritone), the stutter runs twice and each time lands
    one beat later than it should, thin strings hold the pair open. ~2.7 s."""
    air_ = contour(BP(cut(S('fs146932_wind', onset=False), 2.4, 0.4), 1200, 6200), [(0, -44), (0.5, -14), (1.6, -12), (2.4, -44)])
    st = smix((0.08, si_stutter(5, 0.12, 0.74, 150, 40), -1), (1.2, si_stutter(4, 0.15, 0.78, 118, 50), -3))
    cl = contour(pad([41, 47, 65, 71, 77], 1.5, attack=0.45, lpf=3600, width=0.9, gains=[0, -2, -3, -4, -6], section=['cello', 'cello', 'violin', 'violin', 'violin']), [(0, -30), (0.5, -4), (1.0, 0), (1.5, -20)])
    x = smix((0, si_drone(2.6), -14), (0, widen(air_, 0.5), -9), (0, st, -2), (1.0, cl, -3))
    x = hall(x, 0.2, 1.8, 3400, 0.02, 160, 1731)
    x = _tone(mbcomp(x, thr=(-16.0, -22.0, -26.0), ratio=(1.8, 2.0, 2.0)), 1)
    return master(lead(x), ST_LUFS - 1, 's', max_len=2.9)


def si_victory():
    """beaten at its own game: the stutter finally runs clean, the tritone resolves up into a wide open chord."""
    chord = pad([36, 43, 55, 60, 67, 72, 76], 2.0, attack=0.55, lpf=6000, close=4800, width=1.2, gains=[0, -1, -2, -3, -3, -5, -6],
                section=['cello', 'cello', 'cello', 'cello', 'viola', 'violin', 'violin'])
    chord = contour(chord, [(0, -34), (1.3, 0), (1.7, -3), (2.0, -18)])
    x = smix((0, si_stutter(4, 0.2, 1.0, 190, 60), 0), (0.6, chord, -1))
    x = hall(x, 0.22, 2.0, 4200, 0.02, 160, 1732)
    x = _tone(mbcomp(x, thr=(-15.0, -22.0, -26.0), ratio=(1.7, 2.0, 2.0)), 1)
    return master(lead(x), ST_LUFS, 's', max_len=2.8)


def si_defeat():
    """the 4000 move: a stutter that runs out of room, a long gap, a low fall on a tritone that is cut off."""
    knock = si_stutter(4, 0.18, 0.62, 110, 70)
    return result([32, 38, 44, 50], 1.2, 2.7, 1000, 320, ['cello', 'cello', 'cello', 'viola'], [0, -1, -4, -6], knock,
                  contour(BP(cut(S('fs146932_wind', onset=False), 2.0, 0.5), 160, 1600), [(0, -42), (1.0, -17), (2.0, -44)]), -16, lufs=ST_LUFS - 1, att=0.8, glide_=-3.0, seed=1733)


def si_draw():
    two = smix((0, pan(si_tap('k_book_place_1', -4, 'fs743246_stone', -6, 130, 76, 12), -0.5)),
               (0.66, pan(si_tap('k_card_place_1', -2, 'fs743246_stone', -8, 106, 62, 13), 0.5)))
    return result([45, 51, 69, 75], 1.5, 2.3, 1500, 900, ['cello', 'cello', 'violin', 'viola'], [0, -3, -4, -8], two,
                  si_drone(1.4), -20, lufs=ST_LUFS - 1, att=1.2, pad_db=-12, hall_=(0.1, 0.8, 3200), seed=1734)


def si_cine_hit():
    x = smix((0.02, si_stutter(3, 0.14, 0.7, 200, 80, 4), 0), (0.03, sub(38, 28, 0.2, 1.6, 0.6), -4),
             (0.05, contour(LP(cut(S('v_organ_C2'), 1.2, 0.2), 260), [(0, -4), (1.2, -40)]), -6),
             (0.1, contour(BP(cut(S('fs189779_boom'), 1.2, 0.2), 60, 900), [(0, -8), (1.1, -40)]), -8))
    return master(lead(hall(x, 0.12, 1.2, 1800, 0.02, 150, 1735)), HIT_LUFS, 's', max_len=1.7)


def si_jumpscare():
    """a loud knock that repeats itself faster and faster until it is one buzz, then a single dry slap."""
    st = si_stutter(7, 0.1, 0.62, 100, 90, 2)
    rush = contour(BP(swell_rev('fs446010_backwoosh', -2, 0.5), 500, 6500), [(0, -34), (0.45, -2), (0.5, -40)])
    slap = smix((0, transient('k_punch_heavy_1', -3, 130, 5800, 8, -2, 0.12)), (0, thump(58, 38, 0.14, 0.05), -4))
    x = smix((0, widen(st, 0.6)), (0, subdrop(42, 24, 0.8, 0.5), -8), (0.35, rush, -3), (0.88, widen(slap, 0.5), -2))
    return master(lead(hall(x, 0.1, 0.8, 3200, 0.01, 150, 1736)), SCARE_LUFS, 's', max_len=1.6)


def si_glitch():
    """the over-4000 move: a reversed rush pulled into a tight stutter of knocks that closes up and lands as one heavy hit."""
    rush = contour(BP(swell_rev('fs60013_whoosh', -3, 0.4), 500, 5200), [(0, -34), (0.36, -3), (0.4, -42)])
    land = smix((0, transient('k_punch_heavy_1', -2, 120, 5400, 8, -3, 0.12)), (0, thump(64, 40, 0.2, 0.06), -3), (0, click(0.004, 1800, 6500, 1737), -14))
    x = smix((0, widen(rush, 0.5), -3), (0.05, si_stutter(5, 0.07, 0.8, 170, 100), -6), (0.42, widen(land, 0.3), -1), (0.42, subdrop(48, 28, 0.5, 0.3), -9))
    return cue(room(x, 0.07, 0.35, 1738), UI_LUFS + 1.5, 0.9)

# ======================================================================= SCP-990 (pZMbnxzzCus): the dream man. Sleep. Every
# cue is a held breath: reversed air drawn in and let go, pillow-soft felt and cloth for the pieces, a warm low
# viola / cello bed on D that drifts a half step flat and never lands, and for a vision a slow reversed swell that
# opens like an eyelid. Nothing rings; the voice is the breath.
def dm_tap(src='k_soft_medium_1', s=0, cloth='k_cloth_2', cs=-4, f0=118, f1=70, seed=0, airy=-23):
    tr = smix((0, transient(src, s, 150, 5200, 6, -6, 0.13)), (0.004, transient(cloth, cs, 180, 4600, 5, -9, 0.1), -6),
              (0, click(0.003, 1600, 5200, 1900 + seed), -19))
    x = smix((0, widen(tr, 0.3)), (0.001, body('felt', f0, f1, 0.17, 0.04), -7), (0.004, air(0.12, 2600, 1500, 0.04, 1500, 1900 + seed), airy))
    return room(x, 0.09, 0.4, 1900 + seed)


def dm_breath(d=0.5, lo=300, hi=3200, g=-6, seed=0):
    """air drawn in (reversed) and let out, band-limited and soft: a sleeper."""
    inn = contour(BP(swell_rev('fs683101_whoosh', -4, d * 0.55), lo, hi), [(0, -36), (d * 0.5, g), (d * 0.55, -40)])
    return inn


def dm_move_self():
    x = smix((0, dm_tap('k_soft_medium_1', -1, 'k_cloth_2', -4, 120, 72, 1)), (0.07, dm_breath(0.2, 600, 2600, -1), -12), (0.14, dm_tap('k_cloth_2', -9, 'k_cloth_3', -9, 90, 60, 14, -30), -9))
    return cue(x, UI_LUFS, 0.4)


def dm_move_opponent():
    a = dm_tap('k_soft_medium_1', 1, 'k_cloth_3', -3, 142, 80, 2, -22)
    return cue(smix((0, dm_breath(0.18, 500, 2400, -4), -8), (0.15, a), (0.27, dm_tap('k_cloth_3', -8, 'k_cloth_2', -8, 96, 60, 15, -30), -11)), UI_LUFS - 0.5, 0.46)


def dm_capture():
    """a heavy pillow thump, cloth dragged slow, a low fall."""
    tr = smix((0, transient('k_soft_heavy_0', -3, 120, 4800, 7, -5, 0.14)), (0, transient('k_leather_drop', -4, 150, 5200, 6, -7, 0.1), -6))
    drag = pan(HP(LP(cut(S('k_cloth_4'), 0.26, 0.1), 3600), 350), 0.4)
    x = smix((0, widen(tr, 0.3)), (0.001, body('felt', 84, 40, 0.3, 0.06), -3), (0.06, drag, -3), (0, subdrop(58, 34, 0.5, 0.25), -10))
    return cue(room(x, 0.1, 0.45, 1903), UI_LUFS + 0.5, 0.46)


def dm_move_check():
    """a breath caught: air drawn in sharply and held, one dull beat."""
    inn = dm_breath(0.34, 700, 4200, -2)
    beat = smix((0, transient('k_soft_heavy_0', -4, 100, 4300, 6, -3, 0.12)), (0, thump(78, 48, 0.16, 0.05), -6))
    x = smix((0, inn), (0.33, widen(beat, 0.4), 1))
    return cue(room(x, 0.1, 0.45, 1904), UI_LUFS + 0.5, 0.6)


def dm_castle():
    return cue(castle_of(dm_tap('k_soft_medium_1', 1, 'k_cloth_3', -3, 104, 62, 5), dm_tap('k_soft_medium_1', -2, 'k_cloth_2', -5, 92, 54, 6), 'k_cloth_2', -14), UI_LUFS, 0.4)


def dm_promote():
    """set down, then a held viola breath rises a fourth and fades before it lands."""
    hit_ = dm_tap('k_soft_medium_1', 2, 'k_cloth_3', -2, 140, 76, 7, -22)
    rise = contour(pad([50, 55], 0.52, attack=0.18, lpf=2600, width=0.7, gains=[0, -3], section=['viola', 'viola'], glide_=1.5), [(0, -28), (0.34, 0), (0.52, -34)])
    return cue(plate(smix((0, hit_), (0.07, rise, -2), (0.05, dm_breath(0.4, 600, 3000, -8), -4)), 0.07, 0.55, 4800, 0.01, 300, 1907), UI_LUFS + 0.5, 0.62)


def dm_bed(d):
    """a sleeping room: low organ D with a breath of air, rising and falling like chest."""
    h = smix((0, LP(cut(S('v_organ_D2') if False else S('v_organ_C2'), d, 0.2), 380)), (0, BP(cut(S('fs146932_wind', onset=False), d, 0.3), 250, 1400), -6))
    return contour(h, [(0, -42), (d * 0.3, -14), (d * 0.5, -22), (d * 0.75, -13), (d, -42)])


def dm_start():
    """falling asleep: a slow breath in, the bed settles under it, a bowed D minor swells a half step flat and a soft pulse closes
    the eye. ~2.8 s."""
    br = smix((0.1, dm_breath(0.9, 250, 2800, -5)), (1.4, dm_breath(1.0, 200, 2400, -7), -2))
    cl = contour(pad([38, 45, 50, 53, 61], 1.7, attack=0.55, lpf=2200, width=1.0, gains=[0, -1, -2, -4, -6], section=['cello', 'cello', 'viola', 'viola', 'violin'], glide_=-1.0),
                 [(0, -30), (0.7, -3), (1.2, 0), (1.7, -20)])
    beat = smix((0, thump(70, 42, 0.2, 0.05)), (0, transient('k_soft_heavy_0', -5, 100, 4000, 6, -3, 0.2), -5))
    x = smix((0, dm_bed(2.7), -2), (0, widen(br, 0.6), -4), (0.8, cl, -3), (2.2, widen(beat, 0.3), -5))
    x = hall(x, 0.22, 2.0, 2800, 0.02, 160, 1911)
    x = _tone(mbcomp(x, thr=(-16.0, -22.0, -26.0), ratio=(1.8, 2.0, 2.0)), 1)
    return master(lead(x), ST_LUFS - 1, 's', max_len=3.0)


def dm_victory():
    """waking: the breath comes out slow, the bed lifts a fifth and an open major chord rises on cellos and violas."""
    chord = pad([38, 45, 54, 57, 62, 66, 69], 2.0, attack=0.6, lpf=4200, close=3200, width=1.2, gains=[0, -1, -2, -3, -3, -5, -6],
                section=['cello', 'cello', 'cello', 'viola', 'viola', 'violin', 'violin'])
    chord = contour(chord, [(0, -34), (1.3, 0), (1.7, -3), (2.0, -18)])
    x = smix((0, dm_breath(0.9, 250, 3200, -4), 0), (0.5, chord, -2), (0.9, dm_bed(1.6), -10))
    x = hall(x, 0.22, 2.0, 3600, 0.02, 160, 1912)
    x = _tone(mbcomp(x, thr=(-15.0, -22.0, -26.0), ratio=(1.7, 2.0, 2.0)), 1)
    return master(lead(x), ST_LUFS, 's', max_len=2.8)


def dm_defeat():
    """it came true: the breath stops mid-way, a long gap, a low D falls and does not come back."""
    thud = LP(cut(S('k_soft_heavy_0'), 0.4, 0.1), 1200)
    return result([26, 33, 38, 41], 1.0, 2.7, 900, 300, ['cello', 'cello', 'cello', 'viola'], [0, -1, -4, -6], thud,
                  contour(BP(cut(S('fs146932_wind', onset=False), 2.0, 0.5), 140, 1300), [(0, -42), (1.0, -16), (2.0, -44)]), -15, lufs=ST_LUFS - 1, att=0.9, glide_=-3.0, seed=1913)


def dm_draw():
    two = smix((0, pan(dm_tap('k_soft_medium_1', -4, 'k_cloth_2', -4, 100, 58, 12), -0.5)),
               (0.7, pan(dm_tap('k_soft_medium_1', -2, 'k_cloth_3', -5, 86, 50, 13), 0.5)))
    return result([38, 45, 57, 62], 1.4, 2.3, 1800, 1100, ['cello', 'cello', 'viola', 'viola'], [0, -3, -4, -8], two,
                  dm_bed(1.6), -14, lufs=ST_LUFS - 1, att=1.0, pad_db=-12, hall_=(0.1, 0.8, 3000), seed=1914)


def dm_cine_hit():
    x = smix((0, dm_breath(0.45, 250, 2600, -2), -3), (0.4, sub(36, 26, 0.2, 1.7, 0.6), -4),
             (0.4, contour(LP(cut(S('v_organ_C2'), 1.3, 0.2), 240), [(0, -4), (1.3, -40)]), -6),
             (0.42, contour(BP(cut(S('fs189779_boom'), 1.3, 0.2), 50, 700), [(0, -9), (1.2, -40)]), -8))
    return master(lead(hall(x, 0.12, 1.3, 1700, 0.02, 150, 1915)), HIT_LUFS, 's', max_len=1.9)


def dm_jumpscare():
    """you wake: a heavy beat, a breath hauled in over it getting louder, then the second beat lands on the top of the breath and cuts it."""
    rush = contour(BP(swell_rev('fs446010_backwoosh', -2, 0.7), 300, 5200), [(0, -34), (0.65, -2), (0.7, -40)])
    beat = smix((0, transient('k_soft_heavy_0', -2, 110, 5200, 7, -2, 0.14)), (0, thump(52, 34, 0.18, 0.05), -3))
    x = smix((0, widen(beat, 0.5), -3), (0.1, subdrop(40, 24, 0.9, 0.5), -8), (0.25, widen(rush, 0.6), -2), (0.95, widen(beat, 0.5), 0), (0.95, subdrop(36, 22, 0.8, 0.4), -6))
    return master(lead(hall(x, 0.1, 0.9, 2800, 0.01, 150, 1916)), SCARE_LUFS, 's', max_len=1.8)


def dm_vision():
    """a vision: a slow reversed breath opens upward, a soft low viola tone bends a semitone and fades, no ring."""
    sw = contour(BP(swell_rev('fs683101_whoosh', -3, 0.7), 400, 5000), [(0, -36), (0.62, -3), (0.7, -42)])
    tone = contour(HP(BP(cut(S('fs146932_wind', onset=False), 0.8, 0.2), 700, 2600), 500), [(0, -38), (0.45, -6), (0.8, -42)])
    x = smix((0, widen(sw, 0.5), -2), (0.1, widen(tone, 0.6), -6))
    return cue(room(x, 0.09, 0.5, 1917), UI_LUFS + 1.0, 0.95)


import os as _os
DMP = float(_os.environ.get('DMP', '0.24'))


def dm_strike():
    """the vision lands: a dry yank of cloth and at once the dull blow with its body, then a long breath let out over a fading drag."""
    yank = smix((0, transient('k_cloth_3', 2, 90, 6200, 6, -3, 0.05)), (0, click(0.003, 1500, 6500, 1919), -12))
    tr = smix((0.03, transient('k_punch_heavy_1', -4, 110, 4800, 7, -4, 0.14)), (0.032, transient('k_soft_heavy_0', -1, 140, 4400, 6, -6, 0.1), -4))
    out = contour(HP(BP(cut(S('fs683101_whoosh', onset=False), 0.7, 0.2), 300, 2600), 250), [(0, -22), (0.25, -12), (0.7, -44)])
    x = smix((0, widen(yank, 0.4), -2), (0, widen(tr, 0.3)), (0.03, body('felt', 76, 38, 0.34, 0.06), -3), (0.03, subdrop(52, 30, 0.5, 0.25), -8), (0.12, out, -4),
             (0.3, pan(HP(LP(cut(S('k_cloth_4'), 0.3, 0.08), 2600), 300), 0.5), -10))
    two = smix((0.2, pan(dm_tap('k_soft_medium_1', -3, 'k_cloth_2', -4, 150, 84, 21, -26), -0.4), -7), (0.36, pan(dm_tap('k_soft_medium_1', -6, 'k_cloth_3', -5, 190, 104, 22, -28), 0.4), -11))
    sw = contour(BP(cut(S('fs146932_wind', onset=False), 0.9, 0.2), 200, 1800), [(0, -40), (0.5, -9), (0.9, -44)])
    pre = contour(HP(swell_rev('k_cloth_3', -2, DMP), 350), [(0, -36), (0.9*DMP, -3), (DMP, -42)])
    x = smix((DMP, x), (DMP, two), (DMP+0.05, widen(sw, 0.5), -2), (0, widen(pre, 0.5), -3))
    x = peq(x, 2600, 5.0, 0.9)
    return cue(room(x, 0.1, 0.45, 1918), UI_LUFS + 1.5, 1.35)

# ======================================================================= Stockfish, 100 Elo per point (v_RumEOi10w): an engine whose
# rating is spent. Dry chip and metal-latch ticks that fall in pitch like a counter running down, a low cello fifth that sinks a
# step each time it is struck, a cold organ A underneath. The Elo-drop cue (sfe_drop) is a stepped fall of ticks over a sub glide.
def sfe_tap(src='k_chip_lay_1', s=0, aux='k_metal_click', ss=-6, f0=170, f1=96, seed=0, airy=-27):
    tr = smix((0, transient(src, s, 240, 7200, 6, -7, 0.08)), (0.002, transient(aux, ss + 3, 300, 6800, 5, -9, 0.06), -8),
              (0, click(0.002, 3000, 7800, 2100 + seed), -17))
    x = smix((0, widen(tr, 0.15)), (0.001, body('sine', f0, f1, 0.11, 0.04), -8), (0.003, air(0.07, 4600, 2600, 0.02, 1500, 2100 + seed), airy))
    return room(x, 0.04, 0.22, 2100 + seed)


def sfe_count(n=5, gap0=0.1, grow=1.12, f0=210, step=0.9, seed=0, g0=0):
    """a counter running down: n ticks, every one lower, the gaps opening a little."""
    t, g, ev = 0.0, gap0, []
    for i in range(n):
        ev.append((t, sfe_tap('k_chip_lay_1', -1 - i, 'k_metal_click', -6, f0 * (step ** i), f0 * 0.55 * (step ** i), seed + i, -30), g0 - 1.0 * i))
        t += g; g *= grow
    return smix(*ev)


def sfe_move_self():
    return cue(sfe_tap('k_chip_lay_1', 0, 'k_metal_click', -6, 190, 104, 1), UI_LUFS, 0.26)


def sfe_move_opponent():
    a = sfe_tap('k_chip_lay_3', 1, 'k_metal_click', -5, 140, 80, 2, -25)
    return cue(smix((0, a), (0.07, sfe_tap('k_chip_lay_1', -5, 'k_metal_latch', -10, 112, 64, 3, -30), -10)), UI_LUFS - 0.5, 0.32)


def sfe_capture():
    """taken: a flat slap, chips scattered, a short run of falling ticks."""
    tr = smix((0, transient('k_punch_medium_0', -1, 150, 5600, 7, -6, 0.1)), (0.002, transient('k_chips_collide_2', 0, 220, 6200, 6, -8, 0.09), -5))
    x = smix((0, widen(tr, 0.3)), (0.001, body('sine', 104, 50, 0.18, 0.06), -4), (0.09, sfe_count(3, 0.08, 1.15, 180, 0.88, 5, -3), -6))
    return cue(room(x, 0.07, 0.33, 2121), UI_LUFS + 0.5, 0.44)


def sfe_move_check():
    """check: two quick ticks a fifth apart, the second one left hanging."""
    x = smix((0, sfe_tap('k_chip_lay_1', 2, 'k_metal_click', -4, 230, 130, 6)), (0.12, sfe_tap('k_chip_lay_3', -2, 'k_metal_latch', -5, 154, 90, 7), -2))
    return cue(room(x, 0.07, 0.33, 2122), UI_LUFS + 0.5, 0.5)


def sfe_castle():
    return cue(castle_of(sfe_tap('k_chip_lay_1', 1, 'k_metal_click', -5, 160, 90, 8), sfe_tap('k_chip_lay_3', -2, 'k_metal_latch', -8, 132, 76, 9), 'k_chips_handle_1', -13), UI_LUFS, 0.36)


def sfe_promote():
    """set down, then a cello fifth leans up and is cut off."""
    hit_ = sfe_tap('k_chip_lay_1', 3, 'k_metal_click', -4, 220, 120, 10, -25)
    rise = contour(pad([45, 52], 0.46, attack=0.1, lpf=3400, width=0.6, gains=[0, -2], section=['cello', 'cello']), [(0, -28), (0.3, 0), (0.46, -32)])
    return cue(plate(smix((0, hit_), (0.05, rise, -3), (0.1, sfe_count(2, 0.09, 1.0, 260, 1.12, 30), -9)), 0.06, 0.5, 4800, 0.01, 280, 2123), UI_LUFS + 0.5, 0.56)


def sfe_drone(d):
    h = smix((0, LP(cut(S('v_organ_C2'), d, 0.2), 520)), (0, LP(cut(S('v_organ_F#2'), d, 0.2), 420), -8))
    return contour(h, [(0, -42), (0.5, -17), (d - 0.7, -17), (d, -42)])


def sfe_start():
    """a rating spent: a cold organ pair, a row of ticks falling away from a high one (3600 coming down), a cello fifth that sinks. ~2.7 s."""
    air_ = contour(BP(cut(S('fs146932_wind', onset=False), 2.4, 0.4), 900, 5200), [(0, -44), (0.5, -15), (1.6, -13), (2.4, -44)])
    st = smix((0.1, sfe_count(7, 0.12, 1.08, 300, 0.89, 40), -1), (1.5, sfe_tap('k_chip_lay_3', -4, 'k_metal_latch', -8, 90, 52, 60, -28), -3))
    cl = contour(pad([40, 47, 52], 1.6, attack=0.5, lpf=3000, width=0.8, gains=[0, -2, -4], section=['cello', 'cello', 'viola'], glide_=-1.5), [(0, -30), (0.5, -4), (1.0, 0), (1.6, -20)])
    x = smix((0, sfe_drone(2.6), -13), (0, widen(air_, 0.5), -9), (0, st, -2), (0.9, cl, -3))
    x = hall(x, 0.2, 1.8, 3200, 0.02, 160, 2131)
    x = _tone(mbcomp(x, thr=(-16.0, -22.0, -26.0), ratio=(1.8, 2.0, 2.0)), 1)
    return master(lead(x), ST_LUFS - 1, 's', max_len=2.9)


def sfe_victory():
    """the engine runs dry: the counter's last ticks land low and slow, then a wide chord opens."""
    chord = pad([36, 43, 52, 59, 64, 71], 2.0, attack=0.5, lpf=5200, close=4400, width=1.1, gains=[0, -1, -2, -3, -4, -6],
                section=['cello', 'cello', 'cello', 'viola', 'viola', 'violin'])
    chord = contour(chord, [(0, -34), (1.3, 0), (1.7, -3), (2.0, -18)])
    x = smix((0, sfe_count(5, 0.16, 1.2, 150, 0.92, 70), 0), (0.7, chord, -1))
    x = hall(x, 0.22, 2.0, 4000, 0.02, 160, 2132)
    x = _tone(mbcomp(x, thr=(-15.0, -22.0, -26.0), ratio=(1.7, 2.0, 2.0)), 1)
    return master(lead(x), ST_LUFS, 's', max_len=2.8)


def sfe_defeat():
    """full strength after all: a fast hard run of ticks that does not slow, then a low fall that is cut off."""
    knock = sfe_count(6, 0.07, 0.95, 230, 0.97, 80)
    return result([33, 40, 45, 52], 1.1, 2.6, 900, 300, ['cello', 'cello', 'cello', 'viola'], [0, -1, -4, -6], knock,
                  contour(BP(cut(S('fs146932_wind', onset=False), 2.0, 0.5), 140, 1400), [(0, -42), (1.0, -17), (2.0, -44)]), -16, lufs=ST_LUFS - 1, att=0.8, glide_=-3.0, seed=2133)


def sfe_draw():
    """a rating held level: three even ticks, no fall, an open low fifth that just stops."""
    ev = smix((0, sfe_tap('k_chip_lay_1', -2, 'k_metal_click', -6, 150, 84, 12)), (0.34, sfe_tap('k_chip_lay_1', -2, 'k_metal_click', -6, 150, 84, 13), -1), (0.68, sfe_tap('k_chip_lay_1', -2, 'k_metal_click', -6, 150, 84, 14), -2))
    return result([38, 45, 57, 62], 1.2, 2.2, 1800, 1100, ['cello', 'viola', 'viola', 'violin'], [0, -2, -5, -8], ev,
                  sfe_drone(1.4), -20, lufs=ST_LUFS - 1, att=1.0, pad_db=-11, hall_=(0.1, 0.8, 3400), seed=2144)


def sfe_cine_hit():
    x = smix((0.02, sfe_count(3, 0.12, 1.1, 190, 0.85, 4), 0), (0.03, sub(36, 27, 0.2, 1.6, 0.6), -4),
             (0.1, contour(BP(cut(S('fs189779_boom'), 1.2, 0.2), 55, 800), [(0, -8), (1.1, -40)]), -8))
    return master(lead(hall(x, 0.12, 1.2, 1800, 0.02, 150, 2135)), HIT_LUFS, 's', max_len=1.7)


def sfe_jumpscare():
    st = sfe_count(8, 0.08, 0.9, 260, 0.95, 90)
    slap = smix((0, transient('k_punch_heavy_1', -3, 130, 5800, 8, -2, 0.12)), (0, thump(56, 36, 0.14, 0.05), -4))
    return master(lead(hall(smix((0, st, -2), (0.6, slap, 0)), 0.1, 0.9, 2200, 0.02, 150, 2136)), SCARE_LUFS, 's', max_len=1.4)


def sfe_drop():
    """the rating drops: a stepped fall of ticks over a sub glide and a thin breath of air."""
    steps = sfe_count(5, 0.085, 1.06, 320, 0.84, 100, -2)
    fall = smix((0, sub(70, 32, 0.1, 0.55, 0.5), -3), (0.02, contour(BP(cut(S('fs146932_wind', onset=False), 0.6, 0.1), 300, 2600), [(0, -40), (0.2, -16), (0.6, -44)]), -5))
    return master(lead(hall(smix((0, steps, -1), (0, fall, -1)), 0.08, 0.6, 2600, 0.02, 150, 2137)), UI_LUFS + 1.0, 's', max_len=0.9)

# Can YOU Get a Blorne Move? (Rx3xiYu9mTI): the 'blq' set lives in modes_blq.py (it registers TONE['blq'])
import modes_blq as BLQ  # noqa: E402

SETS = {
    # id: (asset dir, prefix, {event: recipe or existing file})
    'Qkj02_53ZBk': ('Qkj02_53ZBk', 'sov', {
        'game-start': sov_start, 'move-self': sov_move_self, 'move-opponent': sov_move_opponent, 'capture': sov_capture,
        'move-check': sov_move_check, 'castle': sov_castle, 'promote': sov_promote, 'victory': sov_victory,
        'defeat': sov_defeat, 'draw': sov_draw}),
    'b2QHgQAQTp0': ('b2QHgQAQTp0', 's4k', {
        'game-start': s4k_start, 'move-self': s4k_move_self, 'move-opponent': s4k_move_opponent, 'capture': s4k_capture,
        'move-check': s4k_move_check, 'castle': s4k_castle, 'promote': s4k_promote, 'victory': s4k_victory,
        'defeat': s4k_defeat, 'draw': s4k_draw, 'cine-hit': s4k_cine_hit, 'jumpscare': s4k_jumpscare}),
    'agJbUnr6PCQ': ('agJbUnr6PCQ', 'pin', {
        'game-start': pin_start, 'move-self': pin_move_self, 'move-opponent': pin_move_opponent, 'capture': pin_capture,
        'move-check': pin_move_check, 'castle': pin_castle, 'promote': pin_promote, 'victory': pin_victory,
        'defeat': pin_defeat, 'draw': pin_draw, 'cine-hit': pin_cine_hit, 'jumpscare': pin_jumpscare}),
    'HuZlhHnES7M': ('icm-scp4975', 'crk', {
        'game-start': crk_start, 'move-self': crk_move_self, 'move-opponent': crk_move_opponent, 'capture': crk_capture,
        'move-check': crk_move_check, 'castle': crk_castle, 'promote': crk_promote, 'victory': crk_victory,
        'defeat': crk_defeat, 'draw': crk_draw, 'cine-hit': crk_cine_hit, 'jumpscare': crk_jumpscare}),
    'Mg2Upjjo2yg': ('Mg2Upjjo2yg', 'j11', {
        'move-self': j11_move_self, 'move-opponent': j11_move_opponent, 'capture': j11_capture, 'move-check': j11_move_check,
        'castle': j11_castle, 'promote': j11_promote, 'draw': j11_draw}),
    'JUlTxosCXuk': ('JUlTxosCXuk', 's2774', {
        'move-self': sl_move_self, 'move-opponent': sl_move_opponent, 'capture': sl_capture, 'move-check': sl_move_check,
        'castle': sl_castle, 'promote': sl_promote, 'victory': sl_victory, 'defeat': sl_defeat, 'draw': sl_draw,
        'cine-hit': sl_cine_hit, 'jumpscare': sl_jumpscare}),
    'BYg7rV53WrM': ('BYg7rV53WrM', 'dark', {
        'move-self': dk_move_self, 'move-opponent': dk_move_opponent, 'capture': dk_capture, 'move-check': dk_move_check,
        'castle': dk_castle, 'promote': dk_promote, 'victory': dk_victory, 'defeat': dk_defeat, 'draw': dk_draw,
        'cine-hit': dk_cine_hit, 'jumpscare': dk_jumpscare}),
    'gHAmif0TenY': ('gHAmif0TenY', 'waldo', {
        'move-self': wd_move_self, 'move-opponent': wd_move_opponent, 'capture': wd_capture, 'move-check': wd_move_check,
        'castle': wd_castle, 'promote': wd_promote, 'victory': wd_victory, 'defeat': wd_defeat, 'draw': wd_draw,
        'cine-hit': wd_cine_hit}),
    '3eP9gACPu-E': ('3eP9gACPu-E', 'bmh', {
        'game-start': bmh_start, 'move-self': bmh_move_self, 'move-opponent': bmh_move_opponent, 'capture': bmh_capture,
        'move-check': bmh_move_check, 'castle': bmh_castle, 'promote': bmh_promote, 'victory': bmh_victory,
        'defeat': bmh_defeat, 'draw': bmh_draw, 'brilliant': bmh_brilliant}),
    'Wxicoona1IY': ('Wxicoona1IY', 'bln', BLN.BOARD),
    '0fDt_06T5Y4': ('0fDt_06T5Y4', 'dog', DOG.BOARD),
    'bAH8qYUsPrE': ('bAH8qYUsPrE', 'evm', EVM.BOARD),
    'P5shB13fkR8': ('P5shB13fkR8', 'trk', TRK.BOARD),
    'lbGTc1ZP9kI': ('lbGTc1ZP9kI', 'cml', {
        'game-start': cml_start, 'move-self': cml_move_self, 'move-opponent': cml_move_opponent, 'capture': cml_capture,
        'move-check': cml_move_check, 'castle': cml_castle, 'promote': cml_promote, 'victory': cml_victory,
        'defeat': cml_defeat, 'draw': cml_draw}),
    'q7wjyqzIcSA': ('q7wjyqzIcSA', 'alf', {
        'game-start': alf_start, 'move-self': alf_move_self, 'move-opponent': alf_move_opponent, 'capture': alf_capture,
        'move-check': alf_move_check, 'castle': alf_castle, 'promote': alf_promote, 'victory': alf_victory,
        'defeat': alf_defeat, 'draw': alf_draw}),
    'q5YUvZH0_60': ('q5YUvZH0_60', 'sgt', {
        'game-start': sgt_start, 'move-self': sgt_move_self, 'move-opponent': sgt_move_opponent, 'capture': sgt_capture,
        'move-check': sgt_move_check, 'castle': sgt_castle, 'promote': sgt_promote, 'victory': sgt_victory,
        'defeat': sgt_defeat, 'draw': sgt_draw}),
    'zOxwjTm3cB4': ('zOxwjTm3cB4', 'nn', {
        'game-start': nn_start, 'move-self': nn_move_self, 'move-opponent': nn_move_opponent, 'capture': nn_capture,
        'move-check': nn_move_check, 'castle': nn_castle, 'promote': nn_promote, 'victory': nn_victory,
        'defeat': nn_defeat, 'draw': nn_draw, 'cine-hit': nn_cine_hit, 'jumpscare': nn_jumpscare}),
    'OMs99DNAEHg': ('OMs99DNAEHg', 'jd', {
        'game-start': jd_start, 'move-self': jd_move_self, 'move-opponent': jd_move_opponent, 'capture': jd_capture,
        'move-check': jd_move_check, 'castle': jd_castle, 'promote': jd_promote, 'victory': jd_victory,
        'defeat': jd_defeat, 'draw': jd_draw, 'cine-hit': jd_cine_hit, 'jumpscare': jd_jumpscare}),
    '3YnsJ9oG6Ds': ('3YnsJ9oG6Ds', 'si', {
        'game-start': si_start, 'move-self': si_move_self, 'move-opponent': si_move_opponent, 'capture': si_capture,
        'move-check': si_move_check, 'castle': si_castle, 'promote': si_promote, 'victory': si_victory,
        'defeat': si_defeat, 'draw': si_draw, 'cine-hit': si_cine_hit, 'jumpscare': si_jumpscare}),
    'v_RumEOi10w': ('v_RumEOi10w', 'sfe', {
        'game-start': sfe_start, 'move-self': sfe_move_self, 'move-opponent': sfe_move_opponent, 'capture': sfe_capture,
        'move-check': sfe_move_check, 'castle': sfe_castle, 'promote': sfe_promote, 'victory': sfe_victory,
        'defeat': sfe_defeat, 'draw': sfe_draw}),
    'pZMbnxzzCus': ('pZMbnxzzCus', 'dm', {
        'game-start': dm_start, 'move-self': dm_move_self, 'move-opponent': dm_move_opponent, 'capture': dm_capture,
        'move-check': dm_move_check, 'castle': dm_castle, 'promote': dm_promote, 'victory': dm_victory,
        'defeat': dm_defeat, 'draw': dm_draw, 'cine-hit': dm_cine_hit, 'jumpscare': dm_jumpscare}),
    'Rx3xiYu9mTI': ('Rx3xiYu9mTI', 'blq', BLQ.BOARD),
}

SHORT = {'game-start': 'start', 'move-self': 'move', 'move-opponent': 'move_opp', 'capture': 'capture', 'move-check': 'check',
         'castle': 'castle', 'promote': 'promote', 'victory': 'victory', 'defeat': 'defeat', 'draw': 'draw',
         'cine-hit': 'cinehit', 'jumpscare': 'scare', 'brilliant': 'brilliant'}
RECIPES, OUT, WIRE = {}, {}, {}
for _id, (_dir, _pre, _ev) in SETS.items():
    WIRE[_id] = {}
    for _e, _fn in _ev.items():
        _n = _pre + '_' + SHORT[_e]
        RECIPES[_n] = _fn
        OUT[_n] = 'assets/modes/%s/%s.mp3' % (_dir, _n)
        WIRE[_id][_e] = OUT[_n]

# John Doe's own cues (SCP-2852): extra files, wired by hand into the mode's sounds map (names jd_step/jd_morph/jd_take)
for _n, _fn in (('jd_step', jd_step), ('jd_morph', jd_morph), ('jd_take', jd_take)):
    RECIPES[_n] = _fn
    OUT[_n] = 'assets/modes/OMs99DNAEHg/%s.mp3' % _n

# the Blorne hunt's own cues (Wxicoona1IY): extra files wired by hand (names bln_reveal / bln_breath / bln_buzz)
for _n, _fn in BLN.EXTRA:
    RECIPES[_n] = _fn
    OUT[_n] = 'assets/modes/Wxicoona1IY/%s.mp3' % _n

# Talking Dog John's own cues (0fDt_06T5Y4): extra files wired by hand (names dog_ask / dog_allow / dog_deny / dog_gone)
for _n, _fn in DOG.EXTRA:
    RECIPES[_n] = _fn
    OUT[_n] = 'assets/modes/0fDt_06T5Y4/%s.mp3' % _n

# Evil Mittens' own cues (bAH8qYUsPrE): extra files wired by hand (names evm_arm / evm_zap / evm_gone)
for _n, _fn in EVM.EXTRA:
    RECIPES[_n] = _fn
    OUT[_n] = 'assets/modes/bAH8qYUsPrE/%s.mp3' % _n

# the Tricky hunt's own cue (P5shB13fkR8): extra file wired by hand (trk_reveal)
for _n, _fn in TRK.EXTRA:
    RECIPES[_n] = _fn
    OUT[_n] = 'assets/modes/P5shB13fkR8/%s.mp3' % _n

# Noname's own cues (SCP-2521): extra files, wired by hand into the mode's sounds map (names nn_step / nn_vanish)
for _n, _fn in (('nn_step', nn_step), ('nn_vanish', nn_vanish)):
    RECIPES[_n] = _fn
    OUT[_n] = 'assets/modes/zOxwjTm3cB4/%s.mp3' % _n

# SCP-1875's own cue (the over-4000 glitch move): extra file wired by hand (name si_glitch)
RECIPES['si_glitch'] = si_glitch
OUT['si_glitch'] = 'assets/modes/3YnsJ9oG6Ds/si_glitch.mp3'

# the dream man's own cues (SCP-990): extra files wired by hand (names dm_vision / dm_strike)
for _n, _fn in (('dm_vision', dm_vision), ('dm_strike', dm_strike)):
    RECIPES[_n] = _fn
    OUT[_n] = 'assets/modes/pZMbnxzzCus/%s.mp3' % _n

# the Elo-drop cue (Stockfish, 100 Elo per point): extra file wired by hand (name sfe_drop)
RECIPES['sfe_drop'] = sfe_drop
OUT['sfe_drop'] = 'assets/modes/v_RumEOi10w/sfe_drop.mp3'
