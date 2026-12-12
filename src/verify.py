"""Check decoded picture cadence and soundtrack against the original PCM recording."""

import itertools
import subprocess
import sys
from pathlib import Path

import av
import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy import signal

from common import DUR as SHORT
from common import FPS, OUT, SR, TMP, ffmpeg
from timeline import MARKS as SHORT_MARKS


def check_chapters(f):
    """Read back the actual MP4 chapter index, including both languages."""
    from coda import CHAPTERS, LENGTH

    meta = subprocess.check_output(
        [ffmpeg(), "-loglevel", "error", "-i", str(f), "-f", "ffmetadata", "-"]
    ).decode("utf8")
    blocks = meta.split("[CHAPTER]")[1:]
    expected = itertools.pairwise((*CHAPTERS, LENGTH))
    for raw, (start, end) in zip(blocks, expected, strict=True):
        values = dict(line.split("=", 1) for line in raw.strip().splitlines())
        assert values["title"] == CHAPTERS[start]
        assert values["TIMEBASE"] == "1/1000"
        assert int(values["START"]) == 1000 * start and int(values["END"]) == 1000 * end
    print("Bilingual chapters", len(blocks))


def verify(f):
    print(f)
    f = Path(f)
    from coda import FINAL_SONG, LENGTH, STAMPS
    from edit import FULL, schedule

    with av.open(str(f)) as src:
        v = src.streams.video[0]
        DUR = round(v.duration * v.time_base)
    assert DUR in (SHORT, FULL, LENGTH, 32, 60)
    final = DUR == LENGTH
    extended = DUR == FULL
    preview = DUR in (32, 60)
    MARKS = STAMPS if final else SHORT_MARKS
    if extended:
        MARKS = sorted(schedule()) + [DUR]
    if DUR == 32:
        from trailer import MARKS
    if DUR == 60:
        from minute import AUDIO, MARKS
    if final:
        check_chapters(f)
    with av.open(str(f)) as c:
        v = c.streams.video[0]
        a = c.streams.audio[0]
        print(v.name, v.width, v.height, v.average_rate, v.frames, float(v.duration * v.time_base))
        print(a.name, a.layout, a.rate, float(a.duration * a.time_base))
        assert (
            v.codec_context.color_primaries,
            v.codec_context.color_trc,
            v.codec_context.colorspace,
        ) == (
            1,
            1,
            1,
        )
        assert v.frames == DUR * FPS and v.average_rate == FPS
        assert v.duration * v.time_base == DUR and abs(a.duration * a.time_base - DUR) < 0.001
        assert (v.width, v.height) in ([(1080, 1920)] if preview else [(1920, 1080), (3840, 2160)])
        assert a.rate == SR and len(a.layout.channels) == 2
        assert v.start_time == 0 and a.start_time == 0
        assert v.name == "h264" and a.name == "aac"
        assert len(c.streams.video) == len(c.streams.audio) == 1
        if final:
            assert len(c.streams.data) == 1
            chapters = c.streams.data[0]
            assert chapters.duration * chapters.time_base == DUR
        assert len(c.streams) == (3 if final else 2)
        v.thread_type = "AUTO"
        v.thread_count = 5
        b = []
        keys = set()
        prev = None
        for i, frame in enumerate(c.decode(video=0)):
            assert frame.pts * v.time_base * FPS == i
            assert frame.format.name == "yuv420p"
            if frame.key_frame:
                keys.add(i)
            p = frame.planes[0]
            step = v.width // 240
            arr = (
                np.frombuffer(p, "u1")
                .reshape(-1, p.line_size)[: frame.height : step, : frame.width : step]
                .astype("f4")
            )
            b.append([arr.mean(), arr.max(), arr.std(), 0 if prev is None else np.abs(arr - prev).mean()])
            prev = arr
            if (i + 1) % 2400 == 0:
                print("Decoded", i + 1)
        b = np.array(b)
        assert len(b) == DUR * FPS
        if final:
            assert {round(cut * FPS) for cut in STAMPS[:-1]} <= keys
            print("Random access at all", len(STAMPS) - 1, "shots")
        np.save(TMP / ("qc-" + str(DUR) + "-" + str(v.width) + ".npy"), b)
        bad = np.where((b[:, 1] < 24) & (np.arange(len(b)) > 60) & (np.arange(len(b)) < FPS * (DUR - 2)))[
            0
        ]
        print("Near-black frames away from start/end", len(bad), bad[:10] / FPS)
        switches = b[:, 3].copy()
        for k in MARKS[:-1]:
            switches[round(k * FPS)] = 0
        idx = np.argsort(switches)[-10:][::-1]
        print(
            "Largest inter-frame changes within shots",
            [(round(float(j) / FPS, 3), round(float(switches[j]), 2)) for j in idx],
        )
        print("Frozen pairs", np.sum(b[1:, 3] == 0))
        # The intentional edge fades may contain identical near-black frames.
        assert not len(bad)
        assert np.all(b[FPS:-FPS, 3] > 0)
        for j, k in itertools.pairwise(MARKS):
            assert b[round(j * FPS) : round(k * FPS), 2].max() > 3
        print("Decoded to end. Frame timestamps contiguous.")
    wave = TMP / ("decoded-" + str(DUR) + "-" + str(v.width) + ".wav")
    subprocess.run(
        [ffmpeg(), "-loglevel", "error", "-y", "-i", str(f), "-vn", "-c:a", "pcm_f32le", str(wave)],
        check=True,
    )
    y, sr = sf.read(wave, dtype="float32")
    reference = (
        TMP / "portrait-score.wav"
        if preview
        else OUT / ("Between Two Clicks - Extended.flac" if extended else "Between Two Clicks.flac")
    )
    if final:
        reference = FINAL_SONG
    if DUR == 60:
        reference = AUDIO
    x, _ = sf.read(reference, dtype="float32")
    print("Decoded / original samples", len(y), len(x))
    y = y[: len(x)]
    assert len(y) == len(x) and np.isfinite(y).all()
    peak = 0.0
    for j in range(0, len(y), 5 * sr):
        peak = max(peak, float(np.max(abs(signal.resample_poly(y[j : j + 5 * sr], 4, 1, axis=0)))))
    lufs = pyln.Meter(sr).integrated_loudness(y)
    print(
        "Decoded loudness",
        round(float(lufs), 3),
        "LUFS. 4x peak",
        round(float(20 * np.log10(peak)), 2),
        "dBTP",
    )
    assert peak < 1.0
    points = [2, 16, 40, 64, 88, 96, 120, 163, 208, 223, 240, 260, 266]
    if extended:
        points = [
            2,
            16,
            40,
            46,
            56,
            60,
            73,
            88,
            94,
            98,
            104,
            112,
            126,
            142,
            152,
            168,
            184,
            188,
            192,
            216,
            242,
            248,
            259,
            278,
            298,
            320,
            344,
            352,
            368,
            376,
            406,
            412,
            422,
            432,
            448,
            456,
            472,
            480,
            488,
            498,
            509,
            523,
            538,
            547,
            555,
        ]
    if preview:
        points = [1, 2, 5, 8, 12, 15, 16, 18, 21, 24, 26, 28, 31]
    if DUR == 60:
        points = sorted(set(MARKS[1:-1]) | {1, 15.25, 28.75, 40.37, 43.88, 50.5, 53, 58.3})
    if final:
        # Include every edit, one timed action from each of the shorter reels
        # and both edges of the displaced second.
        points = sorted(
            set(MARKS[1:-1])
            | {
                2,
                3,
                94,
                112.5,
                190,
                194,
                235,
                263,
                275,
                344.33,
                375.88,
                407.58,
                450,
                457.69,
                461.8,
                492.5,
                496.125,
                503,
                510.25,
                527.5,
                532.65,
                535.25,
                541.75,
                543.23,
                545,
                562.3,
                573,
            }
        )
    for at in points:
        k = round(at * sr)
        a = x[k - 2000 : k + 20000, 0]
        b = y[k - 2000 : k + 20000, 0]
        z = signal.correlate(a, b, mode="full", method="fft")
        lag = np.argmax(z) - len(a) + 1
        r = float(np.max(z) / (np.linalg.norm(a) * np.linalg.norm(b)))
        print("Time", at, "lag", lag, "samples   corr", round(r, 5))
        assert abs(lag) < 5 and r > 0.968
    print("PASS")


if __name__ == "__main__":
    verify(sys.argv[1])
