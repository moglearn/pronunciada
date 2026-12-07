"""Package an acoustic model and dictionary of MontrealCorpusTools/mfa-models (CC BY 4.0) the way sherpa-onnx's
scripts/mfa/*/run.sh do, for use as a teacher with sherpa_onnx.ForcedAligner: meta.json, final.alimdl, tree, lda.mat,
phones.txt and a lexicon.txt (one pronunciation per line, every word of the dictionary)."""
import glob, os, shutil, sys, urllib.request, zipfile
name, aver, dname, dver, out = sys.argv[1:6]              # e.g. german_mfa v3.0.0 german_mfa v3.0.0 fa/german_mfa
base = "https://github.com/MontrealCorpusTools/mfa-models/releases/download"
dl = out + "_dl"; os.makedirs(dl, exist_ok=True); os.makedirs(out, exist_ok=True)
for url, dst in ((f"{base}/acoustic-{name}-{aver}/{name}.zip", f"{dl}/acoustic.zip"), (f"{base}/dictionary-{dname}-{dver}/{dname}.dict", f"{dl}/dictionary.dict")):
    if not os.path.exists(dst): urllib.request.urlretrieve(url, dst + ".tmp"); os.replace(dst + ".tmp", dst)
zipfile.ZipFile(f"{dl}/acoustic.zip").extractall(f"{dl}/x")
src = os.path.dirname(glob.glob(f"{dl}/x/**/meta.json", recursive=True)[0])
for f in ("meta.json", "final.alimdl", "tree", "lda.mat", "phones.txt"):
    if os.path.exists(f"{src}/{f}"): shutil.copy(f"{src}/{f}", out)
def isnum(s):
    try: float(s); return True
    except ValueError: return False
n = 0; seen = set()
with open(f"{out}/lexicon.txt", "w", encoding="utf-8") as g:
    for line in open(f"{dl}/dictionary.dict", encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if len(p) < 2: p = line.split(None, 1)
        word = p[0].strip().lower(); ph = [x for x in p[-1].split() if not isnum(x)]
        if not word or not ph or " " in word or (word, tuple(ph)) in seen: continue
        seen.add((word, tuple(ph))); g.write(word + " " + " ".join(ph) + "\n"); n += 1
shutil.rmtree(dl); print(name, "lexicon lines", n, sorted(os.listdir(out)))
