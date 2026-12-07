"""Single words recorded on their own: Common Voice 22.0 clips whose whole sentence is one word (CC0).

    python -m bench.shortword.real run [--langs ...] [--split dev] [--n 400]
    python -m bench.shortword.real report [--split dev]

The clips are picked and split by speaker (dev / test) by $PRONUNCIADA_CACHE/shortword/cv/pick.py before
any scoring. Each clip is scored against its own word ("said") and against another word of the same
language's set, drawn with default_rng(5) ("wrong"), without the native lead-in recordings ("off",
PRONUNCIADA_CARRIER=0) and with them ("on", =1).
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import numpy as np

from bench.shortword.carriers import WORK, auc

CV = WORK / "cv"
LANGS = ("en", "de", "es", "fr", "it", "pt", "ru", "ja", "ko", "zh")
CVL = {"zh": "zh-CN"}
CONDS = (("off", "0"), ("on", "1"))
SET = "manifest"            # or "phrases": 2-4 word prompts (cv/phrases.py)


FEATURES = False            # --features: also store the word model's inputs (bench/shortword/lone_fit.py)


def lone_features(res) -> dict:
    """The word model's inputs and outputs for a one-word result (the same record as learner_cut.py)."""
    c = res._pronunciada                                                    # noqa: SLF001
    o = res.words[0]
    return {"stress": o.stress_prob, "present": o.present_prob,
            "reg": float(np.asarray(c["w_reg"])[0]), "reg_r2": float(np.asarray(c["w_reg_r2"])[0]),
            "zl": float(np.asarray(c["w_zl"])[0]), "zs": float(np.asarray(c["w_zs"])[0]),
            "s_zl": [float(v) for v in np.asarray(c["s_zl"])], "s_zs": [float(v) for v in np.asarray(c["s_zs"])],
            "W": {k: float(np.asarray(v, np.float64)[0]) for k, v in c["W"].items()
                  if np.asarray(v).dtype.kind in "fiub" and np.asarray(v).shape == (1,)}}


def TAG() -> str:
    return "" if SET == "manifest" else "_" + SET


def manifest(lang: str, split: str) -> list[dict]:
    p = CV / f"{SET}_{CVL.get(lang, lang)}.jsonl"
    rows = [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []
    return [r for r in rows if r["split"] == split]


def run(lang: str, split: str, n: int) -> list[dict]:
    import pronunciada
    from pronunciada.audio import load_audio

    rows = manifest(lang, split)
    rng = np.random.default_rng(5)
    if len(rows) > n:
        rows = [rows[i] for i in sorted(rng.choice(len(rows), n, replace=False))]
    words = sorted({r["text"].lower() for r in rows})
    sc = pronunciada.Scorer(lang, threads=3)
    lone = getattr(sc, "word_lone", None)
    out = []
    for r in rows:
        try:
            wav = load_audio(str(CV / "mp3" / CVL.get(lang, lang) / r["file"]))
        except Exception as e:                                              # noqa: BLE001
            out.append({**r, "error": f"{type(e).__name__}: {e}"})
            continue
        others = [w for w in words if w != r["text"].lower()]
        d = {**r, "dur": len(wav) / 16000, "wrong_text": others[int(rng.integers(len(others)))] if others else None}
        for kind, text in (("said", r["text"]), ("wrong", d["wrong_text"])):
            if text is None:
                continue
            for cond, env in CONDS:
                os.environ["PRONUNCIADA_CARRIER"] = env
                if env in ("lone0", "lone1"):                                # the lone-word model off / on, default lead-in
                    os.environ["PRONUNCIADA_CARRIER"] = ""
                    sc.word_lone = lone if env == "lone1" else None
                sc._lp_cache.clear()                                         # noqa: SLF001
                try:
                    res = sc.score(wav, text)
                    w = res.words[0] if res.words else None
                    d[f"{kind}_{cond}"] = {"prob": res.prob, "sounds": getattr(w, "sounds_prob", None),
                                           "phones": [p.prob for x in res.words for p in x.phones], "words": [x.prob for x in res.words],
                                           "score": getattr(w, "score", None), "accuracy": (res.scores or {}).get("accuracy"), "total": (res.scores or {}).get("total"),
                                           "issues": (res.audio or {}).get("issues"), "n_words": len(res.words)}
                    if FEATURES and len(res.words) == 1:
                        d[f"{kind}_{cond}"].update(lone_features(res))
                except Exception as e:                                      # noqa: BLE001
                    d[f"{kind}_{cond}"] = {"error": f"{type(e).__name__}: {e}"}
        out.append(d)
    os.environ.pop("PRONUNCIADA_CARRIER", None)
    return out


def report(split: str):
    rep = {}
    for lang in LANGS:
        p = WORK / f"real{TAG()}_{lang}_{split}.json"
        if not p.exists() or not manifest(lang, split):
            continue
        R = [r for r in json.loads(p.read_text(encoding="utf-8")) if "error" not in r]
        row = {"n": len(R), "words": len({r["text"].lower() for r in R})}
        for c in [c for c in ("off", "on") if any(f"said_{c}" in r for r in R)]:
            s = np.array([r[f"said_{c}"]["prob"] for r in R if "prob" in r.get(f"said_{c}", {})])
            w = np.array([r[f"wrong_{c}"]["prob"] for r in R if "prob" in r.get(f"wrong_{c}", {})])
            row[c] = {"said_below_half": float(np.mean(s < 0.5)), "said_median": float(np.median(s)),
                      "wrong_accepted": float(np.mean(w >= 0.5)), "auc": auc(s, w),
                      "said_rejected_at_5pct_wrong": float(np.mean(s <= np.quantile(w, 0.95))),
                      "not_heard": float(np.mean(["not_heard" in (r[f"said_{c}"].get("issues") or []) for r in R if "prob" in r.get(f"said_{c}", {})]))}
        rep[lang] = row
        print(lang, row["n"], "clips", row["words"], "words |", " | ".join(
            f"{c}: said<0.5 {row[c]['said_below_half']:.3f} wrong ok {row[c]['wrong_accepted']:.3f} AUC {row[c]['auc']:.4f} "
            f"rej@5% {row[c]['said_rejected_at_5pct_wrong']:.3f} nh {row[c]['not_heard']:.3f}" for c in ("off", "on") if c in row))
    Path(f"results/tables/shortword_real{TAG()}_{split}.json").write_text(json.dumps(rep, indent=1))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=("run", "report"))
    ap.add_argument("--langs", default=",".join(LANGS))
    ap.add_argument("--split", default="dev")
    ap.add_argument("--n", type=int, default=400)
    ap.add_argument("--off-only", action="store_true")
    ap.add_argument("--set", default="manifest", choices=("manifest", "phrases"))
    ap.add_argument("--features", action="store_true")
    ap.add_argument("--default", action="store_true", help="one condition, the library's default (French: lead-in on); stored as 'off'")
    ap.add_argument("--out-tag", default="")
    ap.add_argument("--ab", action="store_true", help="'off' = sentence-trained word model, 'on' = the lone-word model (word_lone.py)")
    a = ap.parse_args(argv)
    global SET, CONDS, FEATURES
    SET = a.set
    FEATURES = a.features
    if a.off_only:
        CONDS = (("off", "0"),)
    if a.default:
        CONDS = (("off", ""),)
    if a.ab:
        CONDS = (("off", "lone0"), ("on", "lone1"))
    if a.step == "report":
        return report(a.split)
    for lang in a.langs.split(","):
        if not manifest(lang, a.split):
            continue
        rows = run(lang, a.split, a.n)
        (WORK / f"real{TAG()}_{lang}_{a.split}{a.out_tag}.json").write_text(json.dumps(rows, default=float, ensure_ascii=False))
        print(lang, len(rows), flush=True)


if __name__ == "__main__":
    main()
