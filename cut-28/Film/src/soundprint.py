"""The engraved curves are driven by the audio's time and frequency structure."""

import math as m
from functools import lru_cache

import cv2
import numpy as np
import skia as sk
import soundfile as sf
from draw import cross, drawim, grad, rgb, stroke
from press import BLUE, WHITE, arrive
from scipy.ndimage import gaussian_filter1d
from scipy.signal import stft

TWOPI = 2 * m.pi


@lru_cache(8)
def band_data(file="learner", a=0.58, b=2.64):
    x, sr = sf.read("assets/" + file + ".wav")
    x = x[round(a * sr) : round(b * sr)]
    freq, t, ft = stft(x, sr, nperseg=1536, noverlap=1440)
    f = np.abs(ft)

    def strength(lo, hi, blur):
        window = f[(freq >= lo) & (freq < hi)]
        v = (window**2).sum(axis=0) ** 0.45
        j = gaussian_filter1d(v, len(v) * blur)
        return j / (np.max(j) + 1e-9)

    return (
        t / t[-1],
        strength(80, 320, 0.038),
        strength(330, 1300, 0.022),
        strength(1800, 7500, 0.043),
    )


def trace(c, x, y, pt):
    a = np.column_stack([x, y])
    b = (a[2:] - a[:-2]) / 6.0
    line = sk.Path()
    line.moveTo(float(x[1]), float(y[1]))
    for row in np.column_stack([a[1:-2] + b[:-1], a[2:-1] - b[1:], a[2:-1]]).tolist():
        line.cubicTo(*row)
    c.drawPath(line, pt)


def sine(t):
    return np.sin(t * TWOPI)


def cosn(t):
    return np.cos(t * TWOPI)


def bloom(u):
    a = np.clip(u, 0, 1)
    return a * a * (3 - 2 * a)


def etching(c, t, x, y, w, h, op=1, form=0, density=90, power=1, blend=0):
    if op <= 0:
        return
    n = density
    segments = 113
    space = np.linspace(-1 / segments, 1 + 1 / segments, segments + 3)[None, :]
    v = np.linspace(-0.5, 0.5, n)[:, None]
    axis, low, middle, high = band_data()
    f = space + 0.035 * sine(v * 0.42 + 0.25 * space + t * 0.041)
    str1 = np.interp(f, axis, low)
    str2 = np.interp(f, axis, middle)
    str3 = np.interp(f, axis, high)
    msk = bloom(np.minimum(space, 1 - space) * 4)
    roll = space * 1.76 + 0.065 * str1 - 0.086 * t + 0.182 * v
    wind = sine(roll * 0.69 - 0.063 * t)
    if form == 0:
        # Two outer edges and a shaft of light through the middle.
        env = (0.086 + 0.69 * str1 + 0.22 * str3 + 0.29 * str2) * msk
        py = (
            0.15 * sine(roll + 0.48 * v)
            + 0.103 * wind
            + 0.19 * v
            + 0.42 * v * str2
            + 0.23 * v * cosn(roll * 1.37 + t * 0.048)
        ) * env
        px = space + 0.056 * wind * v * msk
    elif form == 1:
        env = msk * (0.22 + 0.55 * str1 + 0.33 * str3 + 0.31 * str2)
        py = env * (
            0.28 * sine(roll + 0.37 * v + 0.04 * str3)
            + 0.16 * sine(roll * 1.67 - 0.5 * v)
            + 0.20 * v
        )
        px = space + 0.098 * msk * v * sine(space * 1.01 + t * 0.052 + 0.32 * v)
    elif form == 2:
        # Long contours, highest where the speaker's midrange is strongest.
        env = msk * (0.08 + 0.23 * str1 + 0.27 * str3 + 0.66 * str2)
        py = env * (
            0.9 * v
            + 0.147 * wind
            + 0.12 * v * sine(roll + v)
            + 0.14 * v * sine(roll * 2.13 + 0.31 * t)
        )
        px = space + 0.095 * msk * v * sine(space * 1.52 + t * 0.06 + 0.18 * v)
    else:
        env = msk * (0.26 + 0.35 * str1 + 0.11 * str3 + 0.58 * str2)
        py = env * (
            0.39 * sine(roll + 0.52 * v + 0.04 * str3)
            + 0.065 * sine(roll * 2.07 - 0.30 * v)
            + 0.1 * v
        )
        px = space + 0.058 * msk * v * cosn(space * 1.74 + t * 0.042 + 0.32 * v)
    xx = x + w * (px - 0.5)
    yy = y + h * power * py
    for j in range(n):
        a = j / (n - 1)
        value = 0.5 + 0.5 * m.cos(a * 2 * m.pi * 1.1 - 0.85)
        col = cross(0x1154FF, 0x0030D4, value)
        if blend:
            col = cross(col, WHITE, blend)
        alpha = 0.31 + 0.61 * (abs(a - 0.5) * 2) ** 2
        trace(c, xx[j], yy[j], stroke(col, 1.65 + 1.15 * value, alpha * op, True))


@lru_cache(2)
def acoustic_paper():
    """Blueprints from a log-frequency transform. Assembled at print size."""
    x, sr = sf.read("assets/learner.wav")
    x = x[round(0.58 * sr) : round(2.64 * sr)]
    freq, _, power = stft(x, sr, nperseg=3264, noverlap=3192, nfft=6528)
    src = np.abs(power).astype(np.float32)
    y, x = np.mgrid[0:1400, 0:2048].astype(np.float32)
    freq = 84 * 2 ** (6.6 * (1 - y / 1400))
    val = cv2.remap(
        src,
        x * (src.shape[1] - 1) / 2048,
        freq * 6528 / sr,
        cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REFLECT,
    )
    val = np.maximum(val, 1e-7)
    db = np.log10(val)
    p = (db + 4.1) * 0.39
    p = np.clip(p, 0, 1)
    p = cv2.GaussianBlur(p, (0, 0), 1.25, 1.34)
    k = np.random.default_rng(1965)
    p += k.normal(0, 0.024, p.shape).astype(np.float32)
    blend = np.clip(p, 0, 1)
    keys = [0, 0.18, 0.435, 0.70, 0.86, 1]
    cm = [0x001A82, 0x0022C4, 0x154BFF, 0x087FFF, 0x4DB4FF, 0xC1F2FF]
    tab = np.array([rgb(a) for a in cm])
    out = np.empty((*x.shape, 4), np.uint8)
    out[:, :, 3] = 255
    for j in range(3):
        out[:, :, j] = np.interp(blend, keys, tab[:, j])
    return sk.Image.fromarray(
        out, colorType=sk.ColorType.kRGBA_8888_ColorType, alphaType=sk.AlphaType.kPremul_AlphaType
    ).withDefaultMipmaps()


def emblem(c, x, y, h, t=0, p=1):
    z = h / 3
    c.save()
    area = sk.Path()
    for i, (dx, dy) in enumerate([(-1, -1.5), (0, -0.5), (-1, 0.5)]):
        u = arrive(p, 0.11 * i, 0.78 + 0.11 * i)
        a = x + z * dx
        l = y + z * (dy + 0.64 * (1 - u))
        area.addRect(sk.Rect.MakeXYWH(a, l, z, z * u))
    c.clipPath(area, doAntiAlias=True)
    grad(c, (x - z, y - z * 1.5), (x + z, y + z * 1.5), [0x0821B8, BLUE, 0x1926BF], [0, 0.52, 1])
    drawim(
        c,
        acoustic_paper(),
        x - z * (1.8 + 0.19 * t),
        y - z * (1.79 - 0.07 * m.sin(t)),
        z * 5.12,
        z * 3.52,
        0.48,
    )
    c.save()
    c.translate(x, y)
    c.rotate(-36)
    etching(c, t * 0.50 + 0.28, 0, 0, 4.5 * z, 3.65 * z, form=0, density=73, blend=0.99, op=0.97)
    c.restore()
    c.restore()
