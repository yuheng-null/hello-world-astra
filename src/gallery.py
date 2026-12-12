"""Live action inside the vault is generated directly from the 86 cameras.
Keep a small moving section of each exposure in a GPU texture array. A single
layer address always designates one shot, all the way through the dolly.
"""

import itertools
import math
import subprocess
import sys

import numpy as np

from common import FPS, SRC, TMP

N = 32


def geometry(scale):
    w, h = 320 * scale, 180 * scale
    return w, h, TMP / f"camera-array-{w}-{h}-{N}.bin"


def first_act():
    from coda import STAMPS, START

    return [(x, y) for x, y in itertools.pairwise(STAMPS) if x < START]


def render(scale=1):
    from coda import Final

    W, H, CACHE = geometry(scale)
    f = Final(W, H)
    shots = first_act()
    keyframes = {
        0: 4.83,
        16: 3.92,
        40: 2.84,
        56: 2.92,
        60: 2.8,
        76: 2.7,
        88: 4.39,
        94: 1.08,
        98: 3.63,
        104: 2.58,
        108: 1.9,
        128: 5.34,
        152: 2.95,
        156: 4.52,
        162: 3.78,
        168: 4.88,
        184: 1.02,
        192: 4.23,
        204: 1.4,
        212: 2.56,
        248: 4.5,
        254: 8.75,
        264: 5.37,
        272: 6.73,
        320: 2.79,
        338: 4.72,
        356: 6.43,
        370: 4.35,
        402: 3.37,
        408: 4.69,
        416: 5.78,
        432: 4.64,
        440: 4.9,
        448: 7.44,
        492: 1.32,
    }
    path = CACHE.with_suffix(".partial")
    with path.open("wb") as file:
        file.truncate(N * len(shots) * W * H * 4)
    mapped = np.memmap(path, dtype="u1", mode="r+", shape=(N, len(shots), W * H * 4))
    for k, (a, b) in enumerate(shots):
        center = a + keyframes.get(a, 0.575 * (b - a))
        first = max(a, min(b - N / FPS, center - N / (2 * FPS)))
        print("Gallery", k + 1, a, b)
        for i in range(N):
            f.paint(round(first * FPS) + i)
            mapped[i, k, :] = np.frombuffer(f.data(), "u1")
    mapped.flush()
    del mapped
    path.replace(CACHE)
    print("Generated", len(shots) * N, "frames")


class Tiles:
    def __init__(self, film):
        # The 4K movie doubles both dimensions of every moving image.
        scale = 2 if film.wh[0] == 3840 and film.subtitle is not None else 1
        W, H, CACHE = geometry(scale)
        self.count = len(first_act())
        size = self.count * W * H * 4
        if not CACHE.exists() or CACHE.stat().st_size != size * N:
            subprocess.run([sys.executable, "-B", str(SRC / "gallery.py"), str(scale)], check=True)
        self.images = np.memmap(CACHE, mode="r", dtype="u1", shape=(N, size))
        self.tex = film.ctx.texture_array((W, H, self.count), 4)
        self.tex.repeat_x = False
        self.tex.repeat_y = False
        self.previous = -1

    def update(self, t):
        # Slow enough to keep the moving archive visible at a steep grazing angle.
        k = round((N - 1) * (0.5 - 0.5 * math.cos(math.pi * t * 0.765)))
        if k == self.previous:
            return
        self.tex.write(self.images[k])
        self.tex.build_mipmaps()
        self.previous = k


def coverage():
    """Use the actual curved camera and mechanical masks to expose layer IDs."""
    import moderngl as gl

    from render import MAIN, Film, read

    film = Film(480, 270, False)
    shader = film.base + "\n#define TRACE_LAYERS\n" + read("vault") + MAIN
    p, v = film.prog(shader)
    count = len(first_act())
    assert 0 < count < 255
    p["count"].value = count
    film.screen.use()
    seen = []
    for i in range(FPS * 4):
        p["s"].value = i / FPS
        v.render(gl.TRIANGLES, vertices=3)
        ids = np.frombuffer(film.data(), dtype="u1")[::4]
        seen.append(np.bincount(ids, minlength=count + 1)[1:])
    maxima = np.max(seen, axis=0)
    assert np.all(maxima > 126), np.where(maxima <= 126)
    print("Visible shots", len(maxima), "of", count)


if __name__ == "__main__":
    if "--check" in sys.argv:
        coverage()
    else:
        render(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
