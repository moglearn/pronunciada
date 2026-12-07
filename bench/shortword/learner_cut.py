"""Learner words on their own: speechocean762 words (Mandarin-speaking learners of English, five expert
raters, word accuracy 0-10) cut out of their sentence and scored as a single-word prompt.

    python -m bench.shortword.learner_cut run --split train --n 400
    python -m bench.shortword.learner_cut run --split test --n 400

There is no open set of learners recorded saying single words with human ratings, so this is the nearest
real one: real learner audio, real ratings, an artificial cut (the scorer's own word times, 50 ms of
margin, 10 ms fades, 0.25 s of -70 dBFS noise each side: bench.shortword.carriers.cut). Each word of at
least two sounds and 0.15 s is scored twice: inside its sentence and alone. Stored per word: the human
accuracy, both probabilities, the 0-10 word score, the sound probabilities and the audio check.
"""
from __future__ import annotations

import argparse
import json
import os

import numpy as np

from bench.shortword.carriers import WORK, cut

CONDS = (("off", "0"), ("on", "1"))
EMB = None                  # --emb: a list that collects the first condition's pooled activations per stored word


def run(split: str, n: int, seed: int = 21) -> list[dict]:
    import pronunciada
    from bench.data import load as manifest
    from bench.issue13.collect import load

    recs = sorted(manifest("speechocean762", split=split, lang="en"), key=lambda r: r["id"])
    rng = np.random.default_rng(seed)
    recs = [recs[i] for i in sorted(rng.choice(len(recs), min(n, len(recs)), replace=False))]
    sc = pronunciada.Scorer("en", threads=3)
    LONE = sc.word_lone
    out = []
    for k, r in enumerate(recs):
        try:
            wav = load(r)
            os.environ["PRONUNCIADA_CARRIER"] = "0"
            res = sc.score(wav, r["text"])
        except Exception:                                                   # noqa: BLE001
            continue
        lab = r["labels"]["words"]
        if len(lab) != len(res.words):
            continue
        wreg = np.asarray(res._pronunciada["w_reg"], np.float64)            # noqa: SLF001
        for wi, (w, h) in enumerate(zip(res.words, lab)):
            if len(w.phones) < 2 or w.end - w.start < 0.15:
                continue
            x = cut(wav, w.start, w.end, rng)
            d = {"id": r["id"], "speaker": r["speaker"], "wi": wi, "text": w.text, "n_words": len(lab),
                 "human": h["accuracy"], "human_phones": h["phones_accuracy"], "sent_human": r["labels"]["sentence"],
                 "in_prob": w.prob, "in_sounds": w.sounds_prob, "in_reg": float(wreg[wi]),
                 "in_phones": [p.prob for p in w.phones], "dur": w.end - w.start}
            for cond, env in CONDS:
                os.environ["PRONUNCIADA_CARRIER"] = env
                if env in ("lone0", "lone1"):                               # the lone-word model off / on
                    os.environ["PRONUNCIADA_CARRIER"] = "0"
                    sc.word_lone = LONE if env == "lone1" else None
                if env == "self":                                           # the clip heard after itself
                    import soundfile as sf

                    tmp = str(WORK / f"_self_{os.getpid()}.wav")
                    sf.write(tmp, x, 16000)
                    os.environ["PRONUNCIADA_CARRIER"] = tmp
                    from pronunciada import audio as _A

                    _A._CARRIERS.clear()                                    # noqa: SLF001  (cached by path)
                sc._lp_cache.clear()                                        # noqa: SLF001
                try:
                    one = sc.score(x, w.text)
                except Exception:                                           # noqa: BLE001
                    continue
                c = one._pronunciada                                        # noqa: SLF001
                o = one.words[0]
                d[cond] = {"prob": o.prob, "score": o.score, "total": (one.scores or {}).get("total"), "sounds": o.sounds_prob, "stress": o.stress_prob, "present": o.present_prob,
                           "reg": float(np.asarray(c["w_reg"])[0]), "reg_r2": float(np.asarray(c["w_reg_r2"])[0]),
                           "zl": float(np.asarray(c["w_zl"])[0]), "zs": float(np.asarray(c["w_zs"])[0]),
                           "phones": [p.prob for p in o.phones], "s_reg": [float(v) for v in np.asarray(c["s_reg"])],
                           "s_zl": [float(v) for v in np.asarray(c["s_zl"])], "s_zs": [float(v) for v in np.asarray(c["s_zs"])],
                           "W": {k: float(np.asarray(v, np.float64)[0]) for k, v in c["W"].items()
                                 if np.asarray(v).dtype.kind in "fiub" and np.asarray(v).shape == (1,)},
                           "scores": one.scores, "issues": (one.audio or {}).get("issues")}
                if EMB is not None:
                    d[cond]["_emb"] = np.concatenate([np.asarray(c["word_pooled"]["enc1"], np.float32)[0]]
                                                     + [np.asarray(c["pooled"][k], np.float32) for k in ("enc3", "final")])
            if all(c in d for c, _ in CONDS):
                if EMB is not None:
                    EMB.append(d[CONDS[0][0]].pop("_emb"))
                out.append(d)
        if k % 50 == 0:
            print(k, len(out), flush=True)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=("run",))
    ap.add_argument("--split", default="train")
    ap.add_argument("--n", type=int, default=400)
    ap.add_argument("--conds", default="off,on")
    ap.add_argument("--tag", default="")
    ap.add_argument("--emb", action="store_true")
    a = ap.parse_args(argv)
    global CONDS, EMB
    EMB = [] if a.emb else None
    CONDS = tuple((c, {"off": "0", "on": "1", "self": "self", "old": "lone0", "new": "lone1"}[c]) for c in a.conds.split(","))
    rows = run(a.split, a.n)
    (WORK / f"learner_cut2_en_{a.split}{a.tag}.json").write_text(json.dumps(rows, default=float))
    if EMB is not None:
        np.save(WORK / f"learner_cut2_en_{a.split}{a.tag}_emb.npy", np.stack(EMB))
    print("done", len(rows))


if __name__ == "__main__":
    main()
