"""Programmatic 16:9 artwork for the feature."""

import moderngl as gl
from PIL import Image

from coda import Final
from common import OUT
from render import MAIN, read
from typography import A, B, Type

COMPOSE = """

vec3 scene(vec2 p){
    vec2 q=p-vec2(.369,.004);
    float l=length(q);
    vec2 r=R(.134)*q;
    vec3 film=theatre(r*1.027+vec2(-.038,.036));
    vec3 eye=iris(q*.748-vec2(.212,0.));
    vec3 c=vec3(.001,.003,.011)+.29*stars(p*.75);
    c+=eye*1.38*ss(.73,.512,l);
    c+=film*ss(.49,.63,l)*.36;
    c+=planet(q*10.42+vec2(-.09,-.225))*ss(.17,.153,l);
    c*=.036+.964*ss(-.46,.157,p.x);
    c+=vec3(.005,.012,.023)*gl(l-.6,.22);
    return c;
}
"""


class Portrait(Final):
    def world(self, name):
        if name not in self.programs:
            fs = self.base
            for src, alias, opt in [
                ("vault", "theatre", ""),
                ("planet", "planet", "#define T 246.75\n#define u .676\n"),
                ("iris", "iris", "#define T 27.1\n#define u .515\n#define s 3.1\n"),
            ]:
                fs += "\n" + opt + read(src).replace("vec3 scene(", f"vec3 {alias}(")
                fs += "\n#undef T\n#undef u\n#undef s\n"
            self.programs[name] = self.prog(fs + COMPOSE + MAIN)
        return super().world(name)


def draw():
    f = Portrait(1920, 1080, False)
    f.at = 535.46
    f.layer_pass("vault", 3.46, False, True)
    plate = Type(f)
    f.ctx.enable(gl.BLEND)
    f.ctx.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
    plate.fade = 1.0
    plate.shade(302, 515, 1820, 1374, 0.86)
    txt = plate.text
    txt("AI", 106, 353, 326, "Display", 799, c=A)
    txt("的", 640, 376, 182, "Han", 850)
    txt("自画像", 105, 662, 255, "Han", 945, sp=-6, mx=848)
    txt("HELLO  WORLD", 122, 880, 54, "SpaceMono", c=B, sp=13)
    f.ctx.disable(gl.BLEND)
    pic = (
        Image.frombytes("RGBA", f.wh, f.data()).transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert("RGB")
    )

    pic.save(OUT / "Hello World - Bilibili.jpg", quality=94)


if __name__ == "__main__":
    draw()
