"""Build the full release set, the final feature alone or a selection of stills."""

import argparse
import subprocess
import sys

from common import FPS, OUT, SRC, TMP
from edit import FULL, schedule


def run(program, *args):
    subprocess.run([sys.executable, "-B", str(SRC / (program + ".py")), *args], check=True)


def preview(times, width):
    from chapters import Extension
    from chronicle import Chronicle
    from render import Film

    # Select the source reel without requiring a previously encoded MP4.
    cuts = schedule()
    requests = {"": [], "h": [], "x": []}
    for at in times:
        frame = round(at * FPS)
        if frame < 0 or frame >= FULL * FPS:
            raise ValueError(f"Time {at} outside the movie")
        start = max(t for t in cuts if t * FPS <= frame)
        token = cuts[start]
        prefix = token[0] if token[0].isalpha() else ""
        requests[prefix].append((frame, int(token[len(prefix) :]) * FPS + frame - start * FPS))
    for key, cls in [("", Film), ("h", Chronicle), ("x", Extension)]:
        if not requests[key]:
            continue
        film = cls(width, round(width * 9 / 16))
        for index, source in requests[key]:
            target = TMP / f"hello-{index:05d}.png"
            film.still(source / FPS).save(target)
            print(f"{index / FPS:.3f}s", target)


def final_only(width, fresh, check):
    # Build the source reels in separate processes so the procedural score's
    # seeds and peak memory usage are independent of which tracks are cached.
    sources = {
        "music": (OUT / "Between Two Clicks.flac", TMP / "energy.npy"),
        "history": (TMP / "history.wav", TMP / "hist.npy"),
        "suite": (TMP / "suite.wav", TMP / "boost.npy"),
    }
    changed = fresh
    for name, files in sources.items():
        if fresh or not all(p.is_file() for p in files):
            run(name)
            changed = True
    if changed or not (OUT / "Between Two Clicks - Extended.flac").is_file():
        run("edit")
        changed = True
    flags = ["--fresh"] if fresh else ["--music"] if changed else []
    run("coda", "--standalone", "--width", str(width), *flags)
    if check:
        run("gallery", "--check")
        suffix = "4K60" if width == 3840 else "1080p60"
        run("verify", str(OUT / f"Hello World - Final {suffix}.mp4"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--still", nargs="+", type=float, help="Preview frames of the final cut, in seconds")
    ap.add_argument("--extended", action="store_true", help="Use the previous extended cut for --still")
    ap.add_argument("--fresh", action="store_true", help="Recreate music and invalidate all shot caches")
    ap.add_argument("--check", action="store_true", help="Decode and verify the selected movies")
    ap.add_argument("--final-only", action="store_true", help="Render just the feature and its score")
    ap.add_argument("--width", type=int, choices=(1920, 3840), default=1920)
    args = ap.parse_args()
    if args.width != 1920 and not (args.still or args.final_only):
        ap.error("--width 3840 requires --final-only or --still")
    if args.still:
        if args.extended:
            preview(args.still, args.width)
        else:
            run("coda", "--width", str(args.width), "--still", *map(str, args.still))
    elif args.final_only:
        final_only(args.width, args.fresh, args.check)
    else:
        if args.fresh:
            for score in ("music", "history", "suite"):
                run(score)
        flags = ["--fresh"] if args.fresh else []
        run("build", "--width", "1920", "--preset", "veryfast", *flags)
        run("director", "--width", "1920", *flags)
        run("coda", *flags)
        for task in ("poster", "artwork", "keyart", "game", "trailer", "minute"):
            run(task)
        if args.check:
            run("gallery", "--check")
            for suffix in (
                "1080p60",
                "Extended 1080p60",
                "Final 1080p60",
                "32s Vertical",
                "60s Vertical",
            ):
                run("verify", str(OUT / f"Hello World - {suffix}.mp4"))
