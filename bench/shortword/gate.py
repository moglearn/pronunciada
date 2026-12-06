"""Audio check on real short prompts: flag rates now and with the short-prompt rule (no speech model needed)."""
import json, sys, collections, numpy as np
from pronunciada import quality as Q
from pronunciada.audio import load_audio
from pronunciada.text import get_g2p
from bench.shortword.carriers import WORK
CV = WORK / "cv"
def new_issues(m):
    out = [i for i in Q.issues(m) if i != "mostly_silence"]
    t = Q.THRESHOLDS
    short = m["expected_s"] is not None and m["expected_s"] <= 1.5
    if short:
        if m["speech_s"] < min(t["min_speech_s"], t["speech_ratio"] * m["expected_s"]): out.append("mostly_silence")
    elif m["speech_share"] < t["speech_share"] or m["speech_s"] < t["min_speech_s"]: out.append("mostly_silence")
    return out
for lang in sys.argv[1].split(","):
    fe = get_g2p(lang); cvl = {"zh": "zh-CN"}.get(lang, lang)
    for setn in ("manifest", "phrases"):
        p = CV / f"{setn}_{cvl}.jsonl"
        if not p.exists(): continue
        rows = [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()][:300]
        a, b, n, ex = collections.Counter(), collections.Counter(), 0, []
        for r in rows:
            try:
                wav = load_audio(str(CV / "mp3" / cvl / r["file"])); ref = fe(r["text"])
            except Exception: continue
            m = Q.measure(wav, len(ref.syllables), lang); n += 1; ex.append(m["expected_s"] or 0)
            for i in Q.issues(m): a[i] += 1
            for i in new_issues(m): b[i] += 1
            a["any"] += bool(Q.issues(m)); b["any"] += bool(new_issues(m))
        print(lang, setn, n, "expected_s median", round(float(np.median(ex)), 2), "| now", dict(a), "| new", dict(b), flush=True)
