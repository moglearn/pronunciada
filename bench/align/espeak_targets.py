"""The expected phones from espeak-ng instead of the library's own text front-end: a copy of a cache folder
(full ZIPA columns) whose target is built from `espeak-ng --ipa`, with a small table that turns its symbols into
the ones ZIPA has. English: the whole sentence. Mandarin: the sentence, cut into syllables at the tone marks."""
import json, os, re, subprocess, sys, numpy as np
man, src, dst, lang = sys.argv[1:5]
os.makedirs(dst, exist_ok=True)
def espeak(voice, text):
    return subprocess.run(["espeak-ng", "-q", "--ipa", "--sep=_", "-v", voice, text], capture_output=True, text=True).stdout
EN = {"ɡ": "g", "ɚ": "ɜ˞", "ᵻ": "ɪ", "ɐ": "ə", "n̩": "n", "ɜ": "ɜ˞"}
def en_phones(p):
    p = re.sub("[ˈˌː]", "", p)
    if not p: return []
    for tail in ("ɹ", "l", "ə"):                       # ɑːɹ, əl, aɪə: two sounds in the hand labels
        if len(p) > 1 and p.endswith(tail) and p[:-1] not in ("",): return en_phones(p[:-1]) + [tail]
    return [EN.get(p, p).replace("ɡ", "g")]
ZH_INIT = [("ts.h", "ʈʂʰ"), ("ts.", "ʈʂ"), ("s.", "ʂ"), ("tɕh", "tɕʰ"), ("tsh", "tsʰ"), ("ph", "pʰ"), ("th", "tʰ"), ("kh", "kʰ"), ("χ", "x")]
ZH_FIN = [("onɡ", "ʊŋ"), ("i.", "ɨ"), ("i̪", "ɯ"), ("o-", "ɤ"), ("ər", "ɑɻ"), ("ɡ", "g")]
def zh_phones(p):
    p = re.sub("[ˈˌː0-9]", "", p)
    if len(p) > 1 and p.endswith("ɜ"): p = p[:-1]      # espeak-ng prints one of its tone marks as this letter
    for a, b in ZH_INIT:
        if p == a: return [b]
    for a, b in ZH_FIN: p = p.replace(a, b)
    return [p] if p else []
def target(r):
    if lang == "en":
        out = espeak("en-us", r["text"]).split()
        return {"words": [{"text": str(i), "syllables": [{"phones": [{"ipa": q} for p in w.split("_") for q in en_phones(p)]}]} for i, w in enumerate(out)]}
    chars = [c for c in r["text"] if "\u4e00" <= c <= "\u9fff"]
    toks = [t for w in espeak("cmn", "".join(chars)).split() for t in w.split("_") if t]
    if any("(" in t for t in toks): return None
    tone = [bool(re.search("[0-9]", t)) or (len(re.sub("[ˈˌ]", "", t)) > 1 and t.endswith("ɜ")) for t in toks]
    syls = []; cur = []; done = False                  # a syllable: sounds up to the one with a tone, then a nasal that no vowel follows
    for i, t in enumerate(toks):
        coda = done and t in ("n", "ŋ") and not (i + 1 < len(toks) and tone[i + 1])
        if done and not coda: syls.append(cur); cur = []; done = False
        cur.append(t); done = done or tone[i]
    if cur: syls.append(cur)
    if len(syls) != len(chars): return None
    return {"words": [{"text": c, "syllables": [{"phones": [{"ipa": q} for p in sy for q in zh_phones(p)]}]} for c, sy in zip(chars, syls)]}
n = bad = 0
for line in open(man):
    r = json.loads(line); f = os.path.join(src, r["id"] + ".npz")
    if not os.path.exists(f): continue
    z = dict(np.load(f)); t = target(r)
    if t is None or any(not s["phones"] for w in t["words"] for s in w["syllables"]): bad += 1; continue
    np.savez_compressed(os.path.join(dst, r["id"] + ".npz"), target=json.dumps(t, ensure_ascii=False), dur=z["dur"], lp0=z["lp0"])
    n += 1
print("written", n, "skipped", bad)
