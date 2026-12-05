"""Issue #13: how often candidate "no speech" rules fire per group of bench/issue13/collect.py.

    python -m bench.issue13.analyse [rows.json]
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict

import numpy as np

from bench.issue13.collect import OUT

RULES = {
    "n_dec == 0": lambda r: r["n_dec"] == 0,
    "n_dec <= 1": lambda r: r["n_dec"] <= 1,
    "n_dec < 0.2 n_ref": lambda r: r["n_dec"] < 0.2 * r["n_ref"],
    "n_dec < 0.34 n_ref": lambda r: r["n_dec"] < 0.34 * r["n_ref"],
    "n_dec <= max(1, 0.2 n_ref)": lambda r: r["n_dec"] <= max(1, 0.2 * r["n_ref"]),
    "n_dec <= max(1, 0.25 n_ref)": lambda r: r["n_dec"] <= max(1, 0.25 * r["n_ref"]),
}


def main():
    R = [r for r in json.loads(open(sys.argv[1] if len(sys.argv) > 1 else OUT / "rows.json").read())]
    err = [r for r in R if "error" in r]
    R = [r for r in R if "error" not in r]
    print("rows", len(R), "errors", len(err), sorted({e["error"][:80] for e in err})[:5])
    G = defaultdict(list)
    for r in R:
        G[(r["kind"], r["unit"])].append(r)
    q = lambda v, p: np.round(np.percentile(v, p), 3).tolist() if len(v) else None
    for g, rs in sorted(G.items()):
        ratio = [r["n_dec"] / r["n_ref"] for r in rs]
        tot = [r["scores"]["total"] for r in rs if r["scores"]]
        print(f"\n{g} n={len(rs)}")
        print("  n_dec/n_ref  p1 p5 p50 p95 p99", q(ratio, [1, 5, 50, 95, 99]), " n_dec p1 p50 max", q([r["n_dec"] for r in rs], [1, 50, 100]))
        print("  prob p5 p50 p95", q([r["prob"] for r in rs], [5, 50, 95]), " total p5 p50 p95", q(tot, [5, 50, 95]),
              " completeness mean", round(float(np.mean([r["completeness"] for r in rs])), 3),
              " prob>=0.5:", round(float(np.mean([r["prob"] >= 0.5 for r in rs])), 3),
              " gate:", round(float(np.mean([bool(r["audio"]["issues"]) for r in rs])), 3))
        for name, f in RULES.items():
            fire = [f(r) for r in rs]
            by = defaultdict(list)
            for r, x in zip(rs, fire):
                by[r.get("noise") or r["lang"]].append(x)
            worst = sorted(((round(float(np.mean(v)), 2), k) for k, v in by.items()), reverse=g[0] != "noise")[:3]
            print(f"  {name:28s} fires {np.mean(fire):.3f}   {'highest' if g[0] != 'noise' else 'lowest'}: {worst}")


def after(path, out=None):
    """The rule as shipped, read from the scorer's own output: per group, how often `not_heard` is
    raised, the mean overall score and the share of words passed (prob >= 0.5)."""
    R = [r for r in json.loads(open(path).read()) if "error" not in r]
    G = defaultdict(list)
    for r in R:
        G[(r["kind"], r["unit"])].append(r)
    rows = []
    for (kind, unit), rs in sorted(G.items()):
        nh = [("not_heard" in (r["audio"]["issues"] or [])) for r in rs]
        langs = defaultdict(list)
        for r, x in zip(rs, nh):
            langs[r["lang"]].append(x)
        rows.append({"kind": kind, "unit": unit, "n": len(rs), "not_heard": round(float(np.mean(nh)), 4),
                     "not_heard_n": int(np.sum(nh)),
                     "any_issue": round(float(np.mean([bool(r["audio"]["issues"]) for r in rs])), 4),
                     "mean_total": round(float(np.mean([(r["scores"] or {}).get("total", 0.0) for r in rs])), 2),
                     "sentence_prob_ge_0.5": round(float(np.mean([r["prob"] >= 0.5 for r in rs])), 4),
                     "not_heard_by_lang": {k: round(float(np.mean(v)), 3) for k, v in sorted(langs.items())}})
        print(rows[-1])
    if out:
        with open(out, "w") as f:
            json.dump({"rule": "see pronunciada.scorer.NOT_HEARD", "groups": rows}, f, indent=1)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "after":
        after(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    else:
        main()
