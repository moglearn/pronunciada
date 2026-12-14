"""Original instruments for the film. Everything here runs at 48 kHz."""

import numpy as np
import scipy.signal as si
from cut_clock import BEAT, LEN

S = 48000
PI = np.pi
rng = np.random.default_rng(1628)


def rr():
    return rng.uniform(-1.0, 1.0)


def clock(t):
    return np.arange(round(t * S), dtype=np.float64) / S


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def db(n):
    return 10 ** (n / 20)


def hp(x, f, n=2):
    return si.sosfilt(si.butter(n, f, "highpass", fs=S, output="sos"), x, axis=0)


def lp(x, f, n=2):
    return si.sosfilt(si.butter(n, f, fs=S, output="sos"), x, axis=0)


def band(x, a, b):
    return lp(hp(x, a), b)


def clip(x):
    return np.clip(x, 0, 1)


def osc(ph):
    return np.sin(2 * PI * ph)


def noise(t):
    return rng.standard_normal(len(t))


def rms(x):
    return np.sqrt(np.mean(x**2))


def norm(x, d=0):
    return x * (db(d) / max(rms(x), 1e-9))


def peak(x, d=0):
    return x * (db(d) / max(abs(x).max(), 1e-9))


def env(t, a, r):
    return clip(t / a) * clip((t[-1] - t) / r)


def track():
    return np.zeros((round(LEN * BEAT * S), 2), np.float32)


def place(dst, sec, x, level=0, pan=0):
    i = round(sec * S)
    j = max(0, -i)
    i = max(i, 0)
    dest = dst[i : i + len(x) - j]
    z = x[j : j + len(dest)] * db(level)
    if z.ndim == 1:
        z = z[:, None]
    dest += z * np.sqrt([1 - pan, 1 + pan])


def at(dst, b, x, d=0, p=0):
    place(dst, b * BEAT, x, d, p)


def pan(dst, b, x, d, p_from, p_to):
    width = np.linspace(p_from, p_to, len(x))
    at(dst, b, x[:, None] * np.sqrt(np.stack([1 - width, 1 + width], axis=1)), d)


def room(x, decay=0.83, pre=0.014, lo=200, hi=6500):
    # Independent early reflections and mono-compatible diffuse field.
    t = clock(decay)
    out = track()
    for k in [0, 1]:
        ir = band(noise(t), lo, hi) * np.exp(-5.8 * t / decay) * clip((t - pre) / 0.021)
        ir = ir / np.sqrt(np.sum(ir**2))
        for dt, amp in ((0.0072, 0.17), (0.026, -0.122), (0.053, 0.092)):
            ir[round((pre + dt * (1 + rr() * 0.203)) * S)] += amp
        sig = x[:, k] * 0.8 + x[:, 1 - k] * 0.2
        out[:, k] = si.oaconvolve(sig, ir)[: len(x)]
    return out


def delay(x, beats, value, feedback=0.42, turns=4):
    y = lp(hp(x, 360), 4600)
    output = x.copy()
    for j in range(turns):
        pos = round((j + 1) * beats * BEAT * S)
        output[pos:] += y[:-pos, :: -1 if j % 2 == 0 else 1] * value * feedback**j
    return output


kit, bass, piano, pad, bells, fx, air, speech = (track() for _ in range(8))


def kick(b, g=0, n=32):
    t = clock(0.42)
    f = hz(n)
    ph = f * t + 2.3 * (1 - np.exp(-39 * t)) + 0.234 * (1 - np.exp(-295 * t))
    body = osc(ph) + 0.208 * osc(2 * ph) * np.exp(-13 * t)
    body = np.tanh(body * 1.43) * np.exp(-12.1 * t)
    tic = (peak(band(noise(t), 1250, 4280)) * 0.39 + 0.34 * osc((ph + 0.27) * 5.02)) * np.exp(
        -152 * t
    )
    x = (body + tic) * env(t, 0.00062, 0.064)
    at(kit, b, peak(x), g - 8.6)


def snap(b, g=0):
    t = clock(0.313)
    u = band(noise(t), 770, 6920)
    a = band(noise(t), 465, 2630)
    sn = osc(187 * t + 0.51 * (1 - np.exp(-68 * t))) + 0.419 * osc(323.7 * t)
    x = sn * np.exp(-31 * t) * 0.72 + u * np.exp(-24 * t) * 0.73 + peak(a) * 0.82 * np.exp(-17 * t)
    at(kit, b, peak(hp(np.tanh(x * 1.31) * env(t, 0.0004, 0.03), 126)), g - 13.1, -0.041)
    for j in range(3):
        t = clock(0.152)
        v = band(noise(t), 1180, 7510) * (1 + 0.53 * osc(816 * t))
        x = v * np.exp(-47 * t) * env(t, 0.00033, 0.024)
        at(
            kit,
            b + [0.007, 0.017, 0.052][j] + 0.003 * rr(),
            peak(x),
            g - 17.2 - 0.55 * j,
            [-0.52, 0.34, 0.12][j],
        )


def hat(b, d=-25, p=0.14, op=0.05):
    t = clock(op + 0.036)
    s = noise(t) * 0.42
    for n in [5690, 6803, 8018, 8750, 10500, 11850]:
        s += 0.136 * osc(t * n * (1 + 0.01 * rr()) + 0.17 * rr())
    a = hp(lp(s, 14500), 6010) * np.exp(-3.62 * t / op)
    if op > 0.14:
        a *= 0.7 + 0.3 * osc(23 * t)
    at(kit, b, peak(a * env(t, 0.00046, 0.02)), d + rr() * 0.71, p)


def brush(b, d=-30, p=-0.48, rate=1):
    t = clock(0.113 / rate)
    q = band(noise(t), 5400, 13900)
    # A loose granular accent slightly behind the hard hats.
    x = q * (0.84 + 0.16 * osc(t * (413 + 24 * rr()))) * np.exp(-45 * rate * t)
    at(kit, b, peak(x * env(t, 0.012 / rate, 0.017)), d, p)


def block(b, n=60, d=-25, p=-0.3, rate=1):
    t = clock(0.175 / rate)
    f = hz(n) * rate
    k = (
        osc(f * t + 1.34 * t * osc(f * 2.22 * t)) * 0.71
        + osc(1.52 * f * t) * 0.49
        + osc(4.067 * f * t) * 0.31
    )
    x = k * np.exp(-54 * rate * t) + hp(noise(t), 1100) * 0.29 * np.exp(-154 * t)
    at(kit, b, peak(lp(x, 5300) * env(t, 0.00032, 0.024)), d, p)


def roundbass(b, n, duration, g=0, mute=0, slide=0):
    t = clock(BEAT * duration + 0.063)
    f = hz(n)
    ph = t * f + 0.051 * (1 - np.exp(-73 * t)) + 0.0026 * osc(t * 5.3)
    if slide:
        ph += f * slide * 0.066 * (1 - np.exp(-t / 0.066))
    x = (
        osc(ph)
        + 0.309 * osc(2 * ph + 0.097) * np.exp(-3.6 * t)
        + 0.263 * osc(ph * 3 + 0.379) * np.exp(-4 * t)
    )
    x += 0.111 * osc(4 * ph + 0.125) * np.exp(-17 * t) + 0.059 * osc(ph * 7 + 0.03) * np.exp(
        -11 * t
    )
    x += 0.086 * band(noise(t), 170, 2700) * np.exp(-67 * t)
    y = np.tanh(x * 1.32) * np.exp(-t * (1.98 + 3.65 * mute))
    y = lp(y, 915 - 441 * mute) * env(t, 0.0027, min(0.104, duration * 0.22))
    at(bass, b, peak(y), -14.32 + g + 0.25 * rr())


def tine(b, n, d=1.0, level=-27, pan=0, timbre=0.51):
    t = clock(BEAT * d + 0.094)
    f = hz(n)
    ph = t * f * (1 + rr() * 0.00034)
    z = timbre * np.exp(-6.2 * t)
    x = osc(ph + z * 0.19 * osc(ph * 2 + 0.062)) + 0.164 * osc(2 * ph + 0.12) * np.exp(-4 * t)
    x += 0.298 * osc(ph * 1.0034 - 0.075) + 0.14 * osc(ph * 0.998 + 0.16)
    x += 0.112 * osc(3.991 * ph) * np.exp(-7.1 * t)
    x += 0.121 * band(noise(t), 460, 4020) * np.exp(-99 * t)
    a = env(t, 0.0036, min(0.30, d * 0.19)) * np.exp(-1.71 * t)
    at(piano, b, peak(x * a), level + 0.49 * rr(), pan)


def chord(b, ns, d=1.22, level=-28, tone=0.43, width=0.42):
    for j, n in enumerate(ns):
        t = b + 0.0083 * j + 0.0018 * rr()
        tine(t, n, d, level, -width + 2 * width * j / (len(ns) - 1), tone)


def glass(b, n, d=0.80, level=-21, p=0):
    t = clock(d)
    f = hz(n)
    x = osc(f * t) * np.exp(-6.14 * t) + 0.246 * osc(f * t * 2.004) * np.exp(-12.7 * t)
    x += 0.132 * osc(f * t * 4.13) * np.exp(-32 * t) + 0.14 * lp(noise(t), 3300) * np.exp(-124 * t)
    x += 0.174 * osc(f * t * 0.994) * np.exp(-10 * t)
    at(bells, b, peak(x * env(t, 0.002, 0.076)), level, p)


def mallet(b, n, level=-21, p=0, muffle=0.36):
    t = clock(0.49)
    f = hz(n)
    q = f * t + 0.013 * (1 - np.exp(-82 * t))
    x = (
        osc(q)
        + 0.27 * osc(q * 2.978 + 0.23) * np.exp(-15 * t)
        + 0.23 * osc(q * 4.27) * np.exp(-31 * t)
    )
    x += 0.17 * band(noise(t), 558, 4810) * np.exp(-122 * t)
    x *= np.exp(-(10.1 + muffle * 18) * t) * env(t, 0.00164, 0.06)
    at(bells, b, peak(lp(x, 5700 - 2600 * muffle)), level, p)


def strings(b, ns, d, level=-32, sw=0.35):
    t = clock(d * BEAT + 0.13)
    for j, n in enumerate(ns):
        a = np.zeros_like(t)
        for k in (-1, 0, 1):
            f = hz(n) * (1 + 0.00265 * k + 0.00042 * rr())
            ph = t * f + 0.044 * osc(t * (4.08 + rr() * 0.45) + rr() * 0.5) + 0.036 * rr()
            a += osc(ph) + 0.283 * osc(2 * ph) * (0.42 + 0.24 * osc(0.61 * t))
            a += 0.126 * osc(3 * ph + 0.2 * rr()) + 0.074 * osc(4 * ph + 0.25 * rr())
        a = lp(a, 2250)
        a *= np.sin(np.minimum(1, t / (sw + 0.026 * rr())) * PI * 0.5) ** 2 * env(
            t, 0.019, min(0.9, d * 0.117)
        )
        at(pad, b, peak(a), level + rr() * 0.46, (-1) ** j * (0.23 + rr() * 0.32))
