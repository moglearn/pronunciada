"""Damped strings, sidestick and a shaken brush for the continuous underscore."""

import numpy as np
from synthesis import PI, at, band, bells, clock, env, hz, kit, lp, noise, osc, peak, rr
from timecode import BEAT


def pick(b, note, duration, gain=-24, pan=0.36, mute=0.24, thumb=0.19):
    """A finger release on a nylon string and a short, hollow body response."""
    t = clock(BEAT * duration + 0.125)
    f = hz(note) * (1 + 0.00068 * rr())
    start = 0.049 * (1 - np.exp(-72 * t))
    phase = f * t + start + 0.008 * osc(4.82 * t + 0.15 * rr()) * t
    point = thumb + 0.012 * rr()
    x = np.zeros_like(t)
    for n in range(1, 12):
        # Initial displacement depends on finger position. The higher modes
        # stretch a little, lose energy faster, and cancel at the pluck point.
        pitch = n * (1 + 3.4e-5 * n * n)
        freq = f * pitch
        bridge = (
            1
            + 0.66 * np.exp(-(((freq - 382) / 96) ** 2))
            + 0.58 * np.exp(-(((freq - 704) / 166) ** 2))
        )
        partial = np.sin(n * PI * point) * n**-1.43 * bridge
        fall = 2.1 + 8.2 * mute + (n - 1) * (1.48 + 1.6 * mute)
        x += partial * osc(phase * pitch + 0.009 * rr()) * np.exp(-fall * t)
    x += 0.081 * osc(phase * 1.0044 + 0.105) * np.exp(-t * (3 + 7 * mute))
    nail = band(noise(t), 650, 5230) * np.exp(-145 * t)
    body = (0.35 * osc(105 * t) + 0.47 * osc(201 * t) + 0.21 * osc(294 * t)) * np.exp(-42 * t)
    x = lp(x + 0.069 * nail + 0.104 * body, 5750 - mute * 1730)
    x *= env(t, 0.00215, 0.098)
    at(bells, b + 0.006 * rr(), peak(x), gain + 0.97 * rr(), pan)


def stick(b, gain=-19, pan=-0.135):
    """A cross-stick with the slightest rattle from the wires."""
    t = clock(0.243)
    m = 1 + 0.012 * rr()
    maple = (osc(t * 505 * m) + 0.68 * osc(t * 892 * m) + 0.55 * osc(t * 1870 * m)) * np.exp(
        -92 * t
    )
    skin = 0.74 * (osc(t * 212 * m) + 0.31 * osc(t * 340)) * np.exp(-39 * t)
    brush = band(noise(t), 820, 8350)
    body = band(noise(t), 380, 2800)
    x = maple + skin + (1.13 * brush + 0.69 * body) * np.exp(-46 * t)
    x += 0.37 * brush * np.exp(-22 * t)
    x = peak(np.tanh(x * 1.25) * env(t, 0.00053, 0.052))
    at(kit, b, x, gain, pan)
    at(
        kit,
        b + 0.021 + 0.004 * rr(),
        peak(brush * np.exp(-58 * t) * env(t, 0.0018, 0.03)),
        gain - 7,
        0.32,
    )


def seed(b, level=-29, pan=0.37, span=0.11):
    """Small clumps of grains arrive slightly before and after the beat."""
    t = clock(span * 1.32)
    a = band(noise(t), 4850 + 190 * rr(), 12400)
    z = 0.5 + 0.5 * osc(t * (221 + 43 * rr()))
    x = a * (0.63 + 0.37 * z) + 0.21 * band(noise(t), 2700, 5140)
    x *= np.exp(-5.17 * t / span) * env(t, 0.19 * span, 0.036)
    at(kit, b - 0.025 + 0.005 * rr(), peak(x), level + 0.77 * rr(), pan)
