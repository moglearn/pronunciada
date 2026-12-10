"""A check that needs no reference: how much quiet audio does each aligner put inside words? A long pause that ends
up inside a word (or a word that ends up inside a pause) shows here whichever system made the mistake.
Quiet = a run of at least 200 ms below the recording's own threshold between its noise level and its speech level
(Otsu's method on 25 ms frame energy). Reported: seconds of such runs inside word intervals, per hour of audio."""
import json, os, sys, numpy as np
from labels import *; import zalign, refine
from pronunciada.audio import load_audio
man, cache, mfa, model = sys.argv[1:5]
ACT = None
T = {json.loads(l)["id"]: json.loads(l) for l in open(mfa)}
def otsu(e):
    h, edges = np.histogram(e, 80); c = 0.5 * (edges[:-1] + edges[1:]); w = np.cumsum(h); m = np.cumsum(h * c)
    w1 = w[:-1]; w2 = w[-1] - w1; ok = (w1 > 0) & (w2 > 0)
    v = np.where(ok, w1 * w2 * (m[:-1] / np.maximum(w1, 1) - (m[-1] - m[:-1]) / np.maximum(w2, 1)) ** 2, -1)
    return edges[1:-1][v.argmax()]
def runs(q, n):
    out = np.zeros(len(q), bool); i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if j - i >= n: out[i:j] = True
            i = j
        else: i += 1
    return out
tot = {"MFA model": 0.0, "ZIPA, CTC only": 0.0, "ZIPA + refiner": 0.0}; dur = 0.0; n = 0; far = {k: 0 for k in tot}
for l in open(man):
    r = json.loads(l); t = T.get(r["id"], {}); p = f"{cache}/{r['id']}.npz"
    if "phones" not in t or not os.path.exists(p) or any(x[2] == "spn" for x in t["phones"]): continue
    z = dict(np.load(p)); wav = load_audio(r["wav"])
    ph0, words = zalign.segment(z, json.loads(str(z["target"])), wav, centre=0.035, shifts=(0,), act=ACT)
    ph1 = refine.refine(model, z, ph0, wav, 1, (0,))
    step = 0.01; e = zalign.energy_db(wav, 0.0, step, int(len(wav) / 16000 / step)); q = runs(e < otsu(e), 20)
    if q.mean() > 0.6 or q.mean() < 0.02: thr_ok = False
    S = {"MFA model": [w for w in t["words"] if w[2].strip()], "ZIPA, CTC only": [w for w in zalign.words_of(ph0, words) if w],
         "ZIPA + refiner": [w for w in zalign.words_of(ph1, words) if w]}
    for k, ws in S.items():
        s = sum(q[int(a / step):int(b / step)].sum() * step for a, b, _ in ws); tot[k] += s; far[k] += s > 0.5
    dur += len(wav) / 16000; n += 1
print(f"{n} recordings, {dur / 60:.0f} minutes")
print("| system | quiet audio inside words, seconds per hour | recordings with more than 0.5 s |\n|---|---|---|")
for k in tot: print(f"| {k} | {tot[k] / dur * 3600:.0f} | {far[k]} of {n} |")
