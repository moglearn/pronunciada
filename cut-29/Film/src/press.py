"""Type, colour and camera movement common to both formats."""

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
import skia as sk
from draw import argb, canvas, crop, mark, mix, ramp, ss, text, typ, width

PAPER = 0xF9F9F6
INK = 0x101115
BLUE = 0x174BFA
WHITE = 0xFFFFFF
MUTED = 0x63656B
EMBER = 0xD93A23
DUSK = 0x0C0D10


@dataclass(frozen=True)
class Screen:
    w: int
    h: int

    @property
    def cx(self):
        return self.w * 0.5

    @property
    def cy(self):
        return self.h * 0.5

    @property
    def tall(self):
        return self.h > self.w

    def layout(self, wide, narrow):
        return narrow if self.tall else wide


FULL = Screen(1920, 1080)
FEED = Screen(1080, 1350)


def between(v, a, b):
    t = ramp(v, a, b)
    return t * t * t * (t * (6 * t - 15) + 10)


def arrive(t, a, b):
    p = ramp(t, a, b)
    return 1 - (1 - p) ** 4 * (1 + 4 * p)


def squeeze(t, a, b, f=2.48):
    p = ramp(t, a, b)
    return p**f / (p**f + (1 - p) ** f)


def cover(c, col):
    c.clear(argb(col, 1))


def facew(s, z, ft=500, ls=-0.049):
    return width(s, z, ft, ls)


def caption(c, s, x, y, z, cl=INK, o=1, f=500, k=-0.044, a=0.5):
    text(c, s, x, y, z, cl, o, f, k, a)


def info(c, s, x, y, z, cl=MUTED, o=1, a=0.5):
    text(c, s, x, y, z, cl, o, 420, -0.026, a)


def unmask(c, s, x, y, z, u, cl=INK, o=1, f=500, k=-0.049, a=0.5, offset=0.88):
    if u <= 0 or o <= 0:
        return
    if u >= 1:
        caption(c, s, x, y, z, cl, o, f, k, a)
        return
    w = facew(s, z, f, k)
    crop(c, x - a * w - 0.18 * z, y - 0.655 * z, w + 0.36 * z, 1.302 * z)
    caption(c, s, x, y + z * (1 - u) * offset, z, cl, o * ss(u, 0, 0.58), f, k, a)
    c.restore()


def setline(
    c, s, x, y, z, b, on, cl=INK, d=0.74, spread=0.28, o=1, f=500, k=-0.048, a=0.5, offset=0.69
):
    """Move each word in its own line mask with one shared resting baseline."""
    if o <= 0 or b <= on:
        return
    if b >= on + d + spread:
        caption(c, s, x, y, z, cl, o, f, k, a)
        return
    _, w, p = typ(s, z, f, k)
    words = s.split(" ")
    ix = 0
    crop(c, x - a * w - 0.20 * z, y - 0.649 * z, w + 0.40 * z, 1.295 * z)
    for j, word in enumerate(words):
        start = on + j * spread / max(1, len(words) - 1)
        u = arrive(b, start, start + d)
        if u > 0:
            caption(
                c,
                word,
                x - a * w + p[ix],
                y + z * (1 - u) * offset,
                z,
                cl,
                o * ss(u, 0, 0.52),
                f,
                k,
                0,
            )
        ix += len(word) + 1
    c.restore()


# Resolve the original SVG paths directly to the device, including in motion.
@lru_cache(6)
def signature(col, part):
    import re

    s = Path("assets/logo-light.svg").read_text()
    if part == "name":
        s = re.sub('<g transform="translate\\(0 -360\\)">.*?</g>', "", s, count=1)
    s = s.replace("#000000", f"#{col:06x}")
    dom = sk.SVGDOM.MakeFromStream(sk.MemoryStream(s.encode(), True))
    dom.setContainerSize(sk.Size.Make(6677, 1140))
    return dom


def sign(c, x, y, w, col=INK, alpha=1, name_only=False):
    if alpha <= 0.001:
        return
    c.save()
    if alpha < 0.999:
        q = sk.Paint()
        q.setAlphaf(alpha)
        c.saveLayer(sk.Rect.MakeXYWH(x - w * 0.506, y - w * 0.102, w * 1.012, w * 0.215), q)
    z = w / 6677.0
    c.translate(x - w / 2, y - 525 * z)
    c.scale(z, z)
    signature(col, "name" if name_only else "both").render(c)
    if alpha < 0.999:
        c.restore()
    c.restore()


def lockup(c, x, y, w, motion, col=INK, blue=BLUE, alpha=1):
    d = w * (350 / 6677.0)
    mx = mix(x, x - 0.5 * w + d, motion)
    mark(c, mx, y, d * 3, blue, alpha)
    if motion <= 0:
        return
    crop(c, mx + d * 1.32, y - w * 0.105, w * 0.91 * motion, w * 0.21)
    sign(c, x + (1 - motion) * (0.5 * w - d), y, w, col, alpha, True)
    c.restore()


def image_frame(draw, sz=FULL, factor=1, col=PAPER):
    out = np.empty((round(sz.h * factor), round(sz.w * factor), 4), np.uint8)
    c = canvas(out)
    cover(c, col)
    c.scale(factor, factor)
    draw(c, sz)
    return out
