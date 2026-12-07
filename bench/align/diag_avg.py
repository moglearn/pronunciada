"""Student and MFA make different mistakes: is their average closer to the hand labels?"""
import json, sys, numpy as np
from labels import *; from metrics import *; import zalign, refine
from pronunciada.audio import load_audio
split, model, mfa_f = sys.argv[1:4]
rows = [json.loads(l) for l in open("timit.jsonl")]; rows = [r for r in rows if r["split"] == split]
mfa = {json.loads(l)["id"]: json.loads(l) for l in open(mfa_f)}
A = []
for r in rows:
    z = dict(np.load(f"cache/timit_q4/{r['id']}.npz")); wav = load_audio(r["wav"])
    ph, _ = zalign.segment(z, json.loads(str(z["target"])), wav, centre=0.035); ph = refine.refine(model, z, ph, wav, 1)
    zp = [p for p in ph if p]; mp = [p for p in mfa[r["id"]]["phones"] if p[2] not in SIL]; ref = timit_segments(r["phones"])
    pz = dict(match([x[2] for x in ref], [ipa39(p[2]) for p in zp])); pm = dict(match([x[2] for x in ref], [ipa39(p[2]) for p in mp]))
    for i in pz:
        if i in pm:
            for s in (0, 1): A.append((ref[i][s], mp[pm[i]][s], zp[pz[i]][s]))
A = np.array(A); em = A[:, 1] - A[:, 0]; ez = A[:, 2] - A[:, 0]; d = np.abs(A[:, 1] - A[:, 2])
print(fmt("mfa", summary(em))); print(fmt("student", summary(ez))); print(fmt("average", summary((em + ez) / 2)))
for thr in (0.01, 0.02, 0.04):
    k = d <= thr; print(f"agree within {thr*1000:.0f} ms: {k.mean():.1%}"); print(fmt("  average there", summary((em[k] + ez[k]) / 2))); print(fmt("  student elsewhere", summary(ez[~k]))); print(fmt("  mfa elsewhere", summary(em[~k])))
