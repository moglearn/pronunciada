"""Databaker (BZNSYP) sample -> manifest with the hand-corrected initial / final intervals."""
import glob, json, os, re, sys
root, out = sys.argv[1], sys.argv[2]
lines = open(os.path.join(root, "ProsodyLabeling/000001-010000.txt"), encoding="utf-8").read().replace("\r", "").split("\n")
txt = {}
for a, b in zip(lines[0::2], lines[1::2]):
    if "\t" not in a: continue
    uid, t = a.split("\t", 1); txt[uid] = (re.sub(r"#\d", "", t).strip(), b.strip().split())
def intervals(p):
    t = open(p, encoding="utf-8", errors="replace").read().split("\n"); i = t.index('"IntervalTier"') + 5; out = []
    while i + 2 < len(t) + 1 and i + 2 <= len(t) - 1 or i + 2 == len(t) - 1:
        try: out.append((float(t[i]), float(t[i + 1]), t[i + 2].strip().strip('"')))
        except Exception: break
        i += 3
    return out
rows = []
for w in sorted(glob.glob(os.path.join(root, "Wave/*.wav"))):
    uid = os.path.basename(w)[:-4]
    if uid not in txt: continue
    iv = intervals(os.path.join(root, "PhoneLabeling", uid + ".interval"))
    rows.append({"id": "bz" + uid, "spk": "bznsyp", "wav": w, "text": txt[uid][0], "pinyin": txt[uid][1], "lang": "zh",
                 "units": iv, "split": "dev" if len(rows) < 500 else "test"})
with open(out, "w") as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(len(rows), rows[0]["text"], rows[0]["pinyin"], rows[0]["units"][:6], sorted({u[2] for r in rows for u in r["units"] if not u[2][-1:].isdigit()}))
