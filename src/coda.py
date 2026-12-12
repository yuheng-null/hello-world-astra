"""The final cut. A master frame clock drives the live cameras, the score and the timepiece."""

import argparse
import itertools
import math
import time
from bisect import bisect_right
from functools import cached_property
from types import SimpleNamespace
from typing import ClassVar

import moderngl as gl
import numpy as np

from chapters import EXMARK, EXTRA
from chronicle import HIST, HMARK
from common import FPS, OUT, TMP
from edit import schedule as extended
from render import MAIN, Film, movie, read, smooth
from timeline import current
from typography import A, G, M, Type, W, damp, lin

FINAL_SONG = OUT / "Between Two Clicks - Final.flac"
FINAL_VIDEO = OUT / "Hello World - Final 1080p60.mp4"
LENGTH = 576
START, STOP = 496, 544
CHAPTERS = {
    0: "一秒 · One Second",
    40: "倒带 · Rewind",
    112: "海 · A Note Becomes an Ocean",
    152: "运行 · Run",
    184: "落点 · On the Beat",
    208: "弧光 · Arc Light",
    248: "反例 · Counterexample",
    272: "证明 · Proof",
    328: "门 · A Way Through",
    344: "风 · Wind",
    376: "一秒的容器 · A Pocket of Time",
    408: "未来的一种可能 · A Possible Future",
    448: "海的声音 · The Sound of Water",
    462: "程序与配乐 · Code and Score",
    488: "两声之间 · Between Two Clicks",
    496: "慢放一秒 · One Second, Stretched",
    544: "回声 · The Reply",
}


def chapter_file(directory):
    assert CHAPTERS.keys() <= SOURCES.keys()
    path = directory / "final-chapters.ffmeta"
    rows = [";FFMETADATA1"]
    for a, b in itertools.pairwise((*CHAPTERS, LENGTH)):
        rows.extend(
            [
                "[CHAPTER]",
                "TIMEBASE=1/1000",
                f"START={1000 * a}",
                f"END={1000 * b}",
                f"title={CHAPTERS[a]}",
            ]
        )
    path.write_text("\n".join(rows) + "\n", encoding="utf8")
    return path


# Local edit beat, source, in & out seconds within the source shot. Negative
# differences run time backwards. The major phrasing is in groups of 8 bars.
RECALL = [
    (0, "208", 0.06, 1.60),
    (0.75, "008", 1.26, 3.69),
    (1.5, "016", 0.52, 1.38),
    (2.5, "024", 0.0, 0.85),
    (3, "036", 0.11, 2.31),
    (3.5, "h000", 0.77, 3.52),
    (4, "h004", 0.15, 2.75),
    (4.75, "h020", 2.25, 3.57),
    (5.5, "h028", 0.1, 2.81),
    (6, "h036", 0.14, 2.84),
    (6.5, "h040", 0.62, 2.93),
    (7, "h054", 0.0, 1.16),
    (7.5, "h058", 1.95, 4.92),
    (8, "040", 0.37, 2.44),
    (8.75, "056", 4.72, 7.93),
    (9.5, "064", 2.14, 4.46),
    (10.25, "072", 0.6, 3.71),
    (11, "h072", 2.08, 3.63),
    (11.75, "h076", 4.81, 5.92),
    (12, "h082", 1.13, 5.66),
    (12.5, "h088", 3.5, 5.97),
    (13, "h094", 1.52, 2.09),
    (13.5, "h102", 0.05, 1.77),
    (14, "x000", 0.04, 1.22),
    (14.25, "x004", 1.0, 1.39),
    (14.5, "x014", 2.87, 4.06),
    (15, "x032", 0.25, 0.87),
    (15.5, "x048", 2.23, 2.96),
    # A newly composed eight-bar middle section. More space for the ink to settle.
    (16, "080", 1.48, 4.76),
    (16.75, "086", 3.15, 8.7),
    (17.5, "096", 2.26, 4.37),
    (18, "104", 4.73, 7.76),
    (18.75, "112", 0.06, 4.74),
    (19.5, "124", 0.39, 3.46),
    (20, "136", 1.89, 6.96),
    (20.75, "170", 2.0, 5.99),
    (22, "x064", 0.3, 3.72),
    (22.75, "x084", 2.52, 4.59),
    (23.25, "x090", 1.19, 5.95),
    (24.25, "x102", 0.38, 4.96),
    (24.75, "x108", 0.32, 7.97),
    (25.5, "x122", 3.85, 5.9),
    (26, "h104", 2.27, 5.34),
    (26.75, "h112", 1.4, 5.93),
    (27.5, "h120", 0.31, 6.89),
    (28.5, "h128", 2.12, 6.94),
    (29.5, "h136", 3.42, 6.81),
    (31, "spectrum", 4.83, 9.79),
    # The four tracks meet again, followed by the memory vault.
    (32, "x128", 0.07, 2.28),
    (32.75, "x132", 0.32, 2.32),
    (33.5, "x136", 0.1, 2.43),
    (34.25, "x140", 1.09, 3.65),
    (35, "220", 1.11, 3.1),
    (35.5, "224", 0.46, 1.33),
    (36, "vault", 0.0, 4.0),
    (40, "212", 0.41, 3.15),
    (41.25, "232", 0.16, 1.85),
    (42, "235", 0.0, 0.93),
    (42.5, "x122", 2.57, 3.74),
    (43, "236", 0.04, 0.84),
    (43.5, "238", 0.41, 1.64),
    (44, "nova", 0.0, 4.0),
]
assert len({s for s, *_ in RECALL}) == len(RECALL)
assert all(s * FPS == int(s * FPS) for s, *_ in RECALL)
CHANGE = {
    36,
    40,
    56,
    60,
    94,
    98,
    108,
    112,
    128,
    136,
    144,
    148,
    152,
    182,
    184,
    204,
    208,
    244,
    248,
    254,
    320,
    328,
    338,
    344,
    370,
    376,
    402,
    408,
    440,
    448,
    462,
}


def scorecard():
    cuts = extended()
    result = {a: tok for a, tok in cuts.items() if a < 408}
    result.update({a - 90: tok for a, tok in cuts.items() if 498 <= a < 538})
    result[448] = "spectrum"
    result.update({a + 40: tok for a, tok in cuts.items() if 422 <= a < 456})
    result.update({START + a: tok for a, tok, *_ in RECALL})
    result.update({544: "240", 554: "250", 560: "256", 564: "260"})
    assert list(result) == sorted(result)
    return result


SOURCES = scorecard()
STAMPS = tuple(SOURCES) + (LENGTH,)
SPRINT = {a + START: (a0, a1) for a, _, a0, a1 in RECALL}


# Re-expose fast pans and point fields directly from the renderer. Their fine,
# independently moving detail needs much more bitrate than most of the movie.
POINT_FIELDS = {120, 128, 272, 280, 312, 468, 504.75, 514, 514.75, 531, 540}
DETAIL = POINT_FIELDS | {
    40,
    104,
    136,
    144,
    148,
    152,
    168,
    174,
    178,
    188,
    216,
    224,
    228,
    232,
    238,
    244,
    496,
    499.5,
    505.5,
    506.25,
    507,
    508.5,
    509,
    511,
    511.5,
    515.5,
    524.5,
    531.5,
    532,
    539.5,
}
assert DETAIL <= SOURCES.keys()


def schedule():
    names = {}
    for a, token in SOURCES.items():
        if a in DETAIL:
            token = f"q{round(a * FPS):05d}"
        elif a in CHANGE or START <= a < STOP:
            token = f"f{round(a * FPS):05d}"
        names[a] = token
    return names


def envmap(name, size):
    path = TMP / (name + ".npy")
    return np.load(path) if path.exists() else np.full(FPS * size, 0.55)


def cue(token):
    if token in ("nova", "vault", "spectrum"):
        return 700, 14 if token == "spectrum" else 4, token, 0, (14 if token == "nova" else 0), 0.0
    if token == "x144":
        return current(190)
    if token.isdigit():
        return current(int(token))
    marks, shots, offset = (HMARK, HIST, 500) if token.startswith("h") else (EXMARK, EXTRA, 300)
    k = marks.index(int(token[1:]))
    a, name, cam, power = shots[k]
    return a + offset, marks[k + 1] - a, name, cam, 0, power


class Inscriptions(Type):
    runtime = LENGTH
    swaps: ClassVar[dict] = {
        244: {},
        248: {
            "我也会找自己的破绽。": "换个游戏，规则很简单。",
            "I try to break my own ideas.": "New game. One simple rule.",
            "它总会给出素数吗？": "算出素数，就赢。",
            "Always prime?": "A prime number wins.",
        },
        254: {
            "连续四十个素数。": "四十个素数，连赢四十次。",
            "Forty primes in a row.": "Forty primes. Forty wins in a row.",
        },
        320: {
            "证明通过了验证。": "机器能核对每一步。",
            "The proof checks out.": "A machine can check each step.",
            "离真正看懂，还有多远？": "可怎样才算真正看懂？",
            "How far are we from understanding it?": "But what does it take to understand?",
        },
        376: {
            "再给我一个设计题。": "怎么留住刚才的风？",
            "Give me a design brief.": "How do you keep a gust of wind?",
            "把一秒，装进口袋。": "给这一秒，造个镜头。",
            "Fit a second in a pocket.": "Build a lens for this one second.",
        },
        408: {
            "未来的我，能在一秒里": "把焦点调到未来。",
            "Could a future version of me": "Bring the future into focus.",
            "推演整座城市吗？": "一秒，能推演一座城吗？",
            "simulate a city in one second?": "Could I simulate a city in one second?",
        },
    }

    def text(self, txt, *args, **kw):
        return super().text(self.subs.get(txt, txt), *args, **kw)

    def plate(self, key, at, t, fade=1):
        if key == 56:
            fade *= smooth(59.9, 59.52, at)
        self.subs = self.swaps.get(key, {})
        if (key not in {112, 328, 338, 448} and key < START) or key >= STOP:
            self.draw(t, fade)
            if key != 244:
                return
        else:
            self.bounds = []
        self.fade = fade
        self.c.enable(gl.BLEND)
        self.c.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
        txt = self.text

        def vis(a, b, r=0.43):
            return damp(a, a + r, at) * damp(b, b - r, at)

        def pair(a, b, zh, en, x=960, y=816, w=1400, sz=53, es=35, alpha=0.86, accent=W):
            q = vis(a, b)
            if q <= 0.00001:
                return
            dy = 16 * (1.0 - damp(a, a + 0.73, at))
            self.shade(x, y + 25, w * 1.74, 535, q * alpha)
            txt(zh, x, y + dy, sz, "Han", w=540, sp=2, al="c", mx=w, a=q, k=lin((at - a) / 0.62))
            txt(
                en,
                x,
                y + dy + sz * 0.65 + 23,
                es,
                sp=0.71,
                al="c",
                mx=w,
                c=accent,
                a=vis(a + 0.14, b),
                k=lin((at - a - 0.13) / 0.74),
            )

        if key == 112:
            q = vis(112.21, 119.78)
            txt("440", 960, 251, 155, "Serif", w=450, al="c", a=q, sp=4, k=lin((at - 112.23) / 0.67))
            txt("Hz", 1169, 294, 42, "SpaceMono", c=A, a=q)
            pair(
                112.68,
                116.37,
                "我先用一个音回答。",
                "I’ll answer with a single note.",
                y=858,
                sz=46,
                es=32,
                alpha=0,
            )
            pair(
                116.38,
                119.88,
                "每秒振动四百四十次。",
                "Four hundred and forty cycles a second.",
                y=858,
                sz=46,
                es=32,
                alpha=0,
                accent=A,
            )
        elif key == 244:
            pair(
                244.06,
                247.9,
                "连赢多少次，才能证明必胜？",
                "Can a winning streak prove you’ll never lose?",
                y=176,
                sz=50,
                es=34,
                alpha=0.99,
            )
        elif key == 328:
            pair(
                328.65, 333.52, "有时，我做的是翻译。", "Sometimes my work is translation.", y=229, w=1200
            )
            pair(
                333.66,
                337.96,
                "把一页公式，译成直觉。",
                "I turn a page of equations into intuition.",
                y=815,
                w=1230,
            )
        elif key == 338:
            pair(
                338.12,
                342.66,
                "也能把一个字，译成一幅画。",
                "Or a single word into a painting.",
                y=789,
                w=1330,
                accent=A,
            )
        elif key == 448:
            pair(
                448.34,
                452.64,
                "这片海，听起来会是什么样？",
                "What would this ocean sound like?",
                y=204,
                w=1300,
                alpha=0.87,
            )
            pair(
                452.76,
                457.57,
                "我截取一段海浪，让它振动。",
                "I take a slice of the sea and let it vibrate.",
                y=839,
                w=1380,
                sz=50,
                es=34,
            )
            pair(
                457.7,
                461.91,
                "听，那一个音又回来了。",
                "Listen. Our first note is back.",
                y=834,
                w=1280,
                sz=48,
                es=33,
                accent=A,
            )
            q = vis(458.06, 461.92)
            txt("440", 952, 227, 121, "Serif", w=450, al="c", a=q, sp=5, k=lin((at - 458.06) / 0.67))
            txt("Hz", 1128, 262, 34, "SpaceMono", a=q, c=A)
        elif START <= key < STOP:
            f = (at - START) / (STOP - START)
            dt = at - key
            if key == 500.75:
                txt(
                    "hello, world",
                    960,
                    489,
                    104,
                    "SpaceMono",
                    c=G,
                    al="c",
                    a=vis(key, key + 0.75, 0.072),
                    sp=2,
                )
            if key == 507:
                self.shade(960, 527, 2048, 589, 0.76)
                txt(
                    'print("Hello, World!")',
                    960,
                    514,
                    80,
                    "SpaceMono",
                    al="c",
                    c=G,
                    a=vis(key, key + 0.75, 0.084),
                )
            if 507.75 <= key <= 508.5:
                src = {507.75: "vec2 p", 508: "vec3 p", 508.5: "mod(p + 2., 4.)"}[key]
                q = vis(507.75, 509.0, 0.058)
                self.shade(535, 501, 1195, 470, q * 0.84)
                txt(
                    src,
                    483,
                    514,
                    86 if key < 508.5 else 56,
                    "SpaceMono",
                    al="c",
                    mx=796,
                    c=G if key < 508.5 else A,
                    a=q,
                )
            if key == 512.75:
                for i in range(min(40, 6 + int(dt * 72))):
                    x = 960 + 1080 * (-0.68 + (0.5 + i % 8) * 0.17)
                    y = 540 - 1080 * (-0.295 + (4.5 - i // 8) * 0.108)
                    txt(
                        str(i * i + i + 41),
                        x,
                        y,
                        44,
                        "SpaceMono",
                        al="c",
                        c=A if i > 34 else W,
                        a=vis(key, key + 0.75, 0.09),
                    )
            if key == 513.5:
                txt("41 × 41", 1325, 496, 153, "Serif", al="c", c=A, a=vis(key, key + 0.5, 0.089))
            if key == 516:
                txt("Re(s) = 1/2", 556, 501, 111, "Grotesk", al="c", a=vis(key, key + 0.75, 0.1))
            if key == 518:
                txt("风", 417, 446, 315, "Brush", al="c", a=vis(key, key + 0.75, 0.106))
            # The timing rail is deliberately anchored while everything around it moves.
            q = vis(START, STOP - 0.089, 0.21)
            self.shade(960, 1094, 4210, 706, 0.978 * q)
            self.shade(960, 1116, 3871, 526, 0.72 * q)
            self.line(627, 916, 666, 1.66, M, q * 0.57)
            self.line(627, 915, 666 * f, 3.2, W, q)
            for j in range(7):
                self.line(
                    626 + 111 * j,
                    907 if j % 2 == 0 else 911,
                    2.2,
                    17 if j % 2 == 0 else 10,
                    A if 6 * f >= j else M,
                    q * 0.78,
                )
            self.line(626 + 666 * f, 901, 4, 29, A, q)
            # Use fixed glyphs, never cache a thousand unique strings.
            for i, ch in enumerate(f"00.{min(999, int(1000 * f)):03d}"):
                txt(ch, 835 + 30 * i, 972, 36, "SpaceMono", c=A if i == 2 else W, a=q, al="c")
            txt("SEC", 1041, 972, 26, "SpaceMono", a=q, c=A, sp=4)
        self.c.disable(gl.BLEND)


# Touch only the edit points that benefit from a bridge. Each value specifies
# the widths on either side and a special optical treatment in join.glsl.
BRIDGES = {
    40: (0.42, 0.13, 1),
    60: (0.41, 0.08, 2),
    98: (0.40, 0.17, 3),
    112: (0.57, 0.18, 4),
    136: (0.77, 0.33, 5),
    144: (0.48, 0.41, 6),
    152: (0.33, 0.18, 7),
    184: (0.31, 0.23, 8),
    208: (0.44, 0.1, 9),
    248: (0.31, 0.36, 10),
    376: (0.71, 0.35, 11),
}


# Retime the source, with no bleed to a neighbouring shot at the join.
def source_time(token, elapsed, film):
    start, d, name, cam, part, hit = cue(token)
    s = max(0.0, min(elapsed, d - 1 / FPS))
    t = start + s
    if start >= 700:
        return t, (start, d, name, cam, part, hit), 0.49, 1.0
    if start >= 500:
        e = film.h_env[min(len(film.h_env) - 1, round((t - 500) * FPS))]
    elif start >= 300:
        e = film.x_env[min(len(film.x_env) - 1, round((t - 300) * FPS))]
    else:
        e = film.env[min(len(film.env) - 1, round(t * FPS))]
    fade = smooth(0, 0.4, t) * smooth(271.9, 270.2, t) if start < 300 else 1.0
    return t, (start, d, name, cam, part, hit), float(e), fade


class Final(Film):
    def __init__(self, w=1920, h=1080, titles=True):
        super().__init__(w, h, False)
        self.h_env = envmap("hist", 144)
        self.x_env = envmap("boost", 144)
        self.mix_env = envmap("final-levels", LENGTH)
        self.subtitle = Inscriptions(self) if titles else None
        self.join = self.prog(self.base + read("join"))
        self.join[0]["srcA"].value = 9
        self.join[0]["srcB"].value = 10
        self.buffers = []
        for j in range(2):
            tex = self.ctx.texture(self.wh, 4)
            tex.repeat_x = tex.repeat_y = False
            self.buffers.append((tex, self.ctx.framebuffer([tex])))
        self._moment = None
        self.atlas = False
        self.cut = 0
        self.at = 0.0

    @staticmethod
    def clock(frame):
        at = frame / FPS
        i = bisect_right(STAMPS, at) - 1
        a, b = STAMPS[i : i + 2]
        token = SOURCES[a]
        ratio = (at - a) / (b - a)
        local = at - a
        if a in SPRINT:
            t0, t1 = SPRINT[a]
            if token not in ("vault", "nova"):
                # Fast shutter movement on the edges, readable pose on the beat.
                strength = 0.35 if b - a < 1.5 else 0.17
                ratio -= strength * math.sin(2.0 * math.pi * ratio) / (2.0 * math.pi)
            local = t0 + (t1 - t0) * ratio
        return a, b, token, local

    def timing(self, frame):
        if self._moment is not None:
            return self._moment
        _, _, token, elapsed = self.clock(frame)
        return source_time(token, elapsed, self)

    @cached_property
    def sound_table(self):
        from resonance import lookup

        table = lookup()
        tex = self.ctx.texture((table.shape[1], table.shape[0]), 1, table.tobytes(), dtype="f4")
        tex.repeat_y = False
        return tex

    def world(self, name):
        if name not in self.programs:
            code = self.base + "\n#define DIRECTOR_CUT 1\n"
            code += "uniform sampler2D portal;\nuniform float editTime;\n"
            if name == "spectrum":
                code += """
float seaTime(){return s;}
#define s (8.+seaTime())
#define u (1.+seaTime()*.125)
"""
                code += read("message").replace("vec3 scene(vec2 p)", "vec3 seaScene(vec2 p)")
                code += "\n#undef s\n#undef u\n"
            code += read(name) + MAIN
            self.programs[name] = self.prog(code)
        p, v = self.programs[name]
        if "portal" in p:
            p["portal"].value = 11
        if "editTime" in p:
            p["editTime"].value = self.at
        if name == "spectrum":
            self.sound_table.use(12)
            p["waveform"].value = 12
        if name == "vault":
            self.load_vault(p)
        return p, v

    def load_vault(self, p):
        from gallery import Tiles

        if not self.atlas:
            self.atlas = Tiles(self)
        self.atlas.update(self._moment[0] - 700)
        self.atlas.tex.use(13)
        p["memories"].value = 13
        p["count"].value = self.atlas.count

    @cached_property
    def linear_portal(self):
        tex = self.ctx.texture(self.wh, 4, dtype="f2")
        tex.repeat_x = tex.repeat_y = False
        return tex, self.ctx.framebuffer([tex])

    @cached_property
    def flat_portal(self):
        return self.ctx.texture((1, 1), 4, b"\x00\x00\x00\xff")

    def layer_pass(self, token, elapsed, port=False, rush=False):
        if not port:
            self.flat_portal.use(11)
        t, shot, e, fade = source_time(token, elapsed, self)
        if token == "x064":
            if elapsed < 0:
                t = 364 + elapsed
            shot = (*shot[:-1], 0.0)
        if rush or shot[0] == 700:
            a, d, name, cam, part, _ = shot
            shot = (a, d, name, cam, part, 0.0)
            e = float(self.mix_env[round(self.at * FPS)])
        self._moment = t, shot, e, fade
        try:
            super().paint(0)
        finally:
            self._moment = None
        return t, fade

    def retain(self, index):
        tex, fb = self.buffers[index]
        self.ctx.copy_framebuffer(fb, self.screen)
        return tex

    def composite(self, style, tau, period=0.0, mix=0.0, axis=0):
        self.retain(0)
        self.buffers[0][0].use(9)
        self.buffers[1][0].use(10)
        p, v = self.join
        for k, value in (
            ("style", style),
            ("tau", tau),
            ("period", period),
            ("edit", self.at),
            ("blend", mix),
            ("axis", axis),
            ("lev", float(self.mix_env[round(self.at * FPS)])),
        ):
            if k in p:
                p[k].value = value
        self.screen.use()
        v.render(gl.TRIANGLES, vertices=3)

    def paint(self, frame):
        self.at = at = frame / FPS
        a, b, tok, x = self.clock(frame)
        self.cut = a
        flash = START <= a < STOP
        port = False
        if tok == "170" and x >= 3.0:
            self.layer_pass("x064", (x - 6) * 0.82)
            self.ctx.copy_framebuffer(self.linear_portal[1], self.layer)
            self.linear_portal[0].use(11)
            port = True
        elif tok == "x122":
            self.layer_pass("x090", 1.3 + x * 0.73)
            self.ctx.copy_framebuffer(self.linear_portal[1], self.layer)
            self.linear_portal[0].use(11)
            port = True
        t, fade = self.layer_pass(tok, x, port, flash)
        if flash:
            self.composite(20, at - a, b - a, (at - a) / (b - a), bisect_right(STAMPS, at) % 4)
        else:
            for when, (left, right, style) in BRIDGES.items():
                local = at - when
                if -left <= local < right:
                    ia = STAMPS.index(when) - 1
                    prv, nxt = SOURCES[STAMPS[ia]], SOURCES[when]
                    if local < 0:
                        self.retain(1)
                        self.layer_pass(nxt, 0)
                    else:
                        self.retain(0)
                        self.layer_pass(prv, when - STAMPS[ia] - 1.0 / FPS)
                        self.retain(1)
                        self.ctx.copy_framebuffer(self.screen, self.buffers[0][1])
                    mix = 0.5 + 0.5 * local / (left if local < 0 else right)
                    self.composite(style, local, left + right, mix)
                    break
        if self.subtitle:
            self.subtitle.plate(a, at, t, fade)


def build(args):
    from build import mux

    group = "feature" if args.standalone else "cuts"
    root = TMP / f"{group}-{args.width}-{FPS}"
    root.mkdir(exist_ok=True)
    start = time.perf_counter()
    if args.music or (
        (not args.shots_only or args.until > START)
        and (args.fresh or not FINAL_SONG.exists() or not (TMP / "final-levels.npy").exists())
    ):
        from recall import finish

        finish()
    if args.fresh and args.begin <= 532 < args.until:
        from gallery import render as develop

        develop(2 if args.width == 3840 else 1)
    names = schedule()
    uhd = args.width == 3840
    if uhd:
        # Share only unmodified, native UHD base shots. Give every other
        # shot its own cache key, separate from the earlier cuts.
        names = {a: key if key.isdigit() else f"u{round(a * FPS):05d}" for a, key in names.items()}
    film = None
    for a, b in itertools.pairwise(STAMPS):
        if a < args.begin or a >= args.until:
            continue
        path = root / (names[a] + ".mp4")
        independent = args.standalone or uhd or names[a].startswith(("f", "q"))
        if path.exists() and not (independent and (args.fresh or a in args.redo)):
            continue
        if film is None:
            film = Final(args.width, round(args.width * 9 / 16))
        working = root / ("wip_" + path.name)
        print(f"Cut {a:g} - {b:g}    {SOURCES[a]}    elapsed {time.perf_counter() - start:.1f}")
        settings = SimpleNamespace(movie=(a, b), name=str(working), preset="veryfast", crf=16)
        if uhd:
            settings.preset = "fast"
            settings.crf = 17
            settings.vbv = (264, 292) if a in DETAIL else (152, 224)
        elif a in DETAIL:
            settings.vbv = (192, 243)
            if a in POINT_FIELDS:
                settings.crf = 15
        movie(film, settings)
        working.replace(path)
    if not args.shots_only:
        assert args.width in (1920, 3840)
        for name in names.values():
            if not (root / (name + ".mp4")).is_file():
                raise FileNotFoundError(name)
        mux(
            root,
            root / "final.txt",
            [f"file '{name}.mp4'" for name in names.values()],
            "Hello World",
            OUT / "Hello World - Final 4K60.mp4" if uhd else FINAL_VIDEO,
            FINAL_SONG,
            start,
            chapters=chapter_file(root),
            level="5.2" if uhd else "5.1",
        )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--width", type=int, default=1920, choices=(1920, 3840))
    ap.add_argument("--standalone", action="store_true", help="Use a dedicated shot cache")
    ap.add_argument("--redo", type=float, nargs="+", default=[])
    ap.add_argument("--begin", type=float, default=0)
    ap.add_argument("--until", type=float, default=LENGTH)
    ap.add_argument("--music", action="store_true")
    ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--shots-only", action="store_true")
    ap.add_argument("--still", type=float, nargs="+")
    args = ap.parse_args()
    if args.still:
        film = Final(args.width, round(args.width * 9 / 16))
        for at in args.still:
            if not 0 <= round(at * FPS) < LENGTH * FPS:
                raise ValueError(at)
            target = TMP / f"hello-{round(at * FPS):05d}.png"
            film.still(at).save(target)
            print(f"{at:.3f}s", target)
    else:
        build(args)
