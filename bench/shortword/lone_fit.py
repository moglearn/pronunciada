"""The word model for a one-word prompt (pronunciada/data/calib/word_lone.json).

    python -m bench.shortword.lone_fit cv        # speaker-held-out check, nothing written
    python -m bench.shortword.lone_fit fit       # fit on all development data and write the file

Why: the shipped word model was trained on words inside sentences. A word recorded alone gives it
inputs it never saw (no neighbours, less context for the speech model), and it turns harsh: of learner
words that five experts rated 10 / 10, it scores 3.7 % below 0.5 inside the sentence and 13.5 % alone.

Data, all real recordings:
  learners  speechocean762 TRAIN words cut out of their sentence (bench/shortword/learner_cut.py);
            labels as for the shipped word model: lenient ok = every sound >= 1.0 and word accuracy
            >= 5, strict ok = every sound >= 1.8 and word accuracy >= 8
  natives   Common Voice single-word clips, development half (bench/shortword/real.py --features):
            the clip against its own word (ok) and against another word (not ok), seven languages
Model: two logistic regressions (lenient, strict) on the shipped word model's own inputs and outputs,
and a ridge regression for the 0-10 word accuracy. Inputs are language-independent (the universal
sound model's statistics), as for the shipped word model. Each group (learners, natives ok, natives
not ok) carries the same total weight per head.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from bench.shortword.carriers import WORK, auc

FEATS = ("zl", "zs", "reg", "wl_mean", "wl_min", "wl_min2", "ws_mean", "ws_min", "ws_min2", "wr_mean", "wr_min",
         "word_mean_llr_sub", "word_min_llr_sub", "word_mean_llr_del", "word_min_llr_del", "word_share_del",
         "log_n_phones", "frames_per_phone")
NATIVE_LANGS = ("en", "de", "es", "fr", "pt", "ru", "ja")
OUT = Path("pronunciada/data/calib/word_lone.json")


def row(d: dict) -> list[float]:
    from pronunciada import word_lone as WL

    return WL.features({"features": FEATS}, {k: [v] for k, v in d["W"].items()}, d["zl"], d["zs"], d["reg"]).tolist()


def load(split: str = "train"):
    """X, labels (len, str, grade or NaN), group (speaker), kind ('learner' | 'said' | 'wrong'), lang, shipped prob."""
    X, yl, ys, yg, grp, kind, lang, shipped = [], [], [], [], [], [], [], []
    tag = "_full" if split == "train" else ""
    for r in json.loads((WORK / f"learner_cut2_en_{split}{tag}.json").read_text()):
        d = r["off"]
        hp = [x for x in r["human_phones"] if x is not None]
        X.append(row(d))
        yl.append(float(r["human"] >= 5 and min(hp, default=2.0) >= 1.0))
        ys.append(float(r["human"] >= 8 and min(hp, default=2.0) >= 1.8))
        yg.append(float(r["human"]))
        grp.append("so-" + r["speaker"]); kind.append("learner"); lang.append("en"); shipped.append(d["prob"])
    nsplit = "dev" if split == "train" else "test"
    for l in NATIVE_LANGS:
        p = WORK / f"real_{l}_{nsplit}_feat.json"
        if not p.exists():
            continue
        for r in json.loads(p.read_text(encoding="utf-8")):
            for k, lab in (("said", 1.0), ("wrong", 0.0)):
                d = r.get(f"{k}_off") or {}
                if "W" not in d:
                    continue
                X.append(row(d)); yl.append(lab); ys.append(lab); yg.append(np.nan)
                grp.append(f"cv-{l}-" + r["speaker"]); kind.append(k); lang.append(l); shipped.append(d["prob"])
    return (np.array(X), np.array(yl), np.array(ys), np.array(yg), np.array(grp), np.array(kind), np.array(lang),
            np.array(shipped))


def weights(kind):
    w = np.ones(len(kind))
    for k in ("learner", "said", "wrong"):
        m = kind == k
        if m.any():
            w[m] = len(kind) / (3.0 * m.sum())
    return w


class Std:
    def fit(self, X):
        self.mu = np.nanmean(X, 0)
        self.sd = np.nanstd(X, 0) + 1e-6
        return self

    def __call__(self, X):
        Z = (X - self.mu) / self.sd
        return np.clip(np.where(np.isfinite(Z), Z, 0.0), -6.0, 6.0)


def fit_heads(X, yl, ys, yg, kind, C=0.3):
    from sklearn.linear_model import LogisticRegression, Ridge

    st = Std().fit(X)
    Z, w = st(X), weights(kind)
    m = {"std": st}
    for name, y in (("len", yl), ("str", ys)):
        m[name] = LogisticRegression(C=C, max_iter=5000).fit(Z, y, sample_weight=w)
    g = np.isfinite(yg)
    m["reg"] = Ridge(alpha=10.0).fit(Z[g], yg[g])      # reported by cv only; the library keeps its own 0-10 word score
    return m


def predict(m, X, s=0.5):
    Z = m["std"](X)
    zl = m["len"].decision_function(Z)
    zs = np.minimum(m["str"].decision_function(Z), zl)
    return 1.0 / (1.0 + np.exp(-((1 - s) * zl + s * zs))), np.clip(m["reg"].predict(Z), 0.0, 10.0)


def report(name, p, g, yg, kind, lang):
    from scipy.stats import pearsonr

    L = kind == "learner"
    h = yg[L]
    out = {"learner_pcc": float(pearsonr(p[L], h)[0]), "learner_auc": auc(p[L][h >= 9], p[L][h <= 5]),
           "h10_below_half": float(np.mean(p[L][h == 10] < 0.5)), "bad_accepted": float(np.mean(p[L][h <= 5] >= 0.5)),
           "grade_pcc": float(pearsonr(g[L], h)[0])}
    print(f"{name:10s} learners: PCC {out['learner_pcc']:.3f} AUC {out['learner_auc']:.3f} rated-10 below 0.5 "
          f"{out['h10_below_half']:.3f} rated<=5 accepted {out['bad_accepted']:.3f} grade PCC {out['grade_pcc']:.3f}")
    for l in NATIVE_LANGS:
        s, w = p[(kind == "said") & (lang == l)], p[(kind == "wrong") & (lang == l)]
        if len(s):
            out[l] = {"said_below_half": float(np.mean(s < 0.5)), "wrong_accepted": float(np.mean(w >= 0.5)), "auc": auc(s, w)}
            print(f"   {l}: said<0.5 {out[l]['said_below_half']:.3f} wrong ok {out[l]['wrong_accepted']:.3f} AUC {out[l]['auc']:.4f}")
    return out


def cv():
    from sklearn.model_selection import GroupKFold

    X, yl, ys, yg, grp, kind, lang, shipped = load()
    p, g = np.zeros(len(X)), np.zeros(len(X))
    for tr, te in GroupKFold(5).split(X, yl, grp):
        m = fit_heads(X[tr], yl[tr], ys[tr], yg[tr], kind[tr])
        p[te], g[te] = predict(m, X[te])
    reg0 = np.zeros(len(X))
    rep = {"shipped": report("shipped", shipped, reg0 + 5.0 + shipped, yg, kind, lang), "lone_cv": report("lone (CV)", p, g, yg, kind, lang)}
    Path("results/tables/shortword_lone_cv.json").write_text(json.dumps(rep, indent=1))


def fit():
    X, yl, ys, yg, grp, kind, lang, shipped = load()
    m = fit_heads(X, yl, ys, yg, kind)
    d = {"format": "pronunciada-word-lone", "version": 1, "features": list(FEATS),
         "mu": m["std"].mu.tolist(), "sd": m["std"].sd.tolist(), "clip": 6.0,
         "len": {"w": m["len"].coef_[0].tolist(), "b": float(m["len"].intercept_[0])},
         "str": {"w": m["str"].coef_[0].tolist(), "b": float(m["str"].intercept_[0])},
         "langs": list(NATIVE_LANGS),
         "n": {k: int((kind == k).sum()) for k in ("learner", "said", "wrong")}}
    OUT.write_text(json.dumps(d, indent=1))
    print("wrote", OUT)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=("cv", "fit"))
    {"cv": cv, "fit": fit}[ap.parse_args().step]()
