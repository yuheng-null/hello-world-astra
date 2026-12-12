"""Score for reel H. The relay, key, stone and radio sounds are synthesized here."""

import numpy as np
import pyloudnorm as loud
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

LEN = 144 * SR


def score():
    rng = np.random.default_rng(1956)
    chords, kit, fx, bass, keys, air = [np.zeros((LEN, 2), "f4") for i in range(6)]
    gate = np.ones(LEN, "f4")

    def play(bus, a, w, g, p=0):
        i = round(a * SR)
        if i >= LEN:
            return
        end = min(LEN, i + len(w))
        if w.ndim == 2:
            bus[i:end] += w[: end - i] * g
        else:
            bus[i:end, 0] += g * (1.0 - p) ** 0.5 * w[: end - i]
            bus[i:end, 1] += g * (1.0 + p) ** 0.5 * w[: end - i]

    def note(bus, a, n, d, voice, g, p=0):
        play(bus, a, piece(voice, n, d), g, p)

    kick, snare, taiko, hat, oh, crash, tick = percussion()

    def drum(a, v=0.57):
        play(kit, a, kick, v)
        b = round(a * SR)
        gate[b : b + 11520] *= (0.45 + 0.55 * ramp(sec(0.24), 0.02, 0.24))[: LEN - b]

    def arc(a, d, seq, g):
        for i, letter in enumerate(seq):
            at = a + i * d
            root, *notes = H[letter]
            for j, n in enumerate(notes):
                note(chords, at + j * 0.026, n, d + 0.82, "pad", g * (1.0 - j * 0.09))
            note(bass, at, root, d, "sub", g * 1.9)

    print("1. A memory of the machine")
    arc(0, 4, "DGBSDC", 0.072)
    arc(24, 4, "DBFCGS", 0.083)
    arc(48, 4, "GD", 0.046)
    arc(56, 4, "BFCG", 0.09)
    t = sec(4)
    # Rewinding a magnetic reel with a constantly changing linear velocity.
    for p in [-1.0, 1.0]:
        w = sin(2 * pi * (354 * t + 234 * t * t - 46.3 * t**3) + p * 0.83)
        w += 0.5 * sin(2 * pi * (139 * t - 8.55 * t**2)) + 0.69 * lp(noise(t), 2100)
        play(fx, 0.0, w * env(t, 0.9, 0.53), 0.069, p * 0.73)
    for a in np.linspace(0.0, 1.0, 40, endpoint=False) ** 0.76 * 4:
        play(fx, a, tick, 0.113, 0.4 * sin(a * 8.0))
    hum = sec(24)
    for p in [-1, 1]:
        air0 = (
            lp(noise(hum), 1400)
            + 0.22 * hp(noise(hum), 6500)
            + 0.17 * sin(hum * (2 * pi * 99.68 + 0.21 * p))
        )
        play(fx, 0.0, air0 * env(hum, 0.31, 0.89), 0.063, p * 0.79)
    for j, n in enumerate(
        [62, 69, 65, 64, 62, 57, 58, 65, 74, 70, 69, 65, 67, 69, 62, 65, 72, 67, 64, 62]
    ):
        a = 4.0 + j + 0.025 * sin(j * 3.0)
        note(keys, a, n, 2.9, "piano", 0.175, 0.36 * sin(j * 0.61))
        if j % 2 == 0:
            note(keys, a + 0.61, n + 12, 1.51, "bell", 0.052, 0.7)
    for a in [4, 6, 8, 10, 12, 14, 16, 18, 20, 22]:
        play(kit, a, taiko, 0.284)
        play(kit, a + 1.0, tick, 0.097, 0.56)

    def typing(a, count, dt):
        for j in range(count):
            t = sec(0.102)
            f = rng.uniform(324.0, 792.0)
            key = (
                0.32 * sin(2 * pi * f * t)
                + 0.43 * lp(noise(t), 5900)
                + 0.35 * sin(sweep(3080, 526, t, 0.0029))
            )
            key *= exp(-91 * t) * env(t, 0.0006, 0.05)
            play(fx, a + dt * j, key, rng.uniform(0.18, 0.32), rng.uniform(-0.41, 0.41))
            play(fx, a + dt * j + 0.04, key, 0.073, 0.38)

    typing(16.5, 25, 0.083)
    typing(20.12, 12, 0.116)
    typing(64.32, 12, 0.105)
    # Convolutional layers, neural impulses and the chess match.
    for i in range(12):
        a = 24 + 2 * i
        root, *ch = H["DDBBFFCCGGSS"[i]]
        play(kit, a, taiko, 0.52)
        for j in range(8):
            t = a + 0.25 * j
            idx = [1, 2, 3, 4, 3, 1, 0, 2][7 - j if i < 4 and i % 2 else j]
            note(
                keys,
                t,
                ch[idx] + 12,
                0.347,
                "pulse" if i < 4 or i >= 8 else "spicc",
                0.128,
                0.54 * sin(0.7 * j + i),
            )
            play(fx, t, tick, 0.067, 0.69 * (j % 2 - 0.5))
        for t in [a, a + 0.75, a + 1.5]:
            drum(t, 0.415)
        play(kit, a + 1.0, snare, 0.256)
        if i >= 4:
            for n in ch[:4]:
                note(air, a, n, 1.67, "horn", 0.109)
    # First thirty-six impacts are quavers at double speed. Leave the
    # position still, then drop the thirty-seventh stone exactly at 54.
    for j in range(37):
        at = 48 + j * 0.125 if j < 36 else 54.0
        t = sec(0.324)
        pitch = 1.0 + rng.uniform(-0.055, 0.063)
        w = sin(2 * pi * 913.0 * pitch * t) * exp(-53 * t) + 0.54 * sin(2 * pi * 1846 * pitch * t) * exp(
            -71 * t
        )
        w += 0.97 * sin(2 * pi * 419 * pitch * t) * exp(-37 * t) + 0.6 * hp(noise(t), 1600) * exp(
            -132 * t
        )
        play(fx, at, w * env(t, 0.00043, 0.084), 0.164 if j < 36 else 0.53, 0.45 * sin(j * 5.13))
    play(kit, 54.0, taiko, 0.676)
    for j, n in enumerate([74, 69, 65, 64, 65, 69, 74, 77]):
        note(keys, 54 + j * 0.5, n, 2.73, "piano", 0.196 if j == 0 else 0.124)
    for j in range(7):
        a = 58 + j * 2
        ch = H["BFFCCGG"[j]]
        for i in range(4):
            if j != 3:
                drum(a + 0.5 * i, 0.441)
            note(keys, a + 0.5 * i, ch[2 + (i % 3)] + 12, 0.77, "bell", 0.096, 0.49 * sin(i + j))
            play(kit, a + 0.5 * i + 0.25, oh, 0.065)
        play(kit, a + 1.0, snare, 0.258)
    print("2. Compile")
    arc(72, 4, "DBFSGDBA", 0.102)
    typing(72.1, 22, 0.081)
    typing(76.28, 37, 0.078)
    typing(82.12, 23, 0.091)
    typing(88.15, 27, 0.059)
    for j in range(16):
        a = 72 + j * 2
        root, *ch = H["DDBBFFSSGGDDBBAA"[j]]
        # Clock divisions open from 1/4 to 1/16, then alternate 3+3+2.
        for k in range(16):
            t = a + 0.125 * k
            if (j < 2 and k % 4) or (j < 8 and k % 2):
                continue
            deg = [0, 1, 2, 3, 2, 1, 4, 3, 2, 1, 2, 3, 4, 3, 1, 2][k]
            note(keys, t, ch[deg] + 12, 0.219, "pulse", 0.113, 0.62 * sin(k * 0.58))
            play(kit, t, hat, 0.036 + 0.028 * (k % 4 == 2), 0.57 * sin(k * 3.45))
        pattern = (
            [0, 1.0] if j < 5 else [0.0, 0.75, 1.0, 1.625] if j < 8 else [0.0, 0.375, 0.75, 1.0, 1.5]
        )
        for dt in pattern:
            drum(a + dt, 0.56 if j < 5 else 0.71)
        for dt in [0.5, 1.5]:
            play(kit, a + dt, snare, 0.23 if j < 4 else 0.416)
        for k, dt in enumerate([0.0, 0.25, 0.625, 0.875, 1.0, 1.25, 1.625]):
            note(bass, a + dt, root + 12 * (1 + k % 3 // 2), 0.246, "drive", 0.21 if j >= 4 else 0.11)
        if j >= 8:
            for i, n in enumerate(ch[:4]):
                for k in [0.0, 0.75, 1.5]:
                    note(air, a + k, n, 0.57, "horn", 0.148, 0.21 * sin(i))
    for i, n in enumerate([74, 77, 81, 84, 82, 81, 77, 74, 74, 81, 79, 77, 73, 69, 64, 61]):
        note(air, 88.0 + i, n, 0.877, "solo", 0.149)
    print("3. A future in the conditional")
    arc(104, 4, "BFCSGMJEKM", 0.096)
    # A bowed tremolo on the upper strings, and a resynthesized glass harp.
    for i, chord in enumerate("BFCSGMJEKM"):
        root, *ch = H[chord]
        a = 104.0 + 4 * i
        for j, n in enumerate(ch):
            t = sec(4.6)
            base = 2 * pi * hz(n + 12) * t + 0.087 * sin(37.0 * t + j)
            wave = sin(base + 0.44 * sin(base * 2.0)) + sin(base * 1.003) + 0.18 * sin(3.01 * base)
            wave *= env(t, 0.91, 0.99) * (0.68 + 0.276 * sin(t * 29.3 + j))
            play(air, a + 0.047 * j, wave, 0.033, 0.84 * sin(j + 0.44))
        if 2 <= i <= 7:
            play(kit, a, taiko, 0.51)
            play(kit, a + 2.0, taiko, 0.364, 0.23)
            for j in range(8):
                note(
                    keys,
                    a + j * 0.5,
                    ch[[0, 1, 2, 3, 4, 3, 2, 3][j]],
                    0.72,
                    "spicc",
                    0.122,
                    0.35 * sin(j * 2.7),
                )
            for n in ch[:4]:
                note(chords, a, n, 3.96, "horn", 0.112)
        for j, n in enumerate([ch[1], ch[2], ch[3], ch[4]]):
            note(keys, a + [0.0, 0.75, 1.5, 2.5][j], n, 3.7, "piano", 0.146, 0.17 * sin(j))
    for j, n in enumerate([74, 72, 69, 65, 67, 69, 74, 76, 79, 81, 83, 86, 81, 78, 76, 74]):
        note(air, 120.0 + j, n, 1.62, "solo", 0.142, 0.07)
    for a in [136, 137, 138, 139, 140, 141, 142, 143]:
        t = sec(0.76)
        play(
            fx,
            a,
            sin(2 * pi * hz(81) * t) * env(t, 0.023, 0.51) * exp(-2.6 * t),
            0.071,
            -0.43 + 0.1 * (a - 136),
        )
    print("Transitions")
    marks = [
        4,
        10,
        16,
        20,
        24,
        28,
        32,
        36,
        40,
        44,
        48,
        54,
        58,
        64,
        68,
        72,
        76,
        82,
        88,
        94,
        98,
        102,
        104,
        112,
        120,
        128,
        136,
    ]
    for a in marks:
        t = sec(2.67)
        w = sin(sweep(194.0, 37.0, t, 0.055)) * env(t, 0.002, 0.442) * exp(-2.8 * t)
        play(fx, a, w, 0.498)
        if a not in (16, 20, 48, 54, 104, 136):
            play(kit, a, crash, 0.094)
        if a in (54, 72, 104):
            continue
        t = sec(1.89)
        for p in [-1, 1]:
            w = (lp(noise(t), 1610) + 0.24 * hp(noise(t), 3600)) * env(t, 1.77, 0.087)
            play(fx, a - 1.84, w, 0.131 if a != 136 else 0.065, p * 0.81)
    for a in [30, 38, 46, 62, 70, 86, 92, 96, 100, 118, 126, 134]:
        for i in range(16):
            play(kit, a + i * 0.125, snare, 0.016 + 0.0094 * i, 0.48 * sin(i))
    bass *= gate[:, None]
    chords *= gate[:, None] ** 0.57
    keys *= gate[:, None] ** 0.52
    print("Master")
    y = keys + air + chords + fx + kit + bass
    y += (
        ping(keys) * 0.49
        + rev(keys + air + chords * 0.68, 4.97) * 0.368
        + rev(fx + kit * 0.71, 2.35) * 0.326
    )
    y = hp(y, 26)
    rms = np.sqrt(np.maximum(0.0, uniform_filter1d(np.mean(y * y, axis=1), SR * 2)))
    y *= np.clip((0.188 / (rms + 0.014)) ** 0.55, 0.65, 1.71)[:, None]
    y = np.tanh(y)
    meter = loud.Meter(SR)
    y *= amp(-13.62 - meter.integrated_loudness(y))
    pk = maximum_filter1d(np.max(abs(y), axis=1), 2541)
    y *= uniform_filter1d(np.minimum(1.0, 0.795 / np.maximum(0.001, pk)), 985)[:, None]
    for a, b in [(0, 72), (72, 104), (104, 144)]:
        y[a * SR : a * SR + 480] *= np.linspace(0, 1, 480)[:, None]
        y[b * SR - 10080 : b * SR] *= np.linspace(1, 0, 10080)[:, None]
    sf.write(TMP / "history.wav", y, SR, subtype="PCM_24")
    energy = np.sqrt(np.mean(lp(y[:, 0], 190).reshape(-1, SR // FPS) ** 2, axis=1))
    np.save(TMP / "hist.npy", np.clip(energy / np.percentile(energy, 97), 0.013, 1.0).astype("f4"))
    print("Reel H", meter.integrated_loudness(y))


if __name__ == "__main__":
    score()
