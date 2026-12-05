"""How far scores move when a clean native recording goes through a phone, a codec, a room or a noisy place.

    python -m bench.robustness.channel en,zh 20      # languages, FLEURS validation recordings each

Conditions (all made from the clean recording; ffmpeg does the codecs):
  phone band        resampled to 8 kHz and back (a telephone call, some Bluetooth headsets)
  mp3 32k / opus 12k / aac 32k / amr-like (opus 6k)   encoded and decoded
  clipped           gain x8, hard clipped at full scale
  room echo         direct sound plus a decaying-noise tail: reverberation time and how far the direct
                    sound is above the tail (phone held close: 10 dB; across a hall: -10 dB)
  fan noise         pink noise at 15 and 5 dB SNR
  second voice      another speaker of the language mixed in at 15 and 5 dB SNR
  tones             a held three-note chord at 10 dB SNR (a stand-in for music)
For each: mean and largest change of the sentence probability, words crossing 0.5, and the share of
clips the audio check flags. Writes results/tables/robustness_channel.json.
"""
import json
import os
import subprocess
import sys
import tempfile
import warnings

import numpy as np
import soundfile as sf

warnings.simplefilter("ignore")
import pronunciada                                    # noqa: E402
from bench.issue13.collect import load                # noqa: E402
from bench.pipeline.common import records             # noqa: E402

SR = 16000
FF = os.environ.get("FFMPEG", "ffmpeg")


def codec(w, args, ext):
    with tempfile.TemporaryDirectory() as d:
        a, b, c = f"{d}/a.wav", f"{d}/b.{ext}", f"{d}/c.wav"
        sf.write(a, w, SR, subtype="PCM_16")
        subprocess.run([FF, "-v", "error", "-y", "-i", a, *args, b], check=True)
        subprocess.run([FF, "-v", "error", "-y", "-i", b, "-ar", str(SR), "-ac", "1", c], check=True)
        return sf.read(c, dtype="float32")[0]


def band8k(w):
    n = len(w) // 2
    lo = np.interp(np.arange(n) * 2.0, np.arange(len(w)), np.convolve(w, np.ones(4) / 4, "same"))
    return np.interp(np.arange(len(w)) / 2.0, np.arange(n), lo).astype(np.float32)


def reverb(w, rt60, drr_db, rng):
    """Direct sound plus a decaying-noise tail whose energy is drr_db below the direct sound's."""
    n = int(rt60 * SR)
    h = rng.standard_normal(n) * np.exp(-6.9 * np.arange(n) / n)
    h[:int(0.005 * SR)] = 0.0
    h *= np.sqrt(10 ** (-drr_db / 10) / float(np.sum(h ** 2)))
    h[0] = 1.0
    y = np.convolve(w, h)[:len(w)]
    return (y / max(np.abs(y).max(), 1e-6) * np.abs(w).max()).astype(np.float32)


def mix(w, noise, snr):
    noise = np.resize(noise, len(w)).astype(np.float32)
    p = lambda x: float(np.mean(x ** 2)) + 1e-12      # noqa: E731
    return (w + noise * np.sqrt(p(w) / p(noise) / 10 ** (snr / 10))).astype(np.float32)


def pink(n, rng):
    f = np.fft.rfft(rng.standard_normal(n))
    f /= np.sqrt(np.maximum(np.arange(len(f)), 1))
    return np.fft.irfft(f, n).astype(np.float32)


def chord(n):
    t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * t) * (1 + 0.3 * np.sin(2 * np.pi * 2 * t)) for f in (220.0, 277.2, 329.6)).astype(np.float32)


def main():
    langs, n = sys.argv[1].split(","), int(sys.argv[2])
    path = "results/tables/robustness_channel.json"
    for lang in langs:
        rng = np.random.default_rng(9)
        recs = records("fleurs-validation", lang=lang)
        recs = [recs[i] for i in sorted(rng.choice(len(recs), 2 * n, replace=False))]
        sc = pronunciada.Scorer(lang, threads=3)
        conds = {
            "phone band (8 kHz)": lambda w, o: band8k(w),
            "mp3 32 kbit/s": lambda w, o: codec(w, ["-c:a", "libmp3lame", "-b:a", "32k"], "mp3"),
            "aac 32 kbit/s": lambda w, o: codec(w, ["-c:a", "aac", "-b:a", "32k"], "m4a"),
            "opus 12 kbit/s": lambda w, o: codec(w, ["-c:a", "libopus", "-b:a", "12k"], "ogg"),
            "opus 6 kbit/s": lambda w, o: codec(w, ["-c:a", "libopus", "-b:a", "6k"], "ogg"),
            "clipped (x8)": lambda w, o: np.clip(w * 8, -1, 1),
            "room echo, small room (RT60 0.4 s, direct 10 dB above)": lambda w, o: reverb(w, 0.4, 10, rng),
            "room echo, living room (0.6 s, 5 dB)": lambda w, o: reverb(w, 0.6, 5, rng),
            "room echo, hall (0.9 s, 0 dB)": lambda w, o: reverb(w, 0.9, 0, rng),
            "room echo, far from the microphone (0.9 s, -10 dB)": lambda w, o: reverb(w, 0.9, -10, rng),
            "fan noise, 15 dB": lambda w, o: mix(w, pink(len(w), rng), 15),
            "fan noise, 5 dB": lambda w, o: mix(w, pink(len(w), rng), 5),
            "second voice, 15 dB": lambda w, o: mix(w, o, 15),
            "second voice, 5 dB": lambda w, o: mix(w, o, 5),
            "tones, 10 dB": lambda w, o: mix(w, chord(len(w)), 10),
        }
        only = os.environ.get("ONLY")
        if only:
            conds = {k: v for k, v in conds.items() if only in k}
        out = {k: {"d": [], "flips": 0, "words": 0, "flag": 0, "retry": 0, "err": 0} for k in conds}
        for k in range(n):
            w, o = load(recs[2 * k]), load(recs[2 * k + 1])
            text = recs[2 * k]["text"]
            b = sc.score(w, text)
            for name, f in conds.items():
                r = out[name]
                try:
                    x = sc.score(f(w, o), text)
                except Exception as e:                # noqa: BLE001
                    r["err"] += 1
                    print(lang, name, "ERROR", type(e).__name__, str(e)[:120], flush=True)
                    continue
                r["d"].append(x.prob - b.prob)
                r["flag"] += bool((x.audio or {}).get("issues"))
                r["retry"] += bool((x.audio or {}).get("retry_recommended"))
                for p, q in zip(b.words, x.words):
                    r["words"] += 1
                    r["flips"] += (p.prob >= 0.5) != (q.prob >= 0.5)
        res = {}
        for name, r in out.items():
            d = np.array(r["d"]) if r["d"] else np.zeros(1)
            res[name] = {"clips": len(r["d"]), "errors": r["err"], "mean_change": round(float(d.mean()), 3),
                         "mean_abs_change": round(float(np.abs(d).mean()), 3), "largest_change": round(float(np.abs(d).max()), 3),
                         "moved_over_0.1": int((np.abs(d) > 0.1).sum()), "words": r["words"], "words_crossing_0.5": int(r["flips"]),
                         "flagged": r["flag"], "retry_recommended": r["retry"]}
            print(lang, f"{name:52s}", res[name], flush=True)
        try:
            prev = json.load(open(path))
        except Exception:                             # noqa: BLE001
            prev = {}
        prev.setdefault(lang, {}).update(res)
        json.dump(prev, open(path, "w"), indent=1)


if __name__ == "__main__":
    main()
