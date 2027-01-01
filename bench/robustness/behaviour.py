"""What the scorer returns when the speaker does not simply read the prompt.

    python -m bench.robustness.behaviour en,es,ja,zh 20    # languages, FLEURS validation recordings each

Cases, built from a native recording A (its text is the prompt) and another recording B of the same language:
  as read            A
  said twice         A + 0.4 s pause + A
  first half only    the first half of A's audio (cut at a word boundary of the scorer's own timing)
  second half only   the second half
  restart            the first third of A, a pause, then all of A (a false start)
  extra speech after A + pause + B
  extra speech before B + pause + A
  other sentence     B alone (same language, different text)
  other language     a recording of another language
  long pause inside  A with 1.5 s of room noise inserted at the middle word boundary
  fast               A played 1.25x faster (resampled: pitch rises too)
  slow               A played 0.8x
Writes results/tables/robustness_behaviour.json.
"""
import collections
import json
import sys
import warnings

import numpy as np

warnings.simplefilter("ignore")
import pronunciada                                    # noqa: E402
from bench.issue13.collect import load                # noqa: E402
from bench.pipeline.common import records             # noqa: E402
from pronunciada.findings import coaching as _coaching

SR = 16000
OTHER = {"en": "es", "es": "en", "ja": "zh", "zh": "ja", "de": "fr", "fr": "de", "it": "ru", "ru": "it", "pt": "ko", "ko": "pt"}


def resample(w, f):
    n = int(len(w) / f)
    return np.interp(np.arange(n) * f, np.arange(len(w)), w).astype(np.float32)


def main():
    langs, n = sys.argv[1].split(","), int(sys.argv[2])
    out = {}
    for lang in langs:
        rng = np.random.default_rng(7)
        recs = records("fleurs-validation", lang=lang)
        recs = [recs[i] for i in sorted(rng.choice(len(recs), 2 * n, replace=False))]
        oth = records("fleurs-validation", lang=OTHER[lang])[:n]
        sc = pronunciada.Scorer(lang, threads=3)
        gap = lambda s: (rng.standard_normal(int(s * SR)) * 1e-3).astype(np.float32)   # noqa: E731
        rows = {}
        for k in range(n):
            a, b = recs[2 * k], recs[2 * k + 1]
            A, B, O = load(a), load(b), load(oth[k])
            base = sc.score(A, a["text"])
            if len(base.words) < 4:
                continue
            mid = int(base.words[len(base.words) // 2].start * SR)
            third = int(base.words[max(len(base.words) // 3, 1)].start * SR)
            cases = {"as read": A, "said twice": np.concatenate([A, gap(0.4), A]), "first half only": A[:mid],
                     "second half only": A[mid:], "restart": np.concatenate([A[:third], gap(0.5), A]),
                     "extra speech after": np.concatenate([A, gap(0.4), B]), "extra speech before": np.concatenate([B, gap(0.4), A]),
                     "other sentence": B, "other language": O,
                     "long pause inside": np.concatenate([A[:mid], gap(1.5), A[mid:]]),
                     "fast": resample(A, 1.25), "slow": resample(A, 0.8)}
            for name, wav in cases.items():
                try:
                    r = sc.score(wav[:int(110 * SR)], a["text"])
                    d = {"prob": r.prob, "total": (r.scores or {}).get("total"), "completeness": r.completeness,
                         "fluency": r.fluency, "words_ok": float(np.mean([w.prob >= 0.5 for w in r.words])),
                         "omitted": float(np.mean([bool(w.omitted) for w in r.words])),
                         "issues": (r.audio or {}).get("issues") or [], "warnings": len(r.warnings),
                         "kinds": sorted({it["kind"] for it in _coaching(r)})}
                except Exception as e:                # noqa: BLE001
                    d = {"error": f"{type(e).__name__}: {e}"[:160]}
                rows.setdefault(name, []).append(d)
        summ = {}
        for name, L in rows.items():
            ok = [d for d in L if "error" not in d]
            m = lambda key: round(float(np.mean([d[key] for d in ok])), 3) if ok else None   # noqa: E731
            summ[name] = {"n": len(L), "errors": len(L) - len(ok), "prob": m("prob"), "total": m("total"),
                          "words_ok": m("words_ok"), "omitted": m("omitted"), "completeness": m("completeness"),
                          "prob_ge_half": round(float(np.mean([d["prob"] >= 0.5 for d in ok])), 3) if ok else None,
                          "flagged": round(float(np.mean([bool(d["issues"]) for d in ok])), 3) if ok else None,
                          "issue_counts": dict(collections.Counter(i for d in ok for i in d["issues"])),
                          "extra_speech": round(float(np.mean(["extra_speech" in d["kinds"] for d in ok])), 3) if ok else None,
                          "missing_word": round(float(np.mean(["missing_word" in d["kinds"] for d in ok])), 3) if ok else None}
            print(lang, f"{name:20s}", summ[name], flush=True)
        out[lang] = summ
        try:
            prev = json.load(open("results/tables/robustness_behaviour.json"))
        except Exception:                             # noqa: BLE001
            prev = {}
        prev.update(out)
        json.dump(prev, open("results/tables/robustness_behaviour.json", "w"), indent=1)


if __name__ == "__main__":
    main()
