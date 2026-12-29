"""Shared typography, native product marks, palettes and drawing primitives."""

from functools import lru_cache

import cv2
import numpy as np
import skia as sk

cv2.setNumThreads(1)
chalk = 0xF4F7FC
dim = 0x9DAABD


def ramp(t, a=0, b=1):
    return min(1, max(0, (t - a) / (b - a)))


def ss(t, a=0, b=1):
    x = ramp(t, a, b)
    return x * x * (3 - 2 * x)


def expo(t, a=0, b=1):
    return 1 - (1 - ramp(t, a, b)) ** 4


def gate(t, a, b, l=0.25):
    return ss(t, a, a + l) * ss(t, b, b - l)


def mix(a, b, x):
    return a + (b - a) * x


def cross(a, b, x):
    if x <= 0:
        return a
    if x >= 1:
        return b
    return sum((round(mix((a >> i) & 255, (b >> i) & 255, x)) << i) for i in (0, 8, 16))


def argb(col, op):
    return int(col) | (int(ramp(op) * 255) << 24)


def ink(col, op=1):
    return sk.Paint(Color=argb(col, op), AntiAlias=True)


def rgb(c):
    return [(c >> 16) & 255, (c >> 8) & 255, c & 255]


def canvas(a):
    return sk.Canvas(
        a, colorType=sk.ColorType.kRGBA_8888_ColorType, alphaType=sk.AlphaType.kPremul_AlphaType
    )


def rect(c, x, y, w, h, color, op=1, r=0):
    if op <= 0.001 or w <= 0.01 or h <= 0.01:
        return
    if r:
        c.drawRoundRect(sk.Rect.MakeXYWH(x, y, w, h), r, r, ink(color, op))
    else:
        c.drawRect(sk.Rect.MakeXYWH(x, y, w, h), ink(color, op))


def spot(c, x, y, d, color, op=1):
    if op <= 0.001 or d < 0.01:
        return
    c.drawCircle(x, y, d, ink(color, op))


def stroke(color, w, op=1, cap=True):
    q = ink(color, op)
    q.setStyle(sk.Paint.kStroke_Style)
    q.setStrokeWidth(w)
    if cap:
        q.setStrokeCap(sk.Paint.kRound_Cap)
    return q


def line(c, x, y, u, v, col, op=1, w=1.5, cap=False):
    if op > 0:
        c.drawLine(x, y, u, v, stroke(col, w, op, cap))


def grad(c, at, to, colors, stops=None, rect=None):
    p = sk.Paint(
        Shader=sk.GradientShader.MakeLinear(
            [at, to],
            [argb(*a) if type(a) == tuple else argb(a, 1) for a in colors],
            positions=stops,
        )
    )
    if rect is None:
        c.drawPaint(p)
    else:
        c.drawRect(sk.Rect.MakeXYWH(*rect), p)


def drawim(c, a, x=0, y=0, w=None, h=None, op=1):
    if type(a) == np.ndarray:
        a = sk.Image.fromarray(
            a,
            colorType=sk.ColorType.kRGBA_8888_ColorType,
            alphaType=sk.AlphaType.kPremul_AlphaType,
            copy=False,
        )
    if w is None:
        w = a.width()
    if h is None:
        h = w * a.height() / a.width()
    p = sk.Paint(AntiAlias=True)
    p.setAlphaf(ramp(op))
    c.drawImageRect(
        a,
        sk.Rect.MakeXYWH(x, y, w, h),
        sk.SamplingOptions(sk.FilterMode.kLinear, sk.MipmapMode.kLinear),
        paint=p,
    )


@lru_cache(36)
def face(font):
    if font == "cjk":
        return sk.Typeface.MakeFromFile("assets/FilmCJK.otf")
    return sk.Typeface.MakeFromFile(
        "assets/Geist" + ("Mono" if font == 460 else "") + str(font) + ".ttf"
    )


@lru_cache(2048)
def shaped(txt, sz, ft, ls):
    fo = sk.Font(face(ft), sz)
    fo.setSubpixel(True)
    fo.setLinearMetrics(True)
    fo.setHinting(sk.FontHinting.kNone)
    fo.setEdging(sk.Font.Edging.kAntiAlias)
    g = fo.textToGlyphs(txt)
    adv = fo.getWidths(g)
    pos = np.r_[0, np.cumsum(adv)] + np.arange(len(adv) + 1) * ls * sz
    blob = sk.TextBlob.MakeFromPosText(txt, [(x, 0) for x in pos[:-1]], fo)
    return blob, pos[-1] - ls * sz, pos


def typ(txt, size, ft=420, ls=None):
    if ls is None:
        ls = 0.045 if ft == 460 else (-0.055 if size >= 90 else -0.027)
    return shaped(txt, round(size, 3), ft, ls)


def width(txt, size, ft=420, ls=None):
    return typ(txt, size, ft, ls)[1]


def text(c, txt, x, y, size, col=chalk, op=1, ft=420, ls=None, al=0.5):
    if not txt or op <= 0:
        return
    blob, w, _ = typ(txt, size, ft, ls)
    c.drawTextBlob(blob, x - al * w, y + size * (0.353 if ft != "cjk" else 0.38), ink(col, op))


def mono(c, txt, x, y, size=28, col=dim, op=1, al=0.5, ls=0.07):
    text(c, txt, x, y, size, col, op, 460, ls, al)


def trans(c, x, y, s, x2=None, y2=None, rot=0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if rot:
        c.rotate(rot)
    c.translate(-x if x2 is None else -x2, -y if y2 is None else -y2)


def mark(c, x, y, h, col=chalk, op=1, p=1):
    s = h / 3
    for i, (u, v) in enumerate(((-1.0, -1.5), (0, -0.5), (-1, 0.5))):
        q = expo(p, 0.13 * i, 0.70 + 0.13 * i)
        rect(
            c,
            x + s * (u + 0.5 - 0.5 * q),
            y + s * (v + 0.5 - 0.5 * q),
            s * q + 0.05,
            s * q + 0.05,
            col,
            op * q,
        )


def crop(c, x, y, w, h):
    c.save()
    c.clipRect(sk.Rect.MakeXYWH(x, y, w, h))
