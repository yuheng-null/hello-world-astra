"""Sixty seconds in portrait. Same master clock as the final cut, independent camera gates."""

import argparse
import subprocess
from types import SimpleNamespace

import moderngl as gl
import numpy as np
import pyloudnorm as loud
import soundfile as sf

from coda import FINAL_SONG, RECALL, SOURCES, Final
from common import FPS, OUT, SR, TMP, ffmpeg
from render import MAIN, VERT, movie, smooth
from trailer import PortraitType
from typography import INK, A, B, G, W

FILE = OUT / "Hello World - 60s Vertical.mp4"
AUDIO = TMP / "minute-mix.wav"
MARKS = [0] + [4 + time for time, *_ in RECALL] + [52, 56, 60]
# Recompose both the world rays and the point cloud in the narrow gate.
LENSES = {
    "204": (0.0, 0.04, 1.23),
    "208": (0.0, 0.0, 1.21),
    "008": (0.0, 0.0, 1.89),
    "016": (0.0, 0.03, 1.6),
    "024": (-0.04, 0.0, 1.74),
    "036": (0.0, 0.04, 1.65),
    "h000": (0.0, 0.0, 1.14),
    "h004": (0.29, 0.0, 1.18),
    "h020": (0.0, 0.0, 1.1),
    "h028": (0.0, 0.0, 2.57),
    "h036": (0.0, 0.0, 1.23),
    "h040": (0.326, 0.0, 1.83),
    "h054": (0.229, 0.0, 0.951),
    "h058": (-0.077, 0.023, 1.94),
    "040": (0.0, -0.05, 1.28),
    "056": (0.0, 0.02, 1.42),
    "064": (0.115, 0.009, 1.07),
    "072": (0.0, 0.0, 1.24),
    "h072": (0.0, 0.0, 1.08),
    "h076": (0.36, 0.0, 1.41),
    "h082": (0.365, 0.0, 1.41),
    "h088": (0.291, 0.0, 1.18),
    "h094": (0.0, 0.0, 1.16),
    "h102": (0.14, 0.07, 1.97),
    "x000": (0.265, 0.0, 1.85),
    "x004": (0.0, 0.0, 1.23),
    "x014": (0.0, 0.0, 1.37),
    "x032": (0.0, 0.0, 1.36),
    "x048": (0.0, 0.0, 1.42),
    "080": (0.329, 0.0, 1.41),
    "086": (0.0, 0.0, 2.87),
    "096": (-0.31, 0.0, 1.37),
    "104": (0.0, 0.0, 1.34),
    "112": (0.19, 0.0, 1.35),
    "124": (0.0, 0.0, 1.15),
    "136": (0.275, 0.0, 1.21),
    "170": (0.0, 0.0, 1.05),
    "x064": (0.256, 0.0, 1.13),
    "x084": (-0.173, 0.0, 1.18),
    "x090": (0.077, 0.015, 1.32),
    "x102": (0.0, 0.053, 1.96),
    "x108": (0.0, 0.0, 1.96),
    "x122": (0.0, 0.0, 1.29),
    "h104": (0.25, 0.0, 1.19),
    "h112": (0.25, 0.0, 1.21),
    "h120": (0.166, 0.0, 1.24),
    "h128": (0.131, 0.0, 1.25),
    "h136": (0.216, 0.052, 1.14),
    "spectrum": (0.0, 0.0, 1.51),
    "x128": (0.0, 0.0, 1.24),
    "x132": (0.0, 0.0, 1.52),
    "x136": (0.0, 0.0, 1.49),
    "x140": (0.0, 0.0, 1.45),
    "220": (0.0, 0.0, 1.45),
    "224": (0.0, 0.0, 1.37),
    "vault": (0.0, 0.0, 1.52),
    "212": (0.0, 0.0, 1.24),
    "232": (0.0, 0.0, 1.29),
    "235": (0.0, 0.0, 1.76),
    "236": (0.0, 0.0, 1.89),
    "238": (0.0, 0.0, 1.26),
    "240": (0.0, 0.14, 1.29),
    "260": (0.0, 0.013, 1.19),
}


class Words(PortraitType):
    def set_type(self, t):
        self.fade = smooth(0.0, 0.095, t) * smooth(60, 59.58, t)
        self.bounds = []
        self.c.enable(gl.BLEND)
        self.c.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
        txt = self.text

        def on(a, b, d=0.226):
            return smooth(a, a + d, t) * smooth(b, b - d, t)

        def pair(a, b, zh, en, y=401, accent=B, size=59):
            v = on(a, b)
            self.shade(540, y + 34, 1920, 617, 0.91 * v)
            txt(zh, 540, y, size, "Han", 540, al="c", mx=890, sp=3.1, a=v)
            txt(en, 540, y + 91, 42, "Grotesk", 490, al="c", mx=889, a=v, c=accent, sp=0.61)

        def word(a, b, value, y=445, sz=86, tint=W):
            v = on(a, b, 0.064)
            self.shade(540, y, 1874, 589, 0.8 * v)
            txt(value, 540, y, sz, "SpaceMono", al="c", mx=891, a=v, c=tint)

        if t < 4:
            v = on(0.11, 3.83, 0.31)
            txt("一秒", 540, 576, 113, "Han", 520, al="c", sp=20, a=v)
            txt("ONE SECOND", 540, 715, 42, "SpaceMono", al="c", sp=11, a=v, c=A)
            pair(0.92, 3.92, "能装下多大的世界？", "How much of a world fits inside?", 1257, W, 68)
        elif t < 7.5:
            v = on(4.04, 7.47, 0.15)
            self.shade(541, 432, 2110, 958, 0.95 * v)
            txt("你好，我是", 540, 269, 46, "Han", w=490, al="c", sp=9, a=v)
            txt("Codex", 540, 401, 158, "Display", 790, al="c", mx=823, a=v)
            txt("GPT-6.3 ASTRA", 540, 528, 40, "SpaceMono", al="c", sp=8.4, c=B, a=v)
        elif t < 9.5:
            word(7.5, 8.75, "1950", 1303, 119, A)
            word(8.75, 9.5, "hello, world", 910, 103, G)
            word(8.75, 9.5, "1978", 1303, 119, W)
        elif t < 12:
            for start, label in ((9.5, 1986), (10, 1997), (10.5, 2012), (11, 2016), (11.5, 2017)):
                word(start, start + 0.5, str(label), 1309, 115, W)
        elif t < 15:
            pair(12, 15, "我把一个音，写成了海。", "I turned a note into an ocean.")
        elif t < 18:
            word(15, 15.75, 'print("Hello, World!")', 916, 72, G)
            word(15.75, 16, "vec2 p", 486, 93, G)
            word(16, 16.5, "vec3 p", 486, 93, G)
            word(16.5, 17, "mod(p + 2., 4.)", 486, 81, A)
        elif t < 20:
            pair(18.14, 19.98, "一条弧线，一条赛道。", "One arc. One racetrack.", 391, A)
        elif t < 22:
            word(20, 21.5, "n² + n + 41", 501, 89)
            if t >= 20.75 and t < 21.5:
                for i in range(min(40, 6 + int((t - 20.75) * 72))):
                    x = 540 + 1920 * (-0.68 + (0.5 + i % 8) * 0.17) / 2.87
                    y = 960 - 1920 * (-0.295 + (4.5 - i // 8) * 0.108) / 2.87
                    txt(str(i * i + i + 41), x, y, 32, "SpaceMono", al="c", c=A if i > 34 else W)
            word(21.5, 22, "41 × 41", 490, 91, A)
        elif t < 25:
            word(24, 24.75, "Re(s) = 1/2", 497, 94, A)
        elif t < 28.25:
            word(25.89, 26.75, "WIND", 1282, 62, A)
            txt("风", 540, 906, 398, "Brush", al="c", a=on(26.0, 26.75, 0.077))
            v = on(27.25, 28.25, 0.128)
            txt("风在水面", 540, 412, 105, "Brush", al="c", c=INK, a=v, sp=10, sh=0)
            txt("Wind on water", 540, 534, 51, "Serif", al="c", c=INK, a=v, sh=0)
        elif t < 31.5:
            pair(28.32, 31.45, "把焦点调到未来。", "Bring the future into focus.", 406, A)
        elif t < 35:
            pair(31.58, 34.98, "别的世界，也有海吗？", "Could other worlds have oceans?", 392, W)
        elif 36.0 <= t < 39.0:
            j = int((t - 36) / 0.75)
            a = 36 + j * 0.75
            word(a, a + 0.75, ["PULSE", "BASS", "ARPEGGIO", "THEME"][j], 914, 116, W)
            txt(
                ["鼓点", "低音", "琶音", "旋律"][j],
                540,
                1041,
                55,
                "Han",
                al="c",
                a=on(a, a + 0.75, 0.074),
                sp=11,
                c=A,
            )
        elif 52.0 <= t < 56.0:
            word(52.0, 55.66, "01.000   SEC", 459, 70, A)
            pair(52.46, 55.91, "一秒，够我说一声……", "One second. Just enough to say…", 644, W, 60)
        elif t >= 56.0:
            v = on(56.0, 59.97, 0.21)
            self.shade(540, 954, 2122, 1272, 0.88 * v)
            txt("HELLO", 540, 802, 156, "Display", 795, al="c", a=v, mx=865)
            txt("WORLD", 540, 949, 156, "Display", 795, al="c", a=v, mx=868)
            txt("你好，世界", 540, 1116, 58, "Han", 490, al="c", a=v, sp=12, c=W)
            txt("CODEX   /   GPT-6.3 ASTRA", 540, 1408, 32, "SpaceMono", al="c", a=v, c=A, sp=3.21)
        if 4.0 <= t < 52.0:
            v = on(4.0, 51.9, 0.15)
            f = (t - 4.0) / 48.0
            self.shade(540, 1661, 2530, 904, 0.966 * v)
            self.line(211, 1493, 658, 2.2, W, 0.69 * v)
            self.line(211, 1491, 658 * f, 4.7, W, v)
            self.line(209 + 658 * f, 1478, 5, 31, A, v)
            for i, ch in enumerate(f"00.{min(999, int(1000 * f)):03d}"):
                txt(ch, 402 + 34 * i, 1555, 39, "SpaceMono", al="c", c=A if ch == "." else W, a=v)
            txt("SEC", 646, 1555, 32, "SpaceMono", a=v, c=A, sp=4.5)
        self.c.disable(gl.BLEND)


class Minute(Final):
    def __init__(self, w=1080, h=1920):
        super().__init__(w, h, False)
        self.words = Words(self)
        self.viewport = (0, 0, 1, 1)

    def prog(self, fs, vs=VERT):
        control = "#version 430\nuniform vec4 gateView;\n"
        if fs.endswith(MAIN):
            fs = fs.replace("#version 430", control).replace(
                "scene(p);", "scene(p*gateView.zw+gateView.xy);"
            )
        if "vec2 screen=p.xy*zoom" in vs:
            vs = vs.replace("#version 430", control).replace(
                "gl_Position=vec4(screen*2.", "gl_Position=vec4((screen-gateView.xy)/gateView.zw*2."
            )
            vs = vs.replace("gl_PointSize=clamp(pt,", "gl_PointSize=clamp(pt/sqrt(gateView.z),")
            # The particle title at the first eclipse would overlap the portrait
            # lockup. Suppress that field in the vertical release only.
            vs = vs.replace("tint=col*m*", "if(field==13)gl_Position.x=10.;\n    tint=col*m*")
        fs = fs.replace(
            "const vec2 frameSize=vec2(1.777777778,1.);", "const vec2 frameSize=vec2(.5625,1.);"
        )
        fs = fs.replace(
            "frag=vec4(c,1.);", "if(edit>548.)c*=ss(552.,551.4,edit);frag=vec4(c,1.);"
        ).replace("if(style==20){", "if(style==20 && edit>=548.){c=to(p);}else if(style==20){")
        return super().prog(fs, vs)

    def world(self, name):
        p, v = super().world(name)
        if "gateView" in p:
            p["gateView"].value = self.viewport
        if self._moment[1][4]:
            self.particles[0]["gateView"].value = self.viewport
        return p, v

    def layer_pass(self, token, elapsed, port=False, rush=False):
        if token == "nova":
            k = smooth(0.02, 0.93, elapsed) * smooth(3.44, 2.47, elapsed)
            x, y, r = 0.0, 0.021, 1.37 + 1.62 * k
        else:
            x, y, r = LENSES[token]
        self.viewport = (x, y, r, r)
        if token in ("x090", "x064") and token != SOURCES[self.cut]:
            self.viewport = (0.0, 0.0, (16 / 9) ** 2, 1.0)
        return super().layer_pass(token, elapsed, port, rush)

    def paint(self, frame):
        t = frame / FPS
        if t < 56:
            super().paint(frame + 492 * FPS)
        else:
            self.at = 492.0 + t
            self.cut = 564
            self.layer_pass("260", t - 56)
            self.composite(20, t - 56, 4.0, (t - 56) / 4.0)
        self.words.set_type(t)

    def timing(self, frame):
        if self._moment is not None:
            return self._moment
        if frame >= 56 * FPS:
            return super().timing(frame + 508 * FPS)
        return super().timing(frame + 492 * FPS)


def score():
    # Start on the two clicks. The final greeting resolves with the D-major
    # chord from the ending, while the quieter piano is still resonating.
    y, sr = sf.read(FINAL_SONG, start=492 * SR, stop=552 * SR, dtype="float32")
    z, _ = sf.read(FINAL_SONG, start=564 * SR, stop=568 * SR, dtype="float32")
    assert sr == SR
    y[:216] *= np.linspace(0.0, 1.0, 216)[:, None]
    y[55 * SR :] *= np.interp(
        np.arange(5 * SR) / SR, [0.0, 0.79, 1.01, 1.77, 5.0], [1.0, 1.0, 0.77, 0.0, 0.0]
    )[:, None]
    z[:61] *= np.linspace(0.0, 1.0, 61)[:, None]
    y[56 * SR :] += z * 0.86
    y[-2 * SR :] *= np.interp(
        np.arange(2 * SR) / SR, [0.0, 0.44, 1.54, 1.95, 2.0], [1.0, 0.91, 0.34, 0.0, 0.0]
    )[:, None]
    gain = -13.7 - loud.Meter(SR).integrated_loudness(y)
    y *= 10 ** (gain / 20.0)
    assert np.max(abs(y)) < 0.81
    print("Minute", gain, "dB", np.max(abs(y)), "peak")
    sf.write(AUDIO, y, sr, subtype="PCM_24")


def build():
    score()
    picture = TMP / "one-minute-image.mp4"
    movie(
        Minute(), SimpleNamespace(name=str(picture), movie=[0, 60], preset="fast", crf=16, vbv=(132, 156))
    )
    subprocess.run(
        [
            ffmpeg(),
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(picture),
            "-i",
            str(AUDIO),
            "-map",
            "0:v",
            "-map",
            "1:a",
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
            "-metadata",
            "title=Hello World",
            "-metadata",
            "artist=Codex",
            "-movflags",
            "+faststart+write_colr",
            str(FILE),
        ],
        check=True,
    )
    print(FILE, FILE.stat().st_size)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--score", action="store_true")
    args = ap.parse_args()
    if args.score:
        score()
    else:
        build()
