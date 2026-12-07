"""Where the errors are on a VoxAngeles manifest: first start, inner boundaries, last end; signed."""
import json, os, sys, unicodedata, numpy as np
import zalign, refine
from pronunciada.audio import load_audio
man, cache, model = sys.argv[1:4]
B = {"first start": [], "inner": [], "last end": []}; N = {k: [] for k in B}
for l in open(man):
    r = json.loads(l); p = f"{cache}/{r['id']}.npz"
    if not os.path.exists(p): continue
    z = dict(np.load(p)); wav = load_audio(r["wav"]); hand = r["phones"]; ipa = [unicodedata.normalize("NFD", x[2]) for x in hand]
    if any(not [c for c in s if c in zalign.TID] for s in ipa): continue
    ph, _ = zalign.segment(z, {"words": [{"text": "w", "syllables": [{"phones": [{"ipa": s} for s in ipa]}]}]}, wav, centre=0.035, shifts=(0,))
    if any(q is None for q in ph) or len(ph) != len(hand): continue
    for D, o in ((N, ph), (B, refine.refine(model, z, ph, wav, 1, (0,)) if model != "-" else ph)):
        D["first start"].append(o[0][0] - hand[0][0]); D["last end"].append(o[-1][1] - hand[-1][1])
        D["inner"] += [o[i][0] - hand[i][0] for i in range(1, len(hand))]
for name, D in (("no refiner", N), ("refiner", B)):
    for k, v in D.items():
        a = np.array(v) * 1000
        print(f"{name:11s} {k:12s} n {len(a):6d}  within 20 ms {(np.abs(a) <= 20).mean() * 100:5.1f} %  mean abs {np.abs(a).mean():6.1f}  median signed {np.median(a):+6.1f}  10th/90th pct {np.percentile(a, 10):+.0f}/{np.percentile(a, 90):+.0f}")
