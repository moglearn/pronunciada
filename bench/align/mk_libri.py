import glob, json, os, sys
root, out = sys.argv[1], sys.argv[2]; sets = sys.argv[3:]
n = 0
with open(out, "w") as f:
    for s in sets:
        for tr in sorted(glob.glob(os.path.join(root, s, "*", "*", "*.trans.txt"))):
            d = os.path.dirname(tr)
            for line in open(tr):
                uid, text = line.strip().split(" ", 1)
                f.write(json.dumps({"id": uid, "spk": uid.split("-")[0], "wav": os.path.join(d, uid + ".flac"), "text": text.lower(),
                                    "lang": "en", "split": s}) + "\n"); n += 1
print(n)
