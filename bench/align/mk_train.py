"""Training examples for the boundary refiner: ZIPA's own segmentation gives the place to look, another
aligner (or hand labels) gives the target."""
import json, os, sys, numpy as np
import zalign, feats
from labels import *
from pronunciada.audio import load_audio
man, cache, teacher, out = sys.argv[1:5]
maxn = int(sys.argv[5]) if len(sys.argv) > 5 else 10 ** 9
SH = tuple(int(c) for c in os.environ.get("SHIFTS", "0123"))
cls = coarse if (len(sys.argv) > 6 and sys.argv[6] == "coarse") else ipa39
def hand_zh(r, ph):
    """Databaker intervals -> (start, end) per phone: syllable start, initial | final, syllable end."""
    ref = []; cur = None
    for a, e, l in r["units"]:
        if l.startswith("sil") or l.startswith("sp") or not l: continue
        if l[-1].isdigit(): ref.append((cur[0] if cur else a, cur[1] if cur else None, e)); cur = None
        else: cur = (a, e)
    idx = [i for i, q in enumerate(ph) if q]
    if not idx or max(ph[i][4] for i in idx) + 1 != len(ref) or len(idx) != len(ph): return {}
    out = {}
    for s, (a, m, e) in enumerate(ref):
        mem = [i for i in idx if ph[i][4] == s]
        if not mem: return {}
        for k, i in enumerate(mem):
            st = a if k == 0 else (m if k == 1 and m is not None else None)
            en = e if k == len(mem) - 1 else (m if k == 0 and m is not None else None)
            out[i] = (st, en)
    return out
W = 48
KEEP = float(os.environ.get('KEEP', '1')); rng = np.random.default_rng(0)
T = {json.loads(l)["id"]: json.loads(l) for l in open(teacher)} if teacher != "-" else {}
X, I, Y, B, U = [], [], [], [], []
rows = [json.loads(l) for l in open(man)]
for ui, r in enumerate(rows):
    p = f"{cache}/{r['id']}.npz"
    if not os.path.exists(p) or (T and "phones" not in T.get(r["id"], {})): continue
    z = dict(np.load(p)); wav = load_audio(r["wav"]); tgt = json.loads(str(z["target"]))
    try: ph, _ = zalign.segment(z, tgt, wav, centre=0.035, shifts=SH)
    except Exception as e: print("seg fail", r["id"], str(e)[:60]); continue
    mel = feats.melspec(wav); L, nb, t0, step = feats.tracks(z, SH)
    if T: tt = feats.teacher_times(ph, T[r["id"]]["phones"], cls)
    elif r["lang"] == "zh": tt = hand_zh(r, ph)
    else:
        ref = timit_segments(r["phones"]); idx = [i for i, q in enumerate(ph) if q]
        tt = {idx[b]: (ref[a][0], ref[a][1]) for a, b in match([x[2] for x in ref], [ipa39(ph[i][2]) for i in idx])}
    for (i, side, b0, lt, rt) in feats.queries(ph, float(os.environ['GAP']) if os.environ.get('GAP') else None):
        if i not in tt or tt[i][side] is None or rng.random() > KEEP: continue
        y = (tt[i][side] - b0) / feats.STEP
        if abs(y) > W - 8: continue
        f, c = feats.window(mel, L, nb, t0, step, b0, lt, rt, half=W)
        X.append(f.astype(np.float16)); I.append((lt, rt, side)); Y.append(y + (b0 / feats.STEP - c)); B.append(b0); U.append(ui)
    if len(X) >= maxn: break
    if ui % 300 == 0: print(ui, len(X), flush=True)
np.savez(out, X=np.stack(X), I=np.array(I, np.int16), Y=np.array(Y, np.float32), U=np.array(U, np.int32))
print("examples", len(X), "from", len(set(U)), "recordings; |teacher - zipa| <= 20 ms:", float((np.abs(np.array(Y)) <= 4).mean()))
