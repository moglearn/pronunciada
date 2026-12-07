"""Mandarin: initial and final boundaries against Databaker's hand-corrected intervals."""
import json, sys, unicodedata, numpy as np
from metrics import summary, fmt; import zalign
from pronunciada.audio import load_audio
man, split, cache = sys.argv[1:4]
rows = [json.loads(l) for l in open(man)]; rows = [r for r in rows if split in ("all", r["split"])]
VOWELISH = set("aeiouyɤəɛɔɑɐʊɪɥwjɚɹɻzʐäãõẽ") 
def is_init(ipa):
    s = unicodedata.normalize("NFD", ipa)
    return not (s[0] in VOWELISH) or ipa in ("ʐ", "ɻ", "z", "ɹ")           # r- (and its spellings) is an initial; syllabic ones never come first
def ref_syllables(units):
    out = []; cur = None
    for a, e, l in units:
        if l in ("sil", "sp", "") or l.startswith("sp") or l.startswith("sil"): continue
        if l[-1].isdigit(): out.append({"start": cur[0] if cur else a, "mid": cur[1] if cur else None, "end": e}); cur = None
        else: cur = (a, e)
    return out
def errs(ref, hyp):
    S, E = [], []
    for r, h in zip(ref, hyp):
        if r["mid"] is not None and h.get("mid") is not None:
            S += [h["start"] - r["start"], h["mid"] - r["mid"]]; E += [h["mid"] - r["mid"], h["end"] - r["end"]]
        else:
            S.append(h["start"] - r["start"]); E.append(h["end"] - r["end"])
    return S, E
def run(name, get):
    S, E, used = [], [], 0
    for r in rows:
        ref = ref_syllables(r["units"]); hyp = get(r)
        if hyp is None or len(hyp) != len(ref): continue
        s, e = errs(ref, hyp); S += s; E += e; used += 1
    print(fmt(name + " start", summary(S))); print(fmt(name + " end", summary(E)) + f"  recordings {used}/{len(rows)}")
def syl(phones):          # [(start, end, ipa)] of one syllable
    if not phones: return None
    d = {"start": phones[0][0], "end": phones[-1][1], "mid": None}
    if len(phones) > 1 and is_init(phones[0][2]): d["mid"] = phones[0][1]
    return d
def mfa_reader(path, lex_path):
    lex = {}
    for line in open(lex_path, encoding="utf-8"):
        w, pr = line.rstrip("\n").split(" ", 1)
        if "||" in pr: lex.setdefault(w, []).append([g.split() for g in pr.split("||") if g.strip()])
    d = {json.loads(l)["id"]: json.loads(l) for l in open(path)}
    def get(r):
        x = d[r["id"]]
        if "phones" not in x: return None
        ph = [p for p in x["phones"] if p[2] not in ("sil", "sp", "spn", "")]; out = []
        for a, e, w in x["words"]:
            if not w.strip(): continue
            inside = [p for p in ph if p[0] >= a - 1e-4 and p[1] <= e + 1e-4]
            groups = None
            for pr in lex.get(w, []):
                if [q for g in pr for q in g] == [p[2] for p in inside]: groups = pr; break
            if groups is None: groups = [[p[2] for p in inside]] if len(w) == 1 else None
            if groups is None: return None
            k = 0
            for g in groups: out.append(syl(inside[k:k + len(g)])); k += len(g)
        return out if all(out) else None
    return get
for f in sys.argv[4:]:
    if f.endswith(".jsonl"):
        m = f.split("bznsyp_")[-1][:-6]; run(m, mfa_reader(f, f"fa/{m}/lexicon.txt"))
wavs = {}; 
def zipa(refiner=None, passes=1, **kw):
    def get(r):
        try: z = dict(np.load(f"{cache}/{r['id']}.npz"))
        except FileNotFoundError: return None
        if r["id"] not in wavs: wavs[r["id"]] = load_audio(r["wav"])
        ph, words = zalign.segment(z, json.loads(str(z["target"])), wavs[r["id"]], **kw)
        if refiner:
            import refine; ph = refine.refine(refiner, z, ph, wavs[r["id"]], passes, kw.get("shifts", (0, 1, 2, 3)))
        if any(p is None for p in ph): return None
        n = max(p[4] for p in ph) + 1
        return [syl([(p[0], p[1], p[2]) for p in ph if p[4] == i]) for i in range(n)]
    return get
if sys.argv[-1].endswith(".py"):
    for kw in eval(open(sys.argv[-1]).read()): run("zipa " + json.dumps(kw), zipa(**kw))
