"""Apply the refiner to a ZIPA segmentation."""
import numpy as np, torch
import feats, zalign
from refiner import *
_M = {}
def load(path):
    if path not in _M:
        sd = torch.load(path, map_location="cpu"); m = Refiner(ch=sd["inp.weight"].shape[0]); m.load_state_dict(sd); m.eval(); _M[path] = m
    return _M[path]

def refine(model_path, z, ph, wav, passes=2, shifts=(0, 1, 2, 3)):
    m = load(model_path); mel = feats.melspec(wav); L, nb, t0, step = feats.tracks(z, shifts)
    ph = list(ph)
    for _ in range(passes):
        q = feats.queries(ph)
        if not q: break
        F = [feats.window(mel, L, nb, t0, step, b0, lt, rt) for (_, _, b0, lt, rt) in q]
        x = torch.from_numpy(np.stack([f for f, _ in F])); ids = torch.tensor([(lt, rt, s) for (_, s, _, lt, rt) in q])
        with torch.no_grad(): pos = position(m(x, ids)).numpy()
        new = {}
        for (i, side, *_), (_, c), p in zip(q, F, pos): new[(i, side)] = (c - HALF + p) * feats.STEP
        idx = [i for i, p in enumerate(ph) if p]
        st = {i: new.get((i, 0), ph[i][0]) for i in idx}; en = {i: new.get((i, 1), ph[i][1]) for i in idx}
        for a, b in zip(idx, idx[1:]):                       # neighbours may not overlap; tiny gaps are closed
            if en[a] > st[b] or st[b] - en[a] < 0.02: en[a] = st[b] = 0.5 * (en[a] + st[b])
        for i in idx:
            if en[i] < st[i] + 0.005: en[i] = st[i] + 0.005
        ph = [(st[i], en[i]) + tuple(p[2:]) if p else None for i, p in enumerate(ph)]
    return ph
