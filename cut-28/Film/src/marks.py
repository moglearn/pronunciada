"""Prepare artwork at each final screen size using the original vector masters."""

import re
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
import skia as sk
from draw import canvas, drawim


def vector(file, s=1152, brand=None):
    xml = Path("assets/" + file).read_text()
    if file == "lingolix.svg":
        # Only the wing in the top half identifies the service.
        xml = re.sub(r'<path\b[^>]*aria-label="kanji"[^>]*/>', "", xml)
    if brand is not None:
        xml = xml.replace("#000000", f"#{brand:06x}")
    art = sk.SVGDOM.MakeFromStream(sk.MemoryStream(xml.encode(), True))
    h = round(s * 1140 / 6677) if brand is not None else s
    art.setContainerSize(sk.Size.Make(s, h))
    # Explicit dimensions in the Azure and Lingolix files take priority.
    z = {"Microsoft_Azure.svg": s / 150, "lingolix.svg": s / (90 * 20 / 25.4)}.get(file, 1.0)
    a = np.zeros((h, s, 4), np.uint8)
    c = canvas(a)
    c.scale(z, z)
    art.render(c)
    return a


def image(a):
    return sk.Image.fromarray(
        a, colorType=sk.ColorType.kRGBA_8888_ColorType, alphaType=sk.AlphaType.kPremul_AlphaType
    )


@lru_cache(5)
def source(i):
    f = ["Microsoft_Azure.svg", "chivox-mark.png", "tone.png", "lingolix.svg", "OpenPronounce.png"][
        i
    ]
    if f.endswith(".svg"):
        a = vector(f)
    else:
        a = cv2.imread("assets/" + f, cv2.IMREAD_UNCHANGED)
        if a.shape[2] == 3:
            a = cv2.cvtColor(a, cv2.COLOR_BGR2RGBA)
            # The monochrome corners of this square asset were matted to white.
            edge = np.minimum(a[:, :, 0], np.minimum(a[:, :, 1], a[:, :, 2])).astype(float)
            edge[(a[:, :, 0].astype(float) - edge) > 8] = 0
            strength = np.clip((255 - edge) / 225, 0, 1)
            a[:, :, 3] = np.uint8(np.rint(255 * strength))
            a[:, :, :3][edge > 30] = [33, 32, 32]
        else:
            a = cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA)
        a[:, :, :3] = ((a[:, :, :3].astype(np.uint16) * a[:, :, 3:] + 127) // 255).astype(np.uint8)
    x, y, w, h = cv2.boundingRect(a[:, :, 3])
    return a[y : y + h, x : x + w].copy()


@lru_cache(90)
def prepared(i, width):
    a = source(i)
    h = max(1, round(width * a.shape[0] / a.shape[1]))
    # Area filtering retains true contour coverage even at small logo sizes.
    p = cv2.resize(a, (width, h), interpolation=cv2.INTER_AREA)
    p = cv2.addWeighted(p, 1.18, cv2.GaussianBlur(p, (3, 3), 0.76), -0.18, 0)
    p[:, :, :3] = np.minimum(p[:, :, :3], p[:, :, 3:])
    return image(p)


def draw_brand(c, i, x, y, side, op=1):
    if op <= 0.001 or side < 1:
        return
    w = round(side * [1.03, 1.29, 1, 1.19, 0.97][i])
    factor = max(1, round(c.getTotalMatrix().getScaleX()))
    im = prepared(i, w * factor)
    px, py = x - w * 0.5, y - im.height() * 0.5 / factor
    if x % 1 == 0 and y % 1 == 0:
        px, py = round(px), round(py)
    drawim(c, im, px, py, w, im.height() / factor, op)
