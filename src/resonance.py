"""A shared wavetable for the second ocean and its instrument.
The surface is a periodic sum of harmonics. The last page is a pure sine.
The reader in the synth runs at audio speed, the reader in the camera at
a slow-motion rate. Both address identical displacements.
"""

from functools import lru_cache

import numpy as np

from common import SR


def partials(sec):
    return np.clip((sec - 7.15) / 3.16, 0.0, 1.0)


@lru_cache(maxsize=1)
def lookup():
    p = np.arange(4096)[None, :] * np.pi * 2.0 / 4096
    cutoff = np.linspace(0.0, 1.0, 257)[:, None]
    table = np.repeat(np.sin(p), len(cutoff), axis=0)
    for j, (vol, ph) in enumerate(
        (
            (0.44, -1.83),
            (0.23, -0.13),
            (0.18, -2.08),
            (0.12, 1.76),
            (0.064, 0.03),
            (0.074, -1.91),
            (0.049, 2.43),
            (0.045, 1.51),
            (0.027, -1.04),
            (0.029, 1.59),
            (0.018, 0.51),
        )
    ):
        table += vol * (1.0 - cutoff) ** (1.21 + j * 0.35) * np.sin((j + 2) * p + ph)
    table /= np.max(np.abs(table), axis=1, keepdims=True)
    return table.astype("f4")


def read_wave(turn, page):
    buf = lookup()
    y = page * (buf.shape[0] - 1)
    x = (turn % 1.0) * buf.shape[1]
    lo = x.astype("i4") % buf.shape[1]
    hi = (lo + 1) % buf.shape[1]
    a = y.astype("i4")
    b = np.minimum(a + 1, buf.shape[0] - 1)
    x = x - np.floor(x)
    return (
        (1.0 - y + a) * (buf[a, lo] * (1.0 - x) + buf[a, hi] * x)
        + (y - a) * (buf[b, lo] * (1.0 - x) + buf[b, hi] * x)
    ).astype("f4")


def play():
    # One musical octave at a time. Crossfades avoid discontinuities when the
    # camera lifts the line out of the sea. By local second 10.31 only A4 remains.
    t = np.arange(14 * SR) / SR

    def rise(a, b):
        x = np.clip((t - a) / (b - a), 0.0, 1.0)
        return x * x * (3.0 - 2.0 * x)

    result = np.zeros_like(t)
    for i, f in enumerate((55, 110, 220, 440)):
        a, b = [(3.0, 5.86), (5.86, 7.33), (7.33, 9.69), (9.69, 13.43)][i]
        weight = rise(a - 0.17, a + 0.46) * (1.0 - rise(b - 0.17, b + 0.46))
        k = weight > 0
        result[k] += read_wave(t[k] * f, partials(t[k])) * weight[k] * [1.02, 0.8, 0.55, 0.45][i]
    return result.astype("f4")
