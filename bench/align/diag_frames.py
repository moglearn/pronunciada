"""How often does ZIPA's best non-blank token at a frame agree with the hand label of that frame?"""
import json, sys, numpy as np
from labels import *
from pronunciada.acoustic import load_tokens
tok = load_tokens(); cls = [ipa39(t) if i >= 4 else None for i, t in enumerate(tok)]
man, cache = sys.argv[1], sys.argv[2]
hit = tot = blankdom = 0; hb = tb = 0
for line in open(man):
    r = json.loads(line)
    if r["split"] != "dev": continue
    z = np.load(f"{cache}/{r['id']}.npz"); lp = z["lp0"].astype(np.float32)
    seg = timit_segments(r["phones"])
    for t in range(len(lp)):
        c = t * 0.02 + 0.04
        lab = next((s[2] for s in seg if s[0] <= c < s[1]), None)
        if lab is None: continue
        nb = lp[t].copy(); nb[:4] = -1e9
        k = int(nb.argmax()); isb = lp[t, 0] > np.log(0.5)
        ok = compatible(lab, cls[k] or "?") < 0.5
        tot += 1; hit += ok; blankdom += isb
        if isb: tb += 1; hb += ok
print(f"speech frames {tot}; blank-dominated {blankdom / tot:.1%}; best non-blank token right: all {hit / tot:.1%}, in blank-dominated frames {hb / max(tb, 1):.1%}")
