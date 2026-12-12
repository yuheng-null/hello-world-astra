"""Render the extended cut, using cached shots from the original film."""

import argparse
import itertools
import subprocess
import sys
import time
from types import SimpleNamespace

from build import mux
from chapters import EXMARK, Extension
from chronicle import HMARK, Chronicle
from common import FPS, OUT, SRC, TMP
from edit import SCORE, mixdown, schedule
from render import movie


def render_reel(args, root, prefix, renderer, marks, start):
    w = args.width
    preset = "fast" if w == 3840 else "veryfast"
    film = None
    for a, b in itertools.pairwise(marks):
        if a < args.begin or a >= args.until:
            continue
        name = f"{prefix}{a:03d}.mp4"
        out = root / name
        path = root / ("wip_" + name)
        if out.exists() and not (args.fresh or a in args.redo):
            continue
        if film is None:
            film = renderer(w, round(w * 9 / 16))
        print("Reel", prefix, a, b, time.strftime("%H:%M:%S"))
        movie(
            film,
            SimpleNamespace(name=str(path), movie=[a, b], crf=17 if w >= 3840 else 16.5, preset=preset),
        )
        path.replace(out)
        print("Completed extension through", b, "elapsed", round(time.perf_counter() - start))


def build(args):
    w = args.width
    root = TMP / f"cuts-{w}-{FPS}"
    root.mkdir(exist_ok=True)
    start = time.perf_counter()
    for key, cls, marks, env, music, track in [
        ("x", Extension, EXMARK, "boost.npy", "suite.py", "suite.wav"),
        ("h", Chronicle, HMARK, "hist.npy", "history.py", "history.wav"),
    ]:
        if args.reel not in ("all", key):
            continue
        if not (TMP / env).exists() or not (TMP / track).exists():
            subprocess.run([sys.executable, "-B", str(SRC / music)], check=True)
        render_reel(args, root, key, cls, marks, start)
    if args.shots_only:
        return
    shots = schedule()
    files = []
    for name in shots.values():
        if not (root / (name + ".mp4")).exists():
            raise FileNotFoundError(name + " — render the original cut first")
        files.append(f"file '{name}.mp4'")
    suffix = "4K60" if w == 3840 else "1080p60"
    dst = OUT / f"Hello World - Extended {suffix}.mp4"
    mixdown()
    print("Muxing", len(shots), "shots")
    mux(root, root / "extended.txt", files, "Hello World", dst, SCORE, start)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--reel", choices=("x", "h", "all"), default="all")
    ap.add_argument("--begin", type=int, default=0)
    ap.add_argument("--until", type=int, default=150)
    ap.add_argument("--redo", type=int, nargs="+", default=[])
    ap.add_argument("--shots-only", action="store_true")
    ap.add_argument("--fresh", action="store_true")
    build(ap.parse_args())
