"""BETWEEN TWO CLICKS. An original score for Hello World.
No samples, no speech. Oscillators, noise, physical envelopes and convolution.
"""

import time
from functools import lru_cache

import numpy as np
import soundfile as sf
from scipy import signal as dsp

from common import DUR, FPS, OUT, SR, TMP, ordinates

rng = np.random.default_rng(6302026)
F = np.float32
pi = np.pi
sin, exp = np.sin, np.exp
N = DUR * SR


def sec(d):
    return np.arange(round(d * SR), dtype=F) / SR


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def noise(t):
    return rng.standard_normal(len(t), dtype=F)


def amp(x):
    return 10 ** (x / 20)


def lp(x, f, n=2):
    return dsp.sosfilt(dsp.butter(n, f, "lowpass", fs=SR, output="sos"), x, axis=0).astype(F)


def hp(x, f, n=2):
    return dsp.sosfilt(dsp.butter(n, f, "highpass", fs=SR, output="sos"), x, axis=0).astype(F)


def ramp(t, a, b):
    x = np.clip((t - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def env(t, attack=0.004, release=0.08):
    return ramp(t, 0, attack) * ramp(t, t[-1], t[-1] - release)


def peak(x):
    return x / (0.0001 + np.max(abs(x)))


def bus():
    return np.zeros((N, 2), F)


def add(track, t, x, v=1, p=0):
    a = round(t * SR)
    b = min(N, a + len(x))
    if a >= N or b <= 0:
        return
    y = x[max(0, -a) : b - a]
    if x.ndim == 1:
        track[max(a, 0) : b, 0] += y * (v * (1 - p) ** 0.5)
        track[max(a, 0) : b, 1] += y * (v * (1 + p) ** 0.5)
    else:
        track[max(a, 0) : b] += y * v


def phase(f):
    return np.cumsum(f, dtype="float64") * (2 * pi / SR)


def sweep(f1, f2, t, d):
    return 2 * pi * (f2 * t + (f1 - f2) * d * (1 - exp(-t / d)))


def rev(x, len_s, low=6100, predelay=0.025):
    t = sec(len_s)
    y = np.zeros_like(x)
    for i in range(2):
        ir = (
            hp(lp(noise(t), low), 190)
            * exp(-t * 6.2 / len_s)
            * ramp(t, predelay, predelay + 0.06)
            * env(t, 0.01, 0.25)
        )
        for at in [0.039, 0.06, 0.079, 0.12, 0.174, 0.224]:
            ir[int((at + rng.uniform(0, 0.02)) * SR)] += rng.choice([-1, 1]) * 7.9
        ir /= np.linalg.norm(ir)
        y[:, i] = dsp.oaconvolve(x[:, i] * 0.79 + x[:, 1 - i] * 0.21, ir)[: len(x)]
    return y


def ping(x, dt=0.375, n=4, g=0.38):
    wet = lp(hp(x, 290), 4400)
    out = np.zeros_like(wet)
    for i in range(n):
        k = round(dt * (i + 1) * SR)
        out[k:] += wet[:-k, :: -1 if i % 2 == 0 else 1] * g ** (i + 1)
    return out


@lru_cache(256)
def piece(kind, note, d):
    t = sec(d)
    f = hz(note)
    a = t * (2 * pi * f)
    if kind == "bell":
        # A struck bar with two slowly beating modes.
        x = (
            sin(a) * exp(-1.77 * t)
            + 0.36 * sin(2.005 * a) * exp(-3.2 * t)
            + 0.13 * sin(3.99 * a) * exp(-5 * t)
        )
        x += 0.14 * sin(6.83 * a) * exp(-12 * t) + 0.23 * sin(a * 1.003) * exp(-1.26 * t)
        x += hp(noise(t), 4300) * 0.063 * exp(-90 * t)
        return x * env(t, 0.001, 0.26)
    if kind == "piano":
        x = 0.0
        for i, g in enumerate([1.0, 0.57, 0.34, 0.23, 0.115, 0.1, 0.059, 0.047, 0.018], 1):
            w = a * i * (1.0 + 0.00015 * i * i)
            x = x + g * exp(-t * (0.87 + i * 0.75) * (f / 440) ** 0.31) * (
                sin(w + 0.19 * i) + 0.41 * sin(w * 1.0016)
            )
        return (0.59 * x + 0.134 * lp(noise(t), 3700) * exp(-38 * t)) * env(t, 0.003, 0.32)
    if kind == "pulse":
        mod = sin(2 * a) * exp(-24 * t) * 1.6
        x = sin(a + mod) + 0.34 * sin(2.0 * a) + 0.27 * sin(3 * a + mod)
        return x * exp(-t * 10) * env(t, 0.003, 0.079)
    if kind == "spicc":
        b = a + 0.36 * sin(t * 29.0)
        x = 0
        for i in range(1, 14):
            x += sin(b * i + sin(t * 18.0) * 0.1 * i) / i**0.81
        return np.tanh(x) * exp(-5 * t) * env(t, 0.022, 0.17)
    if kind == "sub":
        x = sin(a) + 0.32 * sin(a * 2.0) + 0.11 * sin(a * 3.0)
        return np.tanh(1.14 * x) * env(t, 0.016, 0.079)
    if kind == "drive":
        x = 0.0
        for j in [0.989, 0.998, 1.003, 1.011]:
            x = x + sin(a * j + sin(2 * a * j) * (0.8 + 0.65 * exp(-15 * t))) + 0.25 * sin(3 * a * j)
        return lp(np.tanh(0.68 * x), 1100) * (0.87 + 0.12 * exp(-4 * t)) * env(t, 0.005, 0.064)
    if kind == "horn":
        x = 0.0
        for j in [0.994, 1.0, 1.004]:
            x = (
                x
                + sin(a * j + 0.17 * sin(27 * t) + sin(a * j) * (0.68 + 1.2 * exp(-0.95 * t)))
                + 0.36 * sin(2 * a * j + 0.32)
            )
        return np.tanh(x * 0.56) * env(t, 0.078, 0.28) * exp(-0.75 * t)
    if kind == "solo":
        x = 0.0
        b = a + 0.29 * ramp(t, 0.09, 0.31) * sin(34 * t) - 2.5 * (1 - exp(-39 * t))
        for k in [1.0, 0.996, 1.006]:
            for i, g in enumerate([1.0, 0.52, 0.35, 0.23, 0.145, 0.086, 0.067, 0.056, 0.035], 1):
                x += g * sin(i * b * k + 0.31 * i * i + 0.26 * sin(t * 16.0))
        return lp(np.tanh(x * 0.33), 3900) * env(t, 0.027, 0.18) * (0.72 + 0.21 * exp(-5 * t))
    if kind == "pad":
        # Slow, independent bowing and detuning across the stereo image.
        out = []
        for j in [-1.0, 1.0]:
            x = 0.0
            for k in [-1.0, 1.0]:
                b = (
                    a * (1.0 + j * 0.0027 + k * 0.0039)
                    + 0.21 * sin(24 * t + k * j)
                    + 0.63 * sin(2.0 * t + j)
                    + 1.7 * k
                    + j
                )
                x = (
                    x
                    + sin(b)
                    + 0.44 * sin(b * 2)
                    + 0.26 * sin(3 * b + 0.3)
                    + 0.13 * sin(4 * b + 0.44)
                    + 0.07 * sin(5 * b)
                )
            out.append(lp(x, 2700) * (0.52 + 0.07 * sin(t * 6.0 + j)))
        return np.stack(out, axis=1) * env(t, min(0.94, d * 0.28), min(1.17, d * 0.39))[:, None]
    raise ValueError(kind)


def percussion():
    t = sec(0.78)
    kick = sin(sweep(194, 49, t, 0.023) - 0.39) * exp(-8.25 * t)
    kick += 0.25 * sin(sweep(285, 84, t, 0.013)) * exp(-26 * t) + 0.24 * hp(noise(t), 5300) * exp(
        -195 * t
    )
    kick = np.tanh(kick * 2.1) * env(t, 0.00064, 0.16)
    t = sec(0.63)
    snare = 0.69 * sin(sweep(357, 185, t, 0.015)) * exp(-16.0 * t)
    snare += hp(noise(t), 900) * (0.21 * exp(-10 * t) + 0.17 * exp(-24 * t))
    snare += lp(hp(noise(t), 800), 9500) * 0.14 * (exp(-10 * t) + 0.5 * exp(-43 * abs(t - 0.031)))
    snare = lp(np.tanh(snare * 1.68) * env(t, 0.001, 0.14), 12500)
    t = sec(1.6)
    taiko = 0.75 * sin(sweep(166, 67, t, 0.042)) * exp(-4.2 * t)
    taiko += 0.36 * sin(sweep(237, 108, t, 0.03)) * exp(-4.5 * t) + 0.24 * sin(
        sweep(261, 179, t, 0.01)
    ) * exp(-6 * t)
    taiko += lp(noise(t), 3500) * 0.52 * exp(-23 * t)
    taiko = peak(np.tanh(taiko * 1.6) * env(t, 0.001, 0.27))
    t = sec(0.29)
    hat = hp(noise(t), 8500) * exp(-43 * t) * env(t, 0.001, 0.06)
    openhat = hp(noise(t), 6900) * exp(-13 * t) * env(t, 0.004, 0.12)
    t = sec(3.6)
    crash = hp(noise(t), 6600) * exp(-2.2 * t) * env(t, 0.008, 0.74)
    t = sec(0.16)
    tick = (sin(2 * pi * 1960 * t) + 0.5 * sin(2 * pi * 3782 * t)) * 0.45 * exp(-85 * t)
    tick += hp(noise(t), 2400) * exp(-149 * t) * 0.39 + 0.87 * sin(sweep(1340, 472, t, 0.007)) * exp(
        -132 * t
    )
    tick *= env(t, 0.00065, 0.04)
    return kick, snare, taiko, hat, openhat, crash, tick


# Bass note, then a voiced triad with extensions.
H = {
    "D": (26, 50, 57, 62, 65, 76),
    "B": (34, 46, 53, 57, 62, 65),
    "F": (29, 48, 53, 57, 60, 69),
    "C": (36, 48, 55, 60, 64, 74),
    "G": (31, 46, 55, 58, 62, 69),
    "A": (33, 45, 52, 57, 61, 64),
    "S": (33, 45, 52, 57, 62, 69),
    "M": (26, 50, 57, 62, 66, 76),
    "E": (28, 52, 55, 59, 64, 71),
    "J": (35, 47, 54, 59, 62, 66),
    "K": (31, 47, 55, 59, 62, 69),
}


def score():
    print("Scoring instruments")
    fx, drum, bass, bed, key, high = bus(), bus(), bus(), bus(), bus(), bus()
    kick, snare, taiko, hat, openhat, crash, tick = percussion()
    duck = np.ones(N, F)

    def inst(track, t, kind, note, length, vol, p=0):
        add(track, t, piece(kind, note, length), vol, p)

    def chord(t, d, letter, v, low=0.0, brass=0):
        root, *notes = H[letter]
        for j, n in enumerate(notes):
            inst(bed, t + 0.023 * j, "pad", n, d + 1.15, v * [0.19, 0.17, 0.156, 0.14, 0.086][j])
            if brass > 0 and j < 4:
                inst(high, t, "horn", n - 12, 1.94, brass * (0.71 if j == 0 else 0.36), (j - 1.5) * 0.28)
        if low:
            inst(bass, t, "sub", root, d + 0.033, low)

    for at, bar, seq, v, b, r in [
        (0, 8, "D", 0.093, 0.042, 0),
        (8, 4, "BS", 0.32, 0.13, 0.09),
        (16, 4, "DBFC", 0.57, 0.22, 0.20),
        (32, 4, "GS", 0.58, 0.21, 0.22),
        (44, 4, "D", 0.24, 0.085, 0),
        (48, 4, "DBFC", 0.51, 0.18, 0),
        (64, 4, "DBFC", 0.69, 0.224, 0.24),
        (80, 4, "GS", 0.36, 0.153, 0),
        (88, 4, "DA", 0.21, 0.099, 0),
        (96, 4, "DB", 0.42, 0.19, 0.27),
        (104, 4, "DGBA", 0.56, 0.19, 0.18),
        (120, 4, "DB", 0.66, 0.22, 0.24),
        (128, 2, "S", 0.53, 0.18, 0.19),
        (130, 6, "G", 0.37, 0.10, 0),
        (136, 4, "BFCG", 0.42, 0.15, 0.06),
        (152, 8, "S", 0.11, 0.046, 0),
        (160, 4, "DBFC", 0.38, 0.142, 0),
        (176, 4, "GBDA", 0.53, 0.166, 0.08),
        (192, 4, "GBS", 0.66, 0.193, 0.2),
        (208, 4, "DBFC", 0.84, 0.19, 0.32),
        (224, 2, "GBCADBCS", 0.78, 0.156, 0.29),
        (242, 4, "MKJA", 0.42, 0.139, 0),
        (260, 8, "M", 0.33, 0.14, 0.125),
    ]:
        for j, l in enumerate(seq):
            chord(at + j * bar, bar, l, v, b, r)
    print("Scoring motif")

    def phrase(at, notes, v, kind="piano", d=2.8, mul=1, track=key):
        for pos, n in notes:
            inst(track, at + pos * mul, kind, n, d, v * rng.uniform(0.84, 1.04), rng.uniform(-0.28, 0.28))

    theme = [
        (0, 69),
        (0.75, 74),
        (1.5, 77),
        (2.75, 76),
        (3.5, 72),
        (4, 69),
        (5.5, 65),
        (6.5, 67),
        (7.5, 69),
    ]
    echo = [(0, 72), (1, 69), (1.75, 65), (2.5, 64), (3, 65), (4, 67), (5.5, 64), (6, 62)]
    phrase(4, [(0, 69), (1.5, 74)], 0.148, "bell", 4.0)
    phrase(8, [(0, 65), (0.75, 69), (2.5, 74), (4, 69), (6, 76)], 0.148, "piano")
    phrase(16, theme, 0.224, "bell")
    phrase(24, echo, 0.204)
    phrase(
        32, [(0, 58), (0.75, 62), (1.5, 69), (2.75, 70), (4, 69), (4.75, 64), (5.5, 62)], 0.203, "bell"
    )
    # A precisely tuned A4 blossoms into chords.
    t = sec(6)
    add(key, 40, sin(2 * pi * 440 * t) * env(t, 0.092, 2.0) * (0.093 + 0.016 * sin(2 * pi * 2 * t)), 1.0)
    phrase(44, [(0, 74), (0.75, 77), (1.88, 76), (3, 72)], 0.21, "bell")
    for at in [48, 64, 136, 160, 176, 192]:
        phrase(at, theme, 0.22 if at != 192 else 0.17, "piano" if at in [48, 160, 176] else "bell")
    for at in [56, 72, 144, 168, 184]:
        phrase(at, echo, 0.208)
    phrase(80, [(0, 55), (0.5, 62), (1.5, 69), (3.5, 70), (4.0, 69), (6, 64)], 0.204, "bell")
    for j in range(40):
        n = [62, 69, 74, 77, 76, 69, 65, 69][j % 8] + (12 if j >= 32 else 0)
        inst(key, 88 + j * 0.125, "pulse", n, 0.46, 0.12 + 0.038 * (j % 4 == 0), 0.42 * sin(j * 0.72))
        add(drum, 88 + j * 0.125, tick, 0.086)
    phrase(94, [(0, 81), (0.5, 77), (1, 73)], 0.161, "bell", 1.0)
    phrase(102, [(0, 69), (0.5, 65), (1, 64)], 0.174)
    phrase(112, [(0, 70), (1, 77), (2, 74), (3.5, 70), (4, 69), (5.5, 64), (7, 61)], 0.183, "bell")
    phrase(120, theme, 0.223, "bell")
    phrase(130, [(0, 74), (0.5, 70), (2, 67), (3, 62), (4.5, 69)], 0.186)
    phrase(152, [(0, 81), (2, 76), (4, 69)], 0.131, "bell", 4.7)
    phrase(201, [(0, 69), (1, 74), (1.5, 76), (2, 81)], 0.24, "bell", 1.48)
    phrase(242, [(0, 69), (0.75, 74), (1.5, 78), (3, 76), (4, 74), (5, 71), (6.5, 67)], 0.244)
    phrase(250, [(0, 66), (0.75, 69), (2.5, 74), (4, 73), (5.5, 69)], 0.208)
    phrase(
        260,
        [(0, 62), (0.035, 69), (0.07, 74), (0.105, 78), (1.5, 81), (4, 76), (6, 74)],
        0.181,
        "bell",
        4.8,
    )
    # A singing high line enters for the dilation sequence.
    lead = [
        (0, 69, 0.68),
        (0.75, 74, 0.69),
        (1.5, 77, 1.2),
        (2.75, 76, 0.65),
        (3.5, 72, 0.49),
        (4, 74, 1.35),
        (5.5, 69, 0.7),
        (6.25, 70, 0.68),
        (7, 69, 0.49),
        (7.5, 65, 0.55),
        (8, 72, 0.65),
        (8.75, 77, 1.12),
        (10, 81, 1.0),
        (11, 79, 0.75),
        (11.75, 77, 0.25),
        (12, 76, 1.45),
        (13.5, 72, 0.83),
        (14.5, 67, 0.69),
        (15.25, 69, 0.72),
        (16, 70, 0.71),
        (16.75, 74, 0.7),
        (17.5, 79, 0.65),
        (18.25, 77, 0.69),
        (19, 74, 0.87),
        (20, 76, 0.46),
        (20.5, 77, 0.39),
        (21, 79, 0.82),
        (22, 81, 1.46),
        (23.5, 76, 0.4),
        (24, 77, 1.1),
        (25.25, 76, 0.64),
        (26, 74, 1.21),
        (27.5, 70, 0.44),
        (28, 72, 0.93),
        (29, 79, 0.88),
        (30, 81, 1.82),
    ]
    for pos, n, d in lead:
        for o, v, p in [(0, 0.216, 0.04), (-12, 0.17, -0.11)]:
            inst(high, 208 + pos, "solo", n + o, d + 0.139, v, p)
    print("Programming sequences")

    def sequence(at, d, letter, strength, step=0.25, dense=False):
        root, *notes = H[letter]
        for j in range(round(d / step)):
            n = notes[[0, 1, 2, 3, 4, 2, 1, 3][j % 8]]
            inst(
                key,
                at + j * step,
                "pulse",
                n + 12,
                0.35,
                strength * (0.83 + 0.24 * (j % 4 == 0)),
                0.62 * sin(j * 1.6),
            )
            if dense and j % 2 == 1:
                inst(high, at + j * step, "spicc", n, 0.39, strength * 0.78, 0.42 * sin(j * 1.15))
        if dense:
            for j in range(round(d * 2)):
                inst(bass, at + j * 0.5 + 0.199, "drive", root + 12, 0.33, 0.182 * strength / 0.13)
                inst(high, at + j * 0.5, "spicc", root + 24, 0.45, 0.145, -0.09)

    for at, d, seq, v, step, dense in [
        (24, 4, "FCGS", 0.079, 0.25, False),
        (48, 4, "DB", 0.09, 0.25, False),
        (56, 4, "FC", 0.091, 0.125, False),
        (64, 4, "DB", 0.092, 0.25, False),
        (72, 4, "FC", 0.109, 0.25, True),
        (100, 4, "B", 0.085, 0.25, False),
        (104, 4, "DGBA", 0.108, 0.25, True),
        (120, 4, "DB", 0.131, 0.125, True),
        (144, 4, "CG", 0.084, 0.25, False),
        (168, 4, "FC", 0.061, 0.25, False),
        (176, 4, "GBDA", 0.088, 0.25, False),
        (192, 4, "GBS", 0.109, 0.125, True),
        (208, 4, "DBFC", 0.136, 0.125, True),
        (224, 2, "GBCADBCS", 0.145, 0.125, True),
    ]:
        for j, l in enumerate(seq):
            sequence(at + j * d, d, l, v, step, dense)
    piece.cache_clear()
    print("Designing transients")

    def kick_at(t, v):
        add(drum, t, kick, v)
        e = sec(0.395)
        a = round(t * SR)
        duck[a : a + len(e)] *= 1.0 - v * 0.96 * (1.0 - ramp(e, 0.018, 0.37))

    for at, bars, pattern, v in [
        (8, 4, "tick", 0.39),
        (16, 4, "half", 0.51),
        (24, 8, "slow", 0.57),
        (48, 4, "tick", 0.37),
        (56, 4, "slow", 0.49),
        (64, 4, "half", 0.41),
        (72, 4, "break", 0.57),
        (80, 4, "tick", 0.37),
        (96, 4, "half", 0.55),
        (104, 8, "break", 0.62),
        (120, 4, "step", 0.64),
        (136, 8, "tick", 0.41),
        (168, 4, "tick", 0.39),
        (176, 4, "slow", 0.49),
        (184, 4, "break", 0.56),
        (192, 6, "step", 0.61),
        (208, 8, "step", 0.79),
        (224, 8, "rush", 0.84),
        (242, 4, "tick", 0.32),
    ]:
        for j in range(bars):
            base = at + j * 2
            if pattern == "tick":
                for a in [0, 1]:
                    add(drum, base + a, tick, v * 0.34, 0.34 * (2 * a - 1))
                continue
            kicks = {
                "half": [0],
                "slow": [0, 1.5],
                "step": [0, 0.5, 1, 1.5],
                "break": [0, 0.75, 1.38],
                "rush": [0, 0.5, 1, 1.5],
            }[pattern]
            snares = {"half": [1], "slow": [1], "step": [0.5, 1.5], "break": [1], "rush": [0.5, 1.5]}[
                pattern
            ]
            for a in kicks:
                kick_at(base + a, v * (0.82 if a else 1))
            for a in snares:
                add(drum, base + a, snare, v * (0.44 if pattern == "half" else 0.65))
                add(drum, base + a + 0.016, snare, v * 0.19, 0.69)
            if pattern in ["half", "slow", "break"]:
                add(drum, base, taiko, v * 0.53, -0.24)
                if j % 2 == 1:
                    add(drum, base + 1.75, taiko, v * 0.36, 0.33)
            for l in range(16):
                if l % 4 == 2:
                    add(drum, base + l * 0.125, openhat, v * 0.101, 0.31)
                elif l % 2 == 0 or pattern == "rush" or j % 4 == 3:
                    add(
                        drum,
                        base + l * 0.125,
                        hat,
                        v * rng.uniform(0.035, 0.095),
                        rng.uniform(-0.51, 0.51),
                    )
            if j % 4 == 3:
                for l in [0, 0.25, 0.375]:
                    add(drum, base + 1.5 + l, taiko, v * (0.27 + 0.31 * l), l * 2 - 1)
    for start, d in [(14, 2), (37, 2), (62, 2), (94, 1.5), (126, 2), (188, 4), (198, 6), (234, 5.5)]:
        t = 0.0
        while t < d - 0.03:
            u = t / d
            add(
                drum,
                start + t,
                snare,
                (0.079 + 0.216 * u * u) * (0.77 + 0.19 * sin(46 * t)),
                0.42 * sin(8 * t),
            )
            t += 0.25 if u < 0.5 else 0.125 if u < 0.84 else 0.0625
    for at in [2, 3, 8, 40, 152, 155, 200, 201, 204, 205, 208, 240, 241, 259.4]:
        add(fx, at, tick, 0.46 if at in [2, 3, 204, 205, 208, 240] else 0.31)
    for i in range(11):
        add(fx, 256.47 + i * 0.142, tick, 0.19 + rng.uniform(-0.03, 0.03), 0.16 * sin(i))
    for at, w in [
        (8, 0.51),
        (12, 0.53),
        (16, 0.85),
        (24, 0.67),
        (30, 0.65),
        (36, 0.51),
        (48, 0.36),
        (56, 0.46),
        (64, 0.85),
        (72, 0.65),
        (76, 0.45),
        (80, 0.4),
        (86, 0.36),
        (96, 0.93),
        (104, 0.74),
        (112, 0.71),
        (120, 0.83),
        (124, 0.63),
        (130, 0.57),
        (136, 0.44),
        (144, 0.56),
        (160, 0.37),
        (170, 0.34),
        (176, 0.45),
        (180, 0.48),
        (186, 0.53),
        (190, 0.42),
        (196, 0.63),
        (200, 0.47),
        (208, 1.0),
        (212, 0.71),
        (216, 0.69),
        (218, 0.54),
        (220, 0.68),
        (224, 0.82),
        (226, 0.56),
        (228, 0.69),
        (230, 0.55),
        (232, 0.76),
        (234, 0.61),
        (235, 0.48),
        (236, 0.69),
        (237, 0.53),
        (238, 0.78),
        (242, 0.41),
        (260, 0.51),
    ]:
        v = sec(3.9)
        boom = sin(sweep(89, 36.7081, v, 0.096)) * exp(-1.81 * v) * env(v, 0.005, 0.5)
        rumble = peak(lp(noise(v), 117)) * exp(-1.03 * v)
        add(fx, at, (boom * 0.44 + rumble * 0.34) * w)
        add(drum, at, taiko, w * 0.39)
        add(drum, at, crash, w * 0.16, 0.14)
        if w > 0.6:
            for side in [-1, 1]:
                e = sec(2.25)
                a = sweep(283, 73.416, e, 0.061)
                breath = lp(noise(e), 1150) * 1.24
                roar = np.tanh(sin(a) * 1.72 + 0.58 * sin(a * 1.49) + breath) * exp(-2.98 * e)
                add(fx, at + 0.006 * side, roar * env(e, 0.005, 0.18), 0.174 * w, side * 0.67)
    # Noise sweeps pan across the screen into the edited cuts.
    for at, d, v in [
        (8, 3, 0.14),
        (12, 0.63, 0.12),
        (16, 4.0, 0.31),
        (24, 1.9, 0.22),
        (30, 1.84, 0.26),
        (36, 0.66, 0.17),
        (40, 2.0, 0.28),
        (48, 2.5, 0.14),
        (56, 3, 0.15),
        (64, 6, 0.29),
        (72, 1.65, 0.18),
        (80, 2.11, 0.17),
        (86, 0.78, 0.114),
        (96, 2.74, 0.25),
        (104, 2, 0.24),
        (112, 4, 0.22),
        (120, 3.4, 0.28),
        (124, 1.3, 0.19),
        (130, 2.67, 0.2),
        (136, 1.58, 0.18),
        (144, 2, 0.17),
        (152, 3.63, 0.23),
        (160, 3.82, 0.097),
        (170, 1.4, 0.15),
        (176, 2.0, 0.2),
        (180, 0.8, 0.17),
        (186, 2.44, 0.195),
        (190, 1, 0.21),
        (196, 1.91, 0.2),
        (204, 7.5, 0.34),
        (208, 1.82, 0.32),
        (212, 1.7, 0.18),
        (216, 1.4, 0.195),
        (220, 1.55, 0.22),
        (224, 2.0, 0.24),
        (228, 1.7, 0.18),
        (232, 1.67, 0.22),
        (236, 0.63, 0.18),
        (240, 3.61, 0.32),
        (260, 2, 0.145),
    ]:
        t = sec(d + 0.8)
        r = ramp(t, 0.0, d)
        mask = r**2 * exp(-np.maximum(0.0, t - d) * 5.55) * env(t, 0.03, 0.23)
        for ch in [-1, 1]:
            a = noise(t)
            y = lp(a, 410) * 2.7 + lp(a, 4600) * 0.38 * r + hp(a, 8500) * 0.079 * r
            add(fx, at - d, y * mask, v * (0.62 + ch * 0.29 * sin(t * 4.0 / d)), 0.82 * ch)
        if d > 2:
            for n in [220, 440, 880]:
                add(
                    fx,
                    at - d,
                    sin(2 * pi * n * (0.5 * t + 0.25 * t * t / d)) * r * env(t, d, 0.82),
                    v * 0.092,
                )

    # Distinct timbres for the different worlds.
    def impact(at, d=2.0, gain=0.29, base=36.708):
        v = sec(d)
        hot = sweep(137, base, v, 0.048)
        sub = sin(hot) * exp(-v * 2.7)
        for sign in [-1, 1]:
            y = noise(v)
            x = np.tanh(sin(2.0 * hot + 2.16 * exp(-v * 9) * sin(hot * 4)) + lp(y, 790) * 1.35)
            x *= exp(-4.8 * v)
            f = hp(lp(y, 2300), 390)
            add(
                fx,
                at,
                (0.84 * sub + 0.69 * x + 0.73 * f * exp(-7.0 * v)) * env(v, 0.002, 0.24),
                gain,
                sign * 0.76,
            )

    for at, k in [
        (16, 0.25),
        (30, 0.23),
        (72, 0.21),
        (96, 0.38),
        (104, 0.28),
        (120, 0.36),
        (160, 0.14),
        (186, 0.26),
        (196, 0.23),
        (208, 0.31),
        (220, 0.32),
        (224, 0.32),
        (232, 0.27),
        (238, 0.31),
        (260, 0.14),
    ]:
        impact(at, gain=k)

    # Low bowed brass and metallic resonators enter on the proof sequence.
    def braam(at, note, d, vol):
        t = sec(d)
        for side in [-1.0, 1.0]:
            p = 2 * pi * hz(note) * (t * (1 + side * 0.0028) + 0.026 * (1 - exp(-18 * t))) + 0.28 * sin(
                23 * t
            )
            w = sin(p) + 0.44 * sin(1.5 * p + 0.7) + 0.37 * sin(2 * p)
            raspy = sin(3 * p + 1.8 * sin(2 * p)) * exp(-t * 1.5)
            y = np.tanh(1.78 * w + raspy + 0.32 * lp(noise(t), 1390))
            y = lp(y, 870)
            add(fx, at, y * env(t, 0.048, d * 0.66) * (0.8 + 0.16 * sin(11 * t)), vol, side * 0.85)

    for at, n, d, v in [
        (7.996, 38, 2.53, 0.104),
        (16, 38, 2.1, 0.128),
        (29.996, 36, 2.8, 0.118),
        (72, 41, 1.3, 0.16),
        (76, 36, 1.31, 0.178),
        (96, 38, 3.42, 0.203),
        (100, 34, 2.85, 0.171),
        (104, 38, 1.5, 0.22),
        (107, 38, 0.74, 0.137),
        (108, 43, 2.45, 0.212),
        (112, 34, 2.8, 0.18),
        (116, 33, 2.6, 0.18),
        (120, 38, 3.23, 0.19),
        (124, 34, 2.9, 0.16),
        (186, 38, 1.6, 0.16),
        (190, 33, 1.6, 0.156),
        (196, 34, 1.4, 0.158),
        (208, 38, 1.7, 0.118),
        (224, 43, 1.36, 0.155),
    ]:
        braam(at, n, d, v)
    # Sharp glass spray and a falling shard tail on the broken pattern.
    for j in range(122):
        t = sec(0.29)
        n = rng.choice([1300, 1960, 2349, 2637, 3520, 3951, 4699]) * rng.uniform(0.994, 1.007)
        z = sin(sweep(n, n * 0.81, t, 0.118) + 0.7 * sin(t * n * 6.4))
        add(
            fx,
            96 + 1.66 * (j / 122) ** 2,
            z * env(t, 0.001, 0.16) * exp(-t * 21.0),
            rng.uniform(0.009, 0.047) * (1.0 - 0.74 * j / 122),
            rng.uniform(-0.97, 0.97),
        )
    # Wind, surf and a distant high overtone, rather than a second dance drop.
    for at, l, v in [(62.0, 12.0, 0.143), (158.0, 18.0, 0.069), (241.0, 10.0, 0.054)]:
        t = sec(l)
        for side in (-1, 1):
            spray = noise(t)
            sw = 0.31 + 0.58 * (0.5 + 0.5 * sin(1.65 * t - 1.78 + side * 0.25)) ** 1.6
            wave = lp(spray, 420) * 1.63 + lp(spray, 4900) * 0.46 * sw
            add(fx, at, wave * env(t, 2.0, 2.8) * sw, v, side * 0.89)
    for i in range(12):
        t = sec(1.5)
        at = 64 + i * 0.625
        n = [74, 77, 81, 88, 89, 81, 77, 70, 74, 77, 81, 84][i]
        a = 2 * pi * t * hz(n)
        add(
            high,
            at,
            (sin(a + 0.15 * sin(t * 22.0)) + 0.24 * sin(a * 2)) * env(t, 0.47, 0.87),
            0.059,
            sin(i * 1.7) * 0.74,
        )
    # A gated lead and a wide saw stack. Its phrase only exists in the final 32 s.
    for j in range(16):
        letter = "DDBBFFCCGBCADBCS"[j]
        _root, *notes = H[letter]
        for pos, d in [(0, 0.61), (0.75, 0.435), (1.5, 0.33)]:
            t = sec(d + 0.084)
            for side in [-1, 1]:
                stack = np.zeros_like(t)
                for k, n in enumerate(notes[1:]):
                    for cents in (-0.006, 0.002, 0.01):
                        b = (
                            t * (hz(n) * (1.0 + cents * side))
                            + 0.06 * sin(t * 4.11 + side)
                            + rng.uniform(-0.5, 0.5)
                        )
                        # polyBLEP-smoothed saw
                        f = hz(n) / SR
                        y = b % 1.0
                        shape = y * 2 - 1
                        shape += np.maximum(0.0, 1 - y / f) ** 2 - np.maximum(0.0, 1 - (1 - y) / f) ** 2
                        stack += shape * (1 if k < 3 else 0.59)
                x = lp(hp(np.tanh(stack * 0.39), 145), 5000)
                add(
                    high,
                    208 + j * 2 + pos,
                    x * env(t, 0.013, 0.141),
                    0.155 if j < 8 else 0.18,
                    side * 0.91,
                )
        if j % 2 == 0:
            add(drum, 208 + 2 * j, crash, 0.133, 0.32)
        for sub in [0.0, 0.75, 1.25, 1.75]:
            add(drum, 208 + 2 * j + sub, taiko, 0.205, 0.31 * sin(j * 3 + sub))
        if j % 4 == 3:
            for i in range(4):
                add(drum, 208 + 2 * j + 1.5 + 0.125 * i, snare, 0.246, (-1) ** i * 0.46)
    # A break in the pressure before the last ascent.
    for at, d in [(207.865, 0.135), (223.76, 0.24), (231.84, 0.16), (239.79, 0.21)]:
        for x in [bed, key, fx, drum, bass, high]:
            a, b = round(at * SR), round((at + d) * SR)
            x[a:b] *= (1.0 - ramp(sec(d), 0.0, d * 0.32))[:, None]
    for k in range(3):
        at = [222.12, 230.28, 236.04][k]
        dur = [1.7, 1.56, 3.68][k]
        t = sec(dur)
        for sign in [-1, 1]:
            b = 2 * pi * (112 + sign * 2) * dur / np.log(6.0) * (6.0 ** (t / dur) - 1.0)
            a = hp(lp(noise(t), 3800), 1650)
            add(fx, at, (sin(b) + 0.42 * sin(2 * b) + a) * env(t, dur * 0.88, 0.14), 0.054, sign * 0.91)
    # The first note is a sine. At the fourth second its overtones take over.
    for k in [2, 3, 4]:
        t = sec(4.1)
        add(
            key,
            41.85,
            sin(t * 2 * pi * 440 * k + 0.091 * sin(t * 12.0)) * env(t, 1.57, 1.96),
            0.053 / k,
            0.43 * sin(k * 4.0),
        )
    # Quiet echoes make the passing zeroes audible.
    for value in ordinates()[:40]:
        arrival = 136 + (float(value) - 29.0) / 1.89
        if 136 < arrival < 144:
            inst(key, arrival, "bell", 86, 0.68, 0.077, 0.65)

    print("Mixing stems")
    # Mechanical stop and the instant after the final pressure wave.
    for at, d in [(39.89, 0.46), (95.91, 0.27), (151.89, 0.42), (203.96, 0.65), (239.955, 0.43)]:
        a = round(at * SR)
        b = round((at - d) * SR)
        for x in [key, bed, high, drum, bass]:
            x[b:a] *= np.linspace(1, 0.06, a - b, dtype=F)[:, None]
            x[a : round((at + 0.077) * SR)] *= 0.036
    bed *= duck[:, None] ** 0.78
    high *= duck[:, None] ** 0.72
    bass *= duck[:, None]
    key *= duck[:, None] ** 0.42
    mix = bus()
    mix += key * 0.9 + ping(key) * 0.8
    mix += rev(key + bed * 0.48, 5.7, 5600) * 0.34
    mix += bed * 0.89
    key = bed = None
    print("Spaces")
    mix += high + 0.16 * rev(high, 3.3, 4900) + 0.53 * ping(high, 0.375, 3, 0.23)
    high = None
    mix += drum + 0.18 * rev(drum, 2.34, 7300)
    drum = None
    mix += fx + 0.29 * rev(fx, 5.66, 5100) + bass * 0.91
    fx = bass = None
    mix = hp(mix, 29)
    for t0, d in [(207.875, 0.125), (223.79, 0.21), (231.86, 0.14), (239.84, 0.16)]:
        mix[round(t0 * SR) : round((t0 + d) * SR)] *= (1.0 - 0.955 * ramp(sec(d), 0, d * 0.39))[:, None]
    return mix


def master(x):
    import pyloudnorm as pyln

    print("Mastering")
    x[:SR] *= np.linspace(0.0, 1, SR, dtype=F)[:, None]
    x[-4 * SR :] *= np.linspace(1, 0.0, 4 * SR, dtype=F)[:, None] ** 1.56
    # Continuous RMS control, saturation and a linked look-ahead peak limiter.
    from scipy.ndimage import maximum_filter1d, uniform_filter1d

    rms = np.sqrt(np.maximum(0.0, uniform_filter1d(np.mean(x * x, axis=1), SR * 2)))
    x *= np.clip((0.197 / (rms + 0.012)) ** 0.48, 0.68, 1.7)[:, None]
    x[:] = np.tanh(x * 1.02)
    meter = pyln.Meter(SR)
    loud = meter.integrated_loudness(x)
    print("Before limiter", loud, np.max(abs(x)))
    x *= amp(-13.7 - loud)
    p = maximum_filter1d(np.max(abs(x), axis=1), 2641)
    g = uniform_filter1d(np.minimum(1, 0.79 / np.maximum(0.001, p)), 1033)
    x *= g[:, None]
    print(
        "Final LUFS", meter.integrated_loudness(x), "peak", np.max(abs(x)), "worst limiter gain", g.min()
    )
    y = lp(x[:, 0], 190)
    e = np.sqrt(np.mean(y.reshape(-1, SR // FPS) ** 2, axis=1))
    energy = np.clip(e / np.percentile(e, 97), 0.013, 1.0).astype(F)
    np.save(TMP / "energy.npy", energy)
    sf.write(TMP / "music.wav", x, SR, subtype="PCM_24")
    sf.write(OUT / "Between Two Clicks.flac", x, SR, subtype="PCM_24")


if __name__ == "__main__":
    start = time.monotonic()
    master(score())
    print("Done", time.monotonic() - start)
