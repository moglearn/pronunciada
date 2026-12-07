"""Manifest of VoxAngeles (Chodroff et al. 2024, CC BY-NC 4.0: evaluation only): single words in 95 languages with
audited IPA transcriptions and manually corrected phone boundaries. Also reads the MFA output the correction started from."""
import glob, json, os, re, sys, zipfile
src, dst, out = sys.argv[1:4]          # the cloned repository, a folder to unpack into, the manifest
def tiers(path):
    raw = open(path, "rb").read()
    txt = raw.decode("utf-16") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else raw.decode("utf-8", "ignore")
    t = {}
    for m in re.finditer(r'name = "(\w+)"(.*?)(?=item \[\d+\]:|\Z)', txt, re.S):
        t[m.group(1)] = [(float(a), float(b), c.strip()) for a, b, c in re.findall(r'xmin = ([\d.eE+-]+)\s+xmax = ([\d.eE+-]+)\s+text = "([^"]*)"', m.group(2))]
    return t
for kind, pat in (("audited", "data/audited_aligned/*.zip"), ("mfa", "processing/forced_alignment/mfa_aligned/*.zip")):
    for z in sorted(glob.glob(os.path.join(src, pat))):
        d = os.path.join(dst, kind)
        if not os.path.exists(os.path.join(d, os.path.basename(z)[:3])) or kind == "mfa": zipfile.ZipFile(z).extractall(d)
mfa = {os.path.basename(p)[:-9]: p for p in glob.glob(os.path.join(dst, "mfa", "**", "*.TextGrid"), recursive=True)}
n = 0
with open(out, "w") as f:
    for tg in sorted(glob.glob(os.path.join(dst, "audited", "*", "*.TextGrid"))):
        wav = tg[:-9] + ".wav"; uid = os.path.basename(tg)[:-9]
        if not os.path.exists(wav): continue
        ph = [p for p in tiers(tg).get("phones", []) if p[2]]
        if not ph: continue
        r = {"id": uid, "lang": uid[:3], "wav": wav, "phones": ph, "split": "test"}
        if uid in mfa:
            r["mfa"] = [p for p in tiers(mfa[uid]).get("phones", []) if p[2] and p[2] not in ("sil", "sp", "spn")]
        f.write(json.dumps(r, ensure_ascii=False) + "\n"); n += 1
print("recordings", n, "with mfa", len(mfa))
