"""Is the median of several MFA models closer to the hand labels than one of them?"""
import json, sys, numpy as np
from labels import *; from metrics import *
rows = [json.loads(l) for l in open("timit.jsonl")]; rows = [r for r in rows if r["split"] == "dev"]
M = [{json.loads(l)["id"]: json.loads(l) for l in open(f)} for f in sys.argv[1:]]
S = [[] for _ in M]; med = []; n3 = 0
for r in rows:
    ref = timit_segments(r["phones"]); per = []
    for m in M:
        mp = [p for p in m[r["id"]]["phones"] if p[2] not in SIL]
        per.append({i: mp[j] for i, j in match([x[2] for x in ref], [ipa39(p[2]) for p in mp])})
    for i in range(len(ref)):
        have = [p[i][0] for p in per if i in p]
        if len(have) == len(M):
            for k, p in enumerate(per): S[k].append(p[i][0] - ref[i][0])
            med.append(float(np.median(have)) - ref[i][0])
for k, f in enumerate(sys.argv[1:]): print(fmt(f.split("mfa-")[-1][:6], summary(S[k])))
print(fmt("median", summary(med)))
