"""A file opens onto the recorded voice. Each graphic returns in the last bar."""

import math as m
from functools import lru_cache

import skia as sk
from draw import (
    crop,
    cross,
    drawim,
    gate,
    grad,
    ink,
    line,
    mix,
    mono,
    ramp,
    rect,
    ss,
    stroke,
    trans,
    typ,
)
from press import (
    BLUE,
    EMBER,
    INK,
    MUTED,
    PAPER,
    WHITE,
    arrive,
    between,
    caption,
    facew,
    lockup,
    setline,
    sign,
    squeeze,
)
from recording import draw_wave, spectrum, thumbnail
from soundprint import etching
from timecode import (
    BEAT,
    answer,
    credit_beat,
    drop_letter,
    en_take,
    english,
    focus_letter,
)


@lru_cache(1)
def alpine():
    return sk.Image.open("assets/Alpine.png").withDefaultMipmaps()


def desktop(c, d, z=1, dy=0):
    im = alpine()
    w = im.width()
    h = im.height()
    s = max(d.w / w, d.h / h) * z
    drawim(c, im, d.cx - w * s * 0.5, d.cy - h * s * 0.5 + dy, w * s, h * s)


def pointer(c, x, y, size, down=0, alpha=1):
    if alpha < 0.001:
        return
    c.save()
    c.translate(x, y)
    s = (1 - 0.115 * down) * size
    c.scale(s, s)
    p = sk.Path()
    p.moveTo(0, 0)
    for a, b in [
        (0, 20),
        (5.02, 15.26),
        (8.43, 23.38),
        (12.12, 21.76),
        (8.72, 13.94),
        (15.72, 13.65),
    ]:
        p.lineTo(a, b)
    p.close()
    q = ink(INK, 0.40 * alpha)
    q.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle, 1.58))
    c.translate(0, 2)
    c.drawPath(p, q)
    c.translate(0, -2)
    s = stroke(WHITE, 2.11, alpha)
    s.setStrokeJoin(sk.Paint.kRound_Join)
    c.drawPath(p, s)
    c.drawPath(p, ink(0x090B0C, alpha))
    c.restore()


def paperclip(c, x, y, w, h, t, shadow=0):
    """The picture is the sheet of paper, with a circular tangent at the fold."""
    r = min(w * 0.145, 36 + 54 * (1 - t))
    f = min(w * 0.32, h * 0.25, 77) * ss(t, 0.18, 0.89)
    r = min(r, (h - f) / 2)
    a, e = x - w * 0.5, x + w * 0.5
    v, s = y - h * 0.5, y + h * 0.5
    p = sk.Path()
    p.moveTo(a, v + r)
    p.quadTo(a, v, a + r, v)
    if f > 1:
        p.lineTo(e - f - 6, v)
        p.quadTo(e - f, v, e - f + 4, v + 4)
        p.lineTo(e - 4, v + f - 4)
        p.quadTo(e, v + f, e, v + f + 6)
    else:
        p.lineTo(e - r, v)
        p.quadTo(e, v, e, v + r)
    p.lineTo(e, s - r)
    p.quadTo(e, s, e - r, s)
    p.lineTo(a + r, s)
    p.quadTo(a, s, a, s - r)
    p.close()
    if shadow > 0.01:
        for b, k, dy in ((19, 0.30, 17), (4, 0.13, 3)):
            g = ink(0x0E1B32, k * shadow)
            g.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle, b))
            c.save()
            c.translate(0, dy)
            c.drawPath(p, g)
            c.restore()
    c.drawPath(p, ink(cross(PAPER, WHITE, ss(t, 0.47, 1))))
    c.save()
    c.clipPath(p, doAntiAlias=True)
    if f > 2:
        r = f * 0.245
        a = sk.Path()
        a.moveTo(e - f, v)
        a.lineTo(e - f, v + f - r)
        a.quadTo(e - f, v + f, e - f + r, v + f)
        a.lineTo(e, v + f)
        a.close()
        a.close()
        c.save()
        c.clipPath(a, doAntiAlias=True)
        grad(c, (e - f, v), (e - f, v + f), [0xF3F4F7, 0xD5D9E0])
        c.restore()


def desk(c, d, b):
    cw = d.cx
    ch = d.cy
    close = squeeze(b, 2.25, 3.86, 2.3)
    a = between(b, 2.43, 3.36)
    leave = between(b, 2.39, 2.98)
    down = max(gate(b, 4.12, 4.37, 0.115), gate(b, 4.43, 4.72, 0.118))
    enter = squeeze(b, 4.51, 5.82, 2.43)
    file_scale = (1 - 0.043 * down) * mix(1.025, 1, ss(b, 3.35, 4.28))
    cy = mix(ch, ch - 61, close)
    cy = mix(cy, target_wave(d)[0], enter)
    width = mix(d.w + 250, 228 * file_scale, close)
    height = mix(d.h + 240, 293 * file_scale, close)
    if close > 0.002 and enter < 0.98:
        desktop(c, d, 1.068 - 0.068 * ss(b, 2.75, 4.75) + 0.12 * enter)
    if 4.168 < b < 5.16:
        rect(c, cw - 158, cy - 175, 316, 352, 0x0C1E30, 0.305 * (1 - ss(enter, 0, 0.18)), 23)
    if enter < 0.98:
        # Drive the zoom in the space of the file, keeping the waveform centred.
        trans(c, cw, cy, 1 + (d.layout(9.25, 5.5) - 1) * enter**1.52)
        paperclip(c, cw, cy, width, height, close, ss(close, 0.19, 0.88) * (1 - ss(enter, 0, 0.4)))
        if close < 1 and enter == 0:
            intro_text(c, d, b, 1 - leave)
            envelope = 1 - ss(close, 0.48, 0.8)
            if envelope > 0:
                t = 1.058 + 0.51 * b
                for flip in [1, -1]:
                    c.save()
                    c.translate(cw, cy)
                    c.scale(flip, flip)
                    # Each border meets the central line as the page closes.
                    yy = (ch - d.layout(23, 62)) * (1 - 0.95 * a)
                    xx = d.layout(305, 163) * (1 - a)
                    ew = mix(d.layout(2810, 2020), 154, a)
                    eh = mix(d.layout(486, 584), 60, a)
                    etching(c, t, xx, yy, ew, eh, op=envelope, form=1, density=68)
                    c.restore()
        q = ss(close, 0.694, 0.965) * (1 - ss(enter, 0.10, 0.56))
        if q > 0:
            draw_wave(
                c,
                cw,
                cy,
                165 * file_scale,
                46 * (1 - enter * 0.82) * file_scale,
                thumbnail,
                BLUE,
                q,
            )
        caption(
            c,
            "WAV",
            cw,
            cy + 103 * file_scale,
            23.5 * file_scale,
            0x8F929A,
            ss(close, 0.83, 1) * (1 - ss(enter, 0.06, 0.26)),
            580,
            0.041,
        )
        c.restore()  # sheet
        alpha = ss(close, 0.78, 1) * (1 - ss(enter, 0.03, 0.26))
        if b >= 4.168:
            rect(c, cw - 101, cy + 192, 202, 60, 0x1A60D9, alpha, 11)
        else:
            caption(c, "float.wav", cw, cy + 224, 42, INK, 0.46 * alpha, 500, -0.029)
        caption(c, "float.wav", cw, cy + 221, 42, WHITE, alpha, 500, -0.029)
        c.restore()
    if enter > 0:
        rect(c, -0.5, -0.5, d.w + 1, d.h + 1, PAPER, ss(enter, 0.22, 0.72))
        _v, w, h = target_wave(d)
        draw_wave(
            c,
            cw,
            cy,
            mix(165, w, enter),
            mix(42, h, enter),
            spectrum,
            cross(BLUE, 0xC7C9CB, enter),
            ss(enter, 0.19, 0.65),
        )
    if b > 3.04 and b < 5.35:
        u = arrive(b, 3.09, 4.46)
        sx = 62 + (d.cx + 66) * (1 - u) + 145 * enter
        sy = 44 + 426 * (1 - u) + 38 * m.sin(m.pi * u) + 174 * enter
        pointer(c, cw + sx, ch - 61 + sy, 3.05 + enter, down, 1 - ss(b, 4.54, 5.17))


def intro_text(c, d, b, op):
    if op <= 0:
        return
    z = d.layout(140, 116)
    c.save()
    zoom = 1 - 0.046 * ss(b, 0, 2.85) - 0.16 * ss(b, 2.33, 3.18)
    c.translate(d.cx, d.cy - 16)
    c.scale(zoom, zoom)
    caption(c, "Can you hear", 0, -0.533 * z, z, INK, op, 500, -0.054)
    caption(c, "what’s missing?", 0, 0.536 * z, z, INK, op, 500, -0.054)
    c.restore()


def target_wave(d):
    return (392, 1574, 163) if not d.tall else (413, 922, 171)


@lru_cache(2)
def transcript(d):
    """Regroup only at word boundaries for the taller feed."""
    z = d.layout(99, 94)
    rows = [(0, 8, 692)] if not d.tall else [(0, 4, 754), (4, 8, 991)]
    runs = []
    for start, stop, y in rows:
        sizes = [facew(w["text"], z, 420, -0.039) for w in english[start:stop]]
        gap = d.layout(31, 35)
        left = d.cx - (sum(sizes) + gap * (len(sizes) - 1)) * 0.5
        for idx, v in enumerate(sizes, start):
            word = english[idx]
            runs.append((word["text"], word["start"], word["prob"], left + v * 0.5, y, z))
            left += v + gap
    return runs


def letterform(d):
    return d.cx, d.layout(390, 480), d.layout(337, 323)


def missing(c, x, y, z, missing_amt, warn=1, alpha=1, clr=INK, cue=BLUE, opdash=1, letter_op=1):
    """The L falls through the baseline. Leave its position standing empty."""
    word = "float"
    _, wd, loc = typ(word, z, 420, -0.039)
    floor = y + 0.353 * z
    left = x - 0.5 * wd
    centre = left + loc[1] + 0.136 * z
    length = 0.36 * z
    thickness = z * 0.0435
    offset = z * 0.081 * missing_amt
    for i, ch in enumerate(word):
        xx = left + loc[i]
        if i == 1:
            if missing_amt < 1 and alpha > 0 and letter_op > 0:
                crop(c, xx - z * 0.03, y - z * 0.57, z * 0.4, z * 0.923 + 0.5)
                caption(
                    c,
                    ch,
                    xx,
                    y + z * 0.771 * missing_amt,
                    z,
                    cross(clr, cue, warn),
                    alpha * letter_op,
                    420,
                    0,
                    0,
                )
                c.restore()
        else:
            caption(c, ch, xx + (-offset if i == 0 else offset), y, z, clr, alpha, 420, 0, 0)
    l = length * ss(missing_amt, 0.12, 0.98)
    if opdash and l > 0:
        rect(c, centre - l / 2, floor - thickness * 0.5, l, thickness, cue, opdash)
    return centre, floor, length, thickness


def label_track(c, d, file, alpha):
    x = d.layout(120, 78)
    y = d.layout(112, 129)
    w = d.layout(275, 305)
    sign(c, x + w * 0.5, y, w, INK, alpha)
    mono(c, file, d.w - x, y, d.layout(32, 35), MUTED, alpha, 1, -0.034)


def playback(c, d, b):
    if b < 5.82:
        desk(c, d, b)
    if b < 5.20:
        return
    u = (b - en_take) * BEAT
    aim = squeeze(b, 10.25, 11.67, 2.17)
    mute = ss(b, 10.23, 11.03)
    if aim < 1:
        t = ss(b, 5.24, 5.93) * (1 - mute)
        label_track(c, d, "float.wav", t)
        if b >= 5.82:
            y, w, h = target_wave(d)
            pos = ramp(u, 0.58, 2.64)
            v = 1 - ss(b, 10.27, 10.96)
            if v > 0:
                trans(c, d.cx - 0.6 * aim * d.w, y - 321 * aim, 1 + 0.92 * aim, d.cx, y)
                draw_wave(c, d.cx, y, w, h, spectrum, 0xC7C9CB, v, pos)
                q0 = ss(u, 0.605, 0.695) * (1 - ss(u, 2.558, 2.645))
                x = d.cx + w * (pos - 0.5)
                line(c, x, y - h - 35, x, y + h + 35, BLUE, q0 * v, 2.55)
                c.restore()
        base = transcript(d)
        _, _, _, x0, y0, z0 = base[-1]
        px, py, pz = letterform(d)
        # Frame the last word; the other words move with the same camera.
        cx = mix(x0, px, aim)
        cy = mix(y0, py, aim)
        sc = mix(1, pz / z0, aim)
        for i, (word, st, prob, xx, yy, z) in enumerate(base):
            x = cx + (xx - x0) * sc
            y = cy + (yy - y0) * sc
            a = arrive(b, 5.17 + 0.041 * i, 5.81 + 0.041 * i)
            y += z * 0.32 * (1 - a)
            col = cross(0xBCBEBB, INK, ss(u, st - 0.035, st + 0.015))
            if i < 7:
                caption(c, word, x, y, z * sc, col, a * (1 - mute), 420, -0.039)
            else:
                missing(c, x, y, z * sc, 0, ss(b, focus_letter - 0.21, focus_letter + 0.08), a, col)
            v = arrive(u, st - 0.029, st + 0.103)
            last = ss(b, 10.76, 11.47) if i == 7 else mute
            q = v * (1 - last)
            if q > 0:
                mono(
                    c,
                    f"{prob:.2f}",
                    x,
                    y + sc * (z * 0.96 + 11 * (1 - v)),
                    z * 0.403 * sc,
                    EMBER if i == 7 else BLUE,
                    q,
                    0.5,
                    -0.041,
                )
    else:
        x, y, z = letterform(d)
        k = between(b, drop_letter - 0.169, drop_letter + 0.224)
        out = ss(b, 17.09, 17.83)
        centre, floor, L, H = missing(c, x, y, z, k, 1, 1 - out, opdash=(b < 17.28))
        z1 = d.layout(90, 88)
        z2 = d.layout(70, 68)
        setline(
            c,
            "One missing L.",
            x,
            d.layout(702, 854) - out * 19,
            z1,
            b,
            answer,
            INK,
            0.68,
            0.18,
            1 - out,
            500,
            -0.045,
            offset=0.35,
        )
        setline(
            c,
            "Pronunciada catches it.",
            x,
            d.layout(816, 971) - out * 19,
            z2,
            b,
            credit_beat,
            MUTED,
            0.68,
            0.17,
            1 - out,
            420,
            -0.039,
            offset=0.40,
        )
        if b >= 17.28:
            assemble(c, d, b, centre, floor, L, H)


def assemble(c, d, b, centre, floor, L, H):
    """A little survivor of the word becomes the three squares of the logo."""
    w = d.layout(834, 794)
    z = w * 350 / 6677.0
    open = squeeze(b, 18.51, 19.91, 2.32)
    if b >= 18.51:
        lockup(c, d.cx, d.cy, w, open)
        return
    for i in range(3):
        to = squeeze(b, 17.28 + i * 0.061, 18.35 + i * 0.061, 1.93)
        dx = (0.5 if i == 1 else -0.5) * z
        dy = (i - 1) * z
        cw = mix(L / 3, z, to)
        ch = mix(H, z, to)
        # The pair trades places around the central square without crossing.
        x = mix(centre + (i - 1) * L / 3, d.cx + dx, to)
        y = mix(floor, d.cy + dy, to)
        y += (i - 1) * m.sin(to * m.pi) * 54
        rect(c, x - 0.5 * cw, y - 0.5 * ch, cw + 0.12, ch + 0.1, BLUE)


def opening(c, d, b):
    if b < 18.50:
        playback(c, d, b)
    else:
        assemble(c, d, b, 0, 0, 0, 0)
