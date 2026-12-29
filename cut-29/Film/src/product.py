"""Title, three recordings, and the languages that share one speech model."""

from functools import lru_cache

import numpy as np
import skia as sk
import soundfile as sf
from draw import cross, grad, ink, mix, mono, ramp, rect, spot, ss, stroke, trans, typ
from press import (
    BLUE,
    INK,
    MUTED,
    PAPER,
    WHITE,
    arrive,
    between,
    caption,
    facew,
    info,
    lockup,
    setline,
    sign,
    squeeze,
    unmask,
)
from soundprint import emblem, etching
from timecode import BEAT, clips, voices


def title(c, d, b):
    tall = d.tall
    x = 78 if tall else 136
    width = d.layout(365, 349)
    unlock = squeeze(b, 19.96, 21.14, 2.13)
    exit = between(b, 25.15, 25.94)
    x0, y0 = d.layout(120, 78), d.layout(112, 129)
    logo_end = d.layout(275, 305)
    # Lock the logo in the same position as in the following listening view.
    end_w = mix(width, logo_end, exit)
    end_x = mix(x, x0, exit) + end_w * 0.5
    end_y = mix(d.layout(150, 134), y0, exit)
    lockup(
        c,
        mix(d.cx, end_x, unlock),
        mix(d.cy, end_y, unlock),
        mix(d.layout(834, 794), end_w, unlock),
        1,
        INK,
        cross(BLUE, INK, unlock),
    )
    fade = 1 - ss(b, 25.074, 25.496)
    mv = 105 * ss(b, 25.05, 25.92)
    if not tall:
        for j, s in enumerate(["State-of-the-art", "pronunciation", "scoring."]):
            unmask(
                c,
                s,
                x - 7 - mv,
                379 + j * 132,
                133,
                arrive(b, 20.57 + 0.202 * j, 21.46 + 0.202 * j),
                INK,
                fade,
                500,
                -0.056,
                0,
                0.58,
            )
        for j, s in enumerate(["On device, open source,", "and in 35 languages."]):
            setline(
                c,
                s,
                x - 1 - mv,
                860 + 75 * j,
                64,
                b,
                21.45 + 0.54 * j,
                0x43464C,
                0.60,
                0.27,
                fade,
                420,
                -0.04,
                0,
                0.34,
            )
        bx, by, bh = 1501, 540, 854
    else:
        for j, s in enumerate(["State-of-the-art", "pronunciation", "scoring."]):
            unmask(
                c,
                s,
                x - 5 - mv,
                641 + 111 * j,
                109,
                arrive(b, 20.57 + 0.202 * j, 21.46 + 0.202 * j),
                INK,
                fade,
                500,
                -0.054,
                0,
                0.56,
            )
        for j, s in enumerate(["On device, open source,", "and in 35 languages."]):
            setline(
                c,
                s,
                x - mv,
                1088 + 83 * j,
                68,
                b,
                21.45 + 0.54 * j,
                0x43464C,
                0.60,
                0.27,
                fade,
                420,
                -0.038,
                0,
                0.34,
            )
        bx, by, bh = 860, 302, 435
    if b > 20.31 and b < 26:
        # Each square closes to a horizontal slit at the height of the next sound.
        dt = 0.43 * (b - 20.6)
        q = between(b, 25.08, 25.995)
        x = mix(bx, d.cx, q)
        y = mix(by, voice_pos(d)[0], q)
        if q < 0.999:
            c.save()
            c.translate(x, y)
            c.scale(1 + 0.55 * q, 1 - 0.991 * q)
            emblem(c, 0, 0, bh, dt, ramp(b, 20.32, 21.64))
            c.restore()
    if b > 25.21:
        multi(c, d, b, True)


@lru_cache(4)
def voice_signal(i):
    _b, key, a, e, _s, _lang = voices[i]
    x, sr = sf.read("assets/" + key + ".wav")
    x = x[round(a * sr) : round(e * sr)]
    signal = np.array([np.sqrt(np.mean(u * u)) for u in np.array_split(x, 97)])
    return (signal / signal.max()) ** 0.9


def voice_pos(d):
    return d.layout((430, 1278, 183), (492, 901, 206))


def spoken(c, d, b, i, alpha):
    st, key, _a, _e, s, language = voices[i]
    elapsed = (b - st) * BEAT
    dx = d.layout(120, 78)
    dy = d.layout(112, 129)
    delay = st - 0.48
    f = arrive(b, delay, st + 0.10)
    o = f * alpha
    info(c, language, d.w - dx, dy + 22 * (1 - f), d.layout(40, 43), INK, o, 1)
    z = d.layout(138, 113) if i == 0 else d.layout(138, 126)
    y = d.layout(760, 882)
    ft = 420 if i == 0 else "cjk"
    k = -0.042 if i == 0 else -0.040
    phrase = s.replace(" ", "") if key == "ja" else s
    _, wd, loc = typ(phrase, z, ft, k)
    caption(c, phrase, d.cx, y + z * (1 - f) * 0.35, z, INK, o, ft, k)
    offset = 0
    for j, word in enumerate(clips[key]["output"]["words"]):
        label = word["text"]
        ix = phrase.index(label, offset)
        offset = ix + len(label)
        px = d.cx - wd / 2 + loc[ix] + facew(label, z, ft, k) * 0.5
        u = arrive(elapsed, word["start"] - 0.022, word["start"] + 0.153)
        mono(
            c,
            format(word["prob"], ".2f"),
            px,
            y + d.layout(147, 151) + 18 * (1 - u),
            d.layout(57, 60),
            BLUE,
            u * o,
            0.5,
            -0.046,
        )


def multi(c, d, b, join=False):
    i = 0 if b < 28.61 else 1 if b < 31.61 else 2
    st, _key, a, e, _s, _language = voices[i]
    elapsed = (b - st) * BEAT
    p = ramp(elapsed / (e - a))
    y, w, h = voice_pos(d)
    amp = voice_signal(i)
    n = len(amp)
    end = between(b, 34.50, 35.41)
    if not join:
        x0, y0 = d.layout(120, 78), d.layout(112, 129)
        logo_end = d.layout(275, 305)
        sign(c, x0 + logo_end / 2, y0, logo_end, INK, 1 - ss(b, 34.29, 34.77))
    col = [BLUE, INK, 0xD74624][i]
    dtick = w / n
    ghost = 0xD5D6D3
    incoming = voice_signal((i - 1) % 3)
    tail = ss(b, st + 2.15, st + 2.52)
    grow = between(b, st - 0.5, st + 0.026)
    if i > 0 and b < st + 0.026:
        amp = mix(incoming, amp, grow)
    else:
        grow = 1
    for j, mag in enumerate(amp):
        u = (j + 0.5) / n
        wave = ramp(b, 25.53 + abs(u - 0.5) * 0.34, 26.10 + abs(u - 0.5) * 0.08) if i == 0 else 1
        bar_x = d.cx + (u - 0.5) * w
        lift = (0.23 * dtick + h * mag) * between(wave, 0, 1)
        h0 = lift * (1 - end)
        if h0 < 0.001:
            continue
        k = cross(ghost, col, ss(p, u - 0.01, u))
        if grow < 1:
            k = cross(cross([BLUE, INK][i - 1], ghost, 0.33), k, grow)
        k = cross(k, ghost, 0.33 * tail)
        bar_w = dtick * d.layout(0.70, 0.73)
        rect(c, bar_x - bar_w / 2, y - h0, bar_w, 2 * h0, k, 1 - end)
    if b > st - 0.48:
        spoken(c, d, b, i, 1 - tail)


# Separate language names for each font. The row order is the same on both
# screens. The ten core languages sit in the middle, eight others run off the edges.
upper = [
    ("Türkçe", 420),
    ("Nederlands", 420),
    ("한국어", "cjk"),
    ("Français", 420),
    ("English", 420),
    ("Italiano", 420),
    ("中文", "cjk"),
    ("Polski", 420),
    ("Svenska", 420),
]
lower = [
    ("Kiswahili", 420),
    ("Čeština", 420),
    ("Русский", 420),
    ("Deutsch", 420),
    ("日本語", "cjk"),
    ("Español", 420),
    ("Português", 420),
    ("Українська", 420),
    ("Suomi", 420),
]


def ribbon(c, d, b, data, y, reverse=False, op=1):
    z = d.layout(72, 77)
    gap = d.layout(114, 98)
    w = [facew(s, z, ft, -0.036) for s, ft in data]
    m = sum(w) + gap * (len(w) - 1)
    k = ramp(b, 34.55, 40.22)
    start = d.cx - m * 0.5 + d.layout(196, 704) * (0.5 - k) * (1 if not reverse else -1) * 2
    c.save()
    c.clipRect(sk.Rect.MakeXYWH(0, y - z, d.w, z * 2))
    for i, ((s, ft), v) in enumerate(zip(data, w)):
        q = arrive(b, 34.78 + 0.091 * i, 35.64 + 0.091 * i)
        x = start + 0.5 * v
        caption(c, s, x, y + (1 - q) * (68 if reverse else -68), z, 0x60636B, q * op, ft, -0.036)
        start += v + gap
    c.restore()
    if op <= 0:
        return
    for x_, sgn in [(0, 1), (d.w, -1)]:
        grad(
            c,
            (x_, 0),
            (x_ + sgn * d.layout(194, 120), 0),
            [PAPER, (PAPER, 0.0)],
            rect=(min(x_, x_ + sgn * 260), y - z, 260, 2 * z),
        )


def model(c, d, b):
    if b < 35.41:
        multi(c, d, b)
    o = 1 - ss(b, 39.23, 39.73)
    for j, row in enumerate([upper, lower]):
        ribbon(c, d, b, row, d.layout(143, 182) if j == 0 else d.layout(938, 1168), bool(j), o)
    y = d.cy
    k = ss(b, 39.24, 39.77)
    z = d.layout(303, 274)
    headline = "31 MB"
    _, w, offset = typ(headline, z, 500, -0.073)
    word = "One model for 35 languages."
    for i, ch in enumerate(headline):
        t = 34.93 + 0.078 * i
        u = arrive(b, t, t + 1.19)
        unmask(
            c,
            ch,
            d.cx - w * 0.5 + offset[i],
            y - d.layout(60, 67) - k * 76,
            z,
            u,
            INK,
            o,
            500,
            0,
            0,
            0.79,
        )
    setline(
        c,
        word,
        d.cx,
        y + d.layout(163, 155) - k * 76,
        d.layout(78, 65),
        b,
        35.72,
        BLUE,
        0.69,
        0.43,
        o,
        500,
        -0.042,
        0.5,
        0.42,
    )


def airplane(c, x, y, size, col=WHITE, op=1):
    c.save()
    c.translate(x, y)
    c.scale(size / 36, size / 36)
    outline = sk.Path()
    outline.moveTo(-17, -1.6)
    for u, v in [
        (-17, -8),
        (-14.4, -8),
        (-10.45, -2.4),
        (-2.4, -2.4),
        (-10.6, -16.9),
        (-6.65, -16.9),
        (5.61, -2.45),
        (13.95, -2.45),
    ]:
        outline.lineTo(u, v)
    outline.cubicTo(19.56, -2.34, 19.56, 2.34, 13.95, 2.45)
    for u, v in [
        (5.61, 2.45),
        (-6.65, 16.9),
        (-10.6, 16.9),
        (-2.4, 2.4),
        (-10.45, 2.4),
        (-14.4, 8),
        (-17, 8),
        (-17, 1.6),
    ]:
        outline.lineTo(u, v)
    outline.close()
    c.drawPath(outline, ink(col, op))
    c.restore()


def dial(c, x, y, d, on, opacity=1):
    w = 1.689 * d
    r = d * 0.5
    rect(c, x - w * 0.5, y - r, w, d, cross(0xC4C6CC, 0x2BCC59, on), opacity, r)
    xx = x + (on - 0.5) * (w - d)
    for a, b, dy in [(0.17, 0.055, 0.04), (0.25, 0.012, 0.008)]:
        p = ink(0x111721, a * opacity)
        p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle, d * b))
        c.drawCircle(xx, y + d * dy, d * 0.428, p)
    spot(c, xx, y, d * 0.434, WHITE, opacity)


def mode_ui(c, d, b):
    from listener import desktop

    desktop(c, d, 1.15 - 0.139 * ss(b, 39, 45.6))
    grad(c, (0, 0), (0, d.h), [(0x0A2147, 0.02), (0x001332, 0.51), (0x032145, 0.25)])
    pop = arrive(b, 39.75, 40.52)
    switch = squeeze(b, 39.06, 40.36, 2.2)
    compress = squeeze(b, 41.87, 43.11)
    tx = d.cx
    py = mix(d.cy, d.layout(245, 319), compress)
    sz = d.layout(1.36, 1.012) * (1 - 0.41 * compress)
    travel = ss(b, 44.91, 45.82)
    # The OS switch is just one control. No device frame or additional chrome.
    trans(c, tx, py - 186 * travel, sz, 0, 0)
    a = ss(pop, 0, 0.39) * (1 - ss(travel, 0.06, 0.7))
    w = mix((d.w + 74) / sz, 894, switch)
    h = mix((d.h + 74) / sz, 204, switch)
    plate = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(-w / 2, -h / 2, w, h), 61 * switch, 61 * switch)
    if b < 45.67:
        for blur, dy, p in [(34, 19, 0.14), (6, 4, 0.074)]:
            shade = ink(0x122446, ss(switch, 0.36, 0.89) * p * (1 - travel))
            shade.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle, blur))
            c.save()
            c.translate(0, dy)
            c.drawRRect(plate, shade)
            c.restore()
        c.drawRRect(
            plate,
            ink(
                cross(PAPER, 0xFBFBFC, ss(switch, 0.57, 1)),
                (1 - 0.045 * switch) * (1 - ss(travel, 0.06, 0.7)),
            ),
        )
        outline = stroke(WHITE, 2.3, a * 0.69)
        c.drawRRect(plate, outline)
        if b < 39.85:
            c.save()
            c.clipRRect(plate, True)
            c.scale((1 - 0.27 * switch) / sz, (1 - 0.27 * switch) / sz)
            c.translate(-d.cx, -d.cy)
            model(c, d, b)
            c.restore()
        rect(c, -392, -54, 108, 108, 0xFF9126, a, 26)
        airplane(c, -338, 0, 76, WHITE, a)
        caption(c, "Airplane Mode", -246, 0, 63, INK, a, 500, -0.041, 0)
        z = between(b, 41.046, 41.54)
        touch = ss(b, 40.89, 41.18) * (1 - ss(b, 41.18, 41.63))
        ts = 1 - touch * 0.046
        trans(c, 305, 0, ts)
        dial(c, 305, 0, 99, z, a)
        c.restore()
        tap = arrive(b, 41.032, 41.63)
        if 0 < tap < 1:
            c.drawCircle(
                270, 0, 43 + 72 * tap, stroke(WHITE, 3, a * ss(tap, 0, 0.15) * (1 - tap) * 0.64)
            )
    c.restore()


def offline(c, d, b):
    if b < 46.09:
        mode_ui(c, d, b)
    if b > 41.99:
        # Let the benchmark take the foreground as the settings row recedes.
        a = 1 - ss(b, 45.10, 45.79)
        yy = d.layout(620, 722) - 79 * (1 - a)
        setline(
            c,
            "It runs offline.",
            d.cx,
            yy,
            d.layout(137, 114),
            b,
            42.08,
            WHITE,
            0.77,
            0.24,
            a,
            500,
            -0.057,
        )
        setline(
            c,
            "Even on a phone CPU.",
            d.cx,
            yy + d.layout(161, 146),
            d.layout(79, 71),
            b,
            42.65,
            WHITE,
            0.65,
            0.26,
            a,
            420,
            -0.041,
        )
        shutter = between(b, 45.06, 46.09)
        y = d.cy
        rect(c, 0, 0, d.w, shutter * (y + 1), PAPER)
        rect(c, 0, d.h - shutter * (y + 1), d.w, shutter * (y + 1), PAPER)


def time_trials(c, d, b):
    # The curtain closes on the switches and the join becomes a sound print.
    if b < 46.09:
        offline(c, d, b)
    if b < 45.77:
        return
    a = arrive(b, 45.84, 47.56)
    leave = between(b, 52.94, 53.68)
    rise = between(b, 45.77, 46.97)
    left = d.layout(507, 540)
    right = d.layout(1413, 540)
    ny = d.layout(455, 401)
    span = d.layout(305, 242)
    label = d.layout(64, 59)
    cap = d.layout(93, 74)
    vanish = ss(b, 52.94, 53.52)
    y0 = d.layout(193, 147)
    setline(
        c,
        "Faster than real time",
        d.cx,
        y0 - 78 * leave,
        cap,
        b,
        46.15,
        INK,
        0.79,
        0.29,
        1 - vanish,
        500,
        -0.049,
    )
    for i, (cx, n, name) in enumerate(
        ((left, 97, "One recording at a time"), (right, 327, "Many at once"))
    ):
        t = 46.78 + i * 0.672
        q = arrive(b, t, t + 0.976)
        dy = d.layout(0, 370) * i
        y = ny + dy + (1 - q) * 52 - leave * 71
        if q > 0:
            label_y = y + d.layout(225, 176)
            # Keep real values intact on every frame, even in the motion masks.
            reel(c, cx, y, str(n) + "×", span, b, t, BLUE, q * (1 - vanish))
            unmask(
                c,
                name,
                cx,
                label_y,
                label,
                arrive(b, t + 0.15, t + 1.12),
                INK,
                1 - vanish,
                420,
                -0.044,
                0.5,
                0.39,
            )
    setline(
        c,
        "On an M3 Pro laptop, without a GPU",
        d.cx,
        d.layout(812, 1105) - 71 * leave,
        d.layout(50, 47),
        b,
        48.02,
        MUTED,
        0.66,
        0.26,
        1 - vanish,
        420,
        -0.036,
    )
    if b < 54.02:
        tm = -0.19 + (b - 45.78) * 0.72
        y = mix(d.cy, d.layout(1047, 1376), a)
        w = d.layout(2840, 1850)
        h = d.layout(389, 310)
        u = squeeze(b, 53.16, 54.01, 1.83)
        yy = mix(y, d.layout(420, 537), u)
        etching(
            c,
            tm,
            d.cx,
            yy,
            mix(w, 72, u),
            h,
            op=1 - ss(b, 53.65, 54.00),
            form=3,
            density=58,
            power=rise * (1 - 0.89 * u),
        )


def reel(c, x, y, s, z, b, t, color=BLUE, alpha=1):
    spacing = -0.064
    _, w, p = typ(s, z, 500, spacing)
    for j, ch in enumerate(s):
        left = x - 0.5 * w + p[j]
        if ch in "×+,":
            caption(c, ch, left, y, z, color, alpha, 500, 0, 0)
            continue
        start = t + j * 0.145
        ang = arrive(b, start, start + 1.14)
        unmask(c, ch, left, y, z, ang, color, alpha, 500, 0, 0, 0.711)


def scope(c, d, b):
    if b < 26:
        title(c, d, b)
    elif b < 34.50:
        multi(c, d, b)
    elif b < 39.06:
        model(c, d, b)
    else:
        time_trials(c, d, b)
