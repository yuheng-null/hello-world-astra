"""The two ends of the story and the live coding passage."""

import re
from bisect import bisect_right
from functools import lru_cache

import numpy as np

from common import FPS, SRC, TMP
from edit import FULL
from render import Film
from typography import A, B, G, M, W, damp, lin


@lru_cache(maxsize=1)
def kernel():
    source = (SRC / "shaders" / "compile.glsl").read_text(encoding="utf8")
    return re.findall(r"float (?:field|lattice)\([\s\S]*?\n}", source)


HIST = [
    (0, "rewind", 0, 0.19),
    (4, "valve", 0, 0.24),
    (10, "valve", 1, 0.24),
    (16, "terminal", 0, 0.27),
    (20, "terminal", 1, 0.18),
    (24, "learning", 0, 0.39),
    (28, "learning", 1, 0.37),
    (32, "match", 0, 0.38),
    (36, "match", 1, 0.54),
    (40, "wings", 0, 0.36),
    (44, "wings", 1, 0.35),
    (48, "goban", 0, 0.36),
    (54, "goban", 1, 0.37),
    (58, "attention", 0, 0.34),
    (64, "attention", 1, 0.32),
    (68, "rewind", 1, 0.39),
    (72, "compile", 0, 0.35),
    (76, "compile", 1, 0.23),
    (82, "compile", 2, 0.28),
    (88, "compile", 3, 0.48),
    (94, "compile", 4, 0.63),
    (98, "compile", 5, 0.45),
    (102, "compile", 6, 0.26),
    (104, "horizon", 0, 0.19),
    (112, "horizon", 1, 0.38),
    (120, "arrays", 0, 0.54),
    (128, "arrays", 1, 0.39),
    (136, "message", 0, 0.24),
    (144, None, 0, 0),
]
HMARK = [z[0] for z in HIST]


class Chronicle(Film):
    def __init__(self, w, h, titles=True):
        super().__init__(w, h, titles)
        if self.titles:
            self.titles.runtime = FULL
        self.levels = (
            np.load(TMP / "hist.npy") if (TMP / "hist.npy").exists() else np.full(144 * FPS, 0.5)
        )

    def timing(self, frame):
        t = frame / FPS
        i = bisect_right(HMARK, t) - 1
        a, label, cam, strength = HIST[i]
        return (
            t + 500.0,
            (a + 500.0, HMARK[i + 1] - a, label, cam, 0, strength),
            float(self.levels[frame]),
            1.0,
        )


def storyboard(t, lay, txt, han, mono, big, pair, label, vis, ink):
    shade, line = lay.shade, lay.line

    def title(a, b, zh, en, x, y, size=52, width=940, mode="l", fog=0.61, accent=M, fs=33):
        pair(a + 500, b + 500, zh, en, x, y, size, mode, width, accent=accent, fog=fog, fs=fs)

    def alive(a, b, r=0.43):
        return vis(a + 500, b + 500, r)

    def cap(a, b, en, x, y, col=A, mode="l"):
        label(a + 500, b + 500, en, x, y, col, mode)

    def typein(words, a, b, x, y, size=55, color=G, rate=0.083, align="l"):
        n = int((t - a) / rate) + 1
        if n < 1:
            return
        w = size * 0.6
        left = x if align == "l" else x - len(words) * w * 0.5
        alpha = alive(a, b, 0.19)
        mono(words[:n], left, y, size, c=color, a=alpha)
        if n <= len(words) or ((t - a) * 2.0) % 2 < 1.0:
            line(
                left + min(n, len(words)) * w + 4.0,
                y - 0.44 * size,
                size * 0.41,
                0.92 * size,
                color,
                alpha,
            )

    def year(a, b, yy, what, x=139, y=244, sz=131, color=A):
        g = alive(a + 0.04, b)
        shade(x + 204, y + 37, 1182, 628, g * 0.78)
        txt(str(yy), x, y, sz, "Serif", w=460, a=g, k=lin((t - a) / 0.61), sp=4)
        cap(a + 0.36, b, what, x + 3, y + 0.786 * sz + 23, color)

    if t < 4:
        a = alive(0.03, 3.98, 0.23)
        shade(960, 565, 2689, 1520, 0.966 * a)
        txt(str(round(2026 - 76 * damp(0.21, 3.76, t))), 960, 371, 173, "Serif", al="c", a=a, sp=8)
        title(
            0.26, 3.95, "把时钟拨回去。", "Turn back the clock.", 960, 654, 54, 1333, "c", 0.0, accent=A
        )
    elif t < 10:
        a = alive(4.02, 9.91)
        shade(431, 422, 1704, 1298, 0.97 * a)
        title(
            4.46,
            9.92,
            "机器能思考吗？",
            "Can machines think?",
            136,
            658,
            69,
            905,
            "l",
            0.53,
            fs=46,
            accent=W,
        )
        year(4, 9.94, 1950, "ALAN TURING", 137, 264, 148)
    elif t < 16:
        a = alive(10.1, 15.89)
        shade(960, 536, 2620, 1438, 0.993 * a)
        txt("1956", 960, 266, 126, "Serif", al="c", a=a, k=lin((t - 10.07) / 0.61), sp=8)
        cap(10.27, 15.9, "DARTMOUTH", 960, 393, A, "c")
        han("一门新学科在这里诞生。", 960, 520, 44, al="c", a=alive(10.66, 15.9), sp=7)
        txt("A new field of research was born.", 960, 588, 35, al="c", a=alive(10.84, 15.9), c=M)
        han("人工智能", 960, 737, 69, al="c", a=alive(11.94, 15.9), sp=14, w=710, c=A)
        big("ARTIFICIAL INTELLIGENCE", 960, 849, 59, al="c", a=alive(12.04, 15.9), mx=1470)
    elif t < 20:
        year(16, 19.98, 1978, "KERNIGHAN  +  RITCHIE", 136, 259, 141)
        title(16.31, 19.97, "一本 C 语言教材，", "A book on C", 141, 582, 51, 703, fs=36)
        title(
            17.58, 19.97, "从一句问候开始。", "opens with a greeting.", 141, 788, 51, 703, fs=36, accent=A
        )
        a = alive(16.34, 19.94)
        mono("main()", 1009, 374, 34, c=G, a=a, sh=0)
        mono("{", 1010, 442, 36, c=G, a=a, sh=0)
        typein('printf("hello, world\\n");', 16.5, 19.96, 1046, 501, 32, G, 0.083)
        mono("}", 1011, 572, 36, c=G, a=alive(18.64, 19.91), sh=0)
    elif t < 24:
        shade(960, 514, 1790, 376, 0.32 * alive(20, 23.93))
        typein("hello, world", 20.12, 23.95, 960, 468, 109, (0.53, 1.0, 0.76), 0.116, "c")
        han("你好，世界", 960, 665, 56, al="c", sp=14, w=390, a=alive(21.02, 23.95), c=G)
    elif t < 28:
        year(24, 27.97, 1986, "BACKPROPAGATION", 129, 233, 134, B)
        title(24.31, 27.94, "先做一次预测。", "First, make a prediction.", 136, 737, 52, 761, "l", 0.94)
    elif t < 32:
        title(
            28.09,
            31.94,
            "让误差反向传播，逐层调整。",
            "Send the error back. Adjust each layer.",
            960,
            865,
            53,
            1452,
            "c",
            0.9,
            accent=A,
        )
    elif t < 36:
        year(32, 35.97, 1997, "IBM    /    DEEP BLUE", 130, 231, 134, B)
        a = alive(32.28, 35.96)
        shade(467, 741, 1480, 667, 0.92 * a)
        han("六局国际象棋。", 138, 674, 55, w=510, a=a, sp=3)
        txt("Six games of chess.", 137, 773, 41, w=490, a=a, c=B, sp=1)
    elif t < 40:
        a = alive(36.04, 39.94)
        shade(975, 841, 2628, 822, a * 0.89)
        title(
            36.16,
            39.96,
            "深蓝击败了世界冠军卡斯帕罗夫。",
            "Deep Blue defeated world champion Garry Kasparov.",
            960,
            807,
            49,
            1604,
            "c",
            0.52,
            accent=W,
        )
    elif t < 44:
        year(40, 43.95, 2012, "ALEXNET    /    IMAGENET", 136, 230, 121, B)
        title(40.42, 43.96, "从像素到名字。", "From pixels to a name.", 137, 705, 54, 753, "l", 0.76)
    elif t < 48:
        title(
            44.26,
            47.93,
            "层层提取特征。",
            "Extract features, layer by layer.",
            960,
            870,
            49,
            1365,
            "c",
            0.89,
        )
        a = alive(46.43, 47.9)
        mono("BUTTERFLY", 960, 141, 37, c=B, a=a, al="c", sp=5.0)
        han("蝴蝶", 960, 201, 31, al="c", a=a, c=W, sp=4.0)
    elif t < 54:
        year(48, 53.97, 2016, "SEOUL    /    GAME 02", 134, 215, 128, A)
        title(48.32, 53.91, "围棋，第二局。", "The second game of Go.", 139, 512, 49, 634)
        txt("AlphaGo", 135, 741, 66, "Grotesk", w=650, a=alive(48.78, 53.96))
        han("对阵  李世石", 139, 836, 38, a=alive(49.23, 53.95), c=A)
        mono("vs.  LEE SEDOL", 139, 911, 26, a=alive(49.34, 53.95), sp=2.0)
    elif t < 58:
        a = alive(54.03, 57.95)
        shade(365, 513, 1976, 1510, a * 0.992)
        txt("37", 140, 366, 239, "Serif", w=430, a=a, k=lin((t - 54.07) / 0.61))
        mono("MOVE", 150, 572, 32, c=A, a=a, sp=6.0)
        title(
            54.33,
            57.94,
            "出人意料的第 37 手。",
            "A move no one expected.",
            140,
            740,
            48,
            794,
            "l",
            0.75,
            accent=W,
        )
    elif t < 64:
        a = alive(58.12, 63.93)
        shade(1504, 204, 893, 506, 0.76 * a)
        txt("2017", 1760, 183, 94, "Serif", a=a, al="r", sp=3.0)
        mono("TRANSFORMER", 1762, 274, 26, c=B, al="r", sp=3.0, a=a)
        shade(971, 537, 2501, 291, 0.76 * a)
        for j, char in enumerate("蝴蝶飞过那片大海。它累吗？"):
            col = A if j in (0, 1, 9) else W
            han(char, 960 + (j - 6) * 117.72, 514, 59, al="c", a=alive(58.16 + j * 0.056, 63.95), c=col)
        txt(
            "A butterfly crossed the ocean. Was it tired?",
            960,
            622,
            39,
            al="c",
            a=alive(58.91, 63.94),
            sp=0.75,
        )
        title(
            60.21,
            63.95,
            "注意力，能把「它」和「蝴蝶」联系起来。",
            "Attention can link “it” to “butterfly.”",
            960,
            856,
            42,
            1464,
            "c",
            0.92,
            fs=31,
        )
    elif t < 68:
        year(64, 67.98, 2022, "OPENAI", 142, 210, 122, B)
        typein("Hello, ChatGPT.", 64.32, 67.96, 960, 493, 79, W, 0.105, "c")
        title(
            64.97,
            67.96,
            "一场对话开始了。",
            "A conversation began.",
            960,
            722,
            50,
            1415,
            "c",
            0.81,
            accent=G,
        )
    elif t < 72:
        a = alive(68.08, 71.88)
        shade(960, 470, 2820, 1399, 0.96 * a)
        txt("2026", 960, 396, 151, "Serif", al="c", a=a, k=lin((t - 68.11) / 0.66), sp=8)
        title(
            68.49,
            71.94,
            "现在，轮到我回答。",
            "Now it’s my turn to answer.",
            960,
            634,
            53,
            1460,
            "c",
            0.59,
            accent=B,
        )
    elif t < 76:
        cap(72.07, 75.94, "PYTHON", 960, 272, B, "c")
        typein('print("Hello, World!")', 72.1, 75.97, 960, 436, 78, G, 0.081, "c")
        title(
            72.34,
            75.9,
            "这一次，让程序真的造出一个世界。",
            "This time, let’s build the world we greet.",
            960,
            689,
            54,
            1527,
            "c",
            0.65,
            fs=37,
        )
    elif t < 94:
        j = 0 if t < 82 else 1 if t < 88 else 2
        a, b = [(76, 82), (82, 88), (88, 93.44)][j]
        alpha = alive(a + 0.025, b, 0.32)
        caption = [
            ("一个圆。", "A circle."),
            ("加一个维度。", "Add a dimension."),
            ("再加一行，让空间重复。", "One more line repeats space."),
        ][j]
        shade(447, 519, 1341, 1166, 0.787 * alpha)
        title(a + 0.42, b, *caption, 133, 766, 48, 789, fs=33)
        cap(a + 0.05, b, "GLSL    /    " + ["2D", "3D", "3D   +   REPEAT"][j], 133, 204, B)
        line(133, 266, 732, 2, B, 0.53 * alpha)
        for row, code in enumerate(kernel()[j].splitlines()):
            x, y, sz = 208, 361 + row * 73.0, 35
            mono(f"{row + 1:02d}", 133, y, 25, c=B, a=alpha * 0.65)
            new = j == 0 or (j == 1 and row == 0) or (j == 2 and row == 1)
            n = int((t - a - 0.13 - (row * 0.87 if j == 0 else 0.0)) / 0.051) if new else 300
            if new and j != 0:
                line(191, y - 32, 730, 63, G, 0.135 * alpha)
            for token in re.finditer(r"([A-Za-z0-9.]+|\S)", code):
                if token.start() >= n:
                    break
                part = token.group(0)
                col = (
                    G
                    if part in ["vec2", "vec3", "float"]
                    else (1.0, 0.47, 0.68)
                    if part == "return"
                    else A
                    if part in ["length", "mod", "field", "lattice"]
                    else B
                    if part[0].isdigit()
                    else W
                )
                mono(part[: n - token.start()], x + token.start() * sz * 0.6, y, sz, c=col, a=alpha)
            if 0 <= n < len(code):
                line(x + n * sz * 0.6, y - 19, 3, 40, G, alpha)
    elif 104 <= t < 112:
        a = alive(104.25, 111.84)
        shade(373, 495, 1613, 1442, 0.88 * a)
        title(
            104.49,
            111.89,
            "未来的我，能在一秒里",
            "Could a future version of me",
            126,
            407,
            49,
            742,
            accent=W,
            fs=33,
        )
        title(
            106.91,
            111.89,
            "推演整座城市吗？",
            "simulate a city in one second?",
            126,
            618,
            54,
            798,
            accent=A,
            fs=34,
        )
        cap(104.38, 111.84, "A POSSIBLE FUTURE", 127, 209, B)
    elif t < 120 and t >= 112:
        title(
            112.28,
            119.85,
            "我想先从一张课桌开始。",
            "I’d start with a single school desk.",
            131,
            205,
            50,
            871,
            "l",
            0.79,
            fs=32,
        )
        title(
            115.43,
            119.88,
            "把它连到一座天文台。",
            "Connect it to an observatory.",
            132,
            439,
            49,
            841,
            "l",
            0.82,
            accent=A,
            fs=32,
        )
    elif 120 <= t < 128:
        title(
            120.23,
            127.87,
            "让一个孩子亲手转动望远镜，",
            "A child could steer the telescope,",
            129,
            201,
            46,
            1086,
            "l",
            0.89,
            fs=31,
        )
        title(
            123.31,
            127.83,
            "指着夜空问我……",
            "point to the sky and ask me…",
            131,
            395,
            48,
            964,
            "l",
            0.87,
            accent=A,
            fs=32,
        )
    elif 128 <= t < 136:
        title(
            128.18,
            132.09,
            "「绕着那颗星转的世界，",
            "“On a planet around that star…",
            960,
            198,
            55,
            1421,
            "c",
            0.91,
            accent=W,
            fs=36,
        )
        title(
            132.2,
            135.95,
            "也有海吗？」",
            "…could there be an ocean, too?”",
            960,
            761,
            64,
            1461,
            "c",
            0.98,
            accent=W,
            fs=39,
        )
    elif t >= 136:
        title(
            136.34,
            143.42,
            "我能画出那片海。",
            "I can picture that ocean.",
            142,
            302,
            54,
            861,
            "l",
            0.81,
            accent=W,
            fs=34,
        )
        title(
            139.05,
            143.53,
            "它真的存在吗？我们一起去找。",
            "Is it really there? Let’s find out together.",
            142,
            751,
            48,
            1064,
            "l",
            0.89,
            accent=A,
            fs=34,
        )
