"""Keys, detents, tension and the impact. All sounds are generated."""

import numpy as np
from cut_clock import at_beat
from synthesis import (
    PI,
    air,
    band,
    clock,
    env,
    fx,
    hz,
    lp,
    noise,
    norm,
    osc,
    pan,
    peak,
    rr,
)
from synthesis import at as play
from timecode import BEAT, TYPE_B, en_take, english, focus_letter


def at(dst, b, *args):
    play(dst, at_beat(b), *args)


def key(b, level=-21.0, size=1, pan=0, space=False):
    # A carefully damped enclosure with a bright switch and lower body.
    t = clock(0.106)
    r = (0.98 + 0.035 * rr()) * size
    p = (220 if space else 417) * r
    wood = osc(t * p) * 0.71 + osc(t * 2.719 * p) * 0.41 + osc(t * 4.05 * p) * 0.217
    wood *= np.exp(-t * (79 if space else 91))
    body = lp(noise(t), 3650) * np.exp(-83 * t)
    click = band(noise(t), 2850, 12750) * np.exp(-198 * t)
    a = wood + 0.91 * body + 1.19 * click
    btm = band(noise(t), 960, 8200) * np.exp(-122 * t) * env(t, 0.00052, 0.016)
    at(fx, b, peak(a * env(t, 0.00017, 0.023)), level, pan)
    at(fx, b + 0.071 + 0.018 * rr(), peak(btm), level - 6, pan + 0.09)


def grip(b, level=-18.0, size=1, p=0):
    t = clock(0.159)
    x = osc(t * 1177 * size) * 0.33 + osc(t * 717 * size) * 0.35 + osc(t * 343 * size) * 0.49
    x = x * np.exp(-91 * t) + band(noise(t), 1680, 7700) * 0.66 * np.exp(-190 * t)
    at(fx, b, peak(x * env(t, 0.00031, 0.032)), level, p)


def click(b, p=0.15):
    grip(b, -15.14, 0.827, p)
    grip(b + 0.042, -20, 1.31, p + 0.036)
    key(b + 0.018, -16.66, 0.76, p, True)


def pearl(b, n, g=-26, p=0, d=0.15):
    t = clock(d)
    f = hz(n)
    ph = t * f + 0.29 * (1 - np.exp(-115 * t)) - 0.42 * (1 - np.exp(-33 * t))
    y = osc(ph) + 0.157 * osc(ph * 2)
    a = np.exp(-5.87 * t / d) * env(t, 0.0023, 0.017)
    at(fx, b, peak(y * a), g, p)


def impact(b, pitch=38, level=-17, length=1.15):
    t = clock(length)
    f = hz(pitch)
    ph = f * t + 1.35 * (1 - np.exp(-56 * t)) + 0.13 * osc(0.64 * t)
    y = osc(ph) + 0.398 * osc(ph * 2 + 0.14) * np.exp(-2 * t)
    y += 0.18 * osc(ph * 3.007) * np.exp(-12 * t)
    x = np.tanh(1.34 * y) * np.exp(-6.86 * t / length)
    x += 0.235 * lp(noise(t), 3370) * np.exp(-34 * t)
    x *= env(t, 0.0053, 0.07)
    at(fx, b, peak(x), level)
    for i in (1, -1):
        a = noise(t)
        body = norm(band(a, 105, 470), -6.7) * np.exp(-8 * t / length)
        splash = norm(band(a, 3410, 11700), -11.67) * np.exp(-16 * t / length)
        at(air, b, peak((body + splash) * env(t, 0.012, 0.081)), level - 7.32, 0.72 * i)


def traverse(when, d=0.37, dbv=-23, r=1, dark=False, reverse=False):
    # "when" is the centre of the gesture, so picture timing is unambiguous.
    t = clock(d)
    q = t / d
    dbv -= 2.8
    a = noise(t)
    progress = q if not reverse else 1 - q
    x = norm(band(a, 113, 557), -5.64) * (1 - 0.42 * progress)
    x += norm(band(a, 446, 1924), -11.34) * (0.44 + 0.62 * progress)
    x += norm(band(a, 2153, 8674), -15.1 if not dark else -24.21) * progress**1.59
    ph = t * 119 + (79 * rr() + 94) * t**2 / d
    x += osc(ph) * 0.11
    vol = env(t, 0.05, 0.068) * np.exp(-7.96 * np.abs(q - 0.55) ** 1.082)
    y = peak(x * vol)
    play(air, at_beat(when) - 0.55 * d / BEAT, y, dbv, -0.42 * r)
    play(air, at_beat(when) - 0.55 * d / BEAT + 0.031, y, dbv - 0.74, 0.57 * r)


def sweep(b, sec, level=-25, tint=False):
    t = clock(sec)
    a = band(noise(t), 980 if tint else 210, 4480)
    e = np.exp(-5 * t / sec) * env(t, 0.024, 0.04)
    x = a * e
    pan(air, at_beat(b) - sec / BEAT, peak(x[::-1]), level, -0.63, 0.26)


def flutter(b, d, steps, g=-25, drift=0.58):
    for i in range(steps):
        q = (i + rr() * 0.28) / steps
        val = np.sin(np.clip(q, 0, 1) * PI)
        a = b + q * d
        p = drift * (q * 2 - 1)
        grip(a, g + rr() * 2.6 - 5 * (1 - val), 0.63 + 0.31 * rr() + q * 0.23, p)
        if i % 3 == 0:
            pearl(a + 0.018, 58 + 13 * q + rr() * 4, g - 4.1, p + 0.08, 0.094)


def ink(b, root, n):
    for i in range(n):
        a = i / (n - 1)
        pearl(b + i * 0.082, root + i * 0.88, -29 + 0.64 * np.cos(a * 2 * PI), a - 0.46, 0.132)
        grip(b + i * 0.082 + 0.011, -29 + 0.6 * rr(), 0.74 + 0.7 * a, a - 0.49)


def sound_design():
    grip(0.062, -21, 0.89, -0.23)
    sweep(2.94, 0.474, -28)
    traverse(2.999, 0.43, -21, 0.8)
    flutter(2.70, 0.747, 9, -28)
    pearl(3.408, 66, -20, 0.16)
    click(4.17)
    click(4.465)
    traverse(5.155, 0.365, -21, -1)
    for j, w in enumerate(english):
        p = j / 7
        grip(en_take + w["start"] / BEAT, -36.41, 0.78 + 0.29 * p, (p - 0.5) * 0.8)
    pearl(9.292, 62, -27, 0.414)
    traverse(10.949, 0.345, -25.6, -1, True)
    pearl(10.94, 54, -22, -0.055, 0.21)
    key(focus_letter - 0.018, -19, 0.78, -0.25)
    grip(13.36, -21, 0.51, 0.01)
    sweep(17.852, 0.588, -24)
    pearl(17.825, 62, -24, 0.08, 0.20)
    for j in range(3):
        grip(17.57 + j * 0.168, -21.45, 0.62 + 0.19 * j, (j - 1) * 0.23)
    traverse(19.207, 0.31, -24, 1.0)
    impact(19.53, 38, -22, 0.41)
    grip(20.66, -25, 1.21, -0.32)
    for j in range(3):
        key(20.638 + 0.221 * j, -26, 1.27 + 0.23 * j, 0.31)
    traverse(25.58, 0.281, -22.91, -1.0, True)
    for j in range(3):
        grip(25.94 + j * 3, -23, 1.176 - 0.21 * j, -0.44 + 0.44 * j)
    for b in (28.63, 31.63):
        traverse(b, 0.187, -29, 0.7, False, True)
    flutter(34.63, 1.374, 17, -29)
    pearl(35.44, 69, -24, 0.17, 0.231)
    impact(35.577, 43, -20, 0.425)
    sweep(39.74, 0.5, -25)
    traverse(39.806, 0.43, -21, -1.0, True)
    pearl(40.128, 66, -21, -0.06)
    click(41.136, 0.31)
    pearl(41.259, 64, -21.3, 0.35)
    grip(41.331, -17, 0.63, 0.36)
    traverse(42.491, 0.28, -27.1, -0.2, True, True)
    sweep(45.489, 0.478, -32)
    traverse(45.555, 0.44, -26, 0.48, False)
    grip(45.931, -24, 0.92)
    # Twin accelerating turns.
    for i in range(2):
        flutter(46.77 + 0.67 * i, 0.79, 6, -34, 0.4)
        pearl(47.39 + 0.636 * i, [66, 69][i], -24, -0.37 + 0.74 * i)
    traverse(53.579, 0.475, -21, -0.8, False, True)
    pearl(54.02, 74, -21, -0.16)
    traverse(55.28, 0.38, -22, 0.83)
    impact(55.805, 38, -20, 0.647)
    flutter(55.42, 0.459, 5, -25, 0.45)
    grip(56.482, -24, 0.787, -0.38)
    grip(56.72, -24, 1.109, 0.39)
    traverse(62.274, 0.351, -23, -0.81)
    flutter(61.66, 1.18, 12, -27)
    for j in range(5):
        t = 62.835 + 0.157 * j
        grip(t, -23.925, 0.79 + 0.11 * j, -0.39 + 0.18 * j)
    sweep(74.86, 1.669, -31.5)
    for j in range(4):
        traverse(74.03 + j * 0.165, 0.357, -30.8 + j * 0.62, (-1) ** j, True)
        key(73.84 + j * 0.19, -26.64, 0.64 + 0.113 * j, 0.21, True)
    grip(75.033, -21, 0.81, 0.21)
    # Quiet contact beneath the key change.
    impact(75.855, 26, -17.94, 1.866)
    impact(75.857, 38, -19.76, 1.05)
    traverse(75.829, 0.21, -24, 0.45)
    for j in range(3):
        grip(75.606 + j * 0.115, -22.55, 0.634 + 0.176 * j, -0.26 + 0.26 * j)
    traverse(83.414, 0.471, -24, -0.8, True, True)
    pearl(84.088, 64, -21, -0.51)
    # Mechanical keystrokes. The two spaces have a lower, wider resonance.
    for i, on in enumerate(TYPE_B):
        is_space = i in (3, 11)
        if i in (2, 6, 9, 13, 16, 20):
            grip(on, -27 + 1.42 * rr(), 0.87 + 0.14 * rr(), 0.18 * rr())
        else:
            key(on, -19.83 + rr() * 2.27, 1 + 0.27 * rr(), -0.27 + 0.021 * i, is_space)
    key(88.98, -14, 0.75, 0.264, True)
    grip(89.11, -19, 0.41, 0.274)
    sweep(89.71, 0.357, -27, True)
    pearl(89.81, 69, -24, 0.07)
    ink(89.719, 56, 26)
    traverse(95.6, 0.245, -24, 1)
    for i, b in enumerate([96.49, 97.28, 98.04]):
        key(b, -21, 0.81 + 0.16 * i, (i - 1) * 0.16)
    traverse(102.875, 0.42, -22, -0.52, True)
    for j in range(3):
        grip(103.15 + j * 0.129, -24, 1.11 - 0.23 * j, -0.19 + 0.115 * j)
    # No imposed effects on either articulation of the English word.
    sweep(108.371, 0.363, -27, True)
    for i in range(3):
        grip(108.198 + i * 0.237, -23, 0.7 + i * 0.32, 0.17 * (i - 1))
    traverse(110.156, 0.294, -25.4, 0.7, True)
    impact(110.315, 38, -17, 0.632)
    for j in range(2):
        grip(111.126 + j * 0.941, -23, 0.78 + 0.27 * j, 0.12)
