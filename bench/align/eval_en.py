import json, sys, itertools, numpy as np
from labels import *; from metrics import *; import zalign
from pronunciada.audio import load_audio
man = sys.argv[1]; split = sys.argv[2]; cache = sys.argv[3]
rows = [json.loads(l) for l in open(man)]; rows = [r for r in rows if split in ("all", r["split"])]
def run(name, get):
    S, E, WS, WE, m, n = [], [], [], [], 0, 0
    for r in rows:
        ref = timit_segments(r["phones"]); ph, wd = get(r)
        se, ee, a, b = boundary_errors(ref, ph, ipa39); S += se; E += ee; m += a; n += b
        rw = [(a_, e_, w.lower()) for a_, e_, w in r["words"]]; hw = [(a_, e_, w.lower().strip(".,?!;:\"")) for a_, e_, w in wd if w.strip()]
        if len(rw) == len(hw):
            WS += [h[0] - x[0] for h, x in zip(hw, rw)]; WE += [h[1] - x[1] for h, x in zip(hw, rw)]
    print(fmt(name + " phone start", summary(S))); print(fmt(name + " phone end", summary(E)) + f"  matched {m}/{n}")
    print(fmt(name + " word start", summary(WS))); print(fmt(name + " word end", summary(WE)))
    return summary(S), summary(E)
for f in sys.argv[4:]:
    if f.endswith(".jsonl"):
        d = {json.loads(l)["id"]: json.loads(l) for l in open(f)}
        run(f.split("/")[-1][:-6], lambda r: ([p for p in d[r["id"]]["phones"] if p[2] not in SIL], d[r["id"]]["words"]))
wavs = {r["id"]: load_audio(r["wav"]) for r in rows}
Z = {r["id"]: dict(np.load(f"{cache}/{r['id']}.npz")) for r in rows}
def zipa(refiner=None, passes=2, **kw):
    def get(r):
        z = Z[r["id"]]; ph, words = zalign.segment(z, json.loads(str(z["target"])), wavs[r["id"]], **kw)
        if refiner:
            import refine; ph = refine.refine(refiner, z, ph, wavs[r["id"]], passes, kw.get("shifts", (0, 1, 2, 3)))
        return [(p[0], p[1], p[2]) for p in ph if p], [w for w in zalign.words_of(ph, words) if w]
    return get
if __name__ == "__main__":
    for kw in eval(open(sys.argv[-1]).read()) if sys.argv[-1].endswith(".py") else [dict()]:
        run("zipa " + json.dumps(kw), zipa(**kw))
