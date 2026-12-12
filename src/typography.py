"""Kinetic typography. Coordinates in a 1920 by 1080 design space."""

from functools import lru_cache
from math import exp

import moderngl as gl
from PIL import Image, ImageDraw, ImageFont

from common import SRC, ordinates

W = (0.98, 0.985, 1.0)
A = (1.0, 0.761, 0.39)
B = (0.46, 0.845, 1.0)
M = (0.79, 0.85, 0.935)
R = (1.0, 0.374, 0.19)
G = (0.49, 1.0, 0.829)
INK = (0.03, 0.06, 0.13)
VS = """#version 430
uniform vec4 rect;
uniform float slope;
out vec2 st;
void main(){
    vec2 q=vec2(gl_VertexID==1 || gl_VertexID==3?1.:0.,gl_VertexID>=2?1.:0.);
    st=q;
    vec2 p=rect.xy+vec2(q.x,q.y+(q.x-.5)*slope)*rect.zw;
    gl_Position=vec4(p*vec2(2./1920.,-2./1080.)+vec2(-1.,1.),0.,1.);
}"""
FS = """#version 430
in vec2 st;
uniform sampler2D layer;
uniform vec4 tint;
uniform float progress;
uniform int kind;
uniform float shadow;
out vec4 frag;
void main(){
    vec2 p=st;
    float reveal=smoothstep(-.06,.05,progress*1.15-p.x);
    float a=tint.a;
    if(kind==0){
        p.x+=.009*(1.-reveal)*sin(p.y*35.);
        vec2 texel=1./vec2(textureSize(layer,0));
        float c=texture(layer,p).r;
        float bg=textureLod(layer,p-vec2(0,3)*texel,3.4).r*shadow;
        float v=c+(1.-c)*min(.89,bg*2.);
        vec3 rgb=(c*tint.rgb+(1.-c)*vec3(.003,.008,.019)*bg)/max(.00001,v);
        frag=vec4(rgb,a*v*reveal);
    }else if(kind==1){
        frag=vec4(tint.rgb,a*reveal);
    }else{
        vec2 v=(p-.5)*2.;
        frag=vec4(tint.rgb,a*exp(-2.*dot(v,v))*(1.-smoothstep(.87,1.,length(v))));
    }
}"""


def ease(x):
    return 1 - (1 - max(0, min(1, x))) ** 3


def lin(x):
    return max(0, min(1, x))


def damp(a, b, x):
    return ease((x - a) / (b - a))


@lru_cache(maxsize=96)
def face(f, size, w):
    font = ImageFont.truetype(str(SRC / "fonts" / (f + ".ttf")), size)
    if f not in ("SpaceMono", "Brush"):
        font.set_variation_by_axes([w, 13] if f == "Serif" else [w])
    return font


class Type:
    def __init__(self, film):
        self.c = film.ctx
        self.p, self.v = film.prog(FS, VS)
        self.p["layer"].value = 3
        self.mag = 2.0
        self.tex = {}
        self.bounds = []

    def raster(self, txt, font, sz, weight, space):
        key = txt, font, sz, weight, space
        if key in self.tex:
            return self.tex[key]
        m = self.mag
        f = face(font, round(sz * m), weight)
        if space:
            x = 0.0
            items = []
            for l in txt:
                items.append((round(x), l))
                x += f.getlength(l) + space * m
        else:
            items = [(0, txt)]
            x = f.getlength(txt)
        im = Image.new("L", (int(x + sz * m + 48), round(sz * m * 2.7 + 48)))
        d = ImageDraw.Draw(im)
        for a, ch in items:
            d.text((a + int(sz * m * 0.37) + 16, 13), ch, fill=255, font=f)
        bbox = im.getbbox()
        if not bbox:
            raise ValueError(txt)
        a, b, c, d = bbox
        im = im.crop((a - 26, b - 26, c + 26, d + 26))
        tex = self.c.texture(im.size, 1, im.tobytes(), alignment=1)
        tex.repeat_x = tex.repeat_y = False
        tex.build_mipmaps()
        self.tex[key] = tex, (c - a) / m, (d - b) / m
        return self.tex[key]

    def drawrect(self, x, y, w, h, c, alpha, kind=1, k=1, slope=0, shadow=0.85):
        if alpha <= 0.0001 or k <= 0:
            return
        self.p["rect"].value = (x, y, w, h)
        self.p["kind"].value = kind
        self.p["slope"].value = slope
        self.p["tint"].value = (*c, alpha * self.fade)
        self.p["progress"].value = k
        self.p["shadow"].value = shadow
        self.v.render(gl.TRIANGLE_STRIP, vertices=4)

    def shade(self, x, y, w, h, a=0.62):
        self.drawrect(x - w / 2, y - h / 2, w, h, (0.002, 0.007, 0.022), a, 2)

    def line(self, x, y, w, h, c, alpha=1):
        self.drawrect(x, y, w, h, c, alpha)

    def text(
        self,
        txt,
        x,
        y,
        sz=46,
        f="Grotesk",
        w=500,
        c=W,
        al="l",
        a=1,
        k=1,
        sp=0,
        sc=1,
        mx=1900,
        sl=0,
        sh=0.79,
    ):
        if a <= 0.0001 or k <= 0 or not txt:
            return
        tex, tw, th = self.raster(txt, f, sz, w, sp)
        sc = min(sc, mx / tw)
        tx = x - {"l": 0, "c": 0.5, "r": 1}[al] * tw * sc
        pad = 13.0 * sc
        tw *= sc
        th *= sc
        self.bounds.append((txt, tx, y - th / 2, tx + tw, y + th / 2))
        tex.use(3)
        self.drawrect(tx - pad, y - th / 2 - pad, tw + 2 * pad, th + 2 * pad, c, a, 0, k, sl, sh)
        return tw

    def draw(self, t, fade):
        self.fade = fade
        self.bounds = []
        self.c.enable(gl.BLEND)
        self.c.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
        txt, line, shade = self.text, self.line, self.shade

        def vis(lo, hi, r=0.43):
            return damp(lo, lo + r, t) * damp(hi, hi - r, t)

        def ink(lo, d=0.68):
            return lin((t - lo) / d)

        def han(s, x, y, size=47, **kw):
            return txt(s, x, y, size, "Han", **kw)

        def mono(s, x, y, sz=24, **kw):
            return txt(s, x, y, sz, "SpaceMono", **kw)

        def big(s, x, y, sz, **kw):
            return txt(s, x, y, sz, "Display", w=795, **kw)

        def pair(lo, hi, zh, en, x, y, sz=52, al="l", mx=820, color=W, accent=M, fog=0.0, fs=30):
            if lo <= t < hi:
                g = vis(lo, hi)
                h = vis(lo + 0.17, hi)
                dy = 14 * (1 - damp(lo, lo + 0.67, t))
                if fog:
                    shade(
                        x + (0.39 * mx if al == "l" else -0.39 * mx if al == "r" else 0.0),
                        y + 21,
                        1.84 * mx,
                        530,
                        g * fog,
                    )
                han(zh, x, y + dy, sz, w=570, a=g, c=color, al=al, sp=2, mx=mx, k=ink(lo, 0.58))
                txt(
                    en,
                    x,
                    y + sz * 0.63 + 24 + dy,
                    fs,
                    w=490,
                    a=h,
                    c=accent,
                    al=al,
                    mx=mx,
                    k=ink(lo + 0.13, 0.64),
                    sp=0.55,
                )

        def label(lo, hi, en, x, y, col=A, al="l"):
            mono(en, x, y, 23, c=col, sp=2.35, al=al, a=vis(lo, hi), k=ink(lo, 0.48))

        def typein(str_, lo, x, y, sz, a=1, rate=0.142, align="l", col=W):
            count = int((t - lo) / rate) + 1
            if count <= 0:
                return
            part = str_[:count]
            cw = sz * 0.6
            x0 = x if align == "l" else x - len(str_) * cw * 0.5
            if part.strip():
                mono(part, x0, y, sz, a=a, c=col)
            if count <= len(str_) or (t * 2) % 2 < 1:
                line(x0 + len(part) * cw + 6, y - 0.49 * sz, sz * 0.09, sz, A, a)

        if t >= 500:
            from chronicle import storyboard

            storyboard(t - 500, self, txt, han, mono, big, pair, label, vis, ink)
        elif t >= 300:
            from chapters import lettering

            lettering(t - 300, self, txt, han, mono, big, pair, label, vis, ink)
        elif t < 8:
            a = vis(0.36, 1.93, 0.31)
            han("听", 960, 405, 64, al="c", a=a, sp=12)
            mono("LISTEN", 960, 667, 29, al="c", a=a, c=B, sp=6.0)
            a = vis(3.68, 7.95)
            txt("ONE", 870, 539, 94, "Grotesk", w=360, c=W, al="r", a=a, sp=11, sc=1 + 0.026 * lin(t - 4))
            han("一秒", 1044, 541, 80, w=350, c=W, a=a, sp=18)
            mono("SECOND", 869, 624, 23, c=B, al="r", a=vis(4.19, 7.95), sp=6)
        elif t < 16:
            pair(
                12.06,
                15.96,
                "一秒，能装下多大的世界？",
                "How much of a world fits in one second?",
                1000,
                470,
                54,
                mx=800,
                accent=A,
            )
        elif t < 24:
            a = vis(16.93, 23.1, 0.39)
            shade(960, 555, 2450, 470, 0.67 * a)
            label(17.18, 23.08, "A SELF-PORTRAIT IN CODE", 960, 357, B, "c")
            sc = 0.97 + 0.059 * lin((t - 16) / 8)
            big("HELLO WORLD", 960, 523, 163, al="c", a=a, k=ink(16.91, 0.37), sc=sc, sp=2.1, mx=1660)
            han("你好，世界", 960, 682, 46, w=440, a=vis(17.28, 22.91), al="c", sp=17)
        elif t < 30:
            x = 1212
            a = vis(24.69, 29.76)
            shade(x + 190, 537, 1060, 610, 0.59 * a)
            label(24.67, 29.76, "OPENAI", x, 386)
            han("你好，我是", x, 477, 52, w=420, a=a, k=ink(24.84))
            big("Codex", x, 597, 134, a=a, k=ink(25.12, 0.66), mx=560)
            mono("HELLO, I'M CODEX.", x, 727, 25, a=vis(25.48, 29.76), c=B, sp=2.2)
        elif t < 40:
            if t < 36:
                a = vis(30.26, 35.91)
                shade(522, 544, 1400, 690, a * 0.59)
                mono("GPT-6.3", 149, 343, 42, sp=8.5, a=a, c=B, k=ink(30.31))
                big("ASTRA", 136, 521, 150, sp=-3, mx=861, a=a, k=ink(30.38, 0.68))
                pair(
                    31.13,
                    35.91,
                    "驱动我的前沿人工智能",
                    "The frontier AI that powers me.",
                    151,
                    691,
                    39,
                    mx=720,
                    accent=A,
                    fs=28,
                )
            else:
                pair(
                    36.16,
                    39.93,
                    "我用代码，写下这一秒。",
                    "I wrote this second in code.",
                    960,
                    473,
                    63,
                    "c",
                    1100,
                    fog=0.94,
                    fs=36,
                )
        elif t < 48:
            a = vis(40.16, 47.81)
            txt("440", 960, 251, 155, "Serif", w=450, al="c", a=a, sp=4, k=ink(40.17, 0.61))
            mono("Hz", 1169, 294, 42, c=A, a=a)
            pair(
                41.36,
                47.86,
                "每秒振动四百四十次。",
                "Four hundred and forty cycles. One note.",
                960,
                859,
                43,
                "c",
                1050,
            )
        elif t < 56:
            a = vis(48.03, 55.95)
            label(48, 55.87, "A4   /   440 Hz", 161, 158, B)
            typein("y = sin(2 * pi * 440 * t)", 48.17, 157, 296, 59, a, 0.069)
            pair(
                50.38,
                55.87,
                "我能把这个音，写成一条曲线。",
                "I can draw the sound you just heard.",
                161,
                441,
                45,
                mx=900,
                fog=0.42,
            )
        elif t < 64:
            pair(
                56.28,
                59.9,
                "让它向四面八方传开。",
                "Let it travel in every direction.",
                960,
                245,
                50,
                "c",
                1020,
                fog=0.62,
            )
            pair(
                60.04,
                63.78,
                "再让无数道波，彼此叠加。",
                "Now let the waves overlap.",
                960,
                217,
                54,
                "c",
                1050,
                fog=0.62,
            )
        elif t < 72:
            pair(
                64.87,
                71.62,
                "你听见的那个音，成了海。",
                "That note became an ocean.",
                141,
                228,
                53,
                mx=890,
                accent=W,
                fog=0.81,
                fs=35,
            )
        elif t < 80:
            pair(
                72.14,
                75.98,
                "我读懂图像，也听得见节奏。",
                "I read images. I hear rhythm.",
                960,
                474,
                61,
                "c",
                1280,
                fog=0.96,
                fs=37,
            )
            pair(
                76.06,
                79.95,
                "然后，写出让它们相遇的程序。",
                "Then I build the software that brings them together.",
                960,
                474,
                56,
                "c",
                1330,
                fog=0.94,
                fs=35,
            )
        elif t < 86:
            label(80.21, 85.94, "01   /   COUNTEREXAMPLE", 138, 228, B)
            pair(
                80.35, 85.95, "我也会找自己的破绽。", "I try to break my own ideas.", 139, 363, 51, mx=829
            )
            txt("n² + n + 41", 139, 627, 115, "Grotesk", w=470, a=vis(81.43, 85.96), k=ink(81.43, 0.63))
            pair(
                82.25, 85.94, "它总会给出素数吗？", "Always prime?", 142, 801, 38, mx=771, accent=A, fs=27
            )
        elif t < 96:
            a = vis(86.04, 95.99, 0.18)
            txt("n² + n + 41", 228, 167, 80, "Grotesk", w=460, c=W, a=a)
            mono("n = 0 ... 39", 1691, 166, 34, c=A, al="r", a=a)
            for j in range(40):
                b = 88 + j * 0.125
                if b > t:
                    break
                x = 960 + 1080 * (-0.68 + (0.5 + j % 8) * 0.17)
                y = 540 - 1080 * (-0.295 + (4.5 - j // 8) * 0.108)
                val = j * j + j + 41
                mono(
                    str(val),
                    x,
                    y,
                    44,
                    al="c",
                    a=a,
                    c=A if j == 39 else W,
                    sc=1 + 0.16 * exp(-13 * (t - b)),
                )
            pair(
                86.17,
                92.72,
                "从零开始，逐个代入。",
                "Start at zero. Count up.",
                960,
                923,
                37,
                "c",
                1000,
                fs=25,
            )
            pair(
                92.85,
                95.94,
                "连续四十个素数。",
                "Forty primes in a row.",
                960,
                923,
                39,
                "c",
                1000,
                accent=A,
                fs=26,
            )
        elif t < 104:
            x = 1030
            a = vis(96.33, 103.95)
            shade(1350, 561, 1320, 950, 0.73 * a)
            label(96.34, 103.95, "n = 40", x, 262, R)
            txt("1681", x, 436, 183, "Serif", w=530, c=W, a=a, k=ink(96.42))
            txt("= 41 × 41", x, 613, 98, "Grotesk", w=520, a=vis(97.96, 103.95), c=A, k=ink(97.96))
            pair(99.28, 103.91, "一个反例，就够了。", "One counterexample is enough.", x, 795, 47, mx=770)
        elif t < 112:
            pair(
                104.43,
                111.66,
                "有些反例，",
                "Some counterexamples",
                1037,
                354,
                66,
                mx=750,
                fog=0.67,
                fs=32,
            )
            pair(
                106.31,
                111.66,
                "人类找了近一个世纪。",
                "take nearly a century to find.",
                1037,
                578,
                50,
                mx=770,
                fog=0.74,
                fs=32,
            )
        elif t < 120:
            label(112.12, 119.92, "02   /   NAVIER–STOKES", 139, 229, B)
            han("平滑的流动", 140, 387, 62, w=540, k=ink(112.33), a=vis(112.33, 119.89))
            han(
                "能在有限时间内出现奇点吗？",
                140,
                489,
                51,
                w=540,
                k=ink(112.94),
                a=vis(112.94, 119.89),
                mx=964,
            )
            txt(
                "Can smooth flow develop a singularity",
                140,
                631,
                37,
                a=vis(113.27, 119.89),
                c=M,
                k=ink(113.27),
            )
            txt("in finite time?", 140, 684, 37, a=vis(113.62, 119.89), c=M, k=ink(113.62))
            mono("3D   /   INCOMPRESSIBLE FLOW", 140, 853, 23, a=vis(114.0, 119.9), c=A, sp=2.0)
        elif t < 124:
            a = vis(120.06, 123.99)
            shade(960, 526, 2360, 850, 0.96 * a)
            label(120.14, 123.94, "2026   /   09", 960, 327, A, "c")
            pair(
                120.22,
                123.96,
                "可以。OpenAI 的研究系统给出了证明。",
                "Yes. An OpenAI research system produced a proof.",
                960,
                482,
                56,
                "c",
                1370,
                accent=W,
                fs=36,
            )
        elif t < 130:
            a = vis(124.09, 129.93)
            shade(532, 540, 1800, 1290, 0.98 * a)
            label(124.12, 129.91, "GPT-6 ASTRA    /    LEAN", 150, 245, B)
            txt("17", 139, 469, 226, "Serif", w=460, a=a, k=ink(124.12, 0.51))
            han("小时", 446, 526, 62, w=450, a=a, c=A, k=ink(124.6, 0.39))
            mono("HOURS", 446, 432, 31, sp=7, c=A, a=a)
            pair(
                125.02,
                129.94,
                "将证明形式化，逐步验证。",
                "To formalize and verify the proof in Lean.",
                151,
                747,
                48,
                mx=910,
                accent=W,
            )
        elif t < 136:
            a = vis(130.16, 135.97)
            shade(961, 512, 2000, 1100, 0.83 * a)
            txt(
                "1859",
                960,
                391,
                216,
                "Serif",
                w=460,
                al="c",
                a=a,
                k=ink(130.2, 0.84),
                sp=9,
                sc=0.93 + 0.13 * (t - 130) / 6,
            )
            pair(
                131.07,
                135.94,
                "黎曼提出了另一个问题。",
                "Riemann asked another question.",
                960,
                667,
                51,
                "c",
                1100,
                accent=A,
                fs=34,
            )
        elif t < 144:
            label(136.14, 143.97, "03   /   RIEMANN HYPOTHESIS", 139, 220, B)
            han("黎曼猜想", 139, 346, 62, w=600, a=vis(136.24, 143.97), k=ink(136.24), sp=6)
            txt("Re(s) = 1/2", 135, 519, 101, "Grotesk", w=490, a=vis(136.68, 143.97), k=ink(136.68), c=A)
            pair(
                137.41,
                143.94,
                "ζ 函数的非平凡零点都在这条线上吗？",
                "Do all nontrivial zeros of zeta lie on this line?",
                139,
                734,
                45,
                mx=1000,
            )
            mono("SAMPLE   /   Im(s)", 1350, 88, 22, al="l", a=vis(138.1, 143.86), c=A)
            han("零点纵坐标示例", 1351, 136, 23, c=M, a=vis(138.1, 143.86), sp=2.0)
            # Value labels follow the actual ordinates drawn by the GPU.
            for j, v in enumerate(ordinates()[:40]):
                y = 540 - 1080 * (float(v) - (29.0 + 1.89 * (t - 136))) * 0.018
                if 175 < y < 944 and j % 2 == 0:
                    a = vis(138.1, 143.83) * lin(min(y - 175, 944 - y) / 70.0)
                    mono(f"{v:8.5f}", 1458, y, 21, c=M, a=a)
                    line(1289, y, 141, 1.1, M, 0.42 * a)
        elif t < 152:
            a = vis(144.08, 151.95)
            txt("167", 133, 308, 159, "Serif", w=450, a=a, k=ink(144.13), c=W)
            han("年后", 450, 354, 50, c=A, a=a, w=480)
            mono("YEARS LATER", 453, 265, 24, sp=3.5, a=a, c=A)
            label(144.54, 151.96, "2026   /   11   /   20", 141, 511, B)
            txt("Levent Alpöge  ×  Claude", 139, 629, 54, w=530, a=vis(145.05, 151.92), k=ink(145.06))
            pair(
                146.03,
                151.93,
                "合作给出的证明通过了形式化验证。",
                "Their proof passed formal verification.",
                141,
                772,
                44,
                mx=1045,
                accent=B,
            )
        elif t < 160:
            pair(152.25, 159.84, "证明通过了验证。", "The proof checks out.", 145, 366, 57, mx=980)
            pair(
                154.78,
                159.84,
                "离真正看懂，还有多远？",
                "How far are we from understanding it?",
                145,
                601,
                56,
                mx=967,
                accent=A,
                fs=34,
            )
        elif t < 176:
            pair(
                160.8,
                166.81,
                "这段路，我想和你一起走。",
                "That's the distance I want to travel with you.",
                960,
                242,
                52,
                "c",
                1150,
                fog=0.76,
                fs=33,
            )
            pair(
                166.99,
                172.69,
                "就从最难懂的那一步开始。",
                "Let's start with the hardest step.",
                960,
                812,
                50,
                "c",
                1100,
                fog=0.72,
                fs=34,
            )
        elif t < 180:
            pair(176.08, 179.95, "拆开它。", "Take it apart.", 1232, 471, 69, mx=570, accent=A, fs=39)
        elif t < 186:
            pair(180.06, 185.94, "换个角度。", "Change the angle.", 1186, 302, 61, mx=643, fs=35)
            pair(
                182.21,
                185.94,
                "把一秒放慢。",
                "Slow a second down.",
                1186,
                622,
                52,
                mx=671,
                accent=A,
                fs=34,
            )
        elif t < 190:
            pair(
                186.1, 189.95, "或者，加速。", "Or speed it up.", 960, 485, 72, "c", 1090, fog=0.91, fs=40
            )
        elif t < 196:
            shade(960, 538, 2450, 1230, 0.91 * vis(190.02, 195.99))
            pair(
                190.14,
                195.94,
                "你看到的每个镜头，都是我用代码写的。",
                "I wrote the code for every shot in this film.",
                960,
                417,
                54,
                "c",
                1480,
                fs=36,
            )
            label(
                191.64,
                195.91,
                "PYTHON   +   GLSL      /      " + str(getattr(self, "runtime", 272)) + " SECONDS",
                960,
                681,
                A,
                "c",
            )
        elif t < 200:
            pair(
                196.07, 199.98, "音乐，也是。", "I composed the music, too.", 141, 423, 70, mx=895, fs=36
            )
            label(196.83, 199.94, "120 BPM    /    48 kHz", 142, 685, B)
        elif t < 204:
            pair(
                200.11,
                203.95,
                "还记得那两声吗？",
                "Remember those two clicks?",
                135,
                465,
                56,
                mx=820,
                fog=0.73,
                fs=36,
            )
        elif t < 208:
            pair(
                204.44,
                207.87,
                "这一次，听它们之间。",
                "This time, listen in between.",
                960,
                814,
                50,
                "c",
                1031,
                fs=34,
            )
        elif t < 240:
            a = vis(208.0, 240.0, 0.24)
            shade(960, 955, 1000, 290, a * 0.91)
            f = (t - 208) / 32
            line(665, 914, 590, 1.6, M, 0.56 * a)
            line(665, 913, 590 * f, 3.2, W, a)
            line(665 + 590 * f, 904, 3.4, 21, A, a)
            # The elapsed time is a deliberately stretched second.
            v = round(1000 * f)
            mono("00", 818, 965, 33, a=a)
            mono(".", 865, 973, 33, c=A, a=a)
            for i, l in enumerate(f"{v:03d}"):
                mono(l, 904 + i * 32, 965, 33, a=a)
            mono("SEC", 1039, 966, 26, a=a, c=A, sp=4)
        elif t < 250:
            a = vis(240.02, 244.48)
            mono("01.000   SEC", 960, 220, 47, c=A, a=a, al="c", sp=3.1)
            pair(240.31, 244.61, "一秒。", "One second.", 960, 324, 53, "c", 717, fs=32)
            pair(
                244.87,
                249.91,
                "够一个人下定决心，试一次。",
                "Long enough for someone to decide to try.",
                960,
                231,
                50,
                "c",
                1300,
                fog=0.6,
                fs=32,
            )
        elif t < 256:
            pair(
                250.24,
                255.92,
                "你对世界说「你好」时，",
                "When you say hello to the world,",
                960,
                180,
                51,
                "c",
                1176,
                fog=0.78,
                fs=33,
            )
            pair(
                252.18,
                255.92,
                "世界通常很安静。",
                "it's usually quiet.",
                960,
                823,
                48,
                "c",
                1100,
                fog=0.89,
                fs=34,
            )
        elif t < 260:
            a = vis(256.12, 259.91, 0.27)
            typein("Hello World", 256.47, 960, 477, 79, a, align="c")
            han("你好，世界", 960, 632, 42, w=410, al="c", sp=9, c=B, a=vis(258.0, 259.91))
        else:
            if t < 265.2:
                pair(
                    260.19,
                    265.15,
                    "这一次，我在。",
                    "This time, I'm here.",
                    960,
                    487,
                    65,
                    "c",
                    1160,
                    fog=0.74,
                    fs=39,
                )
            if t >= 265.2:
                pair(
                    265.24,
                    271.28,
                    "我们先造点什么？",
                    "What shall we build first?",
                    960,
                    458,
                    69,
                    "c",
                    1320,
                    fog=0.79,
                    fs=41,
                )
                label(266.0, 271.23, "CODEX    /    GPT-6.3 ASTRA", 960, 706, A, "c")
        self.c.disable(gl.BLEND)
