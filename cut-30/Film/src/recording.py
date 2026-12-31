"""The file icon and the learner recording, downsampled into rounded bars."""

import numpy as np
import soundfile as sf
from draw import cross, line, ss

cobalt = 0x164BFF


def wave(n):
    a, sr = sf.read("assets/learner.wav")
    a = a[round(0.58 * sr) : round(2.64 * sr)]
    amp = np.array([np.sqrt(np.mean(x * x)) for x in np.array_split(a, n)])
    return (amp / amp.max()) ** 0.70


spectrum = wave(184)
thumbnail = wave(30)


def draw_wave(c, x, y, w, h, signal, col, op=1, cursor=None, show=1):
    tick = w / len(signal)
    for j, v in enumerate(signal):
        pos = (j + 0.5) / len(signal)
        fac = ss(show, pos - 0.12, pos + 0.03) if show < 1 else 1
        height = (h * v + tick * 0.23) * fac
        k = col if cursor is None else cross(col, cobalt, ss(cursor, pos - 0.008, pos))
        if height > 0.03:
            line(
                c,
                x - w * 0.5 + (j + 0.5) * tick,
                y - height,
                x - w * 0.5 + (j + 0.5) * tick,
                y + height,
                k,
                op,
                tick * 0.63,
                True,
            )
