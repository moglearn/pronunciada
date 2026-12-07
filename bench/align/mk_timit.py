"""TIMIT sample -> manifest + reference segments (61-phone labels, seconds)."""
import glob, json, os, re, sys
root = sys.argv[1]; out = sys.argv[2]
rows = []
for d in sorted(glob.glob(os.path.join(root, "dr*-*"))):
    spk = os.path.basename(d)
    for phn in sorted(glob.glob(os.path.join(d, "*.phn"))):
        b = phn[:-4]
        txt = open(b + ".txt").read().split(None, 2)[2].strip()
        ph = [(int(a) / 16000, int(e) / 16000, l) for a, e, l in (x.split() for x in open(phn) if x.strip())]
        wd = [(int(a) / 16000, int(e) / 16000, l) for a, e, l in (x.split() for x in open(b + ".wrd") if x.strip())]
        rows.append({"id": spk + "_" + os.path.basename(b), "spk": spk, "wav": b + ".wav", "text": txt, "lang": "en",
                     "phones": ph, "words": wd})
spk = sorted({r["spk"] for r in rows})
# dev / test by speaker: alternate within the sorted list, so each half has 4 women and 4 men
half = {s: ("dev" if i % 4 in (0, 3) else "test") for i, s in enumerate(spk)}
for r in rows: r["split"] = half[r["spk"]]
with open(out, "w") as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(len(rows), {k: sum(r["split"] == k for r in rows) for k in ("dev", "test")}, half)
