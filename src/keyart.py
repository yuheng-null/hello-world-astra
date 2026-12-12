"""The final cut's cover shares a lens with the 86-shot gallery."""

import moderngl as gl
from PIL import Image

from coda import Final
from common import OUT, TMP
from render import MAIN, read
from typography import A, B, M, Type, W

PORTRAIT = """
vec3 scene(vec2 p){
    vec2 q=p-vec2(.0,.137);
    vec2 r=R(-.17)*q;
    vec3 film=theatre(r*1.46+vec2(-.038,.036));
    vec3 lip=sun(q*2.165+vec2(0.,-.014));
    float l=length(q);
    float a=atan(q.y,q.x)/TAU;
    float fade=ss(-.256,.082,p.y)*ss(.557,.343,p.y);
    vec3 ink=vec3(.001,.002,.008)+.26*stars(R(.36)*p*1.48);
    vec3 light=mix(ice,gold,ss(-.22,.2,q.x));
    float edge=ss(.154,.189,l);
    vec3 c=ink+.673*film*(.023+.973*fade)*edge;
    c+=lip*ss(.485,.207,l);
    // The minute marks use the same sixty positions as the clock in the coda.
    float pip=gl(arc(a,60.),.042);
    float full=gl(arc(a,12.),.013);
    float cursor=gl(arc(a,4.),.0061);
    c+=light*.171*gl(l-.146,.00053);
    c+=light*(.324*pip+.896*full+cursor)*ss(.147,.145,l)*ss(.140-.006*full-.011*cursor,.142-.006*full-.011*cursor,l);
    c+=light*.014*gl(l-.146,.014);
    c+=gold*.012*gl(q.y-.079,.007)*fade;
    // Dawn from the reply at 01.000 seconds, inside the face of the clock.
    c+=planet(q*10.45+vec2(-.033,-.262))*ss(.144,.122,l)*.66;
    return c;
}
"""


def draw_phone():
    from trailer import PortraitType

    f = Sleeve(1080, 1920, False)
    f.at = 535.46
    f.layer_pass("vault", f.at - 532, False, True)
    plate = PortraitType(f)
    f.ctx.enable(gl.BLEND)
    f.ctx.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
    plate.fade = 1.0
    plate.shade(540, 138, 1905, 537, 0.85)
    plate.text("CODEX   /   GPT-6.3 ASTRA", 540, 147, 32, "SpaceMono", al="c", c=B, sp=5.2)
    plate.shade(540, 1312, 2000, 851, 0.855)
    plate.text("HELLO", 540, 1179, 172, "Display", 795, sp=2.7, al="c", mx=890, c=W)
    plate.text("WORLD", 540, 1329, 172, "Display", 795, sp=2.3, al="c", mx=911, c=W)
    plate.text("你好，世界", 540, 1497, 60, "Han", 490, c=W, al="c", sp=18)
    for left in (190, 818):
        plate.line(left, 1496, 72, 4, A)
    plate.text("A SELF-PORTRAIT IN CODE", 540, 1720, 26, "SpaceMono", al="c", c=M, sp=4.8)
    plate.text("60 SECONDS", 540, 1781, 27, "SpaceMono", al="c", c=A, sp=6.4)
    f.ctx.disable(gl.BLEND)
    poster = (
        Image.frombytes("RGBA", f.wh, f.data()).transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert("RGB")
    )
    poster.save(OUT / "Hello World - 60s Vertical Cover.jpg", quality=96, subsampling=0, optimize=True)
    poster.resize((558, 992), Image.Resampling.LANCZOS).save(TMP / "coverOne.jpg", quality=96)


class Sleeve(Final):
    def world(self, name):
        if name == "vault" and not self.programs:
            # Reframe the two source cameras. The occluding body is rendered
            # in the space between the spectator and the inner film reels.
            gallery = read("vault").replace("vec3 scene(", "vec3 theatre(")
            sun = read("eclipse").replace("vec3 scene(", "vec3 sun(")
            vertical = self.wh[0] < self.wh[1]
            planet = ""
            if vertical:
                planet = (
                    "\n#define T 246.75\n#define u .676\n"
                    + read("planet").replace("vec3 scene(", "vec3 planet(")
                    + "\n#undef T\n#undef u\n"
                )
            self.programs[name] = self.prog(
                self.base
                + gallery
                + sun
                + planet
                + (
                    PORTRAIT
                    if vertical
                    else """
vec3 scene(vec2 p){
    vec2 q=p-vec2(.357,.002);
    vec2 r=R(.134)*q;
    vec3 film=theatre(r*.87+vec2(-.038,.036));
    vec3 lip=sun(q*1.475+vec2(.0,-.014));
    float l=length(q);
    float fade=ss(-.67,.33,p.x);
    float light=ss(.87,.24,l);
    vec3 ink=vec3(.001,.002,.007)+.14*stars(p*.75);
    float edge=ss(.228,.274,l);
    vec3 c=ink+.49*film*(.004+.996*fade)*edge;
    c+=lip*ss(.65,.24,l);
    c+=gold*.017*gl(q.y-.12,.01)*fade;
    return c;
}
"""
                )
                + MAIN
            )
        return super().world(name)


def draw():
    f = Sleeve(3840, 2160, False)
    f.at = 535.46
    f.layer_pass("vault", f.at - 532, False, True)
    plate = Type(f)
    f.ctx.enable(gl.BLEND)
    f.ctx.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
    plate.fade = 1.0
    plate.shade(416, 531, 1684, 1319, 0.726)
    plate.text("CODEX   /   GPT-6.3 ASTRA", 121, 132, 30, "SpaceMono", c=B, sp=4.9)
    plate.text("HELLO", 104, 396, 182, "Display", 795, sp=2.2, mx=932, c=W)
    plate.text("WORLD", 100, 562, 182, "Display", 795, sp=1.9, mx=954, c=W)
    plate.line(122, 715, 67, 4, A)
    plate.text("你好，世界", 226, 713, 56, "Han", 470, c=W, sp=17)
    plate.text("A SELF-PORTRAIT IN CODE", 123, 955, 25, "SpaceMono", c=M, sp=4.2)
    plate.shade(1619, 977, 1171, 329, 0.84)
    plate.text("FINAL CUT    /    09 MIN 36 SEC", 1798, 955, 24, "SpaceMono", sp=2.84, c=W, al="r")
    f.ctx.disable(gl.BLEND)
    poster = (
        Image.frombytes("RGBA", f.wh, f.data()).transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert("RGB")
    )
    poster.save(OUT / "Hello World - Final Cover.jpg", quality=96, subsampling=0, optimize=True)
    poster.resize((1200, 675), Image.Resampling.LANCZOS).save(TMP / "coverFinal.jpg", quality=96)


if __name__ == "__main__":
    draw()
    draw_phone()
