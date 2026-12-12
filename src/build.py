"""Render resumable shots and mux a fast-start H.264 + AAC movie.
Usage: python src/build.py [--width 1920] [--fresh]
"""

import argparse
import itertools
import subprocess
import sys
import time
from types import SimpleNamespace

from common import FPS, OUT, SRC, TMP, ffmpeg
from render import Film, movie
from timeline import MARKS


def encode(w, clear=False, preset="fast", take=None):
    directory = TMP / f"cuts-{w}-{FPS}"
    directory.mkdir(exist_ok=True)
    playlist = directory / "concat.txt"
    title = "Hello World"
    ident = "4K" if w == 3840 else str(round(w * 9 / 16)) + "p"
    subtitle = f"{ident}{FPS}"
    dst = OUT / f"{title} - {subtitle}.mp4"
    audio = TMP / "music.wav"
    if (
        not audio.exists()
        or not (TMP / "energy.npy").exists()
        or not (OUT / "Between Two Clicks.flac").exists()
    ):
        subprocess.run([sys.executable, "-B", str(SRC / "music.py")], check=True)
    film = Film(w, round(w * 9 / 16))
    files = []
    stamp = time.perf_counter()
    # Keeping camera cuts independent also makes a revision inexpensive.
    for a, b in itertools.pairwise(MARKS):
        path = directory / f"{int(a):03d}.mp4"
        working = directory / f"wip_{int(a):03d}.mp4"
        files.append("file '" + path.name + "'")
        if clear or not path.exists() or (take and a in take):
            print(f"\n[{a}-{b}] {subtitle}   {time.strftime('%H:%M:%S')}")
            args = SimpleNamespace(
                movie=[a, b], name=str(working), crf=17 if w >= 3840 else 16.5, preset=preset
            )
            movie(film, args)
            working.replace(path)
            elapsed = time.perf_counter() - stamp
            print(f"Completed {b} seconds. Total elapsed {elapsed:.1f}s.")
    mux(directory, playlist, files, title, dst, audio, stamp)


def mux(directory, playlist, files, title, dst, audio, stamp, *, chapters=None, level=None):
    playlist.write_text("\n".join(files), encoding="utf8")
    staged = directory / "feature.mp4"
    tag = "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1"
    if level:
        # The final contains both quiet, reusable shots and fast particle fields.
        # Signal the highest required level uniformly in the AVC header and all SPS.
        tag += f":level={level}"
    chapter_args = []
    if chapters is not None:
        chapter_args = ["-f", "ffmetadata", "-i", str(chapters), "-map_chapters", "2"]
    cmd = [
        ffmpeg(),
        "-loglevel",
        "error",
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(playlist),
        "-i",
        str(audio),
        *chapter_args,
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "320k",
        "-ar",
        "48000",
        "-metadata",
        "title=" + title,
        "-metadata",
        "artist=Codex",
        "-metadata",
        "comment=A self-portrait in code. Original score: Between Two Clicks.",
        "-metadata:s:a:0",
        "title=Between Two Clicks",
        "-bsf:v",
        tag,
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-colorspace",
        "bt709",
        "-movflags",
        *(["+write_colr", "-moov_size", "2097152"] if level == "5.2" else ["+faststart+write_colr"]),
        str(staged),
    ]
    subprocess.run(cmd, check=True)
    if dst.drive == staged.drive:
        staged.replace(dst)
    else:
        import shutil

        shutil.copy2(staged, dst)
    print("Finished", dst, dst.stat().st_size, time.perf_counter() - stamp)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--preset", default="fast")
    ap.add_argument("--redo", nargs="+", type=int)
    a = ap.parse_args()
    encode(a.width, a.fresh, a.preset, a.redo)
