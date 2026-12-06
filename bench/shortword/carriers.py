"""Single-word prompts in every language: does the French fix of issue #10 (a lone short word is heard
after native speech, pronunciada.audio.carriers) help the other languages?

    python -m bench.shortword.carriers build  [--langs ...]     # carriers from FLEURS TRAIN, French recipe
    python -m bench.shortword.carriers run    [--langs ...] [--n 100]
    python -m bench.shortword.carriers report                    # -> results/tables/shortword_carriers.json

Carriers (experiment files in $PRONUNCIADA_CACHE/shortword/, shipped only where adopted): the first
1.4-1.7 s, cut 40 ms after a word end, of the first six FLEURS train recordings by id in which every
word up to the cut scores >= 0.8; peak-normalised to 0.5, int16 (bench/sound_feedback/isolated_words.py).
Test words (FLEURS VALIDATION, natives; the carriers come from train): per language N recordings drawn
with default_rng(12); from each one word of at least two sounds and 0.15 s, cut at the scorer's word
times with 50 ms of margin, 10 ms fades, 0.25 s of -70 dBFS noise on each side.
  said    the cut word with itself as the text
  wrong   the cut word with the next recording's cut word as the text (a different word)
Conditions: "off" (PRONUNCIADA_CARRIER=0) and "on" (the language's carriers).
Rule, fixed before the run: carriers are adopted for a language when, with them, the share of correctly
said words scored below 0.5 falls by at least a fifth AND the said-vs-wrong AUC of the word score does not
fall by more than 0.005. French (already shipped) is the reference row.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import numpy as np

from bench.issue13.collect import load

SR = 16000
LANGS = ("en", "de", "es", "fr", "it", "pt", "ru", "ja", "ko", "zh")
WORK = Path(os.environ.get("PRONUNCIADA_CACHE") or Path.home() / ".cache" / "pronunciada") / "shortword"
OUT = Path("results/tables/shortword_carriers.json")


def car_path(lang: str) -> Path:
    return WORK / f"carriers_{lang}.npz"


def build(lang: str, sc) -> None:
    from bench.data import load as manifest
    from pronunciada.audio import EDGE_FRAME

    p = car_path(lang)
    if p.exists():
        return
    out, meta = {}, []
    os.environ["PRONUNCIADA_CARRIER"] = "0"
    for rec in sorted(manifest("fleurs", split="train", lang=lang), key=lambda r: r["id"]):
        if len(out) >= 6:
            break
        try:
            wav = load(rec)
            res = sc.score(wav, rec["text"])
        except Exception:                                                   # noqa: BLE001
            continue
        ends = [w.end for w in res.words]
        ok = [e for k, e in enumerate(ends) if 1.4 <= e + 0.04 <= 1.7 and all(w.prob >= 0.8 for w in res.words[:k + 1])]
        if not ok:
            continue
        x = wav[:int((ok[0] + 0.04) * SR)]
        x = x[:len(x) // EDGE_FRAME * EDGE_FRAME].astype(np.float64)
        n = int(0.01 * SR)
        x[-n:] *= np.linspace(1.0, 0.0, n)
        x = x / max(float(np.abs(x).max()), 1e-6) * 0.5
        out[f"c{len(out)}"] = (x * 32767).astype(np.int16)
        meta.append({"id": rec["id"], "seconds": round(len(x) / SR, 2), "words": [w.text for w in res.words if w.end <= ok[0]]})
        print(lang, "carrier", meta[-1], flush=True)
    WORK.mkdir(parents=True, exist_ok=True)
    np.savez(p, **out)
    (WORK / f"carriers_{lang}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))


def cut(wav, s, e, rng):
    x = wav[max(0, int((s - 0.05) * SR)): int((e + 0.05) * SR)].astype(np.float32).copy()
    n = int(0.01 * SR)
    if len(x) > 2 * n:
        x[:n] *= np.linspace(0, 1, n, dtype=np.float32)
        x[-n:] *= np.linspace(1, 0, n, dtype=np.float32)
    pad = lambda: (rng.standard_normal(int(0.25 * SR)) * 10 ** (-70 / 20)).astype(np.float32)
    return np.concatenate([pad(), x, pad()])


def run(lang: str, sc, n: int) -> list[dict]:
    from bench.pipeline.common import records

    rng = np.random.default_rng(12)
    recs = records("fleurs-validation", lang=lang)
    recs = [recs[i] for i in sorted(rng.choice(len(recs), min(n, len(recs)), replace=False))]
    os.environ["PRONUNCIADA_CARRIER"] = "0"
    cuts = []
    for r in recs:
        wav = load(r)
        res = sc.score(wav, r["text"])
        ws = [w for w in res.words if len(w.phones) >= 2 and w.end - w.start >= 0.15 and w.prob >= 0.5]
        if ws:
            w = ws[int(rng.integers(len(ws)))]
            cuts.append({"id": r["id"], "text": w.text, "n_phones": len(w.phones), "in_sentence": w.prob,
                         "wav": cut(wav, w.start, w.end, rng)})
    rows = []
    on = "" if lang == "fr" and not car_path(lang).exists() else str(car_path(lang))
    for k, c in enumerate(cuts):
        o = cuts[(k + 1) % len(cuts)]
        for kind, text in (("said", c["text"]), ("wrong", o["text"])):
            if kind == "wrong" and text.lower() == c["text"].lower():
                continue
            d = {"lang": lang, "id": c["id"], "kind": kind, "text": text, "audio_word": c["text"],
                 "n_phones": c["n_phones"], "in_sentence": c["in_sentence"]}
            for cond, env in (("off", "0"), ("on", on or "1")):
                os.environ["PRONUNCIADA_CARRIER"] = env
                sc._lp_cache.clear()        # noqa: SLF001  (the scorer caches the model's output per recording)
                try:
                    res = sc.score(c["wav"], text)
                    d[cond] = {"prob": res.prob, "word": res.words[0].prob if res.words else None,
                               "phones": [p.prob for w in res.words for p in w.phones],
                               "issues": (res.audio or {}).get("issues")}
                except Exception as e:                                      # noqa: BLE001
                    d[cond] = {"error": f"{type(e).__name__}: {e}"}
            rows.append(d)
    os.environ.pop("PRONUNCIADA_CARRIER", None)
    return rows


def auc(pos, neg):
    from scipy.stats import rankdata

    r = rankdata(np.concatenate([pos, neg]))
    return float((r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def report():
    rep = {"protocol": __doc__, "langs": {}}
    for lang in LANGS:
        p = WORK / f"rows_{lang}.json"
        if not p.exists():
            continue
        R = [r for r in json.loads(p.read_text(encoding="utf-8")) if all("error" not in r[c] for c in ("off", "on"))]
        row = {"n_said": sum(r["kind"] == "said" for r in R), "n_wrong": sum(r["kind"] == "wrong" for r in R)}
        for c in ("off", "on"):
            s = np.array([r[c]["prob"] for r in R if r["kind"] == "said"])
            w = np.array([r[c]["prob"] for r in R if r["kind"] == "wrong"])
            row[c] = {"said_below_half": float(np.mean(s < 0.5)), "said_median": float(np.median(s)),
                      "wrong_accepted": float(np.mean(w >= 0.5)), "auc": auc(s, w),
                      "not_heard_said": float(np.mean(["not_heard" in (r[c]["issues"] or []) for r in R if r["kind"] == "said"]))}
        a, b = row["off"], row["on"]
        row["adopt"] = bool(b["said_below_half"] <= 0.8 * a["said_below_half"] and a["said_below_half"] > 0
                            and b["auc"] >= a["auc"] - 0.005)
        rep["langs"][lang] = row
        print(lang, row["n_said"], "| said<0.5", round(a["said_below_half"], 3), "->", round(b["said_below_half"], 3),
              "| wrong accepted", round(a["wrong_accepted"], 3), "->", round(b["wrong_accepted"], 3),
              "| AUC", round(a["auc"], 4), "->", round(b["auc"], 4), "| adopt", row["adopt"])
    OUT.write_text(json.dumps(rep, indent=1))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=("build", "run", "report"))
    ap.add_argument("--langs", default=",".join(LANGS))
    ap.add_argument("--n", type=int, default=100)
    a = ap.parse_args(argv)
    if a.step == "report":
        return report()
    import pronunciada

    for lang in a.langs.split(","):
        sc = pronunciada.Scorer(lang, threads=3)
        if a.step == "build":
            if lang != "fr":
                build(lang, sc)
        else:
            rows = run(lang, sc, a.n)
            WORK.mkdir(parents=True, exist_ok=True)
            (WORK / f"rows_{lang}.json").write_text(json.dumps(rows, default=float))
            print(lang, len(rows), flush=True)


if __name__ == "__main__":
    main()
