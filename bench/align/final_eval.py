"""Final table: every system on the same boundaries (those every system has), start and end separately."""
import json, sys, time, unicodedata, numpy as np
from labels import *; import zalign, refine
from pronunciada.audio import load_audio
lang, man, cache, split = sys.argv[1:5]; mfa_files = [a for a in sys.argv[5:] if a.endswith(".jsonl")]
rows = [json.loads(l) for l in open(man)]; rows = [r for r in rows if r["split"] == split]
import importlib; ez = None
if lang == "zh":
    sys.argv = ["x", man, split, cache]; ez = importlib.import_module("eval_zh")
def keyed_en(r, phones):
    ref = timit_segments(r["phones"]); hp = [p for p in phones if p[2] not in SIL and ipa39(p[2]) is not None]
    out = {}
    for i, j in match([x[2] for x in ref], [ipa39(p[2]) for p in hp]):
        out[(r["id"], i, "s")] = hp[j][0] - ref[i][0]; out[(r["id"], i, "e")] = hp[j][1] - ref[i][1]
    return out
def keyed_en_words(r, words):
    rw = r["words"]; hw = [w for w in words if w[2].strip()]
    if len(rw) != len(hw): return {}
    out = {}
    for i, (h, x) in enumerate(zip(hw, rw)): out[(r["id"], i, "s")] = h[0] - x[0]; out[(r["id"], i, "e")] = h[1] - x[1]
    return out
def keyed_zh(r, syls):
    ref = ez.ref_syllables(r["units"])
    if syls is None or len(syls) != len(ref): return {}
    out = {}
    for i, (x, h) in enumerate(zip(ref, syls)):
        out[(r["id"], i, "s0")] = h["start"] - x["start"]; out[(r["id"], i, "e1")] = h["end"] - x["end"]
        if x["mid"] is not None and h.get("mid") is not None:
            out[(r["id"], i, "sm")] = h["mid"] - x["mid"]; out[(r["id"], i, "em")] = h["mid"] - x["mid"]
    return out
systems = {}; wsys = {}; speed = {}
for f in mfa_files:
    name = f.split("/")[-1][:-6].split("_", 1)[1]
    d = {json.loads(l)["id"]: json.loads(l) for l in open(f)}
    if lang == "en":
        systems[name] = {k: v for r in rows for k, v in keyed_en(r, d[r["id"]].get("phones", [])).items()}
        wsys[name] = {k: v for r in rows for k, v in keyed_en_words(r, d[r["id"]].get("words", [])).items()}
    else:
        g = ez.mfa_reader(f, f"fa/{name}/lexicon.txt"); systems[name] = {k: v for r in rows for k, v in keyed_zh(r, g(r)).items()}
import os
MODELS = [("ZIPA, no refiner", None)] + ([tuple(x.split("=")) for x in os.environ["MODELS"].split(";")] if os.environ.get("MODELS") else [("ZIPA + refiner (open data)", "models/zipa_refiner_open.pt"), ("ZIPA + refiner (hand-tuned)", "models/zipa_refiner_hand.pt")])
for name, model in MODELS:
    S = {}; WS = {}; t_ref = 0.0
    for r in rows:
        z = dict(np.load(f"{cache}/{r['id']}.npz")); wav = load_audio(r["wav"])
        t = time.perf_counter()
        ph, words = zalign.segment(z, json.loads(str(z["target"])), wav, centre=0.035, shifts=(0,))
        if model: ph = refine.refine(model, z, ph, wav, 1, (0,))
        t_ref += time.perf_counter() - t
        if lang == "en":
            S.update(keyed_en(r, [(p[0], p[1], p[2]) for p in ph if p])); WS.update(keyed_en_words(r, [w for w in zalign.words_of(ph, words) if w]))
        else:
            if any(p is None for p in ph): continue
            n = max(p[4] for p in ph) + 1
            S.update(keyed_zh(r, [ez.syl([(p[0], p[1], p[2]) for p in ph if p[4] == i]) for i in range(n)]))
    systems[name] = S; wsys[name] = WS; speed[name] = t_ref
def table(sysd, title):
    common = set.intersection(*[set(v) for v in sysd.values()])
    print(f"\n### {title}: {len(common) // 2} units on {len({k[0] for k in common})} recordings (boundaries every system produced)\n")
    print("| system | side | mean abs error | median | within 10 ms | within 20 ms | within 50 ms |"); print("|---|---|---|---|---|---|---|")
    res = {}
    for name, v in sysd.items():
        for side, lab in (("s", "start"), ("e", "end")):
            a = np.abs(np.array([v[k] for k in sorted(common) if k[2][0] == side])) * 1000
            print(f"| {name} | {lab} | {a.mean():.1f} ms | {np.median(a):.1f} ms | {(a <= 10).mean() * 100:.1f} % | {(a <= 20).mean() * 100:.1f} % | {(a <= 50).mean() * 100:.1f} % |")
        res[name] = {k: abs(v[k]) * 1000 for k in common}
    return res, common
res, common = table(systems, f"{lang} phone boundaries, {split} half")
if lang == "en": table(wsys, "en word boundaries")
# paired bootstrap over recordings: refiner (open data) against each other system, share within 20 ms
ids = sorted({k[0] for k in common}); rng = np.random.default_rng(0)
per = {n: {u: [] for u in ids} for n in res}
for n in res:
    for k, e in res[n].items(): per[n][k[0]].append(e)
for a in [n for n, mdl in MODELS if mdl]:
    for b in res:
        if b in [n for n, mdl in MODELS if mdl]: continue
        d20 = []; dm = []
        for _ in range(2000):
            pick = rng.choice(len(ids), len(ids))
            xa = np.concatenate([per[a][ids[i]] for i in pick]); xb = np.concatenate([per[b][ids[i]] for i in pick])
            d20.append((xa <= 20).mean() - (xb <= 20).mean()); dm.append(xa.mean() - xb.mean())
        d20 = np.array(d20) * 100; dm = np.array(dm)
        print(f"{a} minus {b}: within 20 ms {d20.mean():+.1f} points [{np.percentile(d20, 2.5):+.1f}, {np.percentile(d20, 97.5):+.1f}]; mean error {dm.mean():+.1f} ms [{np.percentile(dm, 2.5):+.1f}, {np.percentile(dm, 97.5):+.1f}]")
print("\nown coverage:", {n: len(v) // 2 for n, v in systems.items()})
print("segmentation + refiner time (s), excluding the ZIPA pass:", {k: round(v, 1) for k, v in speed.items()}, "audio s:", round(sum(float(np.load(f"{cache}/{r['id']}.npz")["dur"]) for r in rows)))
