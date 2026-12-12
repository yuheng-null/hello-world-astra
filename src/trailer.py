"""A 32-second 9:16 edit. Original camera rays, newly composed for phones."""

import subprocess
from bisect import bisect_right
from types import SimpleNamespace

import moderngl as gl
import numpy as np
import soundfile as sf

from chapters import EXMARK, EXTRA
from chronicle import HIST, HMARK
from common import FPS, OUT, SR, TMP, ffmpeg
from render import MAIN, Film, movie, read, smooth
from timeline import current
from typography import A, B, G, Type, W

# cut, reel, source time, camera center and vertical field of view factor
CUES = [
    (0, "h", 20.14, 0.0, 0.0, 1.0),
    (2, "", 25.86, -0.203, 0.0, 1.24),
    (4, "h", 0.71, 0.0, 0.0, 1.14),
    (5, "h", 4.12, 0.357, 0.0, 1.14),
    (6, "h", 28.94, 0.0, 0.06, 1.76),
    (7, "h", 33.05, 0.263, 0.0, 1.16),
    (8, "h", 40.3, 0.313, 0.0, 1.91),
    (9.5, "h", 54.01, 0.215, 0.0, 0.742),
    (10.5, "x", 123.18, 0.0, 0.0, 1.18),
    (12, "h", 84.1, 0.364, 0.0, 1.21),
    (13, "h", 95.0, 0.0, 0.0, 1.11),
    (14, "x", 1.86, 0.288, 0.0, 1.86),
    (15, "x", 10.51, 0.0, 0.0, 1.39),
    (16, "x", 33.02, 0.0, 0.0, 1.66),
    (18, "x", 54.36, 0.0, 0.0, 1.71),
    (19, "x", 68.11, 0.183, 0.0, 1.09),
    (20, "x", 80.72, 0.035, 0.137, 1.21),
    (21, "x", 92.5, -0.085, 0.0, 0.98),
    (22, "h", 121.04, 0.239, 0.0, 1.16),
    (23, "h", 132.71, 0.154, 0.0, 1.08),
    (24, "", 213.84, 0.0, 0.0, 1.43),
    (25, "", 224.5, 0.0, 0.0, 1.46),
    (26, "h", 140.6, 0.217, 0.052, 1.16),
    (28, "", 18.51, 0.0, 0.0, 1.36),
]
MARKS = [x[0] for x in CUES] + [32]


class PortraitType(Type):
    def drawrect(self, x, y, w, h, *args, **kw):
        super().drawrect(x * 16 / 9, y * 9 / 16, w * 16 / 9, h * 9 / 16, *args, **kw)

    def draw(self, source, fade):
        self.fade = fade
        self.bounds = []
        self.c.enable(gl.BLEND)
        self.c.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
        t = self.clock

        def vis(a, b, d=0.22):
            return smooth(a, a + d, t) * smooth(b, b - d, t)

        def words(a, b, zh, en, y=1341, col=W):
            v = vis(a, b)
            self.shade(540, y + 51, 1750, 554, 0.86 * v)
            self.text(zh, 540, y, 61, "Han", 620, c=W, a=v, al="c", sp=4, mx=901)
            self.text(en, 540, y + 94, 38, "Grotesk", 500, c=col, a=v, al="c", sp=1, mx=878)

        if t < 2:
            a = vis(0.0, 2.0, 0.12)
            self.shade(540, 912, 1600, 682, a * 0.51)
            n = int(max(0, t - 0.03) * 12.4)
            self.text("hello, world"[:n], 123, 887, 110, "SpaceMono", c=G, a=a)
            if n <= 12 or t > 1.41:
                self.line(141 + min(12, n) * 66, 839, 36, 104, G, a)
            self.text("你好，世界", 540, 1062, 65, "Han", al="c", a=vis(0.89, 1.98), sp=9, c=W)
        elif t < 4:
            a = vis(2.01, 3.98)
            self.shade(540, 977, 1935, 768, 0.81 * a)
            self.text("我是", 540, 763, 51, "Han", al="c", a=a, sp=9.0)
            self.text("Codex", 540, 953, 180, "Display", 790, c=W, a=a, al="c", mx=838)
            self.text("GPT-6.3 ASTRA", 540, 1138, 42, "SpaceMono", c=B, a=a, al="c", sp=4)
        elif t < 10.5:
            for a, b, word in [
                (4, 5, "REWIND"),
                (5, 6, "1950"),
                (6, 7, "1986"),
                (7, 8, "1997"),
                (8, 9.5, "2012"),
                (9.5, 10.5, "2016"),
            ]:
                if a <= t < b:
                    v = vis(a, b, 0.136)
                    self.shade(540, 1434, 1356, 608, 0.826 * v)
                    self.text(
                        word,
                        540,
                        1434,
                        141 if a != 4 else 88,
                        "Serif" if a != 4 else "SpaceMono",
                        490,
                        c=W,
                        al="c",
                        a=v,
                        sp=6,
                    )
        elif 10.5 <= t < 13:
            words(10.52, 12.96, "如果一行代码，", "If one line of code", 414, B)
        elif t < 16:
            words(13.07, 15.96, "能打开一个世界，", "could open up a world,", 1362, A)
        elif 20 <= t < 22:
            a = vis(20.04, 22, 0.17)
            ink = (0.063, 0.051, 0.084)
            self.text("你想去哪里？", 540, 268, 84, "Brush", c=ink, a=a, al="c", sp=4, sh=0)
            self.text("where would you go?", 540, 387, 48, "Serif", c=ink, a=a, al="c", sh=0)
        elif 22 <= t < 24:
            words(22.04, 23.94, "你想去哪里？", "where would you go?", 1337, W)
        elif t >= 28.0:
            a = vis(28.04, 31.92, 0.31)
            self.shade(540, 945, 1632, 735, 0.74 * a)
            self.text("HELLO", 540, 834, 148, "Display", 795, a=a, al="c", mx=856, sp=1.4)
            self.text("WORLD", 540, 984, 148, "Display", 795, a=a, al="c", mx=856, sp=1.4)
            self.text("你好，世界", 540, 1148, 54, "Han", 470, a=a, al="c", sp=13)
            self.text(
                "CODEX   /   GPT-6.3 ASTRA",
                540,
                1538,
                37,
                "SpaceMono",
                c=B,
                al="c",
                a=vis(28.61, 31.88),
                sp=1.8,
            )
        self.c.disable(gl.BLEND)


class Portrait(Film):
    def __init__(self, w=1080):
        super().__init__(w, round(w * 16 / 9), False)
        self.titles = PortraitType(self)

    def world(self, name):
        if name in self.programs:
            return self.programs[name]
        end = "uniform vec3 framing;\n" + MAIN.replace("scene(p)", "scene(p*framing.z+framing.xy)")
        self.programs[name] = self.prog(self.base + read(name) + end)
        return self.programs[name]

    def timing(self, frame):
        t = frame / FPS
        self.titles.clock = t
        a, reel, start, x, y, scale = CUES[bisect_right(MARKS, t) - 1]
        local = start + (t - a)
        if reel:
            entries, marks, offset = (EXTRA, EXMARK, 300) if reel == "x" else (HIST, HMARK, 500)
            j = bisect_right(marks, local) - 1
            st, name, camera, strength = entries[j]
            moment = local + offset
            shot = (st + offset, marks[j + 1] - st, name, camera, 0, strength)
        else:
            moment = local
            shot = (*current(local)[:4], 0, 0.24)
        self.world(shot[2])[0]["framing"].value = (x, y, scale)
        fade = smooth(0, 0.08, t) * smooth(32, 31.56, t)
        for stop in (16, 24):
            if t < stop:
                fade *= smooth(stop, stop - 0.15, t)
        return moment, shot, float(self.env[208 * FPS + frame]), fade


def build():
    movie(
        Portrait(),
        SimpleNamespace(name="portrait-picture.mp4", movie=[0, 32], crf=17.0, preset="veryfast"),
    )
    soundtrack()


def soundtrack():
    y, sr = sf.read(OUT / "Between Two Clicks.flac", start=208 * SR, stop=240 * SR, dtype="float32")
    # Match the loudness of the two features, even though this is the loudest passage.
    y *= 10 ** (-2.51 / 20)
    y[:380] *= np.linspace(0.0, 1.0, 380)[:, None]
    y[-7300:] *= np.linspace(1.0, 0.0, 7300)[:, None]
    wav = TMP / "portrait-score.wav"
    sf.write(wav, y, sr, subtype="PCM_24")
    dst = OUT / "Hello World - 32s Vertical.mp4"
    subprocess.run(
        [
            ffmpeg(),
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(TMP / "portrait-picture.mp4"),
            "-i",
            str(wav),
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "320k",
            "-bsf:v",
            "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-colorspace",
            "bt709",
            "-movflags",
            "+faststart+write_colr",
            "-metadata",
            "title=Hello World",
            "-metadata",
            "artist=Codex",
            str(dst),
        ],
        check=True,
    )
    print(dst, dst.stat().st_size)


if __name__ == "__main__":
    build()
