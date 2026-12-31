"""Published pairwise results aggregated for one readable, animated graphic."""

import skia as sk
from draw import cross, grad, ink, line, mark, mix, ramp, rect, ss
from marks import draw_brand
from numerals import numerals, placement
from press import (
    BLUE,
    DUSK,
    INK,
    MUTED,
    PAPER,
    WHITE,
    arrive,
    between,
    caption,
    info,
    setline,
    squeeze,
    unmask,
)
from product import time_trials
from timecode import losses, results
from victory import WINS, products

order = ["Microsoft Azure", "OpenPronounce", "Chivox", "TonePerfect", "Lingolix"]
benchmarks = sorted(products, key=lambda r: order.index(r[0]))
LEVEL = sum(u for _, _, u in benchmarks)
assert WINS == 122 and LEVEL == 41 and losses == 0 and WINS + LEVEL + losses == len(results)


def home(d):
    return (482, 404, 114) if not d.tall else (540, 211, 102)


def rivals(c, d, b, out):
    cx = d.layout(1437, 540)
    cy = d.layout(406, 830)
    v = arrive(b, 55.08, 56.47)
    # Preserve the official identities and keep Azure the focal point.
    satellites = [(1, -217, -79, 89), (4, -217, 79, 92), (2, 217, -79, 91), (3, 217, 79, 89)]
    r = 1 - out
    if v > 0.001 and r > 0.001:
        for i, dx, dy, sz in satellites:
            q = arrive(b, 55.20, 56.84)
            offset = mix(0.71, 1, q)
            draw_brand(
                c,
                i,
                cx + dx * offset,
                cy + dy * offset + 62 * (1 - q) - 48 * out,
                sz * (0.8 + 0.20 * q),
                q * r,
            )
        draw_brand(c, 0, cx, cy + 74 * (1 - v) - 42 * out, 222 * (0.78 + 0.22 * v), v * r)


def duel(c, d, b):
    if b < 54.05:
        time_trials(c, d, b)
    x, y, h = home(d)
    move = squeeze(b, 54.50, 56.12, 2.23)
    fade = ss(b, 61.24, 61.93)
    tx = mix(d.cx, x, move)
    ty = mix(d.layout(420, 537), y, move)
    by = mix(d.layout(637, 730), d.layout(641, 377), move) - 38 * fade
    cx = d.layout(1437, 540)
    cy = d.layout(641, 1036) - 38 * fade
    size = d.layout(80, 79)
    if b < 61.30:
        mark(c, tx, ty, h, BLUE, 1, ramp(b, 53.72, 54.35))
    setline(
        c,
        "Our 31 MB model",
        tx,
        by,
        size,
        b,
        53.97,
        INK,
        0.737,
        0.23,
        1 - fade,
        500,
        -0.05,
        0.5,
        0.51,
    )
    setline(
        c,
        "Pronunciada runs offline",
        x,
        d.layout(760, 478) - 38 * fade,
        d.layout(50, 51),
        b,
        56.26,
        MUTED,
        0.68,
        0.26,
        1 - fade,
        420,
        -0.036,
        0.5,
        0.46,
    )
    setline(
        c,
        "vs.",
        d.cx,
        d.layout(641, 616) - 38 * fade,
        60,
        b,
        55.59,
        MUTED,
        0.63,
        0,
        1 - fade,
        420,
        -0.049,
    )
    rivals(c, d, b, fade)
    setline(
        c,
        "Microsoft Azure",
        cx,
        cy,
        size,
        b,
        55.29,
        INK,
        0.82,
        0.14,
        1 - fade,
        500,
        -0.05,
        0.5,
        0.54,
    )
    setline(
        c,
        "and 4 more providers",
        cx,
        cy + d.layout(119, 106),
        d.layout(50, 51),
        b,
        56.35,
        MUTED,
        0.69,
        0.29,
        1 - fade,
        420,
        -0.036,
        0.5,
        0.46,
    )


def levels(d, i):
    count = benchmarks[i][1]
    if d.tall:
        return (74, 591 + 140 * i, count * 16.623, 19)
    return (652, 438 + 113 * i, count * 8.52, 31)


def bars(c, d, b):
    mx, my, h = home(d)
    z = h / 3.0
    for i in range(5):
        x, y, w, t = levels(d, i)
        ox = mx + (0.5 if i == 2 else -0.5) * z
        oy = my + (-1 if i < 2 else 0 if i == 2 else 1) * z
        u = between(b, 61.30 + i * 0.048, 62.84 + i * 0.11)
        # Start scale at one point per comparison. All five stop on one ruler.
        into = 62.65 + d.layout(0, 0.29) + i * 0.156
        grow = arrive(b, into, into + 1.58)
        left = mix(ox - 0.5 * z, x, u)
        hh = mix(z, t, u)
        cy = mix(oy, y, u)
        rect(c, left, cy - hh / 2, mix(z, w, grow) + 0.024, hh + 0.024, BLUE)


def chart(c, d, b):
    tall = d.tall
    exit = ss(b, 73.38, 73.97)
    op = 1 - exit
    if op <= 0:
        return
    on = d.layout(61.82, 62.26)
    where = "pronunciada.dev/benchmarks"
    if not tall:
        setline(
            c,
            "How often was Pronunciada more accurate?",
            126,
            128,
            77,
            b,
            on,
            INK,
            0.78,
            0.336,
            op,
            500,
            -0.051,
            0,
            0.42,
        )
        info(
            c,
            "163 comparisons on real learner speech",
            130,
            221,
            45,
            MUTED,
            op * ss(b, on + 0.31, on + 0.92),
            0,
        )
        heads = [
            (130, "Opponent", MUTED, 0),
            (555, "Pronunciada wins", BLUE, 0),
            (1310, "Too close to call", MUTED, 0.5),
            (1656, "Opponent wins", MUTED, 0.5),
        ]
        base = 329
        labels = [579, 1310, 1656]
    else:
        setline(
            c,
            "How often was Pronunciada",
            69,
            116,
            74,
            b,
            on,
            INK,
            0.75,
            0.235,
            op,
            500,
            -0.049,
            0,
            0.40,
        )
        setline(
            c,
            "more accurate?",
            69,
            196,
            74,
            b,
            on + 0.113,
            INK,
            0.75,
            0.175,
            op,
            500,
            -0.049,
            0,
            0.40,
        )
        info(
            c,
            "163 comparisons on real learner speech",
            73,
            295,
            45,
            MUTED,
            op * ss(b, on + 0.31, on + 0.92),
            0,
        )
        heads = [
            (74, "Opponent", MUTED, 0),
            (511, "Pronunciada|wins", BLUE, 0.5),
            (733, "Too close|to call", MUTED, 0.5),
            (925, "Opponent|wins", MUTED, 0.5),
        ]
        base = 393
        labels = [511, 733, 925]
    for j, (px, words, col, al) in enumerate(heads):
        lines = words.split("|")
        q = ss(b, on + 0.40 + 0.043 * j, on + 1.08 + 0.043 * j)
        for k, s in enumerate(lines):
            ypos = base + 40 * k - (len(lines) - 1) * 20 + (1 - q) * 12
            caption(c, s, px, ypos, d.layout(38, 35.5), col, q * op, 500, -0.029, al)
    x = d.layout(130, 74)
    y = d.layout(378, 468)
    q = arrive(b, on + 0.39, on + 1.36)
    line(c, x, y, x + (d.w - 2 * x) * q, y, 0xC9CBCD, op, 1.65)
    for i, (name, w, level) in enumerate(benchmarks):
        t = d.layout(62.54, 63.01) + i * 0.156
        h = d.layout(438 + i * 113, 537 + i * 140)
        v = arrive(b, t, t + 0.85)
        caption(c, name, x, h + (1 - v) * 19, d.layout(47, 44), INK, op * v, 420, -0.033, 0)
        for j, (val, px, col) in enumerate(zip([w, level, losses], labels, [BLUE, MUTED, INK])):
            qt = t + 0.103 + j * 0.14
            u = arrive(b, qt, qt + 0.75)
            caption(c, str(val), px, h + (1 - u) * 24, d.layout(57, 55), col, u * op, 500, -0.045)
    info(
        c,
        where,
        x,
        d.layout(1006, 1272),
        d.layout(32, 34),
        MUTED,
        ss(b, on + 1.8, on + 2.52) * op,
        0,
    )


def contest(c, d, b):
    if b < 61.94:
        duel(c, d, b)
    if b < 61.30:
        return
    if b < 74:
        chart(c, d, b)
    if b < 73.64:
        bars(c, d, b)
    else:
        score(c, d, b)


def royal(c, d, amount=1):
    # Maintain the same cobalt as the bars at the top. The slightly deeper
    # lower end keeps white letters readable on bright phone screens.
    grad(
        c,
        (0, -0.02 * d.h),
        (d.w * 0.067, d.h),
        [BLUE, cross(BLUE, 0x1249F8, amount), cross(BLUE, 0x0935D9, amount)],
        [0, 0.44, 1],
    )


def score(c, d, b):
    U = placement(d.tall)
    dx, dy, dw, dh = U.dash
    unroll = between(b, 74.59, 75.31)
    white = cross(PAPER, WHITE, ss(b, 74.23, 75.18))
    lx = mix(0, dx - dw / 2, unroll)
    rx = mix(d.w, dx + dw / 2, unroll)
    u = dy - 0.5 * dh
    e = dy + 0.5 * dh
    if b < 74.94:
        f = [-0.5, u / 2, e, mix(e, d.h, 1 / 3), mix(e, d.h, 2 / 3)]
        z = [u / 2, u, mix(e, d.h, 1 / 3), mix(e, d.h, 2 / 3), d.h + 0.5]
        q = sk.Path()
        for i in range(5):
            x, y, w, h = levels(d, i)
            k = 73.64 + 0.036 * i
            span = between(b, k, k + 0.94)
            height = between(b, k + 0.10, k + 1.14)
            l = mix(x, -2, span)
            r = mix(x + w, d.w + 2, span)
            a = mix(y - h / 2, f[i] - (1 if i not in (0, 2) else 0), height)
            v = mix(y + h / 2, z[i], height)
            q.addRect(sk.Rect.MakeXYWH(l, a, r - l, v - a))
        if b > 74.6:
            q.addRect(sk.Rect.MakeXYWH(-0.5, u - 3, lx + 0.5, dh + 6))
            q.addRect(sk.Rect.MakeXYWH(rx, u - 3, d.w - rx + 0.5, dh + 6))
        c.save()
        c.clipPath(q, doAntiAlias=True)
        royal(c, d, ss(b, 73.68, 74.60))
        c.restore()
    else:
        royal(c, d)
    if b > 74.7:
        amount = ss(b, 82.89, 83.82)
        if amount > 0:
            rect(c, 0, 0, d.w, d.h, DUSK, amount)
        if b < 83.41:
            rect(c, lx, u, rx - lx, dh, white)
    if b < 74.80:
        return
    total_op = 1 - ss(b, 82.88, 83.54)
    if total_op <= 0:
        return
    ty = d.layout(176, 315)
    y = d.layout(799, 858)
    fy = d.layout(916, 988)
    k = ss(b, 82.72, 83.63)
    for j, (x, s) in enumerate([(-317, "Pronunciada"), (d.layout(542, 480), "Opponents")]):
        f = arrive(b, 74.94 + 0.139 * j, 75.90 + 0.139 * j)
        unmask(
            c, s, U.at(x), ty - 64 * k, d.layout(74, 58), f, WHITE, total_op, 500, -0.042, 0.5, 0.48
        )
    # One broad movement, landing together. No outlines or intersecting strokes.
    for j, path in enumerate(numerals(d.tall)):
        start = 75.103 + [0, 0.062, 0.123, 0.24][j]
        f = arrive(b, start, start + 0.941)
        if f > 0:
            c.save()
            c.clipRect(sk.Rect.MakeXYWH(0, dy - U.zoom * 191, d.w, U.zoom * 381.7))
            c.translate(
                (39 if j == 3 else -39) * (1 - f) * U.zoom, (180 * (1 - f) - 72 * k) * U.zoom
            )
            c.drawPath(path, ink(WHITE, ss(f, 0, 0.824) * total_op))
            c.restore()
    unmask(
        c,
        "Statistically significant wins",
        d.cx,
        y - 55 * k,
        d.layout(66, 58),
        arrive(b, 75.66, 76.64),
        WHITE,
        total_op,
        500,
        -0.043,
        0.5,
        0.59,
    )
    unmask(
        c,
        "41 of 163 comparisons were inconclusive.",
        d.cx,
        fy - 58 * k,
        d.layout(47, 43),
        arrive(b, 76.17, 77.06),
        WHITE,
        total_op * 0.87,
        420,
        -0.026,
        0.5,
        0.37,
    )
