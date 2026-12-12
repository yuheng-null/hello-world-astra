"""Final mix of Between Two Clicks. No voice tracks or recorded samples.
The reprises use the same instruments, but new voicings, transitions, foley
and a separate eight-bar orchestral passage between the two drops.
"""

import numpy as np
import pyloudnorm as loud
import soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d

from coda import FINAL_SONG, LENGTH, RECALL, START
from common import FPS, OUT, SR, TMP
from edit import SCORE
from music import (
    H,
    amp,
    env,
    exp,
    hp,
    hz,
    lp,
    noise,
    peak,
    percussion,
    phase,
    pi,
    piece,
    ping,
    ramp,
    rev,
    sec,
    sin,
    sweep,
)
from resonance import play as surface_sound


def bus(length):
    return np.zeros((round(length * SR), 2), "f4")


def put(track, at, y, v=1.0, pan=0.0):
    a = round(at * SR)
    lo = max(0, -a)
    hi = min(len(y), len(track) - a)
    if hi <= lo:
        return
    x = y[lo:hi]
    if x.ndim == 1:
        track[a + lo : a + hi, 0] += x * (v * (1.0 - pan) ** 0.5)
        track[a + lo : a + hi, 1] += x * (v * (1.0 + pan) ** 0.5)
    else:
        track[a + lo : a + hi] += x * v


def level(y):
    return loud.Meter(SR).integrated_loudness(y)


def moved(y, target):
    return y * amp(target - level(y))


def cym(d, band=5150):
    t = sec(d)
    x = hp(lp(noise(t), band), 811)
    return peak(x * exp(-t * 5.1 / d) * env(t, 0.006, 0.19))


def boom(f=41, d=1.88, source=185):
    t = sec(d)
    b = sin(sweep(source, f, t, 0.049)) * exp(-3.71 * t / d)
    b += sin(sweep(source * 2.1, f * 2.0, t, 0.018)) * exp(-6.5 * t / d) * 0.24
    return peak(np.tanh(b * 1.27) * env(t, 0.003, 0.31))


def passby(speed, shift=0.0, tonality=1.0, pan=1):
    # Moving source at a fixed distance. Propagation delay, pitch shift,
    # lateral motion and the noise trail all follow the same trajectory.
    t = sec(speed)
    z = (t / speed - 0.52) * 8.4
    d = np.sqrt(1.0 + z * z)
    mix = sin(sweep(0.56, 0.91, t, 0.43))
    turn = (t - 0.0192 * d * speed) * 2 * pi * 62.0 * 2 ** (shift / 12.0)
    pressure = 0.0
    for h in (1, 2.023, 3.01, 4.65, 6.022, 9.01, 16.0):
        pressure += sin(turn * h + 0.22 * mix) / (h**0.94)
    air = hp(lp(noise(t), 4760), 490) * 0.52 + lp(noise(t), 825) * 3.5
    y = (air + pressure * tonality) * env(t, 0.148 * speed, 0.29 * speed) / d**1.72
    w = 0.86 * z / d * pan
    return peak(np.stack([np.sqrt(1.0 - w) * y, np.sqrt(1.0 + w) * y], axis=1))


def snap(strength=1.0):
    t = sec(0.38)
    x = lp(hp(noise(t), 920), 13400) * exp(-t * 124.0) * 0.39
    for f in (741.0, 1265.0, 2631.0, 4452.0, 6219.0):
        x += sin(sweep(f * 1.17, f, t, 0.003)) * exp(-t * f**0.48 * 1.38) * (0.09 + 182.0 / f)
    return peak(x * env(t, 0.00065, 0.071)) * strength


def snap_cam(dst, t):
    metal = snap()
    for j, (a, v) in enumerate(
        [(-0.081, 0.18), (-0.048, 0.29), (0.0, 0.94), (0.027, 0.58), (0.076, 0.52), (0.118, 0.23)]
    ):
        put(dst, t + a, metal[::2] if j == 3 else metal, v * 0.45, (-1) ** j * 0.24)
    put(dst, t, boom(110, 0.39, 422), 0.16)
    put(dst, t + 0.013, passby(0.19, 14, 0.03, -1), 0.063)


def lift(length, base=92, factor=5.4):
    t = sec(length)
    y = bus(length)
    for side in (-1, 1):
        angle = phase(base * (1.0 + 0.009 * side) * np.power(factor, t / length))
        m = sin(angle) + sin(angle * 2.005) * 0.52 + 0.34 * sin(angle * 3.01)
        jet = hp(lp(noise(t), 5310), 1120)
        jet *= 0.45 + 0.53 * ramp(t, 0.0, length * 0.86)
        put(y, 0, (m * 0.44 + jet) * env(t, 0.96 * length, 0.081), 1.0, 0.87 * side)
    return peak(y)


def room(dst, at, v=0.35, span=1.81):
    # Carry the disappearing room across the next shot. The preceding 500 ms
    # are the only source for this tail, so there is no backward echo.
    start = round(at * SR)
    x = bus(span + 0.56)
    x[: round(0.5 * SR)] = dst[start - round(0.5 * SR) : start]
    x = rev(x, span, 4990)
    x *= env(sec(span + 0.56), 0.47, 0.54)[:, None]
    put(dst, at - 0.5, x, v)


def ocean():
    # Dissolve a D-major horizon into the note. At local second ten
    # the bowed harmonies withdraw to expose a clean 440-cycle sine.
    a = bus(15.4)
    wet = bus(15.4)
    foam = bus(15.4)
    for j, (start, end, name) in enumerate(((-0.93, 3.79, "M"), (2.64, 6.6, "S"), (5.9, 9.8, "A"))):
        n0, *notes = H[name]
        for k, n in enumerate(notes):
            put(wet, start + 0.03 * k, piece("pad", n, end - start), 0.085 if k < 3 else 0.047)
        put(a, start + 0.52, piece("sub", n0, end - start - 0.82), 0.089)
    for j, (t, n) in enumerate([(0.046, 74), (1.52, 69), (2.34, 76), (3.5, 74), (5.97, 69), (7.42, 76)]):
        put(wet, t, piece("bell", n, 2.97), 0.104 - 0.009 * j, sin(2.2 * j) * 0.42)
    wave = surface_sound()
    y = sec(14.0)
    e = 0.185 + 0.064 * ramp(y, 3.0, 10.0)
    e *= 1.0 - 0.41 * ramp(y, 11.73, 13.5)
    put(a, 0, wave * e, 1.0)
    put(wet, 0, wave * e, 0.19)
    for side in [-1, 1]:
        t = sec(13.99)
        v = noise(t)
        air = lp(v, 389) * 1.98 + lp(v, 3329) * 0.33
        shape = (0.58 + 0.4 * sin(t * 1.87 + 0.36 * side)) * env(t, 1.26, 5.5)
        put(foam, -0.65, air * shape, 0.104, side * 0.91)
    for j, t in enumerate([3.0, 5.86, 7.33, 9.69]):
        put(a, t, boom(54 + 17 * j, 0.74), 0.067 - 0.009 * j)
        put(foam, t - 0.52, cym(0.52)[::-1], 0.069 - 0.006 * j)
    # The sine is transcribed into notes, turning the sustained note back into a score.
    for j, n in enumerate([69, 73, 76, 81, 85, 88]):
        put(wet, 12.5 + 0.25 * j, piece("pulse", n, 0.59), 0.09 + 0.007 * j, (-1) ** j * 0.42)
    put(a, 12.18, lift(1.77, 110, 4), 0.097)
    put(a, 13.34, passby(0.99, 12, 0.11), 0.072)
    a += wet + foam + rev(wet, 3.44) * 0.43 + ping(wet, 0.375, 3, 0.39) * 0.26
    return moved(hp(a, 23), -16.15)


def arco(note, d, wide=False):
    # Several independently bowed harmonic voices in a virtual stereo section.
    t = sec(d)
    stack = bus(d)
    for j in range(6):
        width = (j - 2.5) / 2.5
        f = hz(note) * (1.0 + width * (0.0046 if not wide else 0.0067))
        vibrato = ramp(t, 0.039, 0.41) * (0.19 + 0.055 * width) * sin((32.0 + j * 0.44) * t + 1.78 * j)
        v = 2 * pi * f * t + vibrato + 0.21 * sin(t * (3.0 + width) + j * 0.31) + j * 1.66
        z = np.zeros_like(t)
        for k in range(1, 12):
            z += sin(k * v + 1.23 * k * k) / (k**1.11)
        z += hp(lp(noise(t), 5340), 850) * 0.033
        z *= env(t, 0.115 if wide else 0.052, min(0.271, d * 0.41)) * (0.85 - 0.17 * sin(3.7 * t + j))
        put(stack, 0.0028 * j, z, 0.32, width * 0.83)
    return lp(stack, 6940)


def middle():
    # A 3 + 3 + 2 motif on D minor. The ink on paper suspends the pattern.
    bed, low, lead, kit, fx = [bus(17.3) for _ in range(5)]
    kick, snare, taiko, hat, openhat, crash, _tick = percussion()
    duck = np.ones(len(kit), "f4")
    for bar, key in enumerate("DBFCGDBS"):
        a = 2 * bar
        root, *chord = H[key]
        for j, n in enumerate(chord):
            put(bed, a - 0.15 + 0.022 * j, piece("pad", n, 2.61), 0.114 if j < 3 else 0.065)
            put(bed, a + 0.011 * j, arco(n, 2.31, True), 0.075 if j < 4 else 0.049)
        put(low, a, piece("sub", root, 2.16), 0.228)
        for j, b in enumerate((0, 0.75, 1.5)):
            volume = (0.89, 0.58, 0.66)[j]
            if bar == 3:
                volume *= 0.49
            put(bed, a + b, piece("horn", chord[0], 1.14), 0.164 * volume, -0.31)
            put(bed, a + b, piece("horn", chord[1], 1.14), 0.109 * volume, 0.31)
            put(low, a + b, piece("drive", root + 12, 0.58 if j == 0 else 0.4), 0.175 * volume)
            put(kit, a + b, taiko, 0.55 * volume, (-1) ** j * 0.26)
        for j in range(16):
            note = chord[(0, 1, 2, 3, 2, 1, 0, 1, 2, 3, 4, 2, 3, 2, 1, 3)[j]]
            at = a + 0.125 * j
            if bar == 3 and j < 12:
                continue
            put(
                bed,
                at,
                piece("spicc", note, 0.39),
                0.111 + (0.059 if j % 4 == 0 else 0),
                0.62 * sin(j * 1.32),
            )
            put(
                bed,
                at,
                piece("pulse", note + 12, 0.33),
                0.026 if bar < 4 else 0.059,
                0.59 * sin(j * 1.82),
            )
            put(kit, at, openhat if j % 4 == 2 else hat, 0.025 if j % 2 else 0.056, 0.43 * sin(j * 2.3))
        if bar in (0, 2, 4, 6):
            put(kit, a, crash, 0.109, 0.49)
            put(fx, a, boom(hz(root), 2.81), 0.37)
        if bar == 3:
            hits = [0, 1.5]
        elif bar < 4:
            hits = [0, 0.75, 1.5]
        elif bar < 6:
            hits = [0, 0.75, 1.0, 1.5, 1.75]
        else:
            hits = [0, 0.5, 1.0, 1.5]
        for k in hits:
            put(kit, a + k, kick, 0.67 if k == 0 else 0.47)
            idx = round((a + k) * SR)
            w = sec(0.29)
            duck[idx : idx + len(w)] *= 1.0 - 0.65 * env(w, 0.004, 0.276)
        for k in [1.0] if bar < 4 else [0.5, 1.5]:
            put(kit, a + k, snare, 0.43 if bar != 3 else 0.179)
            put(kit, a + k + 0.027, snare, 0.119, -0.37)
        if bar in (1, 5, 7):
            for j in range(7):
                put(kit, a + 1.5 + j * 0.0625, snare, 0.059 + 0.033 * j, sin(j * 2.7) * 0.51)
    melody = [
        (0, 74),
        (0.75, 77),
        (1.5, 81),
        (2.75, 77),
        (3.5, 74),
        (4, 72),
        (4.75, 77),
        (5.5, 81),
        (6, 79),
        (7.25, 76),
        (8, 79),
        (8.75, 82),
        (9.5, 81),
        (10, 77),
        (10.75, 76),
        (11.5, 74),
        (12, 77),
        (12.5, 79),
        (13.0, 81),
        (13.5, 82),
        (14.0, 81),
        (15.0, 76),
        (15.5, 81),
    ]
    for j, (a, n) in enumerate(melody):
        duration = (melody[j + 1][0] if j + 1 < len(melody) else 16) - a
        put(lead, a, arco(n, duration + 0.249), 0.202 if a < 8 else 0.229)
        put(lead, a, piece("piano", n - 12, 1.99), 0.116, -0.35)
        put(lead, a, piece("bell", n, 2.11), 0.089, 0.33)
        if a >= 8:
            put(lead, a, piece("solo", n - 12, duration + 0.171), 0.168, 0.17)
    put(fx, 4.48, lift(1.55, 65, 4.2), 0.13)
    put(fx, 7.26, cym(0.71)[::-1], 0.26)
    put(fx, 12.07, lift(3.76, 78, 9.6), 0.18)
    for n in range(14):
        put(kit, 14 + n * 0.125, snare, 0.086 + n * 0.017, (-1) ** n * 0.51)
    kit += rev(kit, 2.4, 8100) * 0.291
    bed *= duck[:, None] ** 0.74
    low *= duck[:, None]
    lead *= duck[:, None] ** 0.29
    full = bed + lead + low + fx + kit + rev(bed * 0.55 + lead, 3.81) * 0.39 + ping(lead) * 0.37
    full *= env(sec(17.3), 0.011, 0.84)[:, None]
    full = np.tanh(hp(full, 25) * 0.91)
    full *= ramp(sec(17.3), 15.88, 15.706)[:, None]
    return moved(full, -11.93)


def reprise(music):
    """The movements meet on a common bar line. Let gestures from earlier
    scenes take the place of individual percussion hits throughout this pass."""
    a = START * SR
    end = (START + 48) * SR
    kick, snare, taiko, hat, _openhat, crash, tick = percussion()
    big, small = bus(50), bus(50)
    for j, (b, token, *_) in enumerate(RECALL):
        if b in (0, 4, 8, 12, 16, 20, 24.25, 26, 28.5, 32, 36, 40, 44):
            put(big, b, boom(38 if b % 8 == 0 else 46, 1.6), 0.128 if b < 32 else 0.173)
        if token in ("h000", "036", "220", "h094", "x102", "h128", "232", "235", "238"):
            put(small, b - 0.19, passby(0.59, 5, 0.39, (-1) ** j), 0.121)
        if token in ("h072", "h020"):
            for k in range(4):
                put(small, b + k * 0.125, tick[:: 1 + k % 2], 0.117 - 0.012 * k, -0.45 + 0.31 * k)
        if token == "h054":
            t = sec(0.36)
            x = (
                sin(2 * pi * 913 * t) * exp(-53 * t)
                + 0.73 * sin(2 * pi * 419 * t) * exp(-37 * t)
                + hp(noise(t), 1600) * 0.52 * exp(-132 * t)
            )
            put(small, b, x * env(t, 0.00043, 0.09), 0.297, 0.14)
            put(big, b, taiko, 0.141, -0.17)
        if token == "x004":
            t = sec(0.59)
            x = sin(sweep(228, 104, t, 0.013)) * exp(-18 * t) + 0.65 * sin(
                sweep(379, 166, t, 0.008)
            ) * exp(-28 * t)
            x += 0.79 * lp(noise(t), 2700) * exp(-54 * t)
            x = np.tanh(x * 1.23) * env(t, 0.00062, 0.24)
            # Cut to the wide angle on the exact frame of contact.
            put(big, b, x, 0.262, -0.15)
            put(small, b + 0.059, x, 0.078, 0.43)
        if token == "h040":
            for i in range(3):
                put(small, b + 0.131 * i, cym(0.26, 7012), 0.057, 0.54 * sin(i * 3.9))
        if token == "x032":
            put(small, b - 0.36, passby(0.87, 0.0, 0.88, -1), 0.112)
        if token == "x122":
            snap_cam(small, b + 0.414 if b < 30 else b + 0.29)
        if token == "086":
            for k in range(10):
                put(small, b + k * 0.0625, tick, 0.058, -0.61 + 0.126 * k)
        if token in ("h136", "170", "x064", "spectrum"):
            put(small, b - 0.57, passby(1.41, 0, 0.04, (-1) ** j), 0.097)
        if token in ("136", "h112"):
            put(small, b, piece("bell", 81 if token == "136" else 77, 1.51), 0.065, -0.54)
    # Kick / bass / sixteenth grid / lead. Keep adding parts across the launch.
    for j in range(8):
        n0, *chord = H["GBCADBCS"[j]]
        b = 32 + 2 * j
        for k in [0, 0.75, 1.5] if j % 2 == 0 else [0, 0.5, 1.0, 1.5]:
            put(big, b + k, kick, 0.145 if j < 4 else 0.191)
        for k in (0, 1):
            put(big, b + k, piece("sub", n0, 0.82), 0.048 if j < 2 else 0.066)
        for k in range(16):
            p = b + k * 0.125
            if j >= 1:
                n = chord[(1, 3, 2, 4, 3, 1, 0, 2)[k % 8]]
                put(small, p, piece("pulse", n + 12, 0.37), 0.038 + 0.007 * (k % 2), 0.74 * sin(k * 1.61))
            if j >= 2:
                put(small, p, hat, 0.015 + 0.013 * (k % 2), sin(k * 0.89) * 0.6)
        if j >= 2:
            put(small, b, crash, 0.043, 0.41 * (-1) ** j)
            for n in chord[1:3]:
                put(big, b, piece("horn", n, 1.49), 0.057, 0.52 * (-1) ** n)
        if j in (5, 6, 7):
            put(small, b, arco([74, 72, 81][j - 5], 2.07), 0.039)
    for at, span, v in [
        (2.43, 1.54, 0.057),
        (9.64, 2.31, 0.055),
        (13.61, 2.21, 0.07),
        (34.47, 1.49, 0.075),
        (36.27, 3.5, 0.104),
        (42.11, 1.84, 0.071),
        (44.1, 3.63, 0.081),
    ]:
        put(small, at, lift(span, 86, 8.23), v)
    for x0 in (36.0, 37.0, 38.0, 39.0):
        put(big, x0, passby(0.89, 2, 0.8, (-1) ** int(x0)), 0.114)
    for j in range(3):
        for k in range(3 * (j + 1)):
            p = 44 + j + k / (3 * (j + 1))
            put(small, p, snare, 0.047 + 0.015 * j, (-1) ** k * 0.6)
    for j in range(12):
        put(small, 47 + j * 0.0625, taiko, 0.063 + j * 0.007, (-1) ** j * 0.35)
    small += rev(small, 1.83, 6541) * 0.28
    small += rev(hp(big, 130), 3.9, 7319) * 0.26
    t = sec(50)
    grid = np.ones(len(t), "f4")
    for at, stop in [(16.0, 0.21), (32.0, 0.23), (40.0, 0.157), (48.0, 0.19)]:
        grid *= 1.0 - ramp(t, at - stop - 0.06, at - stop + 0.013) * ramp(t, at + 0.006, at)
    emphasis = 1.0 + 0.069 * ramp(t, 25, 36) + 0.051 * ramp(t, 40, 46)
    part = music[a:end]
    part *= emphasis[: len(part), None]
    part += ((big + small) * grid[:, None])[: len(part)]
    # Second hand arriving in the room at full scale, separate from the closing snare.
    put(music, START + 48.0, tick, 0.147)
    put(music, START + 48.0, boom(37, 2.41), 0.11)


def cut_soundtrack(music):
    """Pre-laps and short room tails establish a shared acoustic space."""
    for t, jump in [
        (40, 0.29),
        (112, 0.22),
        (152, 0.29),
        (184, 0.28),
        (208, 0.18),
        (248, 0.38),
        (344, 0.25),
        (376, 0.16),
        (408, 0.32),
        (448, 0.52),
        (462, 0.32),
        (472, 0.31),
        (488, 0.25),
    ]:
        room(music, t, jump, 2.49 if t == 448 else 1.69)
    for at, d, trans, v, bias in [
        (40, 0.94, -3, 0.112, -1),
        (60, 0.62, 12, 0.048, 1),
        (98, 0.57, 15, 0.072, -1),
        (112, 0.86, 0, 0.066, 1),
        (136, 1.57, -5, 0.088, -1),
        (144, 1.12, -8, 0.11, 1),
        (152, 0.74, 12, 0.061, -1),
        (184, 0.72, -8, 0.091, 1),
        (208, 0.96, 8, 0.13, -1),
        (216, 1.27, 0.0, 0.11, -1),
        (224, 0.81, 5, 0.098, 1),
        (228, 0.72, 12, 0.089, -1),
        (232, 1.18, 7, 0.117, 1),
        (238, 0.74, 3, 0.092, -1),
        (248, 1.19, -1, 0.174, 1),
        (344, 2.3, 3, 0.11, -1),
        (376, 0.76, 9, 0.058, 1),
        (408, 0.92, 5, 0.09, -1),
        (424, 1.03, 9, 0.068, 1),
        (432, 1.55, 2, 0.096, -1),
        (440, 1.84, 4, 0.064, 1),
        (472, 0.77, 6, 0.083, -1),
        (488, 0.91, 3, 0.097, 1),
    ]:
        tonal = 0.04 if at in (136, 344, 376, 440) else 0.79 if 208 <= at <= 248 else 0.35
        put(music, at - 0.52 * d, passby(d, trans, tonal, bias), v)
    # Lose the engine as the crystalline surface comes into focus.
    t = sec(2.61)
    f0 = phase(87 + 71 * ramp(t, 0, 0.97) - 117 * ramp(t, 0.95, 1.65))
    roar = (sin(f0) + 0.42 * sin(2 * f0) + 0.183 * sin(3.01 * f0)) * 0.41
    put(music, 246.8, roar * env(t, 0.86, 1.52), 0.152)
    put(music, 248, piece("bell", 81, 2.39), 0.079, 0.36)
    # Ink on water, a moving focus ring and a mechanical shutter.
    put(music, 375.7, snap(), 0.063, -0.13)
    for j in range(15):
        put(music, 375.31 + 0.7 * (j / 14) ** 0.72, snap()[::2], 0.054 + j * 0.003, 0.52 - 0.058 * j)
    for k in (388, 389.95, 391.9, 393.85, 395.8):
        put(music, k, snap(), 0.119, 0.31 * sin(k))
    snap_cam(music, 407.579)
    put(music, 408, boom(40, 2.73), 0.111)
    put(music, 408, cym(2.43, 12700), 0.13, 0.54)
    # Hold the last harmony of the horizon through the hand-off into water.
    for index, note in enumerate((50, 57, 62, 66, 69)):
        put(music, 446.53 + 0.021 * index, piece("pad", note, 3.36), 0.067 - 0.005 * index)
    put(music, 447.18, passby(1.69, -2, 0.017), 0.064)
    put(music, 461.29, passby(1.27, 2, 0.56, -1), 0.103)
    put(music, 461.53, cym(0.47, 8072)[::-1], 0.122, 0.36)
    # Falling sine tail into the waves, once at the first shoreline and once
    # at the reprise. Use the same pitch both times.
    t = sec(2.63)
    for time0 in (135.17, 447.2):
        put(music, time0, sin(2 * pi * 440 * t) * env(t, 0.91, 1.49), 0.018)
    for k in (152.0, 344.0, 376.0, 472.0, 488.0):
        put(music, k, boom(39, 1.95), 0.083)


def finish():
    print("Splicing")
    music = bus(LENGTH)
    old, sr = sf.read(SCORE, dtype="float32")
    assert sr == SR and len(old) == 560 * SR
    for a, b, position in [(0, 408, 0), (498, 538, 408), (422, 472, 462)]:
        put(music, position, old[a * SR : b * SR])
    del old
    # Use the uninterrupted master of the closing cue for the planet, keyboard
    # and eclipse. There is no edit in the piano's decaying notes.
    ending, sr = sf.read(OUT / "Between Two Clicks.flac", start=224 * SR, dtype="float32")
    put(music, 528, ending)
    print("Voice of the sea")
    surf = ocean()
    surf[: round(0.21 * SR)] *= ramp(sec(0.21), 0.0, 0.21)[:, None]
    put(music, 448, surf)
    print("Writing eight bars")
    put(music, 512, middle())
    print("Sound design")
    cut_soundtrack(music)
    reprise(music)
    print("Mastering")
    # Preserve the musical dynamic range. A linked, look-ahead limiter only
    # acts on transients from the added performances.
    assert np.isfinite(music).all()
    before = level(music)
    music *= amp(-13.63 - before)
    pk = maximum_filter1d(np.max(abs(music), axis=1), 3167)
    gain = uniform_filter1d(np.minimum(1.0, 0.786 / np.maximum(0.001, pk)), 1241)
    music *= gain[:, None]
    print(
        "Input LUFS",
        before,
        "Final LUFS",
        level(music),
        "Peak",
        np.max(abs(music)),
        "Worst gain",
        np.min(gain),
        "Pressed",
        np.mean(gain < 0.995),
    )
    for x, y in [(0, 408), (408, 448), (448, 462), (496, 512), (512, 528), (528, 544), (544, 576)]:
        print(x, y, round(level(music[x * SR : y * SR]), 2))
    en = np.sqrt(np.mean(lp(music[:, 0], 190).reshape(-1, SR // FPS) ** 2, axis=1))
    np.save(TMP / "final-levels.npy", np.clip(en / np.percentile(en, 97), 0.013, 1.0).astype("f4"))
    sf.write(FINAL_SONG, music, SR, subtype="PCM_24")
    assert sf.info(FINAL_SONG).frames == LENGTH * SR


if __name__ == "__main__":
    finish()
