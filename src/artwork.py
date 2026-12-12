"""Extended cut cover, generated from the finale and set in the film fonts."""

import moderngl as gl
from PIL import Image

from chronicle import Chronicle
from common import FPS, OUT, TMP
from typography import A, B, M, Type, W


def draw():
    film = Chronicle(3840, 2160, False)
    layer = Type(film)
    film.world("message")[0]["coverPan"].value = 0.19
    film.paint(round(141.62 * FPS))
    layer.fade = 1.0
    film.ctx.enable(gl.BLEND)
    film.ctx.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
    layer.shade(403, 526, 1950, 1874, 0.88)
    layer.shade(343, 627, 1770, 684, 0.45)
    layer.text("CODEX   /   GPT-6.3 ASTRA", 135, 165, 29, "SpaceMono", sp=3.9, c=B)
    layer.text("HELLO", 119, 347, 168, "Display", 795, sp=1.71, mx=946)
    layer.text("WORLD", 118, 513, 168, "Display", 795, sp=1.43, mx=946)
    layer.line(133, 654, 59, 4, A, 0.99)
    layer.text("你好，世界", 224, 655, 51, "Han", 480, sp=13, c=W)
    layer.text("A SELF-PORTRAIT IN CODE", 133, 947, 25, "SpaceMono", sp=4.4, c=M)
    layer.text("EXTENDED CUT    /    09 MIN 20 SEC", 1771, 947, 24, "SpaceMono", sp=2.83, c=W, al="r")
    film.ctx.disable(gl.BLEND)
    image = (
        Image.frombytes("RGBA", film.wh, film.data())
        .transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        .convert("RGB")
    )
    image.save(OUT / "Hello World - Extended Cover.jpg", quality=96, subsampling=0, optimize=True)
    image.resize((1280, 720), Image.Resampling.LANCZOS).save(TMP / "coverEX.jpg", quality=95)


if __name__ == "__main__":
    draw()
