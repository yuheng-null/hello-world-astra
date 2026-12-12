"""4K cover, typeset directly on the eclipse environment."""

import moderngl as gl
from PIL import Image

from common import FPS, OUT, TMP
from render import Film
from typography import B, M, Type, W


def poster():
    film = Film(3840, 2160, False)
    lay = Type(film)
    film.paint(round(21.5 * FPS))
    lay.fade = 1.0
    film.ctx.enable(gl.BLEND)
    film.ctx.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
    lay.shade(960, 532, 2980, 546, 0.78)
    lay.text("CODEX    /    GPT-6.3 ASTRA", 960, 342, 30, "SpaceMono", al="c", sp=4.1, c=B)
    lay.text("HELLO WORLD", 960, 528, 173, "Display", 795, al="c", sp=2, mx=1628)
    lay.text("你好，世界", 960, 692, 53, "Han", 520, al="c", sp=14.1, c=W)
    lay.text("A SELF-PORTRAIT IN CODE", 960, 977, 21, "SpaceMono", al="c", sp=4.6, c=M)
    film.ctx.disable(gl.BLEND)
    im = (
        Image.frombytes("RGBA", film.wh, film.data())
        .transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        .convert("RGB")
    )
    im.save(OUT / "Hello World - Cover.jpg", quality=96, subsampling=0, optimize=True)
    im.resize((1280, 720), Image.Resampling.LANCZOS).save(TMP / "poster.jpg", quality=95)


if __name__ == "__main__":
    poster()
