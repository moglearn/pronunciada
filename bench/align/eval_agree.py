"""Sentences without hand labels: how far ZIPA's boundaries are from the MFA model's, with and without the refiner.
Words are compared where both systems have the same number of words; phones where the two phone strings line up
(vowel with vowel, a consonant with the same consonant). A phone boundary is "inside a word" or "at a word edge"."""
import json, os, sys, numpy as np
from labels import *; import zalign, refine, feats
from pronunciada.audio import load_audio
man, cache, mfa, model = sys.argv[1:5]
T = {json.loads(l)["id"]: json.loads(l) for l in open(mfa)}
rows = [json.loads(l) for l in open(man)]
rows = [r for r in rows if os.path.exists(f"{cache}/{r['id']}.npz")][:int(os.environ.get('N', 10**9))]
ACT = None
W = {"ZIPA, CTC only": [], "ZIPA + refiner": []}; P = {k: [] for k in W}; used = spn = 0; dur = 0.0
for r in rows:
    t = T.get(r["id"], {})
    if "phones" not in t or any(x[2] == "spn" for x in t["phones"]): spn += 1; continue
    z = dict(np.load(f"{cache}/{r['id']}.npz")); wav = load_audio(r["wav"])
    ph0, words = zalign.segment(z, json.loads(str(z["target"])), wav, centre=0.035, shifts=(0,), act=ACT)
    ph1 = refine.refine(model, z, ph0, wav, 1, (0,))
    mw = [w for w in t["words"] if w[2].strip()]; used += 1; dur += len(wav) / 16000
    for name, ph in (("ZIPA, CTC only", ph0), ("ZIPA + refiner", ph1)):
        hw = [w for w in zalign.words_of(ph, words) if w]
        if len(hw) == len(mw):
            for i, (h, m) in enumerate(zip(hw, mw)): W[name].append((r["id"], i, h[0] - m[0], h[1] - m[1]))
        tt = feats.teacher_times(ph, t["phones"], coarse)
        idx = [i for i, p in enumerate(ph) if p]
        for i, (s, e) in tt.items():
            k = idx.index(i)
            first = k == 0 or ph[idx[k - 1]][3] != ph[i][3]; last = k == len(idx) - 1 or ph[idx[k + 1]][3] != ph[i][3]
            P[name].append((r["id"], i, ph[i][0] - s, ph[i][1] - e, first, last))
def line(name, a):
    a = np.abs(np.array(a, float)) * 1000
    return f"| {name} | {len(a)} | {a.mean():.1f} ms | {np.median(a):.1f} ms | {(a <= 20).mean() * 100:.1f} % | {(a <= 50).mean() * 100:.1f} % |"
print(f"{used} recordings ({dur / 60:.0f} minutes), {spn} left out (a word the MFA dictionary does not have)\n")
head = "| system | boundaries | mean distance | median | within 20 ms | within 50 ms |\n|---|---|---|---|---|---|"
kw = set.intersection(*[{(x[0], x[1]) for x in v} for v in W.values()]); kp = set.intersection(*[{(x[0], x[1]) for x in v} for v in P.values()])
for title, pick in (("word starts", lambda v: [x[2] for x in v if (x[0], x[1]) in kw]), ("word ends", lambda v: [x[3] for x in v if (x[0], x[1]) in kw])):
    print(f"### {title}\n\n{head}"); [print(line(n, pick(v))) for n, v in W.items()]; print()
for title, pick in (("phone boundaries inside a word", lambda v: [x[2] for x in v if (x[0], x[1]) in kp and not x[4]] + [x[3] for x in v if (x[0], x[1]) in kp and not x[5]]),
                    ("phone boundaries at a word edge", lambda v: [x[2] for x in v if (x[0], x[1]) in kp and x[4]] + [x[3] for x in v if (x[0], x[1]) in kp and x[5]])):
    print(f"### {title}\n\n{head}"); [print(line(n, pick(v))) for n, v in P.items()]; print()
