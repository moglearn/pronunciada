"""Single-syllable Mandarin tone model, second fit (issue 16).

    python -m bench.prosody.issue16.head2 shipped                 # the shipped model on every set
    python -m bench.prosody.issue16.head2 cv   [--win ext] [--level 1] [--aug 0.3]   # speaker-grouped CV on TRAIN
    python -m bench.prosody.issue16.head2 test [--win ext] [--level 1] [--save 1]

Reads the captures of bench/prosody/issue16/capture3.py ($PRONUNCIADA_CACHE/issue16/cap/all_*.pkl: the
Common Voice one-character clips and AISHELL-3 cut-out syllables of issue 12, with their speaker
split; h16_base.pkl: the recordings attached to issue 16, never trained on). --win: which syllable
window the sequence model's probabilities come from (def: as aligned; ext: end moved to the end of
the voiced stretch; extn: nucleus end moved too). --level 1: the model also reads the pitch level.
--aug S: a share S of the tone-4 training clips again with a simulated creaky ending (tried, not used).
--iters / --leaves: model size (shipped: 400 / 31)."""
import collections
import glob
import os
import pickle
import sys

import numpy as np

from pronunciada import prosody as PR
from pronunciada.prosody import isolated as ISO

CACHE = os.path.expanduser(os.path.join(os.environ.get("PRONUNCIADA_CACHE", "~/.cache/pronunciada"), "issue16"))
args = sys.argv[2:]
OPT = {args[i].lstrip("-"): args[i + 1] for i in range(0, len(args) - 1, 2)}
WIN = OPT.get("win", "def")
LEVEL = OPT.get("level", "0") == "1"


def feats(d, win=None, level=None):
    win = WIN if win is None else win
    level = LEVEL if level is None else level
    P = d["P"].get(win, d["P"]["def"])
    ws, we = d["win"].get(win, d["win"]["def"])[:2]
    lo, hi = max(0, ws - ISO.CTX_BEFORE), min(len(d["f0"]), we + ISO.CTX_AFTER)
    return ISO.features(P, d["f0"][lo:hi], d["voiced"][lo:hi], d["voicing"][lo:hi], ws - lo, we - lo,
                        level=level)


def load():
    items = []
    for p in sorted(glob.glob(os.path.join(CACHE, "cap", "all_*.pkl"))):
        items += pickle.load(open(p, "rb"))
    hp = os.path.join(CACHE, "h16_base.pkl")
    if os.path.exists(hp):
        items += pickle.load(open(hp, "rb"))
    out = []
    for d in items:
        if "P" not in d:
            continue
        r = d["rec"]
        if d["exp"] != r["tone"]:
            continue
        grp = {"dev": "TRAIN", "a3train": "TRAIN", "test": "CVTEST", "a3test": "A3TEST", "issue": "ISSUE12",
               "h16": "H16"}[r["split"]]
        out.append(dict(d=d, y=r["tone"], grp=grp, spk=r["engine"] + ":" + str(r["voice"]),
                        ch=r.get("text") or r.get("pinyin")))
    return out


def creak_copies(rows, share, seed=int(OPT.get("seed", 11))):
    """Tone-4 training clips again, with the pitch of the last 25 to 60 % of the voiced stretch halved:
    what the pitch tracker returns when a falling tone ends in creaky voice (issue 16). The sequence
    model's probabilities are kept as they are."""
    rng = np.random.default_rng(seed)
    out = []
    for r in rows:
        if r["y"] != 4 or rng.random() >= share:
            continue
        d = dict(r["d"])
        f0 = d["f0"].copy()
        ws, we = d["win"].get(WIN, d["win"]["def"])[:2]
        v = d["voiced"] & (f0 > 0)
        rs = [q for q in ISO._runs(v) if q[1] > ws - 5 and q[0] < we + 5]
        if not rs:
            continue
        idx = np.flatnonzero(v[rs[0][0]:rs[-1][1]]) + rs[0][0]
        if len(idx) < 12:
            continue
        cut = idx[int(len(idx) * (1 - rng.uniform(0.25, 0.6)))]
        sel = v & (np.arange(len(f0)) >= cut)
        f0[sel] = np.maximum(f0[sel] / 2.0, 50.0)
        d["f0"] = f0
        out.append(dict(r, d=d, aug=True))
    return out


def fit(rows, X):
    from sklearn.ensemble import HistGradientBoostingClassifier

    m = HistGradientBoostingClassifier(max_iter=int(OPT.get("iters", 200)), learning_rate=float(OPT.get("lr", 0.05)),
                                       max_leaf_nodes=int(OPT.get("leaves", 15)), l2_regularization=1.0,
                                       random_state=0)
    y = np.array([r["y"] for r in rows])
    cnt = collections.Counter(y)
    w = np.array([1.0 / cnt[k] for k in y]) * len(y) / 4
    m.fit(X, y, sample_weight=w)
    return m


def shift(P, b):
    P = np.clip(P, 1e-6, 1 - 1e-6)
    return 1 / (1 + np.exp(-(np.log(P / (1 - P)) + b)))


def auc(pos, neg):
    pos, neg = np.asarray(pos), np.asarray(neg)
    r = np.argsort(np.argsort(np.concatenate([pos, neg]), kind="stable")) + 1.0
    return (r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def evaluate(rows, P, b=0.0):
    """P: [n, 4] probabilities of tones 1-4 before the calibration shift b."""
    y = np.array([r["y"] for r in rows])
    Ps = shift(P, b)
    tp = Ps[np.arange(len(y)), y - 1]
    wr = np.concatenate([Ps[i, [u for u in range(4) if u != y[i] - 1]] for i in range(len(y))]) if len(y) else np.zeros(0)
    heard = P.argmax(1) + 1
    return dict(n=len(y), acc=float((heard == y).mean()), FA=float((tp < 0.5).mean()), WA=float((wr >= 0.5).mean()),
                AUC=float(auc(tp, wr)),
                by={int(t): (int((y == t).sum()), round(float((heard[y == t] == t).mean()), 3),
                             round(float((tp[y == t] >= 0.5).mean()), 3)) for t in sorted(set(y))})


def fmt(e):
    return (f"n={e['n']:5d} top-1 {e['acc']:.3f}  flagged {e['FA']:.3f}  wrong accepted {e['WA']:.3f}  AUC {e['AUC']:.3f}"
            f"  by tone (n, top-1, pass): {e['by']}")


def report(rows, P, b, title):
    print(f"== {title} (shift {b:+.3f})")
    for g in ("CVTEST", "A3TEST", "ISSUE12"):
        idx = [i for i, r in enumerate(rows) if r["grp"] == g]
        if idx:
            print(f"{g:8s}", fmt(evaluate([rows[i] for i in idx], P[idx], b)))
    for spk in ("female", "male"):
        idx = [i for i, r in enumerate(rows) if r["grp"] == "H16" and r["spk"] == "h16:" + spk]
        if idx:
            print(f"H16 {spk:6s}", fmt(evaluate([rows[i] for i in idx], P[idx], b)))
    idx = [i for i, r in enumerate(rows) if r["grp"] == "H16" and r["y"] in (2, 3)]
    if idx:
        print("H16 tones 2 and 3, both speakers", fmt(evaluate([rows[i] for i in idx], P[idx], b)))


def main():
    mode = sys.argv[1]
    rows = load()
    print("rows", dict(collections.Counter(r["grp"] for r in rows)), "| win", WIN, "| level", LEVEL)
    if mode == "shipped":
        lv = ISO.options(PR.DATA)["level"]
        for win in ("def", "ext", "extn"):
            P = np.array([ISO.predict(feats(r["d"], win, lv), PR.DATA)[0] for r in rows])
            report(rows, P, ISO._model(str(PR.DATA))[1]["logit_shift"], f"shipped model, window {win}")
        return
    X = np.array([feats(r["d"]) for r in rows])
    tr = [i for i, r in enumerate(rows) if r["grp"] == "TRAIN"]
    train = [rows[i] for i in tr]
    spk = sorted({r["spk"] for r in train})
    rng = np.random.default_rng(7)
    fold = {s: int(rng.integers(5)) for s in spk}
    AUG = float(OPT.get("aug", 0))
    extra = creak_copies(train, AUG) if AUG else []
    Xe = np.array([feats(r["d"]) for r in extra]) if extra else np.zeros((0, X.shape[1]))
    print("creak copies", len(extra))
    Pcv = np.zeros((len(train), 4))
    for f in range(5):
        a = [k for k, r in enumerate(train) if fold[r["spk"]] != f]
        b_ = [k for k, r in enumerate(train) if fold[r["spk"]] == f]
        ea = [k for k, r in enumerate(extra) if fold[r["spk"]] != f]
        Pcv[b_] = fit([train[k] for k in a] + [extra[k] for k in ea],
                      np.concatenate([X[tr][a], Xe[ea]])).predict_proba(X[tr][b_])
    # calibration as in issue 12: wrong tones accepted as often as by the sequence model on TRAIN
    target = float(OPT.get("wa", 0.0)) or None
    if target is None:
        import json

        platt = json.load(open(PR.DATA / f"{PR.TONE_MODEL}.json", encoding="utf-8"))["platt"]
        cur = np.array([[float(PR._platt(min(1.0, float(q)), platt)) for q in r["d"]["P"]["def"].max(0)[:4]]
                        for r in train])
        y = np.array([r["y"] for r in train])
        target = float(np.mean([cur[i, u] >= 0.5 for i in range(len(y)) for u in range(4) if u != y[i] - 1]))
    lo, hi = -6.0, 6.0
    for _ in range(40):
        b = (lo + hi) / 2
        if evaluate(train, Pcv, b)["WA"] > target:
            hi = b
        else:
            lo = b
    print(f"calibration: target wrong-acceptance {target:.3f} -> shift {b:+.3f}")
    print("TRAIN (cross-validated)", fmt(evaluate(train, Pcv, b)))
    if mode == "cv":
        # the issue-16 recordings under the cross-validated folds' sibling: one model on all of TRAIN
        m = fit(train + extra, np.concatenate([X[tr], Xe]))
        report(rows, m.predict_proba(X), b, "fit on TRAIN")
        return
    m = fit(train + extra, np.concatenate([X[tr], Xe]))
    report(rows, m.predict_proba(X), b, "fit on TRAIN")
    if OPT.get("save") == "1":
        pickle.dump(dict(model=m, shift=b, win=WIN, level=LEVEL, aug=AUG, n_features=X.shape[1],
                         iters=int(OPT.get("iters", 200)), leaves=int(OPT.get("leaves", 15))),
                    open(os.path.join(CACHE, f"head_{WIN}_{int(LEVEL)}.pkl"), "wb"))


if __name__ == "__main__":
    main()
