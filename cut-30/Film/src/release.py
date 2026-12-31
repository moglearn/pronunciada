"""Install, adoption and the return of the last consonant in the opening blend."""

import math as m
from functools import lru_cache

import numpy as np
from competition import score
from draw import cross, mix, mono, rect, ss, typ
from listener import missing
from numerals import placement
from press import DUSK, WHITE, arrive, between, cover, lockup, setline, squeeze, unmask
from soundprint import etching
from timecode import PACKAGE, TYPE_B, daily, restore

FROST = 0x9ABBFF
PALE = 0xC2C3CA
ttl = ["Moglearn", "Nihongo Go Academy", "Phonimo"]
ACTS = (96.35, 97.13, 97.91)


def install(c, d, b):
    U = placement(d.tall)
    dx, dy, dw, dh = U.dash
    if b < 83.86:
        score(c, d, b)
    else:
        cover(c, DUSK)
    y = d.cy + d.layout(115, 107)
    s = d.layout(69, 55)
    t = between(b, 83.41, 84.91)
    large = 1 - ss(b, 89.02, 89.67)
    sz = d.layout(153, 126)
    xx = d.cx
    setline(
        c,
        "Open source.",
        xx,
        d.cy - d.layout(100, 116) - 44 * (1 - large),
        sz,
        b,
        83.92,
        WHITE,
        0.74,
        0.204,
        large,
        500,
        -0.055,
    )
    n = sum(ti <= b for ti in TYPE_B)
    _, wd, loc = typ(PACKAGE, s, 460, -0.034)
    x0 = xx - 0.5 * wd
    xt = x0 + loc[n] + 0.315 * s
    if n > 0 and large > 0:
        mono(c, PACKAGE[:n], x0, y - 47 * (1 - large), s, WHITE, large, 0, -0.034)
    if b >= 83.41:
        x = mix(dx, xt, t)
        v = mix(dy, y + 0.38 * s, t)
        w = mix(dw, 0.51 * s, t)
        h = mix(dh, 0.091 * s, t)
        col = cross(WHITE, FROST, t)
        if b > 88.97:
            u = between(b, 88.97, 90.05)
            x = mix(x, d.cx, u)
            v = mix(v, download_row(d), u)
            w = mix(w, d.layout(1323, 924), u)
        if b < 89.97:
            rect(c, x - 0.5 * w, v - 0.5 * h, w, h, col, 1 - ss(b, 89.6, 89.97))


def download_row(d):
    return d.layout(397, 513)


@lru_cache(1)
def counts():
    return np.cumsum([0] + [a["downloads"] for a in daily])


def downloads(c, d, b):
    if b < 89.97:
        install(c, d, b)
    else:
        cover(c, DUSK)
    vals = counts()
    total = len(daily)
    mx = max(v["downloads"] for v in daily)
    span = d.layout(1340, 910)
    tick = span / total
    py = download_row(d)
    vanish = ss(b, 95.15, 95.94)
    for i, row in enumerate(daily):
        start = 89.68 + 0.0463 * i
        j = arrive(b, start, start + 0.84)
        gt = between(b, 95.14 + i * 0.0079, 95.71 + i * 0.0079)
        h = d.layout(249, 290) * row["downloads"] / mx * j
        a = 1 - gt
        x = d.cx + tick * (i - (total - 1) / 2)
        w = tick * 0.791
        u = ss(b, start + 0.12, start + 0.86)
        color = cross(0xF9FAFB, 0x91B1FF, u)
        rect(c, x - 0.5 * w, py - h * a, w, h * a, color, j * a)
    p = ss(b, 89.71, 91.98)
    v = round(np.interp(p, np.linspace(0, 1, len(vals)), vals))
    value = f"{v:,}" if v < 20000 else "20,000+"
    z = d.layout(224, 208)
    yy = d.layout(589, 718)
    unmask(
        c,
        value,
        d.cx,
        yy - 38 * vanish,
        z,
        arrive(b, 89.58, 90.62),
        WHITE,
        1 - vanish,
        500,
        -0.061,
        0.5,
        0.57,
    )
    setline(
        c,
        "PyPI downloads",
        d.cx,
        yy + 184 - 38 * vanish,
        d.layout(86, 83),
        b,
        90.39,
        WHITE,
        0.67,
        0.12,
        1 - vanish,
        420,
        -0.044,
        0.5,
        0.45,
    )
    setline(
        c,
        "in six weeks",
        d.cx,
        yy + 296 - 38 * vanish,
        d.layout(66, 63),
        b,
        90.92,
        PALE,
        0.62,
        0.27,
        1 - vanish,
        420,
        -0.042,
        0.5,
        0.42,
    )


def deployments(c, d, b):
    if b < 96.17:
        downloads(c, d, b)
    else:
        cover(c, DUSK)
    vanish = between(b, 102.23, 103.04)
    y = d.cy - d.layout(307, 348)
    z = d.layout(113, 93)
    setline(
        c,
        "Already live in 3 apps",
        d.cx,
        y - 35 * vanish,
        d.layout(69, 64),
        b,
        95.65,
        PALE,
        0.74,
        0.35,
        1 - vanish,
        420,
        -0.042,
        0.5,
        0.54,
    )
    for i, label in enumerate(ttl):
        on = ACTS[i]
        y0 = d.cy - 96 + i * d.layout(142, 152)
        unmask(
            c,
            label,
            d.cx,
            y0 - 35 * vanish,
            z,
            arrive(b, on, on + 0.81),
            WHITE,
            1 - vanish,
            500,
            -0.050,
            0.5,
            0.56,
        )


def word_box(d):
    return d.cx, d.cy - 10, d.layout(337, 323)


def assembly(c, d, b):
    if b < 103.06:
        deployments(c, d, b)
    else:
        cover(c, DUSK)
    x, y, z = word_box(d)
    opening = ss(b, 102.98, 103.79)
    reappear = between(b, restore - 0.167, restore + 0.231)
    go = ss(b, 107.89, 108.83)
    show = opening * (1 - go)
    keep = between(b, 108.14, 109.22)
    lft, baseline, tape, height = missing(
        c, x, y, z, 1 - reappear, 1, show, WHITE, FROST, b >= 103.90, 1 - ss(b, 107.98, 108.29)
    )
    if b < 103.90:
        for i in range(3):
            a = arrive(b, ACTS[i], ACTS[i] + 0.691)
            k = between(b, 102.15 + i * 0.09, 103.55 + i * 0.09)
            width = mix(30, tape / 3, k)
            h = mix(30, height, k)
            v = mix(d.cy + d.layout(348, 419), baseline, k)
            u = mix(d.cx + (i - 1) * 50, lft + (i - 1) * tape / 3, k)
            tile_w = width * a
            rect(c, u - tile_w / 2, v - h * a * 0.5, tile_w + 0.06, h * a, FROST, a)
    if b > 107.89:
        # The blue ascender becomes the three squares for the last lockup.
        final_w = d.layout(908, 817)
        zt = final_w * 350 / 6677.0
        fx = mix(lft - 0.013 * z, d.cx, keep)
        y = d.cy - d.layout(70, 91)
        fy = mix(d.cy - 10 - 0.057 * z, y, keep)
        if b < 109.26:
            # Start exactly on the stem of the blue lowercase letter.
            # It breaks into thirds before the two outer pieces bend inward.
            lean = between(b, 108.09, 109.11)
            short = between(b, 108.09, 108.92)
            for i in range(3):
                v = (i - 1) * (mix(0.20 * z, zt, keep) + 13 * m.sin(m.pi * lean))
                u = zt * (0.5 if i == 1 else -0.5) * lean
                cw = mix(0.08791 * z, zt, short)
                ch = mix(0.201 * z, zt, short)
                rect(c, fx + u - cw / 2, fy + v - ch / 2, cw, ch, FROST, ss(b, 107.89, 107.98))
        else:
            signoff(c, d, b, final_w, y)


def signoff(c, d, b, w, y):
    q = squeeze(b, 109.39, 110.97, 2.2)
    # Recall the beginning at the edge of the picture. The address stays fixed.
    if b > 110.214:
        for flip in [1, -1]:
            u = arrive(b, 110.23 + 0.32 * flip, 113.34 + 0.25 * flip)
            c.save()
            c.translate(d.cx, d.cy)
            c.scale(flip, flip)
            cx = d.layout(472, 178)
            cy = d.cy + d.layout(33, 19) + 132 * (1 - u)
            if flip == 1:
                cy += d.layout(58, 26)
            tune = 0.855 + 0.201 * (b - 110.2)
            etching(
                c,
                tune,
                cx,
                cy,
                d.layout(2674, 1850),
                d.layout(458, 438),
                form=1,
                density=65,
                op=0.765 * u,
                blend=0.235,
            )
            c.restore()
    lockup(c, d.cx, y, w, q, WHITE, FROST)
    a = arrive(b, 110.75, 111.97)
    mono(c, "by moglearn_", d.cx, y + 170 + 21 * (1 - a), d.layout(54, 51), PALE, a, 0.5, -0.037)
    unmask(
        c,
        "github.com/moglearn/pronunciada",
        d.cx,
        d.h - d.layout(167, 209),
        d.layout(56, 51),
        arrive(b, 111.73, 112.93),
        WHITE,
        1,
        420,
        -0.032,
        0.5,
        0.468,
    )


def finish(c, d, b):
    if b < 89.59:
        install(c, d, b)
    elif b < 95.64:
        downloads(c, d, b)
    else:
        assembly(c, d, b)
