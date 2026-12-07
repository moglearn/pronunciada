"""For a language whose dictionary misses many words: cut each recording into the stretches where the teacher knew
every word (at least MINW words in a row), so that those stretches can still be used. Writes the cut audio, a manifest
and the teacher's intervals shifted to each cut."""
import json, os, sys
import soundfile as sf
man, teacher, outdir, oman, oteach = sys.argv[1:6]; MINW = 3; PAD = 0.02
os.makedirs(outdir, exist_ok=True)
T = {json.loads(l)["id"]: json.loads(l) for l in open(teacher)}
n = 0
with open(oman, "w") as fm, open(oteach, "w") as ft:
    for line in open(man):
        r = json.loads(line); t = T.get(r["id"], {})
        if "phones" not in t: continue
        spn = [(a, e) for a, e, p in t["phones"] if p == "spn"]
        words = [(a, e, w, any(a - 1e-4 <= 0.5 * (x + y) <= e + 1e-4 for x, y in spn)) for a, e, w in t["words"] if w.strip()]
        runs = []; cur = []
        for w in words + [(0, 0, "", True)]:
            if w[3]:
                if len(cur) >= MINW: runs.append(cur)
                cur = []
            else: cur.append(w)
        if not runs: continue
        audio, sr = sf.read(r["wav"], dtype="float32", always_2d=True)
        for k, run in enumerate(runs):
            a = max(0.0, run[0][0] - PAD); e = run[-1][1] + PAD; uid = f"{r['id']}_{k}"; wav = os.path.join(outdir, uid + ".wav")
            sf.write(wav, audio[int(a * sr):int(e * sr), 0], sr)
            fm.write(json.dumps({"id": uid, "wav": wav, "lang": r["lang"], "text": " ".join(w[2] for w in run)}, ensure_ascii=False) + "\n")
            ft.write(json.dumps({"id": uid, "phones": [(x - a, y - a, p) for x, y, p in t["phones"] if run[0][0] - 1e-4 <= 0.5 * (x + y) <= run[-1][1] + 1e-4],
                                 "words": [(w[0] - a, w[1] - a, w[2]) for w in run]}, ensure_ascii=False) + "\n"); n += 1
print("stretches", n)
