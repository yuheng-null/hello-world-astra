"""Pack the track, WebGL program and bonus game into one offline page."""

import base64
import subprocess
import sys

from common import OUT, SRC, TMP, ffmpeg


def encode(b):
    return base64.b64encode(b).decode("ascii")


def build():
    src = TMP / "suite.wav"
    if not src.exists():
        subprocess.run([sys.executable, "-B", str(SRC / "suite.py")], check=True)
    music = subprocess.check_output(
        [
            ffmpeg(),
            "-loglevel",
            "error",
            "-ss",
            "30",
            "-t",
            "34",
            "-i",
            str(src),
            "-ar",
            "48000",
            "-b:a",
            "224k",
            "-c:a",
            "libmp3lame",
            "-f",
            "mp3",
            "pipe:1",
        ]
    )
    common = (SRC / "shaders" / "base.glsl").read_text(encoding="utf8").split("\n", 1)[1]
    race = (SRC / "shaders" / "arc.glsl").read_text(encoding="utf8")
    data = (SRC / "game.html").read_text(encoding="utf8")
    for font in ("Display", "SpaceMono"):
        face = SRC / "fonts" / f"{font}.ttf"
        data = data.replace(f"__{font}__", encode(face.read_bytes()))
        data = data.replace(
            f"__{font}_LICENSE__", (face.parent / (face.name + "-OFL.txt")).read_text(encoding="utf8")
        )
    data = data.replace("__JS__", (SRC / "game.js").read_text(encoding="utf8"))
    data = data.replace("__GLSL__", common + "\n" + race).replace("__MP3__", encode(music))
    dst = OUT / "Arc Light.html"
    dst.write_text(data, encoding="utf8")
    print(dst.name, dst.stat().st_size)


if __name__ == "__main__":
    build()
