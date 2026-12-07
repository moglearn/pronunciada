"""ZIPA (with and without the refiner) on VoxAngeles: the expected phones are the audited transcription, the reference is
the manually corrected boundaries. Languages the refiner was never trained on."""
import collections, json, os, sys, unicodedata, numpy as np
import zalign, refine
from pronunciada.acoustic import AcousticModel
from pronunciada.audio import load_audio
man, cache = sys.argv[1:3]; models = [tuple(x.split("=")) for x in os.environ["MODELS"].split(";")]
os.makedirs(cache, exist_ok=True); am = None
rows = [json.loads(l) for l in open(man)]
E = collections.defaultdict(dict); langs = {}
for r in rows:
    p = f"{cache}/{r['id']}.npz"
    try:
        if not os.path.exists(p):
            am = am or AcousticModel(precision="q4"); wav = load_audio(r["wav"])
            np.savez_compressed(p, lp0=am.posteriors(wav).astype(np.float16), dur=len(wav) / 16000)
        z = dict(np.load(p)); wav = load_audio(r["wav"])
        hand = r["phones"]; ipa = [unicodedata.normalize("NFD", x[2]) for x in hand]
        if any(not [c for c in s if c in zalign.TID] for s in ipa): continue          # a phone ZIPA has no symbol for
        tgt = {"words": [{"text": r["id"], "syllables": [{"phones": [{"ipa": s} for s in ipa]}]}]}
        ph, _ = zalign.segment(z, tgt, wav, centre=0.035, shifts=(0,))
        if any(q is None for q in ph) or len(ph) != len(hand): continue
        outs = {"ZIPA, no refiner": ph}
        for name, path in models: outs[name] = refine.refine(path, z, ph, wav, 1, (0,))
        if "mfa" in r and len(r["mfa"]) == len(hand): outs["MFA (the output the hand correction started from)"] = r["mfa"]
    except Exception as e:  # noqa
        print("skip", r["id"], str(e)[:80], file=sys.stderr); continue
    langs[r["id"]] = r["lang"]
    for name, o in outs.items():
        E[name][r["id"]] = ([o[i][0] - hand[i][0] for i in range(len(hand))], [o[i][1] - hand[i][1] for i in range(len(hand))])
common = set.intersection(*[set(v) for v in E.values()])
print(f"\n{len(common)} words, {sum(len(E['ZIPA, no refiner'][u][0]) for u in common)} phones, {len({langs[u] for u in common})} languages (words every system has)\n")
print("| system | side | mean abs error | median | within 10 ms | within 20 ms | within 50 ms |\n|---|---|---|---|---|---|---|")
for name, v in E.items():
    for k, lab in ((0, "start"), (1, "end")):
        a = np.abs(np.concatenate([v[u][k] for u in sorted(common)])) * 1000
        print(f"| {name} | {lab} | {a.mean():.1f} ms | {np.median(a):.1f} ms | {(a <= 10).mean() * 100:.1f} % | {(a <= 20).mean() * 100:.1f} % | {(a <= 50).mean() * 100:.1f} % |")
# inner boundaries only (the word's own start and end are set by the recording's cut)
print("\ninner boundaries only (between two phones of a word), within 20 ms:")
for name, v in E.items():
    a = np.abs(np.concatenate([v[u][0][1:] for u in sorted(common)])) * 1000
    print(f"  {name}: {(a <= 20).mean() * 100:.1f} %, mean {a.mean():.1f} ms, n {len(a)}")
per = collections.defaultdict(lambda: collections.defaultdict(list))
for name, v in E.items():
    for u in common: per[name][langs[u]] += [abs(x) * 1000 for k in (0, 1) for x in v[u][k]]
names = list(E); print("\nlanguages where each system has the larger share within 20 ms:")
for a in names[1:]:
    for b in names:
        if a == b: continue
        w = sum((np.array(per[a][l]) <= 20).mean() > (np.array(per[b][l]) <= 20).mean() for l in per[a]); print(f"  {a} above {b}: {w} of {len(per[a])}")
