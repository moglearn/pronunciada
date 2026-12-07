"""Cache ZIPA log-posteriors (at 0 / 5 / 10 / 15 ms shifts) and the expected phones for a manifest.
Compact form: only the columns of blank and of the tokens the text expects."""
import json, os, sys, numpy as np
from pronunciada.acoustic import AcousticModel, load_tokens
from pronunciada.audio import load_audio
from pronunciada.core import phones_for
man, cache = sys.argv[1], sys.argv[2]
prec = None if len(sys.argv) < 4 or sys.argv[3] == "-" else sys.argv[3]
full = len(sys.argv) > 4
os.makedirs(cache, exist_ok=True)
am = AcousticModel(precision=prec); TID = {t: i for i, t in enumerate(load_tokens())}
n = 0
for line in open(man):
    r = json.loads(line)
    p = os.path.join(cache, r["id"] + ".npz")
    if os.path.exists(p): continue
    try:
        wav = load_audio(r["wav"]); tgt = phones_for(r["text"], r["lang"])
    except Exception as e:  # noqa
        print("skip", r["id"], str(e)[:80]); continue
    cols = sorted({0} | {TID[c] for w in tgt["words"] for s in w["syllables"] for ph in s["phones"] for c in ph["ipa"] if c in TID})
    lps = {}
    for k, s in enumerate((0,)):
        lp = am.posteriors(np.concatenate([np.zeros(s, np.float32), wav]))
        lps[f"lp{k}"] = (lp if full else lp[:, cols]).astype(np.float16)
    np.savez_compressed(p, target=json.dumps(tgt, ensure_ascii=False), dur=len(wav) / 16000, cols=np.array(cols if not full else range(lp.shape[1])), **lps)
    n += 1
    if n % 500 == 0: print(n, flush=True)
print("done", n)
