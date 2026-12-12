"""Off-screen, linear-light multi-pass renderer. All timing is in seconds."""

import argparse
import math
import subprocess
import time
from functools import cached_property

import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw

from common import DUR, FPS, SRC, TMP, ffmpeg, ordinates
from timeline import current

SH = SRC / "shaders"
VERT = """#version 430
out vec2 uv;
void main(){
    uv=vec2(gl_VertexID==1 ? 2. : 0.,gl_VertexID==2 ? 2. : 0.);
    gl_Position=vec4(uv*2.-1.,0.,1.);
}"""
MAIN = """
in vec2 uv;
out vec4 frag;
void main(){
 vec2 p=(uv-.5)*vec2(res.x/res.y,1.);
 vec3 rgb=scene(p);
 frag=vec4(clamp(rgb,vec3(0.),vec3(50.)),1.);
}"""
LIGHT = """#version 430
uniform sampler2D raw;
in vec2 uv;
out vec4 frag;
void main(){
 vec3 c=texture(raw,uv).rgb;
 float l=max(max(c.x,c.y),c.z);
 frag=vec4(c*(.065+.94*smoothstep(.10,1.3,l)),1.);
}"""


def smooth(a, b, t):
    u = max(0, min(1, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def read(name):
    return (SH / (name + ".glsl")).read_text(encoding="utf8") + "\n"


class Film:
    def __init__(self, w, h, titles=True):
        c = self.ctx = gl.create_standalone_context(require=430)
        print(c.info["GL_RENDERER"], w, h)
        self.wh = (w, h)
        self.programs = {}
        self.raw = c.texture((w, h), 4, dtype="f2")
        self.glow = c.texture((w // 2, h // 2), 4, dtype="f2")
        self.out = c.texture((w, h), 4)
        for x in (self.raw, self.glow, self.out):
            x.repeat_x = x.repeat_y = False
        self.layer, self.small, self.screen = [
            c.framebuffer([x]) for x in (self.raw, self.glow, self.out)
        ]
        a = np.random.default_rng(630).integers(0, 256, (256, 256), dtype="u1")
        self.noise = c.texture(
            (256, 256), 2, np.stack([a, np.roll(a, (-17, -37), axis=(0, 1))], axis=-1).tobytes()
        )
        self.noise.use(5)
        self.base = read("base")
        self.luma = self.prog(LIGHT)
        self.grade = self.prog(self.base + read("post"))
        self.titles = None
        if titles:
            from typography import Type

            self.titles = Type(self)
        self.env = (
            np.load(TMP / "energy.npy") if (TMP / "energy.npy").exists() else np.ones(FPS * DUR) * 0.5
        )

    def prog(self, fs, vs=VERT):
        c = self.ctx
        p = c.program(vertex_shader=vs, fragment_shader=fs)
        for n, v in [
            ("rng", 5),
            ("raw", 0),
            ("glow", 1),
            ("res", self.wh),
            ("zeros", 6),
            ("targets", 7),
            ("primes", 8),
        ]:
            if n in p:
                p[n].value = v
        return p, c.vertex_array(p, [])

    def world(self, name):
        if name not in self.programs:
            self.programs[name] = self.prog(self.base + read(name) + MAIN)
        return self.programs[name]

    @cached_property
    def particles(self):
        z = ordinates().astype("f4")
        self.zeta = self.ctx.texture((len(z), 1), 1, z.tobytes(), dtype="f4")
        self.zeta.use(6)
        # Point targets are made from the same letterforms as the title compositor.
        from typography import face

        rng = np.random.default_rng(7919)
        field = np.zeros((512 * 512, 4), "f4")
        for j, words in enumerate(["HELLO WORLD", "ASTRA"]):
            f = face("Display", 240, 795)
            mask = Image.new("L", (4210, 510))
            d = ImageDraw.Draw(mask)
            offset = 50
            for ch in words:
                d.text((offset, 20), ch, font=f, fill=255)
                offset += f.getlength(ch) + (3.09 if j == 0 else -4.8)
            mask = mask.crop(mask.getbbox())
            y, x = np.nonzero(np.array(mask) > 100)
            ix = rng.integers(0, len(x), len(field))
            field[:, 2 * j] = (x[ix] + rng.random(len(ix)) - mask.width * 0.5) / mask.width
            field[:, 2 * j + 1] = (mask.height * 0.5 - y[ix] - rng.random(len(ix))) / mask.width
        self.targets = self.ctx.texture((512, 512), 4, field.tobytes(), dtype="f4")
        self.targets.use(7)
        sieve = np.ones(512 * 512 + 1, "u1") * 255
        sieve[:2] = 0
        for k in range(2, 513):
            if sieve[k]:
                sieve[k * k :: k] = 0
        self.primes = self.ctx.texture((512, 512), 1, sieve[1:].tobytes())
        self.primes.use(8)
        return self.prog(read("sprite"), self.base + read("particles"))

    def timing(self, frame):
        t = frame / FPS
        return t, current(t), float(self.env[frame]), smooth(0, 0.4, t) * smooth(DUR - 0.1, DUR - 1.8, t)

    def paint(self, frame):
        t, shot, level, fade = self.timing(frame)
        a, d, name, cam, part, hit = shot
        s = t - a
        u = s / d
        beat = math.exp(-8 * (t % 0.5))
        uniform = {
            "T": t,
            "s": s,
            "u": u,
            "cam": cam,
            "hit": hit,
            "beat": beat,
            "lev": level,
            "field": part,
            "fade": fade,
        }

        def draw(pair, n=3):
            p, vao = pair
            for key, x in uniform.items():
                if key in p:
                    p[key].value = x
            vao.render(gl.TRIANGLES if n == 3 else gl.POINTS, vertices=n)

        self.layer.use()
        self.noise.use(5)
        draw(self.world(name))
        if part and (part != 13 or s < 1.64 or s > 6.5):
            ctl = self.ctx
            ctl.enable(gl.PROGRAM_POINT_SIZE | gl.BLEND)
            ctl.blend_func = gl.ONE, gl.ONE
            draw(
                self.particles,
                [
                    0,
                    145000,
                    220000,
                    85000,
                    530000,
                    450000,
                    260000,
                    100000,
                    230000,
                    220000,
                    45000,
                    440000,
                    520000,
                    262144,
                    786432,
                ][part],
            )
            ctl.disable(gl.PROGRAM_POINT_SIZE | gl.BLEND)
        self.raw.use(0)
        self.small.use()
        draw(self.luma)
        self.glow.build_mipmaps(0, min(8, int(math.log2(self.wh[1] // 2))))
        self.glow.use(1)
        self.screen.use()
        draw(self.grade)
        if self.titles:
            self.titles.draw(t, uniform["fade"])

    def data(self):
        return self.screen.read(components=4, alignment=1)

    def still(self, t):
        self.paint(round(t * FPS))
        return (
            Image.frombytes("RGBA", self.wh, self.data())
            .transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            .convert("RGB")
        )


def bench(film, ts):
    for t in ts:
        n = round(t * FPS)
        film.paint(n)
        film.data()
        start = time.perf_counter()
        for i in range(8):
            film.paint(n + i)
            film.data()
        elapsed = (time.perf_counter() - start) / 8
        print(t, current(t)[2], round(elapsed * 1000, 2), "ms")


def sheet(film, ts, n=3, w=480, title="cuts"):
    h = round(w * film.wh[1] / film.wh[0])
    sheet = Image.new("RGB", (n * w, math.ceil(len(ts) / n) * (h + 18)), (22, 22, 22))
    for i, t in enumerate(ts):
        still = film.still(t)
        x, y = i % n * w, i // n * (h + 18)
        sheet.paste(still.resize((w, h), Image.Resampling.LANCZOS), (x, y))
        ImageDraw.Draw(sheet).text(
            (x + 8, y + h + 1), f"{t:06.2f}   {film.timing(round(t * FPS))[1][2]}", (230, 230, 230)
        )
    sheet.save(TMP / (title + ".jpg"), quality=95)


def movie(film, args):
    w, h = film.wh
    rate, buffer = getattr(args, "vbv", (152, 224) if w >= 3840 else (36, 60))
    path = TMP / args.name
    path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg(),
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgba",
        "-s",
        f"{w}x{h}",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-an",
        "-vf",
        "vflip,scale=out_color_matrix=bt709:in_range=full:out_range=tv,format=yuv420p",
        "-c:v",
        "libx264",
        "-threads",
        "7",
        "-g",
        str(FPS * 2),
        "-maxrate",
        f"{rate}M",
        "-bufsize",
        f"{buffer}M",
        "-preset",
        args.preset,
        "-crf",
        str(args.crf),
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-colorspace",
        "bt709",
        "-movflags",
        "faststart",
        str(path),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    start = time.perf_counter()
    lo, hi = [round(t * FPS) for t in args.movie]
    try:
        for n in range(lo, hi):
            film.paint(n)
            proc.stdin.write(film.data())
            if (n + 1 - lo) % 90 == 0:
                dt = time.perf_counter() - start
                rate = (n + 1 - lo) / dt
                print(
                    f"{(n + 1) / FPS:6.2f}s  {rate:5.2f}fps    elapsed {dt:.0f}    remaining {(hi - n - 1) / rate:.1f}s"
                )
    finally:
        proc.stdin.close()
        rc = proc.wait()
    if rc:
        raise RuntimeError("ffmpeg " + str(rc))
    print("Wrote", path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("-w", type=int, default=1280)
    ap.add_argument("--bare", action="store_true")
    ap.add_argument("--still", nargs="+", type=float)
    ap.add_argument("--sheet", nargs="+", type=float)
    ap.add_argument("--bench", nargs="+", type=float)
    ap.add_argument("--movie", nargs=2, type=float)
    ap.add_argument("--name", default="test.mp4")
    ap.add_argument("--col", type=int, default=3)
    ap.add_argument("--tw", type=int, default=480)
    ap.add_argument("--crf", type=float, default=15)
    ap.add_argument("--preset", default="fast")
    args = ap.parse_args()
    f = Film(args.w, round(args.w * 9 / 16), not args.bare)
    if args.still:
        for t in args.still:
            f.still(t).save(TMP / f"{t:g}.png")
    if args.sheet:
        sheet(f, args.sheet, args.col, args.tw)
    if args.bench:
        bench(f, args.bench)
    if args.movie:
        movie(f, args)
