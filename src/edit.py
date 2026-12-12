"""The edit decision list is authoritative for picture and sound."""

from common import OUT, SR, TMP
from timeline import MARKS

# Source reel, in and out in seconds. All cuts fall on a bar line.
EDL = (
    ("", 0, 40),
    ("h", 0, 72),
    ("", 40, 80),
    ("h", 72, 104),
    ("x", 0, 64),
    ("", 80, 176),
    ("x", 64, 128),
    ("", 176, 200),
    ("x", 128, 144),
    ("", 200, 250),
    ("h", 104, 144),
    ("", 250, 272),
)
FULL = sum(b - a for reel, a, b in EDL)
SCORE = OUT / "Between Two Clicks - Extended.flac"


def schedule():
    from chapters import EXMARK
    from chronicle import HMARK

    result = {}
    timer = 0
    for reel, a, b in EDL:
        cuts = {"": MARKS, "h": HMARK, "x": EXMARK}[reel]
        assert a in cuts and b in cuts
        for k in cuts:
            if a <= k < b:
                name = f"{reel}{k:03d}"
                result[timer + k - a] = "x144" if name == "190" else name
        timer += b - a
    assert timer == FULL and len(set(result.values())) == len(result)
    return result


def mixdown():
    import numpy as np
    import soundfile as sf

    media = {"": OUT / "Between Two Clicks.flac", "x": TMP / "suite.wav", "h": TMP / "history.wav"}
    with sf.SoundFile(SCORE, "w", samplerate=SR, channels=2, subtype="PCM_24") as out:
        for j, (r, a, b) in enumerate(EDL):
            block, sr = sf.read(media[r], start=a * SR, stop=b * SR, dtype="float32")
            assert len(block) == (b - a) * SR and sr == SR
            if j:
                block[:480] *= np.linspace(0, 1, 480)[:, None]
            if j < len(EDL) - 1:
                block[-4800:] *= np.linspace(1, 0, 4800)[:, None]
            out.write(block)
    assert sf.info(SCORE).frames == FULL * SR
    print("Extended duration", FULL, "s")


if __name__ == "__main__":
    mixdown()
