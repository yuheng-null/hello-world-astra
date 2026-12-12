"""Original movements for the extended cut, on a shared 120 BPM grid."""

import numpy as np
import pyloudnorm
import soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d

from common import FPS, SR, TMP
from music import (
    H,
    amp,
    env,
    exp,
    hp,
    hz,
    lp,
    noise,
    percussion,
    pi,
    piece,
    ping,
    ramp,
    rev,
    sec,
    sin,
    sweep,
)

T = 144 * SR


def music():
    rng = np.random.default_rng(11362)

    def bus():
        return np.zeros((T, 2), "f4")

    keys, strings, kit, low, effects = bus(), bus(), bus(), bus(), bus()

    def play(buf, t, x, gain, pan=0):
        a = round(t * SR)
        b = min(T, a + len(x))
        if b <= a:
            return
        if x.ndim == 1:
            buf[a:b, 0] += x[: b - a] * (gain * (1.0 - pan) ** 0.5)
            buf[a:b, 1] += x[: b - a] * (gain * (1.0 + pan) ** 0.5)
        else:
            buf[a:b] += x[: b - a] * gain

    def note(buf, at, n, d, kind, v, p=0):
        play(buf, at, piece(kind, n, d), v, p)

    kick, snare, taiko, hat, openhat, crash, tick = percussion()
    print("Arc Light")
    for a, seq, d, vol in [
        (0, "D", 8, 0.055),
        (8, "DGBA", 4, 0.088),
        (24, "BS", 4, 0.1),
        (32, "DBFC", 4, 0.111),
        (48, "GBDABCDA", 2, 0.117),
        (64, "DBFCGDSD", 4, 0.065),
        (96, "GBDSBFCG", 4, 0.096),
        (128, "DBGS", 4, 0.068),
    ]:
        for j, letter in enumerate(seq):
            start = a + d * j
            root, *ch = H[letter]
            for i, n in enumerate(ch):
                note(strings, start + i * 0.026, n, d + 0.85, "pad", vol * (1.0 - 0.1 * i))
            note(low, start, root, d, "sub", vol * 2)
    # Physical impacts: a short air attack, two resonances and a reflection.
    for j, start in enumerate([4, 5, 6, 7, 8, 10, 12, 14, 20]):
        t = sec(0.64)
        broad = lp(noise(t), 2700)
        thud = 0.84 * sin(sweep(228, 104, t, 0.013)) * exp(-18 * t) + 0.54 * sin(
            sweep(379, 166, t, 0.008)
        ) * exp(-32 * t)
        thud += 0.73 * broad * exp(-52 * t) + 0.31 * sin(2 * pi * 614 * t) * exp(-72 * t)
        thud += 0.19 * hp(noise(t), 1200) * exp(-99 * t)
        if start in (8, 10, 12, 14):
            thud += 0.46 * sin(2 * pi * 52 * t) * exp(-8.1 * t)
        thud = np.tanh(thud * 1.31) * env(t, 0.0006, 0.28)
        pan = (j % 3 - 1) * 0.29
        play(effects, start, thud, 0.559, pan)
        play(effects, start + 0.056, thud, 0.108, -0.6)
        play(effects, start + 0.129, thud, 0.061, 0.7)
    for j, n in enumerate([62, 69, 74, 77, 76, 69, 65, 67, 69, 74, 81, 77, 74, 70, 69, 64]):
        note(keys, 8 + j * 0.75, n, 1.63, "bell", 0.131 + 0.049 * (j % 4 == 0), 0.35 * sin(j))
    for j in range(8):
        play(kit, 15.0 + j, tick, 0.156, -0.44 + 0.11 * j)
        play(kit, 16.0 + j, taiko, 0.226 + 0.018 * j)
    for j in range(4):
        t = sec(0.28)
        play(keys, 30 + j * 0.5, sin(2 * pi * (880 if j < 3 else 1760) * t) * env(t, 0.001, 0.19), 0.137)
    # Syncopated bass, wide FM lead and double-time drums.
    duck = np.ones(T, "f4")
    for j in range(20):
        a = 24 + 2 * j
        dense = j >= 4
        letter = ("BBSS" + "DDBBFFCC" + "GBDABCDA")[j]
        root, *ch = H[letter]
        v = 0.693 if dense else 0.456
        for pos in [0, 0.5, 1, 1.5] if j < 12 else [0, 0.375, 0.75, 1.25, 1.5]:
            play(kit, a + pos, kick, v)
            start = round((a + pos) * SR)
            duck[start : start + 16800] *= 0.43 + 0.57 * ramp(sec(0.35), 0.026, 0.274)
        for pos in [0.5, 1.5]:
            play(kit, a + pos, snare, 0.43 if dense else 0.28)
            play(kit, a + pos + 0.022, snare, 0.106, 0.72)
        for i in range(16):
            play(
                kit,
                a + 0.125 * i,
                openhat if i % 4 == 2 else hat,
                rng.uniform(0.036, 0.081),
                sin(i * 4.8) * 0.56,
            )
            n = ch[[1, 2, 3, 1, 4, 3, 1, 0][i % 8]]
            if dense or i % 2 == 0:
                note(
                    keys,
                    a + i * 0.125,
                    n + 12,
                    0.28,
                    "pulse",
                    0.105 if dense else 0.081,
                    0.53 * sin(i * 1.31),
                )
        for pos in [0.0, 0.1875, 0.625, 0.875, 1.125, 1.5, 1.75]:
            if dense:
                note(low, a + pos, root + 12, 0.285, "drive", 0.256)
        if dense:
            for pos in [0, 0.75, 1.25]:
                t = sec(0.541)
                for channel in [-1, 1]:
                    block = np.zeros_like(t)
                    for k in ch[:4]:
                        p = hz(k) * (1.0 + channel * 0.0051) * 2 * pi * t
                        block += sin(p + sin(p * 2.0) * 1.25 * exp(-3.2 * t)) + 0.43 * sin(p * 1.995)
                    play(
                        strings,
                        a + pos,
                        lp(np.tanh(block * 0.51), 3400) * env(t, 0.011, 0.2),
                        0.164,
                        0.81 * channel,
                    )
    for j, n in enumerate(
        [
            74,
            77,
            81,
            76,
            70,
            74,
            77,
            72,
            72,
            77,
            81,
            84,
            79,
            76,
            72,
            67,
            70,
            74,
            77,
            81,
            81,
            79,
            76,
            73,
            70,
            77,
            84,
            79,
            77,
            76,
            73,
            69,
        ]
    ):
        note(keys, 32 + j, n, 0.923, "solo", 0.188, 0.1)
        note(keys, 32.75 + j, n - 12, 0.34, "solo", 0.087, -0.21)
    t = sec(33.5)
    for ch in (-1, 1):
        whine = 2 * pi * 98 * (t + 0.023 * sin(2 * pi * t + 0.37 * ch))
        motor = sin(whine + sin(whine * 1.5)) + 0.23 * sin(whine * 3.01)
        play(
            effects,
            30.3,
            (lp(motor, 690) * 0.044 + lp(noise(t), 1950) * 0.049) * env(t, 1.7, 1.7),
            1,
            ch * 0.74,
        )
    for a in range(32, 64):
        t = sec(0.36)
        rush = hp(lp(noise(t), 4700), 720) * env(t, 0.112, 0.248)
        play(effects, a - 0.099, rush, 0.194, 0.6 * sin(a * 2.3))
    print("Translation")

    # Bent plucked strings and a breath-driven flute in pentatonic D.
    def pluck(when, n, vol, p):
        t = sec(3.7)
        f = hz(n)
        phase = (
            2 * pi * f * (t + 0.00069 * sin(t * 28) * ramp(t, 0.13, 0.57) + 0.0018 * ramp(t, 0.32, 0.76))
        )
        x = sum(
            sin(phase * j * (1.0 + 0.000066 * j * j)) * exp(-t * (1.25 + 0.44 * j)) / j**0.82
            for j in range(1, 11)
        )
        x += 0.28 * hp(noise(t), 5200) * exp(-t * 76.0)
        play(keys, when, x * env(t, 0.002, 0.45), vol, p)

    for j, n in enumerate([62, 69, 74, 77, 79, 77, 74, 69, 65, 67, 69, 72, 69, 65, 62, 57]):
        pluck(64 + 1.5 * j, n, 0.189, 0.51 * sin(j))
        if j % 3 == 1:
            pluck(64.76 + 1.5 * j, n + 7, 0.082, -0.51 * sin(j))
    for j in range(15):
        pluck(73.5 + 0.118 * j, [50, 53, 57, 60, 62][j % 5] + 12 * (j // 5), 0.082, (j - 7.0) / 12.0)
    for at, n, d in [
        (76, 74, 2.45),
        (78.21, 77, 1.25),
        (79.25, 79, 2.73),
        (82.0, 81, 1.12),
        (83.0, 77, 1.48),
        (84.4, 74, 2.18),
        (87.0, 69, 1.44),
        (88.2, 72, 1.25),
        (89.22, 74, 2.75),
        (92.0, 69, 2.48),
    ]:
        t = sec(d)
        p = 2 * pi * hz(n) * t + 0.16 * sin(29 * t) + 0.6 * sin(t * 6.7) + 3.2 * exp(-24 * t)
        x = sin(p) + 0.21 * sin(p * 2 + 0.31) + 0.14 * sin(p * 3) + 0.13 * lp(noise(t), 3100)
        play(strings, at, x * env(t, 0.21, 0.39), 0.118)
    t = sec(32)
    for side in [-1, 1]:
        x = lp(noise(t), 1400) * (0.87 + 0.42 * sin(t * 0.83 + side))
        play(effects, 64, x * env(t, 1.68, 3.0), 0.071, 0.9 * side)
    print("Camera and spectrum")
    for a in range(96, 128, 2):
        ch = H["GBDSBFCG"[(a - 96) // 4]]
        for i in range(8):
            t = a + 0.25 * i
            note(
                keys, t, ch[[1, 2, 3, 2, 5, 3, 4, 2][i]] + 12, 0.449, "spicc", 0.116, 0.49 * sin(t * 2.8)
            )
            play(effects, t, tick, 0.114 if i % 4 else 0.216, 0.48 * sin(t * 2.91))
        play(kit, a, taiko, 0.472)
        play(kit, a + 1.0, snare, 0.283)
        if a >= 104:
            for n in ch[:4]:
                note(strings, a, n, 1.72, "horn", 0.094)
            play(kit, a, kick, 0.543)
            play(kit, a + 1.5, kick, 0.498)
            play(kit, a + 1.737, taiko, 0.29, -0.29)
    for at in [96.0, 102.0, 108.0, 110.0, 112.0, 114.0, 116.0, 118.0, 120.0, 122.0, 126.0, 127.5]:
        for j in range(3):
            t = sec(0.18)
            x = 0.67 * lp(noise(t), 6500) + sin(sweep(1788.0, 311.0, t, 0.005))
            play(
                effects,
                at + j * 0.049,
                x * env(t, 0.0009, 0.04) * exp(-45.0 * t),
                0.24 - j * 0.065,
                0.53 * sin(at + j),
            )
    for i in range(32):
        at = 128.0 + 0.5 * i
        play(kit, at, kick, 0.71)
        play(kit, at + 0.25, openhat, 0.085)
        root, *ch = H["DBGS"[i // 8]]
        if i > 7:
            note(low, at + 0.123, root + 12, 0.376, "drive", 0.26)
        if i > 15:
            for j in range(4):
                note(keys, at + 0.125 * j, ch[j + 1] + 12, 0.266, "pulse", 0.161, 0.46 * sin(i + j))
            if i % 2:
                play(kit, at, snare, 0.37)
    for i, n in enumerate([69, 74, 77, 76, 72, 69, 65, 62]):
        note(keys, 140.0 + 0.5 * i, n, 1.23, "bell", 0.18)
    for at in [
        0.0,
        8.0,
        14.0,
        20.0,
        24.0,
        28.0,
        32.0,
        40.0,
        44.0,
        48.0,
        54.0,
        60.0,
        64.0,
        70.0,
        76.0,
        84.0,
        90.0,
        96.0,
        102.0,
        108.0,
        116.0,
        122.0,
        128.0,
        132.0,
        136.0,
        140.0,
    ]:
        strength = 0.36 if 64 <= at < 96 else 0.88
        t = sec(1.7)
        play(
            effects,
            at,
            sin(sweep(179, 39, t, 0.049)) * exp(-2.6 * t) * env(t, 0.004, 0.66),
            0.47 * strength,
        )
        play(kit, at, crash, 0.121 * strength)
        if at > 2:
            t = sec(1.5)
            for side in [-1, 1]:
                y = lp(noise(t), 800) + 0.23 * hp(noise(t), 4800)
                play(effects, at - 1.5, y * env(t, 1.42, 0.084), 0.145 * strength, 0.84 * side)
    for st in [22, 30, 46, 62, 106, 120, 126, 142]:
        for j in range(16):
            play(kit, st + j * 0.125, snare, 0.033 + j * 0.014, 0.37 * sin(j))
    strings *= duck[:, None] ** 0.69
    low *= duck[:, None]
    keys *= duck[:, None] ** 0.68
    out = keys + strings + ping(keys) * 0.63 + rev(keys + strings * 0.67, 4.55) * 0.35
    out += kit + low + effects + rev(kit * 0.5 + effects, 2.46) * 0.32
    out = hp(out, 26)
    rms = np.sqrt(np.maximum(0.0, uniform_filter1d(np.mean(out * out, axis=1), SR * 2)))
    out *= np.clip((0.192 / (rms + 0.013)) ** 0.52, 0.64, 1.85)[:, None]
    y = np.tanh(out)
    loud = pyloudnorm.Meter(SR).integrated_loudness(y)
    y *= amp(-13.67 - loud)
    pk = maximum_filter1d(np.max(abs(y), axis=1), 2641)
    g = uniform_filter1d(np.minimum(1, 0.79 / np.maximum(0.001, pk)), 1033)
    y *= g[:, None]
    # The three pieces are performed in order on a separate reel.
    for a, b in [(0, 64), (64, 128), (128, 144)]:
        y[a * SR : a * SR + 480] *= np.linspace(0, 1, 480)[:, None]
        y[b * SR - 12000 : b * SR] *= np.linspace(1, 0, 12000)[:, None]
    sf.write(TMP / "suite.wav", y, SR, subtype="PCM_24")
    energy = np.sqrt(np.mean(lp(y[:, 0], 190).reshape(-1, SR // FPS) ** 2, axis=1))
    np.save(TMP / "boost.npy", np.clip(energy / np.percentile(energy, 97), 0.013, 1.0).astype("f4"))
    print("Suite", pyloudnorm.Meter(SR).integrated_loudness(y))


if __name__ == "__main__":
    music()
