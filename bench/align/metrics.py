import numpy as np
from labels import *

def boundary_errors(ref_seg, hyp_seg, hyp_cls):
    """ref_seg [(s, e, class)], hyp_seg [(s, e, label)] -> (start errors, end errors, matched, n ref)"""
    hc = [hyp_cls(h[2]) for h in hyp_seg]
    keep = [i for i, c in enumerate(hc) if c is not None]
    pairs = match([r[2] for r in ref_seg], [hc[i] for i in keep])
    se = [hyp_seg[keep[j]][0] - ref_seg[i][0] for i, j in pairs]
    ee = [hyp_seg[keep[j]][1] - ref_seg[i][1] for i, j in pairs]
    return se, ee, len(pairs), len(ref_seg)

def summary(err):
    a = np.abs(np.asarray(err)) * 1000
    return {"n": len(a), "mean": a.mean(), "median": np.median(a), "bias": float(np.mean(err)) * 1000,
            **{f"<{k}": (a <= k).mean() * 100 for k in (10, 20, 25, 50)}}

def fmt(name, s):
    return f"{name:34s} n={s['n']:5d} mean {s['mean']:5.1f} med {s['median']:5.1f} bias {s['bias']:+5.1f} | <=10 {s['<10']:4.1f} <=20 {s['<20']:4.1f} <=25 {s['<25']:4.1f} <=50 {s['<50']:4.1f}"
