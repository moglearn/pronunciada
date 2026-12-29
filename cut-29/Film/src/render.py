"""The 66-second film. Each second is 60 frames and each beat is 30 frames."""

import cv2
from competition import contest
from cut_clock import design
from listener import opening
from press import FULL, image_frame
from product import scope
from release import finish
from timecode import BEAT


def paint(c, d, b):
    if b < 19.96:
        opening(c, d, b)
    elif b < 53.31:
        scope(c, d, b)
    elif b < 83.41:
        contest(c, d, b)
    else:
        finish(c, d, b)


def frame(b, d=FULL, factor=1):
    return image_frame(lambda c, layout: paint(c, layout, b), d, factor)


# These shots have no changing pixels. The encoder still sees every frame.
holds = [
    (15.17, 17.07),
    (19.93, 19.947),
    (57.20, 61.23),
    (65.64, 73.37),
    (77.08, 82.7),
    (87.84, 88.90),
    (92.59, 95.12),
    (98.81, 102.11),
    (103.94, 105.74),
    (106.28, 107.86),
]


def hold_key(b):
    b = design(b)
    for j, (x, y) in enumerate(holds):
        if x <= b <= y:
            return j
    return None


# Shutter angle and temporal sampling. The transcription stays crisp on voice.
def exposure(b):
    for a, x in [
        (2.31, 3.98),
        (4.36, 5.87),
        (10.22, 11.73),
        (11.80, 12.47),
        (17.24, 19.93),
        (19.96, 21.39),
        (25.06, 26.3),
        (28.59, 29.26),
        (31.59, 32.26),
        (34.40, 35.6),
        (39.01, 40.48),
        (41.84, 43.25),
        (45.08, 46.44),
        (54.45, 56.26),
        (61.28, 63.12),
        (73.58, 76.27),
        (83.32, 85.01),
        (88.51, 90.18),
        (102.10, 103.81),
        (105.68, 106.29),
        (108.04, 111.04),
    ]:
        if a <= b <= x:
            return 0.52, 5
    if (
        b < 2.3
        or 21.29 < b < 25.21
        or 34.4 < b < 39.4
        or 46.25 < b < 54.01
        or 63.1 < b < 65.54
        or 89.8 < b < 92.6
        or 111.04 < b < 120.01
    ):
        return 0.38, 2
    return 0.0, 1


def recorded(i, d=FULL, factor=1, fps=60, quality=1):
    beat = i / (fps * BEAT)
    b = design(beat)
    if not quality:
        return frame(b, d, factor)
    spread, num = exposure(b)
    if num == 1:
        return frame(b, d, factor)
    if quality > 1 and num > 2:
        num = 7
    out = frame(design(max(0, beat - spread / 60)), d, factor)
    for k in range(1, num):
        s = frame(design(beat + (2 * k / (num - 1) - 1) * spread / 60), d, factor)
        cv2.addWeighted(out, k / (k + 1), s, 1 / (k + 1), 0, out)
    return out
