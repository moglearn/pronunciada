"""The no-speech rule (issue #13) on real single-word recordings.

    python -m bench.issue13.short_real run --split dev [--langs ...] [--n 300]
    python -m bench.issue13.short_real report --split dev

Real lone words: Common Voice 22.0 clips whose whole sentence is one word (CC0), validated (two or more
up-votes, more up than down), picked and split by speaker into dev / test before any scoring
(bench/shortword); Mandarin: one-character clips of bench/issue12 (votes not kept in its manifest).
Each clip is scored against its own word ("said") and another word of the set ("wrong"). Noise: the
eight noise-only kinds of bench/issue13/collect.py, 1.5 s and 3 s long, against 12 of the words.
Everything is scored with the rule switched off (PRONUNCIADA_NOT_HEARD=0) and the numbers the rule reads
are kept, so any version of the rule can be evaluated afterwards without scoring again:
  n_ref, n_dec, peak (largest posterior of an expected sound in its span), and what the speech model
  made of the recording by itself: top (the largest posterior of any sound in any frame), mass (sum over
  frames of 1 - P(not a sound)); and from the waveform: the audio check's issues, signal-to-noise estimate
  and speech seconds, and the pitch tracker's voiced seconds (all, and the longest unbroken stretch).
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import numpy as np

from bench.issue13.collect import OUT, noises

LANGS = ("en", "de", "es", "fr", "pt", "ru", "ja", "zh")
CV = OUT.parent / "shortword" / "cv"
ZH = OUT.parent / "issue12" / "cv" / "manifest2.jsonl"


def clips(lang: str, split: str, n: int) -> list[dict]:
    if lang == "zh":
        rows = [json.loads(x) for x in ZH.read_text(encoding="utf-8").splitlines()]
        rows = [{"path": r["path"], "text": r["text"], "validated": None} for r in rows if r["split"] == split]
    else:
        rows = [json.loads(x) for x in (CV / f"manifest_{lang}.jsonl").read_text(encoding="utf-8").splitlines()]
        rows = [{"path": str(CV / "mp3" / lang / r["file"]), "text": r["text"], "validated": True} for r in rows
                if r["split"] == split and int(r.get("up") or 0) >= 2 and int(r.get("up") or 0) > int(r.get("down") or 0)]
    rng = np.random.default_rng(13)
    if len(rows) > n:
        rows = [rows[i] for i in sorted(rng.choice(len(rows), n, replace=False))]
    return rows


def row(sc, wav, text, **meta) -> dict:
    from pronunciada import features as F
    from pronunciada.acoustic import greedy_tokens
    from pronunciada.align import score_reference

    try:
        r = sc.score(wav, text)
    except Exception as e:                                  # noqa: BLE001
        return {**meta, "text": text, "error": f"{type(e).__name__}: {e}"}
    c = r._pronunciada                                       # noqa: SLF001
    lpa, ref = c["lpa"], c["ref"]
    peak = np.nan_to_num(np.asarray(c["tab"]["peak_post"], np.float64))
    if sc._carriers(wav):                                    # noqa: SLF001  the rule reads the clip alone
        lpa = sc._posteriors(wav, {}, use_carriers=False)[0]  # noqa: SLF001
        ev0 = score_reference(lpa, ref, insertion=False)
        peak = np.nan_to_num(np.asarray(F.phone_table(lpa, ref, ev0, sc.native, len(wav) / 16000)["peak_post"], np.float64))
    P = np.exp(np.asarray(lpa, np.float64))
    from pronunciada.prosody.f0 import track as f0_track

    tr = f0_track(np.asarray(wav, np.float32))
    v = np.asarray(tr.voiced, bool) & (np.asarray(tr.f0) > 0)
    edges = np.flatnonzero(np.diff(np.concatenate([[0], v.astype(np.int8), [0]])))
    run = int((edges[1::2] - edges[::2]).max()) if len(edges) else 0
    a = r.audio or {}
    dec = greedy_tokens(lpa)
    return {**meta, "text": text, "prob": float(r.prob), "word": float(r.words[0].prob) if r.words else None,
            "n_words": len(r.words), "n_ref": len(ref.phones), "n_dec": len(dec),
            "dec": "".join(t for t, _, _ in dec), "dec_frames": int(sum(e - s for _, s, e in dec)),
            "peak": float(peak.max()) if len(peak) else 0.0, "peaks": [round(float(v), 3) for v in peak],
            "top": float(P[:, 4:].max()) if len(P) else 0.0, "mass": float((1 - P[:, :4].sum(1)).sum()) if len(P) else 0.0,
            "frames": int(len(P)), "dur": len(wav) / 16000, "issues": a.get("issues"),
            "snr": a.get("snr_db"), "speech_s": a.get("speech_s"), "speech_db": a.get("speech_db"),
            "voiced_s": float(v.sum()) * 0.01, "voiced_run_s": run * 0.01}


def run(lang: str, split: str, n: int) -> list[dict]:
    import pronunciada
    from pronunciada.audio import load_audio

    os.environ["PRONUNCIADA_NOT_HEARD"] = "0"
    cl = clips(lang, split, n)
    words = sorted({c["text"] for c in cl})
    rng = np.random.default_rng(7 if split == "dev" else 8)
    sc = pronunciada.Scorer(lang, threads=3)
    out = []
    for c in cl:
        try:
            wav = load_audio(c["path"])
        except Exception:                                    # noqa: BLE001
            continue
        meta = dict(lang=lang, split=split, file=Path(c["path"]).name, validated=c["validated"])
        out.append(row(sc, wav, c["text"], kind="said", **meta))
        others = [w for w in words if w.lower() != c["text"].lower()]
        if others:
            out.append(row(sc, wav, others[int(rng.integers(len(others)))], kind="wrong", said=c["text"], **meta))
    prompts = [words[i] for i in rng.choice(len(words), min(12, len(words)), replace=False)]
    for k, text in enumerate(prompts):
        for dur in (1.5, 3.0):
            for name, x in noises(np.random.default_rng((100 if split == "dev" else 500) + k), dur).items():
                out.append(row(sc, x, text, lang=lang, split=split, kind="noise", noise=name, file=f"{name}-{k}-{dur}"))
    return out


def fires(r: dict, few: float = 0.2, peak: float = 0.3) -> bool:
    """The released rule."""
    return r["n_dec"] < few * r["n_ref"] or (r["n_dec"] <= r["n_ref"] and r["peak"] < peak)


def fires_new(r: dict) -> bool:
    """The rule with the waveform condition (scorer._clear_speech): it does not fire when the audio check
    raises nothing and the longest voiced stretch is 50 ms or more."""
    return fires(r) and not (not r["issues"] and r["voiced_run_s"] >= 0.05 - 1e-9)


def report(split: str, rule=fires) -> None:
    R = [r for r in json.loads((OUT / f"short_real_{split}.json").read_text(encoding="utf-8")) if "error" not in r]
    print("lang   said: n  fired  of those scored>=0.5 | wrong: n fired | noise: n fired  not fired and scored>=0.5")
    tot = np.zeros(8, int)
    for lang in LANGS:
        L = [r for r in R if r["lang"] == lang]
        if not L:
            continue
        s, w, z = ([r for r in L if r["kind"] == k] for k in ("said", "wrong", "noise"))
        v = [len(s), sum(map(rule, s)), sum(rule(r) and r["prob"] >= 0.5 for r in s), len(w), sum(map(rule, w)),
             len(z), sum(map(rule, z)), sum((not rule(r)) and r["prob"] >= 0.5 for r in z)]
        tot += v
        print(f"{lang:5s} {v[0]:8d} {v[1]:6d} {v[2]:8d}             | {v[3]:8d} {v[4]:5d} | {v[5]:8d} {v[6]:5d} {v[7]:8d}")
    v = tot
    print(f"all   {v[0]:8d} {v[1]:6d} {v[2]:8d}             | {v[3]:8d} {v[4]:5d} | {v[5]:8d} {v[6]:5d} {v[7]:8d}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=("run", "report"))
    ap.add_argument("--split", default="dev")
    ap.add_argument("--langs", default=",".join(LANGS))
    ap.add_argument("--n", type=int, default=300)
    a = ap.parse_args(argv)
    if a.step == "report":
        print("the rule as released in the first fix")
        report(a.split)
        print("with the waveform condition")
        return report(a.split, fires_new)
    p = OUT / f"short_real_{a.split}.json"
    rows = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
    for lang in a.langs.split(","):
        rows = [r for r in rows if r["lang"] != lang] + run(lang, a.split, a.n)
        p.write_text(json.dumps(rows, ensure_ascii=False))
        print(lang, len(rows), flush=True)


if __name__ == "__main__":
    main()
