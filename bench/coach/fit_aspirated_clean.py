"""The aspiration head refitted without the three languages whose reference sounds come from
share-alike lexicons (issue #14).

    python -m bench.coach.fit_aspirated_clean          # -> pronunciada/data/sounds/aspirated_head.npz

pronunciada/data/sounds/attr_heads.npz is fitted on FLEURS train of all ten languages; the labels
of it / pt / ru are attributes of reference sounds built from the CC BY-SA WikiPron lexicons
(docs/LICENSING.md, open question 4). This file holds the one head that scoring reads for Korean
and Mandarin, "aspirated", fitted by the same rule as bench/coach/fit_r4.py heads on the other
seven languages only: en zh ja es fr de ko (FLEURS train, CC BY 4.0; references from the
project's own rules, CMUdict, ipa-dict, pyopenjtalk and pypinyin, none share-alike).
Same variants, same choice (best "honest" accuracy on the audit swaps, at most 2,500 sounds per
language). Report: results/tables/aspirated_head_clean.json.
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from bench.coach import fit_r4 as F
from pronunciada import attr_heads as AH

LANGS = ("en", "zh", "ja", "es", "fr", "de", "ko")
OUT = Path("pronunciada/data/sounds/aspirated_head.npz")
H = "aspirated"


def main():
    V, C, L, labs = F.train_rows()
    nat, sw = F.audit_rows()
    classes = list(AH.HEADS[H][1])
    rng = np.random.default_rng(0)
    idx = [i for i, lb in enumerate(labs) if H in lb]
    pick = []
    for l in LANGS:
        li = [i for i in idx if L[i] == l]
        if len(li) > F.PER_LANG:
            li = list(rng.choice(li, F.PER_LANG, replace=False))
        pick += li
    pick = np.array(sorted(pick))
    y = np.array([labs[i][H] for i in pick])
    nat_labs = [AH.labels(p) for p in nat["ipa"]]
    ni = np.array([i for i, lb in enumerate(nat_labs) if H in lb])
    ny = np.array([nat_labs[i][H] for i in ni])
    items = []
    for s in sw:
        t = F.truth_of(s)
        if t is None:
            continue
        a, r = AH.labels(t[0]), AH.labels(t[1])
        if H in a and H in r and a[H] != r[H]:
            items.append((s, a[H], r[H]))
    old = AH.AttrHeads.load("pronunciada/data/sounds/attr_heads.npz").heads[H]
    res, models = {}, {}

    def score(pred_fn, key):
        Pn = pred_fn(nat["V"][ni], nat["C"][ni])
        pn = np.array(classes)[Pn.argmax(1)]
        Ps = pred_fn(np.stack([s["V"] for s, _, _ in items]), np.stack([s["C"] for s, _, _ in items]))
        ps = np.array(classes)[Ps.argmax(1)]
        by = defaultdict(list)
        for p, (s, a, r) in zip(ps, items):
            by[s["lang"]].append((p == a, p == r))
        res[key] = {"native_acc": float(np.mean(pn == ny)),
                    "native_by_lang": {l: float(np.mean(pn[nat["lang"][ni] == l] == ny[nat["lang"][ni] == l]))
                                       for l in F.LANGS if (nat["lang"][ni] == l).any()},
                    "swap_n": len(items), "swap_honest": float(np.mean([p == a for p, (_, a, _) in zip(ps, items)])),
                    "swap_follows_ref": float(np.mean([p == r for p, (_, _, r) in zip(ps, items)])),
                    "swap_by_lang": {l: {"n": len(v), "honest": float(np.mean([x for x, _ in v])),
                                         "follows_ref": float(np.mean([q for _, q in v]))} for l, v in sorted(by.items())}}

    def old_fn(Vx, Cx):
        X = np.concatenate([Vx[:, old["cols"]], Cx[:, old["cols"]]], 1) if old["ctx"] else Vx[:, old["cols"]]
        return F.predict(old, X)

    score(old_fn, "shipped_ten_languages")
    for vn, sl in F.VARIANTS.items():
        for ctx in (False, True):
            key = f"{vn}{'+ctx' if ctx else ''}"
            m = F.fit_head(F.design(V[pick], C[pick], sl, ctx), y, classes)
            models[key] = (m, sl, ctx)
            score(lambda Vx, Cx, m=m, sl=sl, ctx=ctx: F.predict(m, F.design(Vx, Cx, sl, ctx)), key)
            print(key, {k: round(v, 3) for k, v in res[key].items() if isinstance(v, float)}, flush=True)
    cand = {k: v for k, v in res.items() if k in models}
    best = max(cand, key=lambda k: (cand[k]["swap_honest"], cand[k]["native_acc"]))
    assert cand[best]["swap_honest"] >= 0.6 and cand[best]["swap_honest"] > cand[best]["swap_follows_ref"]
    m, sl, ctx = models[best]
    z = {"heads": np.array([H]), f"{H}/cols": np.arange(sl.start, sl.stop).astype(np.int16),
         f"{H}/ctx": np.array([ctx]), f"{H}/mu": m["mu"].astype(np.float16), f"{H}/sd": m["sd"].astype(np.float16),
         f"{H}/W": m["W"].astype(np.float16), f"{H}/b": m["b"].astype(np.float32), f"{H}/classes": np.array(classes)}
    np.savez_compressed(OUT, **z)
    rep = {"head": H, "train_langs": list(LANGS), "n_train": int(len(pick)),
           "n_train_by_lang": {l: int(sum(L[i] == l for i in pick)) for l in LANGS}, "chosen": best, "variants": res}
    Path("results/tables/aspirated_head_clean.json").write_text(json.dumps(rep, indent=1, default=float))
    print("chosen", best, json.dumps({k: res[k] for k in (best, "shipped_ten_languages")}, indent=0, default=float))



def caps():
    """python -m bench.coach.fit_aspirated_clean caps: the round-17 cap (s0, slope) and coaching bars
    for ko / zh refitted with this head by the rule of bench/round17/fit.py (FLEURS validation), and
    both heads on the held-out FLEURS test chunks (looked at once). Written as the "permissive" block
    of the ko / zh aspiration entries of data/sounds/contrast_heads.json (the default entries are not
    changed); report results/tables/aspirated_head_clean_caps.json."""
    from bench.round17 import fit as R

    cfg_p = Path("pronunciada/data/sounds/contrast_heads.json")
    cfg = json.loads(cfg_p.read_text(encoding="utf-8"))
    clean = AH.AttrHeads.load(OUT)
    full = AH.AttrHeads.load("pronunciada/data/sounds/attr_heads.npz")
    rep = {"langs": {}}
    for lang in ("ko", "zh"):
        entry = next(e for e in cfg["langs"][lang] if e["contrast"] == "aspiration")
        R.AH.shipped = lambda: clean
        D = R.prepare(lang, "validation")
        r = R.fit_cap(D, lang, "aspiration")
        b = r["best"]
        assert r["adopted"] and r["members"] == entry["members"]
        bars = R.coach_bars(D, lang, "aspiration", b)
        # coaching bars only where the shipped entry has them (Mandarin: coaching off, see coach_note)
        coach = {s: (v["bar"] if entry["coach"].get(s) is not None else None) for s, v in bars.items()}
        new = {"file": OUT.name, "s0": b["s0"], "slope": b["slope"], "coach": coach}
        out = {"shipped": {k: entry[k] for k in ("s0", "slope")}, "permissive": new, "q": b["q"]}
        mem = set(r["members"])
        for split in ("validation", "test"):
            for name, heads, e in (("shipped", full, entry), ("permissive", clean, new)):
                R.AH.shipped = lambda heads=heads: heads
                D = R.prepare(lang, split)
                s = [R.evidence(D[k], "aspirated", mem) for k in ("nat", "ed", "pl")]
                out.setdefault(split, {})[name] = R.metrics(D, "aspiration", *s, e["s0"], e["slope"])
                if name == "shipped":
                    out[split]["no_cap"] = R.metrics(D, "aspiration", *s, 0.0, None)
        rep["langs"][lang] = out
        entry["permissive"] = new
    Path("results/tables/aspirated_head_clean_caps.json").write_text(json.dumps(rep, indent=1, default=float))
    cfg_p.write_text(json.dumps(cfg, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    import sys

    {"fit": main, "caps": caps}[sys.argv[1] if len(sys.argv) > 1 else "fit"]()
