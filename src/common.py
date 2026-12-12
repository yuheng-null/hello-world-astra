import os
from functools import lru_cache
from pathlib import Path

SRC = Path(__file__).resolve().parent
OUT = SRC.parent
TMP = Path(os.getenv("ASTRA_TEMP", OUT / ".build")).expanduser().resolve()
TMP.mkdir(exist_ok=True, parents=True)
FPS = 60
DUR = 272
SR = 48000


@lru_cache(maxsize=1)
def ordinates():
    """Positive ordinates of the first 80 nontrivial zeros of zeta."""
    import numpy as np

    path = SRC / "zeros.npy"
    if path.exists():
        return np.load(path)
    import mpmath as mp

    with mp.workdps(20):
        return np.array([float(mp.im(mp.zetazero(i))) for i in range(1, 81)], np.float64)


def ffmpeg():
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()
