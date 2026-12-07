"""Held-out check of the one-word word model (word_lone.py): results/tables/shortword_lone_heldout.json.

    python -m bench.shortword.lone_report

Reads the two A/B runs, each scored once after the model was fixed:
  learner_cut run --split test --conds old,new --tag _ab     speechocean762 TEST words cut out of their sentence
  real run --split test --ab --out-tag _ab                    Common Voice single-word clips, held-out half
"old" is the sentence-trained word model, "new" the lone-word model.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.stats import pearsonr

from bench.shortword.carriers import WORK, auc

LANGS = ("en", "de", "es", "fr", "pt", "ru", "ja")


def learners() -> dict:
    R = json.loads((WORK / "learner_cut2_en_test_ab.json").read_text())
    h = np.array([r["human"] for r in R], float)
    out = {"words": len(R), "speakers": len({r["speaker"] for r in R}),
           "rated_10": int((h == 10).sum()), "rated_5_or_less": int((h <= 5).sum())}
    inp = np.array([r["in_prob"] for r in R])
    out["in_sentence"] = {"rated_10_below_half": float(np.mean(inp[h == 10] < 0.5)),
                          "rated_5_or_less_accepted": float(np.mean(inp[h <= 5] >= 0.5)),
                          "auc": auc(inp[h >= 9], inp[h <= 5]), "pcc": float(pearsonr(inp, h)[0]),
                          "score_pcc": float(pearsonr([r["in_reg"] for r in R], h)[0])}
    for c in ("old", "new"):
        p = np.array([r[c]["prob"] for r in R])
        g = np.array([r[c]["score"] for r in R], float)
        t = np.quantile(p[h <= 5], 1 - out["in_sentence"]["rated_5_or_less_accepted"])
        out[c] = {"rated_10_below_half": float(np.mean(p[h == 10] < 0.5)),
                  "rated_8_9_below_half": float(np.mean(p[(h >= 8) & (h < 10)] < 0.5)),
                  "rated_5_or_less_accepted": float(np.mean(p[h <= 5] >= 0.5)),
                  "auc": auc(p[h >= 9], p[h <= 5]), "pcc": float(pearsonr(p, h)[0]),
                  "score_pcc": float(pearsonr(g, h)[0]),
                  "score_mean": {"10": float(g[h == 10].mean()), "8-9": float(g[(h >= 8) & (h < 10)].mean()),
                                 "6-7": float(g[(h >= 6) & (h < 8)].mean()), "<=5": float(g[h <= 5].mean())}}
    return out


def natives() -> dict:
    out = {}
    for l in LANGS:
        p = WORK / f"real_{l}_test_ab.json"
        if not p.exists():
            continue
        R = [r for r in json.loads(p.read_text(encoding="utf-8"))
             if all("prob" in r.get(f"{k}_{c}", {}) for k in ("said", "wrong") for c in ("off", "on"))]
        row = {"clips": len(R), "words": len({r["text"].lower() for r in R})}
        for c, name in (("off", "old"), ("on", "new")):
            s = np.array([r[f"said_{c}"]["prob"] for r in R])
            w = np.array([r[f"wrong_{c}"]["prob"] for r in R])
            row[name] = {"said_below_half": float(np.mean(s < 0.5)), "wrong_accepted": float(np.mean(w >= 0.5)), "auc": auc(s, w)}
            if c == "on":
                gs = np.array([r["said_on"]["score"] for r in R], float)
                gw = np.array([r["wrong_on"]["score"] for r in R], float)
                row[name]["score_said_mean"], row[name]["score_wrong_mean"] = float(np.nanmean(gs)), float(np.nanmean(gw))
        out[l] = row
    return out


def main():
    rep = {"learners_en": learners(), "natives": natives()}
    Path("results/tables/shortword_lone_heldout.json").write_text(json.dumps(rep, indent=1))
    L = rep["learners_en"]
    print(f"learners: {L['words']} words, {L['speakers']} speakers, {L['rated_10']} rated 10, {L['rated_5_or_less']} rated <= 5")
    for k in ("in_sentence", "old", "new"):
        d = L[k]
        print(f"  {k:12s} rated 10 below 0.5 {d['rated_10_below_half']:.3f}  rated <= 5 accepted {d['rated_5_or_less_accepted']:.3f}  "
              f"AUC {d['auc']:.3f}  PCC {d['pcc']:.3f}  score PCC {d['score_pcc']:.3f}  {d.get('score_mean', '')}")
    for l, r in rep["natives"].items():
        print(f"  {l} {r['clips']} clips: " + " | ".join(
            f"{k}: said<0.5 {r[k]['said_below_half']:.3f} wrong ok {r[k]['wrong_accepted']:.3f} AUC {r[k]['auc']:.4f}" for k in ("old", "new"))
            + f" | score said {r['new']['score_said_mean']:.2f} wrong {r['new']['score_wrong_mean']:.2f}")


if __name__ == "__main__":
    main()
