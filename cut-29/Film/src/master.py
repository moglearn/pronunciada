"""Print the two stereo mixes. Leave the voice, effects and music independently editable."""

import sys

import numpy as np
import pyloudnorm as pyln
import scipy.signal as si
import soundfile as sf
from balance import NARRATION_GAINS, mix_layers, score_gain
from cut_clock import SECONDS, at_beat
from foley import sound_design
from music import film
from narrator import lines, take_file
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from synthesis import (
    S,
    air,
    at,
    bass,
    bells,
    clip,
    clock,
    db,
    delay,
    env,
    fx,
    hp,
    kit,
    lp,
    norm,
    pad,
    piano,
    place,
    rms,
    room,
    speech,
    track,
)
from timecode import (
    BUILD,
    en_end,
    en_on,
    en_start,
    ref_on,
    replay,
    replay_in,
    replay_out,
    voices,
)


def dehiss(x, ref):
    # Estimate the noise floor using pre-roll. High floor keeps room texture.
    _, _, f = si.stft(x, fs=S, nperseg=1024, noverlap=768)
    _, _, p = si.stft(ref, fs=S, nperseg=1024, noverlap=768)
    n = np.mean(np.abs(p) ** 2, axis=1, keepdims=True)
    v = np.abs(f) ** 2
    v = gaussian_filter1d(gaussian_filter1d(v, 1.15, axis=1), 1.6, axis=0)
    strength = np.sqrt(np.maximum(0, v - 1.38 * n) / (v + 1.0e-10))
    u = gaussian_filter1d(gaussian_filter1d(strength, 1.36, axis=0), 1.31, axis=1)
    _, z = si.istft((0.44 + 0.56 * u) * f, fs=S, nperseg=1024, noverlap=768)
    return z[: len(x)]


def level_voice(x, ratio=0.57):
    v = si.sosfiltfilt(si.butter(1, 11, fs=S, output="sos"), abs(x))
    body = x / (1 + v / rms(x) * 1.26) ** ratio
    return body


def example(file, t0, t1, b, l):
    full, sr = sf.read("assets/" + file + ".wav")
    assert sr == S
    s = round(t0 * sr)
    e = round(t1 * sr)
    x = full[s:e]
    x = hp(x, 114 if file in ["ko", "ja"] else 78, 3)
    if file in ("ja", "ko", "es"):
        bg = hp(full[: round(0.41 * S)], 110, 3)
        x = dehiss(x, bg)
    if file == "learner":
        background = hp(full[: round(0.252 * S)], 78, 3)
        x = dehiss(x, background)
        x = x - 0.60 * hp(x, 4780) + 0.138 * hp(x, 1710)
        if t0 < 0.7:
            x *= clip((np.arange(len(x)) / S - 0.122) / 0.076) ** 1.8
    if file == "ja":
        x -= 0.173 * lp(x, 405)
    if file == "es":
        # The hiss at the end of the plural is quiet in the original recording.
        x += 0.29 * hp(x, 2090)
        x *= np.interp(np.arange(len(x)) / S, [0, 0.62, 0.699, 0.777, 1], [1, 1, 0.88, 0.92, 0.92])
    if file == "ko":
        x *= np.interp(
            np.arange(len(x)) / S, [0, 0.705, 0.76, 0.832, 0.872], [1, 1, 0.91, 0.79, 0.28]
        )
    if file == "reference":
        x -= 0.185 * hp(x, 6070)
    t = np.arange(len(x)) / S
    x = x * env(t, 0.009, 0.028)
    if file in ("es", "ko"):
        # The next word starts with a consonant. Leave the original scored
        # interval intact, and taper the very end in the listening mix only.
        x *= clip((t[-1] - t - 0.034) / 0.058)
    x = level_voice(x)
    at(speech, at_beat(b), norm(x, l))


def all_speech():
    example("learner", en_start, en_end, en_on, -16.69)
    example("learner", replay_in, replay_out, replay, -16.85)
    for b, f, a, e, label, lang in voices:
        example(f, a, e, b, -16.43)
    example("reference", 0, 1, ref_on, -16.62)
    return speech + 0.098 * room(speech, 0.566, 0.013, 388, 6530)


def voice_eq(x, f, q, gain):
    # Minimum-phase peaking section, stable coefficients at 48 kHz.
    a = 10 ** (gain / 40)
    w = 2 * np.pi * f / S
    s, c = np.sin(w) / (2 * q), -2 * np.cos(w)
    return si.lfilter([1 + s * a, c, 1 - s * a], [1 + s / a, c, 1 - s / a], x)


# Small per-line trim in dB after matching spoken loudness.
trims = {
    "listen": -0.33,
    "missing": -0.12,
    "detail": 0.23,
    "compact": 0.08,
    "private": -0.24,
    "speed": 0.08,
    "ask": -0.03,
    "azure": 0.14,
    "pairs": 0.17,
    "question": -0.26,
    "reveal": 0.46,
    "open": 0.0,
    "downloads": -0.08,
    "return": -0.88,
    "sign": -0.29,
}


def make_narration():
    dst = track()
    meter = pyln.Meter(S, block_size=0.28)
    for sec, key, _ in lines:
        x, sr = sf.read(take_file(key))
        assert sr == S
        x = hp(x, 73, 2)
        x = voice_eq(x, 185, 0.72, 0.85)
        x = voice_eq(x, 423, 0.91, -0.63)
        x = voice_eq(x, 3420, 1.04, -0.58)
        # De-ess the strongest consonants without softening the rest of the line.
        high = si.sosfiltfilt(si.butter(2, 5070, btype="high", fs=S, output="sos"), x)
        sibilance = si.sosfiltfilt(si.butter(1, 23, fs=S, output="sos"), abs(high))
        body = si.sosfiltfilt(si.butter(1, 19, fs=S, output="sos"), abs(x))
        srms = sibilance / (body + 0.1 * rms(x))
        x = x - 0.43 * high * clip((srms - 0.21) / 0.44)
        # A low-ratio leveller with 16 ms lookahead.
        envelope = maximum_filter1d(abs(x), int(S * 0.032))
        env_s = si.sosfiltfilt(si.butter(1, 6, fs=S, output="sos"), envelope)
        x *= np.maximum(1.0, env_s / (rms(x) * 1.75)) ** -0.34
        x = x * env(np.arange(len(x)) / S, 0.004, 0.014)
        x *= db(-18.02 + trims.get(key, 0) - meter.integrated_loudness(x))
        place(dst, sec, x)
    return dst + room(dst, 0.27, 0.014, 390, 6500) * 0.027


def print_stems():
    film()
    sound_design()
    sp = all_speech()
    vo = make_narration()
    # Colour the room of each family independently to keep the centre clean.
    groove = kit + 0.182 * room(kit, 0.584, 0.007, 620, 8500)
    plucked = piano + room(piano, 1.385, 0.024, 300, 6150) * 0.362
    spark = delay(bells, 0.749, 0.145, 0.47) + room(bells, 1.155, 0.013, 530, 6240) * 0.437
    cloud = pad + room(pad, 1.548, 0.022, 382, 6800) * 0.432
    bassline = bass + 0.118 * room(bass, 0.54, 0.018, 248, 2345)
    # Small envelope dip triggered by low-frequency attacks.
    env_k = maximum_filter1d(abs(lp(kit, 144)[:, 0]), int(0.031 * S))
    trip = si.sosfiltfilt(si.butter(1, 7.3, fs=S, output="sos"), env_k)
    space = (1 - np.minimum(0.18, 0.46 * trip))[:, None]
    music = (
        groove * 0.935 + (bassline * 1.04 + plucked * 1.059 + spark * 0.878 + cloud * 0.97) * space
    )
    # Give the music a little width around the centred voice, leaving low bass
    # in the middle. The two extra terms cancel identically on a mono fold.
    sides = hp((music[:, 0] - music[:, 1]) * 0.5, 225, 2)
    music[:, 0] += 0.48 * sides
    music[:, 1] -= 0.48 * sides
    music *= score_gain()
    fxmix = (
        fx * 1.04
        + air
        + room(air, 0.784, 0.015, 283, 4900) * 0.19
        + room(fx, 0.62, 0.011, 530, 7230) * 0.156
    )
    return [("Music", music), ("Effects", fxmix), ("Voices", sp * 0.5), ("Narrator", vo * 0.5)]


def limiter(stereo, name):
    meter = pyln.Meter(S)
    x = hp(stereo, 26, 2) * env(clock(SECONDS), 0.006, 0.305)[:, None]
    for k in range(3):
        if name == "narrated" and NARRATION_GAINS is not None:
            x *= NARRATION_GAINS[k]
        else:
            x *= db(-15.0 - meter.integrated_loudness(x))
        v1 = maximum_filter1d(abs(x).max(axis=1), round(S * 0.022))
        v2 = si.sosfiltfilt(si.butter(1, 54, fs=S, output="sos"), v1)
        x = x / np.maximum(1.0, v2 / 0.768)[:, None]
    assert np.isfinite(x).all()
    print(
        name,
        "loudness",
        round(meter.integrated_loudness(x), 2),
        "peak",
        round(20 * np.log10(abs(x).max()), 3),
        flush=True,
    )
    sf.write(BUILD / (name + ".wav"), x, S, subtype="PCM_24")


def mix():
    BUILD.mkdir(exist_ok=True, parents=True)
    if "--remix" not in sys.argv:
        for name, x in print_stems():
            assert abs(x).max() < 1.0, (name, abs(x).max())
            sf.write(BUILD / (name + ".wav"), x, S, subtype="PCM_24")
    music, fxmix, sp, vo = [
        sf.read(BUILD / (n + ".wav"), dtype="float32")[0]
        for n in ("Music", "Effects", "Voices", "Narrator")
    ]
    limiter(sp * 2 * 0.758 + music + fxmix * 0.75, "master")
    parts = mix_layers(music, fxmix, sp, vo)
    limiter(sum(parts), "narrated")


if __name__ == "__main__":
    mix()
