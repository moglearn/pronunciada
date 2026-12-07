"""Cache ZIPA log-posteriors for recordings whose expected phones are the teacher aligner's own phones (its
dictionary pronunciation, in IPA), so no text front-end of ours is needed for that language. Recordings where the
teacher had an out-of-vocabulary word are left out."""
import json, os, sys, unicodedata, numpy as np
from pronunciada.acoustic import AcousticModel, load_tokens
from pronunciada.audio import load_audio
man, teacher, cache = sys.argv[1:4]
os.makedirs(cache, exist_ok=True); TID = {t: i for i, t in enumerate(load_tokens())}
T = {json.loads(l)["id"]: json.loads(l) for l in open(teacher)}
SIL = ("sil", "sp", "spn", "", "<eps>")
def clean(p):      # MFA spelling -> ZIPA tokens: no tie bar, plain g, c-cedilla as one character, dark l as l + overlay
    return unicodedata.normalize("NFD", p).replace(chr(0x261), "g").replace(chr(0x361), "").replace("c" + chr(0x327), chr(0xe7)).replace(chr(0x26b), "l" + chr(0x334))
am = AcousticModel(precision="q4"); n = skip = 0; lost = {}
for line in open(man):
    r = json.loads(line); t = T.get(r["id"], {}); p = os.path.join(cache, r["id"] + ".npz")
    if "phones" not in t or any(x[2] == "spn" for x in t["phones"]): skip += 1; continue
    if os.path.exists(p): n += 1; continue
    words = []
    for a, e, w in t["words"]:
        if not w.strip(): continue
        ph = [clean(x[2]) for x in t["phones"] if x[2] not in SIL and a - 1e-4 <= 0.5 * (x[0] + x[1]) <= e + 1e-4]
        if ph: words.append({"text": w, "syllables": [{"phones": [{"ipa": q} for q in ph]}]})
    phs = [q["ipa"] for w in words for q in w["syllables"][0]["phones"]]
    for q in phs:
        for c in q:
            if c not in TID: lost[c] = lost.get(c, 0) + 1
    if not phs or any(not [c for c in q if c in TID] for q in phs) or len(phs) != sum(x[2] not in SIL for x in t["phones"]): skip += 1; continue
    wav = load_audio(r["wav"]); cols = sorted({0} | {TID[c] for q in phs for c in q if c in TID})
    lp = am.posteriors(wav)
    np.savez_compressed(p, target=json.dumps({"words": words}, ensure_ascii=False), dur=len(wav) / 16000, cols=np.array(cols), lp0=lp[:, cols].astype(np.float16)); n += 1
print("cached", n, "left out", skip, "characters ZIPA has no token for:", lost)
