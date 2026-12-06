"""Issue #13: what the scorer returns when the prompt was not said. Collects one row per (audio, prompt).

    python -m bench.issue13.collect [--langs en,de,...] [--n 40]      # -> $PRONUNCIADA_CACHE/issue13/rows.json

Per language (FLEURS validation, natives; clips drawn with numpy default_rng(13)):
  said / sentence     the clip with its own text
  said / word         one word cut out of the clip at the scorer's own word times (0.15 s margin), prompt = the word
  wrong / sentence    the clip with another clip's text
  wrong / word        a cut word with another clip's cut word as the prompt
  noise / sentence, noise / word
                      no speech at all, with the prompts above (10 each): digital silence, white noise at
                      -50 / -30 dBFS, pink and brown noise at -35, mains hum, short clicks, and the issue's own
                      recording (0.24 s of digital silence, then room noise at about -50 dBFS)
English also: speechocean762 test (learners) with their own text, "said / learner".
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import numpy as np
import soundfile as sf
from pronunciada.nativeness import of as _nat_of

SR = 16000
OUT = Path(os.environ.get("PRONUNCIADA_CACHE") or Path.home() / ".cache" / "pronunciada") / "issue13"
LANGS = ("en", "de", "es", "fr", "it", "pt", "ru", "ja", "ko", "zh")
S_KEYS = ("dec_ins_rate", "dec_sub_rate", "dec_del_rate", "share_del", "blank_share_speech", "post_max_mean",
          "mean_llr_sub", "speech_share", "voiced_share")


def noises(rng, dur: float) -> dict:
    n = int(dur * SR)
    w = rng.standard_normal(n)

    def level(x, db):
        return (x / (np.sqrt(np.mean(x * x)) + 1e-12) * 10 ** (db / 20)).astype(np.float32)

    f = np.fft.rfftfreq(n, 1 / SR)
    f[0] = f[1]
    pink = np.fft.irfft(np.fft.rfft(w) / np.sqrt(f), n)
    brown = np.fft.irfft(np.fft.rfft(w) / f, n)
    t = np.arange(n) / SR
    hum = sum(np.sin(2 * np.pi * 60 * k * t) / k for k in (1, 2, 3, 5))
    clicks = np.zeros(n)
    for i in rng.choice(n - 200, max(3, int(dur * 4)), replace=False):
        clicks[i:i + 80] += rng.standard_normal(80) * np.hanning(80)
    out = {"silence": np.zeros(n, np.float32), "white-50": level(w, -50), "white-30": level(w, -30),
           "pink-35": level(pink, -35), "brown-35": level(brown, -35), "hum-35": level(hum, -35),
           "clicks": (clicks * 0.2 + w * 10 ** (-60 / 20)).astype(np.float32)}
    p = OUT / "dl" / "pets.wav"
    if p.exists():
        x, sr = sf.read(p, dtype="float32")
        assert sr == SR
        out["issue-clip"] = np.resize(x, n) if n > len(x) else x[:n]
    return out


def load(rec) -> np.ndarray:
    a = str(rec["audio"])
    if a.startswith("parquet:"):
        from bench.pipeline.common import iter_parquet_audio

        path, i = a[len("parquet:"):].rsplit(":", 1)
        return next(w for _, w in iter_parquet_audio(path, {int(i)}))
    wav, sr = sf.read(a, dtype="float32")
    assert sr == SR
    return wav if wav.ndim == 1 else wav.mean(1)


def row(sc, wav, text, **meta) -> dict:
    try:
        r = sc.score(wav, text)
    except Exception as e:                                  # noqa: BLE001
        return {**meta, "text": text, "error": f"{type(e).__name__}: {e}"}
    c = r._pronunciada                                       # noqa: SLF001
    S = c["S"]
    from pronunciada.acoustic import greedy_tokens

    return {**meta, "text": text, "prob": r.prob, "scores": r.scores, "completeness": r.completeness,
            "fluency": r.fluency, "nativeness": _nat_of(r),
            "word_prob": [w.prob for w in r.words], "present": [w.present_prob for w in r.words],
            "omitted": [bool(w.omitted) for w in r.words], "n_ref": len(c["ref"].phones),
            "n_dec": len(greedy_tokens(c["lpa"])), "n_frames": int(len(c["lpa"])),
            "peak_post": [float(p.features.get("peak_post", np.nan)) for w in r.words for p in w.phones],
            "audio": r.audio, "S": {k: float(S[k][0]) for k in S_KEYS if k in S},
            "words": [(w.text, w.start, w.end, len(w.phones)) for w in r.words]}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--langs", default=",".join(LANGS))
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--out", default=str(OUT / "rows.json"))
    a = ap.parse_args(argv)
    import pronunciada
    from bench.pipeline.common import records

    rows = []
    for lang in a.langs.split(","):
        rng = np.random.default_rng(13)
        recs = records("fleurs-validation", lang=lang)
        recs = [recs[i] for i in sorted(rng.choice(len(recs), min(a.n, len(recs)), replace=False))]
        sc = pronunciada.Scorer(lang, threads=3)
        cuts = []
        for k, r in enumerate(recs):
            wav = load(r)
            m = row(sc, wav, r["text"], lang=lang, kind="said", unit="sentence", id=r["id"])
            rows.append(m)
            other = recs[(k + 1) % len(recs)]
            rows.append(row(sc, wav, other["text"], lang=lang, kind="wrong", unit="sentence", id=r["id"]))
            ws = [w for w in m.get("words", []) if w[3] >= 2 and w[2] - w[1] >= 0.12]
            if ws:
                t, s, e, _ = ws[int(rng.integers(len(ws)))]
                cuts.append((r["id"], t, wav[max(0, int((s - 0.15) * SR)): int((e + 0.15) * SR)]))
        for k, (rid, t, cw) in enumerate(cuts):
            rows.append(row(sc, cw, t, lang=lang, kind="said", unit="word", id=rid))
            ot = cuts[(k + 1) % len(cuts)][1]
            if ot.lower() != t.lower():
                rows.append(row(sc, cw, ot, lang=lang, kind="wrong", unit="word", id=rid))
        for k in range(min(10, len(recs), len(cuts))):
            for unit, text, dur in (("sentence", recs[k]["text"], 4.0), ("word", cuts[k][1], 1.5)):
                for name, x in noises(np.random.default_rng(100 + k), dur).items():
                    rows.append(row(sc, x, text, lang=lang, kind="noise", unit=unit, id=f"{name}-{k}", noise=name))
        if lang == "en":
            so = records("speechocean762", split="test")
            for i in sorted(rng.choice(len(so), 400, replace=False)):
                rows.append(row(sc, load(so[i]), so[i]["text"], lang=lang, kind="said", unit="learner", id=so[i]["id"]))
        print(lang, len(rows), flush=True)
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(rows, default=float))


if __name__ == "__main__":
    main()
