"""Where the MFA aligner and the ZIPA segmentation agree, how good is the boundary?"""
import json, sys, numpy as np
from labels import *; from metrics import *; import zalign
from pronunciada.audio import load_audio
rows = [json.loads(l) for l in open("timit.jsonl")]; rows = [r for r in rows if r["split"] == "dev"]
mfa = {json.loads(l)["id"]: json.loads(l) for l in open(sys.argv[1])}
A = []   # (ref, mfa, zipa) start times of phones matched by all three
for r in rows:
    z = dict(np.load(f"cache/timit_q4/{r['id']}.npz")); ph, _ = zalign.segment(z, json.loads(str(z["target"])), load_audio(r["wav"]), centre=0.035)
    zp = [p for p in ph if p]; mp = [p for p in mfa[r["id"]]["phones"] if p[2] not in SIL]
    ref = timit_segments(r["phones"])
    pz = dict(match([x[2] for x in ref], [ipa39(p[2]) for p in zp])); pm = dict(match([x[2] for x in ref], [ipa39(p[2]) for p in mp]))
    for i in pz:
        if i in pm: A.append((ref[i][0], mp[pm[i]][0], zp[pz[i]][0]))
A = np.array(A); em = A[:, 1] - A[:, 0]; ez = A[:, 2] - A[:, 0]; d = np.abs(A[:, 1] - A[:, 2])
print("common", len(A)); print(fmt("mfa", summary(em))); print(fmt("zipa", summary(ez))); print(fmt("average", summary((em + ez) / 2)))
for thr in (0.01, 0.02, 0.03):
    k = d <= thr; print(f"agree within {thr*1000:.0f} ms: {k.mean():.1%} of boundaries"); print(fmt("  mfa there", summary(em[k]))); print(fmt("  average there", summary((em[k] + ez[k]) / 2)))
