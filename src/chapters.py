"""Three movements added in the extended edit. Time within this reel is 0..144."""

from bisect import bisect_right
from math import exp

import numpy as np

from common import FPS, TMP
from edit import FULL
from render import Film
from timeline import current
from typography import INK, A, B, G, M, W, damp, lin

EXTRA = [
    (0, "court", 0, 0.4),
    (4, "court", 1, 0.27),
    (8, "court", 2, 0.36),
    (14, "court", 3, 0.25),
    (20, "court", 4, 0.4),
    (24, "arc", 0, 0.44),
    (28, "arc", 1, 0.31),
    (32, "arc", 2, 0.89),
    (40, "arc", 3, 0.45),
    (44, "arc", 4, 0.42),
    (48, "arc", 5, 0.86),
    (54, "arc", 6, 0.5),
    (60, "arc", 7, 0.49),
    (64, "silk", 0, 0.18),
    (70, "silk", 1, 0.24),
    (76, "breeze", 0, 0.25),
    (84, "breeze", 1, 0.14),
    (90, "breeze", 2, 0.09),
    (96, "optic", 0, 0.27),
    (102, "optic", 1, 0.38),
    (108, "optic", 2, 0.61),
    (116, "optic", 3, 0.51),
    (122, "optic", 4, 0.75),
    (128, "orchestra", 0, 0.15),
    (132, "orchestra", 1, 0.25),
    (136, "orchestra", 2, 0.3),
    (140, "orchestra", 3, 0.6),
    (144, "library", 2, 0.22),
    (150, None, 0, 0),
]
EXMARK = [k[0] for k in EXTRA]


class Extension(Film):
    def __init__(self, w, h, titles=True):
        super().__init__(w, h, titles)
        if self.titles:
            self.titles.runtime = FULL
        self.levels = (
            np.load(TMP / "boost.npy") if (TMP / "boost.npy").exists() else np.full(144 * FPS, 0.55)
        )

    def timing(self, frame):
        clock = frame / FPS
        if clock >= 144:
            t = 190.0 + clock - 144.0
            return t, current(t), float(self.env[round(t * FPS)]), 1.0
        i = bisect_right(EXMARK, clock) - 1
        a, name, camera, strength = EXTRA[i]
        return (
            clock + 300.0,
            (a + 300.0, EXMARK[i + 1] - a, name, camera, 0, strength),
            float(self.levels[frame]),
            1.0,
        )


def lettering(t, lay, txt, han, mono, big, pair, label, vis, ink):
    shade, line = lay.shade, lay.line

    # The base title compositor runs on its own clock.
    def title(a, b, zh, en, x, y, size=54, width=980, mode="l", fog=0.53, accent=M, fs=33):
        pair(a + 300, b + 300, zh, en, x, y, size, mode, width, accent=accent, fog=fog, fs=fs)

    def alive(a, b):
        return vis(a + 300, b + 300)

    def cap(a, b, en, x, y, col=A):
        label(a + 300, b + 300, en, x, y, col)

    if t < 4:
        cap(0.12, 3.95, "MOTION   /   SOUND", 129, 298, B)
        title(0.38, 3.97, "先听，再看。", "Listen first. Then look.", 130, 491, 68, 724)
    elif t < 8:
        title(
            4.12,
            7.92,
            "听，球落在哪一拍？",
            "Which beat does the ball land on?",
            960,
            165,
            51,
            1250,
            "c",
            0.72,
        )
    elif t < 14:
        title(
            8.15,
            13.87,
            "我能把声音和动作对齐。",
            "I can match a sound to a movement.",
            137,
            184,
            50,
            1000,
        )
    elif t < 20:
        title(
            14.17,
            19.91,
            "让一次弹跳，留下完整的弧线。",
            "Reconstruct the arc of a bounce.",
            960,
            152,
            48,
            1340,
            "c",
            0.61,
        )
    elif t < 24:
        title(
            20.08,
            23.96,
            "现在，把弧线交给玩家。",
            "Now put a player on that curve.",
            960,
            771,
            56,
            1210,
            "c",
            0.83,
        )

    elif t < 28:
        title(
            24.13,
            27.97,
            "我把它写成了一个游戏。",
            "I turned it into a game.",
            960,
            823,
            55,
            1200,
            "c",
            0.91,
        )
    elif t < 32:
        a = alive(28.05, 31.93)
        shade(961, 272, 1820, 700, a * 0.87)
        big("ARC LIGHT", 960, 235, 124, al="c", mx=1260, a=a, k=lin((t - 28.03) / 0.6))
        han("弧 光", 960, 385, 48, c=A, al="c", a=a)
        if t > 29.96:
            j = int((t - 30.0) * 2.0)
            mono(["03", "02", "01", "GO"][j], 960, 533, 68, c=B if j < 3 else A, al="c", a=a)
    elif t < 64:
        if t < 40:
            title(
                32.47,
                37.36,
                "每道光环，都踩在重拍上。",
                "Every gate lands on a downbeat.",
                137,
                178,
                43,
                851,
                "l",
                0.86,
                fs=28,
            )
        if t >= 48 and t < 54:
            title(
                48.26,
                53.54,
                "代码写好了。方向，交给你。",
                "I wrote the code. You take the controls.",
                960,
                201,
                52,
                1240,
                "c",
                0.89,
                fs=34,
            )
        if 32 < t < 62:
            a = alive(32, 62)
            shade(289, 913, 807, 306, 0.85 * a)
            mono("ARC LIGHT", 133, 880, 28, c=W, sp=3.0, a=a)
            mono(f"GATE  {int(t - 32):02d}   /   32", 133, 943, 26, c=G, a=a)
            shade(1607, 918, 792, 310, 0.83 * a)
            mono("129.6 KM/H", 1768, 883, 30, c=W, al="r", a=a)
            line(1470, 943, 298, 3, M, a * 0.42)
            line(1470, 942, 298 * (t - 32) / 32.0, 6, A, a)

    elif t < 70:
        a = alive(64.1, 69.9)
        shade(420, 500, 1420, 1360, 0.9 * a)
        txt("风", 373, 346, 316, "Brush", al="c", a=a, k=lin((t - 64.18) / 0.96), sh=0.5)
        languages = ["WIND", "VENT", "VIENTO", "VENTO", "VIND", "RÜZGÂR", "WIND"]
        f = max(0.0, (t - 65.16) / 0.696)
        j = min(len(languages) - 1, int(f))
        txt(
            languages[j],
            370,
            610,
            56,
            "Serif",
            c=A,
            al="c",
            sp=6.0,
            a=alive(65.0, 69.83),
            sc=1 + 0.074 * exp(-6 * (f - j)),
            mx=540,
        )
        title(
            64.48,
            69.72,
            "我能把「风」译成许多种语言。",
            "I can say “wind” in many languages.",
            145,
            823,
            49,
            1145,
            "l",
            0.82,
        )
    elif t < 76:
        a = alive(70.22, 75.8)
        txt(
            "可怎么译给一座山听？",
            957,
            351,
            90,
            "Brush",
            c=INK,
            al="c",
            a=a,
            sp=6,
            k=lin((t - 70.22) / 1.3),
            sh=0,
        )
        txt(
            "But how do I say it to a mountain?",
            960,
            487,
            47,
            "Serif",
            c=INK,
            al="c",
            a=alive(70.57, 75.8),
            sh=0,
            sp=1.15,
        )
        line(931, 593, 58, 4, (0.75, 0.135, 0.08), a)
    elif t < 84:
        for j, ch in enumerate("山不语"):
            a = alive(77.51 + 0.415 * j, 83.82)
            txt(
                ch,
                262,
                202 + j * 107,
                95,
                "Brush",
                c=INK,
                al="c",
                a=a,
                k=lin((t - 77.49 - 0.415 * j) / 0.57),
                sh=0,
            )
        a = alive(78.89, 83.86)
        txt("The mountain says nothing.", 177, 546, 41, "Serif", c=INK, a=a, sh=0, mx=504)
        line(363, 384, 45, 50, (0.76, 0.162, 0.071), a)
        txt("山", 385, 409, 32, "Brush", al="c", a=a, sh=0)
    elif t < 90:
        a = alive(84.26, 89.81)
        shade(910, 849, 1830, 653, 0.83 * a)
        txt("万松俯首", 960, 776, 97, "Brush", al="c", a=a, k=lin((t - 84.27) / 1.04), sp=15)
        txt("Ten thousand pines bow.", 960, 888, 45, "Serif", al="c", a=alive(84.88, 89.82), sp=2)
    elif t < 96:
        a = alive(90.55, 95.82)
        txt(
            "风在水面，写了回信。",
            181,
            204,
            70,
            "Brush",
            c=INK,
            a=a,
            k=lin((t - 90.55) / 1.66),
            sh=0,
            sp=3,
        )
        txt(
            "On the water, the wind writes back.",
            184,
            306,
            40,
            "Serif",
            c=INK,
            a=alive(91.0, 95.71),
            sh=0,
        )
        a = alive(92.05, 95.74)
        line(906, 171, 53, 57, (0.76, 0.14, 0.053), a)
        txt("风", 932, 200, 39, "Brush", al="c", a=a, sh=0)
    elif t < 102:
        title(96.32, 101.92, "再给我一个设计题。", "Give me a design brief.", 141, 405, 53, 748)
        title(
            98.25, 101.92, "把一秒，装进口袋。", "Fit a second in a pocket.", 141, 651, 59, 757, accent=A
        )
        cap(96.18, 101.92, "OPTICS    /    DESIGN BRIEF", 140, 216, B)
    elif t < 108:
        title(
            102.22,
            107.85,
            "我能把一张草图，拆成零件。",
            "I can break a sketch down into parts.",
            960,
            865,
            51,
            1120,
            "c",
            0.71,
        )
    elif t < 116:
        a = alive(108.05, 111.79)
        shade(421, 154, 890, 320, 0.64 * a)
        mono("VIRTUAL ASSEMBLY", 137, 111, 23, sp=3.0, a=a, c=B)
        han("模拟装配", 137, 183, 38, c=W, a=a, sp=7)
        a = alive(108.05, 115.95)
        for i in range(5):
            k = damp(108 + i * 1.95, 108.17 + i * 1.95, t)
            line(1289 + i * 99, 921, 83, 5, M, a * 0.4)
            line(1289 + i * 99, 919, 83 * k, 9, A, a)
    elif t < 122:
        title(116.18, 121.92, "按下快门，", "Press the shutter.", 143, 413, 56, 798)
        title(
            118.36,
            121.92,
            "这一秒，就能带走了。",
            "Take this second with you.",
            142,
            616,
            51,
            759,
            accent=A,
        )
    elif 128 < t < 144:
        j = int((t - 128.0) // 4)
        words = ["PULSE", "BASS", "ARPEGGIO", "THEME"][j]
        notes = ["鼓点", "低音", "琶音", "旋律"][j]
        col = [B, (1.0, 0.46, 0.65), G, A][j]
        at = 128 + j * 4
        a = alive(at, at + 3.95)
        shade(960, 537, 1470, 768, a * 0.94)
        big(
            words,
            960,
            494,
            124,
            al="c",
            a=a,
            k=lin((t - at) / 0.45),
            mx=1290,
            sc=1.0 + 0.033 * exp(-15.0 * (t % 0.5)),
        )
        han(notes, 960, 641, 51, al="c", a=a, sp=14, c=col)
        # Sixteen sixteenth notes to a two-second bar.
        m = int(8.0 * t) % 16
        for i in range(16):
            x = 616 + i * 43
            pulse = i == m
            level = 31 if pulse else [21, 6, 13, 6][i % 4]
            line(x, 864 - level, 22, level, col if pulse else W, a * (1 if pulse else 0.56))
        mono(f"0{j + 1}   /   04", 960, 325, 25, c=col, sp=3, a=a, al="c")
