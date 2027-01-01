"""Azure-format output: a pronunciada result in the JSON *shape* of Microsoft Azure Speech
"Pronunciation Assessment" detailed results, for apps that already parse that format.

    from pronunciada.compat.azure import to_azure
    doc = to_azure(result)                       # Speech SDK layout (nested "PronunciationAssessment")
    doc = to_azure(result, layout="rest")        # REST short-audio layout (scores flat on each entry)

Only the shape is compatible. Every number is pronunciada's own (calibrated probabilities and
regression scores rescaled to 0-100), computed by a different model with different training
data; it is not Azure's output, not identical to it and not endorsed by Microsoft. Score
distributions differ, so thresholds tuned on Azure scores must be re-chosen on pronunciada
output, not copied. Field-by-field mapping: docs/AZURE_COMPAT.md.

Mapping (HundredMark; FivePoint divides by 20):
  NBest[0] AccuracyScore      100 x result.scores["accuracy"]  (speechocean762-style 0-10 / 10);
                              fallback 100 x mean word prob
  NBest[0] FluencyScore       100 x result.scores["fluency"] (= result.fluency)
  NBest[0] CompletenessScore  100 x result.completeness
  NBest[0] ProsodyScore       100 x result.scores["prosodic"] (omitted when absent)
  NBest[0] PronScore          100 x result.scores["total"]; fallback 100 x result.prob
  Word AccuracyScore          100 x WordResult.score, the 0-1 word rating (accuracy_from="prob": 100 x
                              WordResult.prob, the pass / fail probability, as before 1.3)
  Word ErrorType              Omission (a skipped word), Mispronunciation (the word-level
                              check, else prob < 0.5), Insertion (speech that is not in the
                              text, as extra entries), else None
  Syllable AccuracyScore      100 x mean score of the syllable's sounds
  Phoneme AccuracyScore       100 x PhoneResult.score (the 0-1 sound rating); Phoneme = our IPA symbol
  NBestPhonemes               the expected sound only (Score = its AccuracyScore)
  Offset / Duration           seconds x 10^7 (100-ns ticks), from our alignment
"""
from __future__ import annotations

TICKS = 10_000_000
GRANULARITIES = ("Phoneme", "Word", "FullText")
LOCALES = {"en": "en-US", "zh": "zh-CN", "ja": "ja-JP", "es": "es-ES", "fr": "fr-FR", "de": "de-DE",
           "it": "it-IT", "pt": "pt-BR", "ru": "ru-RU", "ko": "ko-KR"}
NO_SPACE = ("zh", "ja")


def _ticks(sec) -> int:
    return max(0, int(round(float(sec or 0.0) * TICKS)))


def _scale(p, factor: float) -> float | None:
    if p is None:
        return None
    return round(min(1.0, max(0.0, float(p))) * factor, 1)


def _miscue_items(result, items=None):
    """Word-level findings (skipped word, speech outside the text, mispronounced word) of a live
    result; None for a result rebuilt from JSON."""
    if items is not None:
        return items
    if getattr(result, "_pronunciada", None) is None:
        return None
    from ..findings import coaching
    from ..unread import scored

    try:
        part, at = scored(result)
        found = coaching(part, sensitivity="balanced")
        if len(at) == len(result.words):
            return found
        for it in found:
            for k in ("word_index", "after_word"):
                if it.get(k) is not None and 0 <= it[k] < len(at):
                    it[k] = at[it[k]]
        read = set(at)
        return found + [{"kind": "missing_word", "word": w.text, "word_index": k} for k, w in enumerate(result.words) if k not in read]
    except Exception as e:  # noqa: BLE001  (the scores are still valid; only the error labels are lost)
        import warnings

        warnings.warn(f"word-level findings unavailable ({type(e).__name__}: {e}); "
                      "ErrorType is left at None for this result", RuntimeWarning, stacklevel=2)
        return None


def _syllable_phones(result, wi: int, w) -> list[list[int]]:
    """Phone indices (within the word) of each syllable of word wi."""
    nsy = len(w.syllables)
    c = getattr(result, "_pronunciada", None)
    if c is not None:
        from ..unread import whole

        ref = whole(c)
        s0 = ref.words[wi].syllables[0]
        p0 = ref.words[wi].phones[0]
        groups = [[] for _ in range(nsy)]
        for k in range(len(w.phones)):
            si = ref.phones[p0 + k].syllable - s0
            if 0 <= si < nsy:
                groups[si].append(k)
        return groups
    # rebuilt result (no reference): assign each sound to the syllable holding its midpoint
    groups = [[] for _ in range(nsy)]
    for k, p in enumerate(w.phones):
        mid = 0.5 * (p.start + p.end)
        best = min(range(nsy), key=lambda j: (0 if w.syllables[j].start <= mid <= w.syllables[j].end
                                              else min(abs(mid - w.syllables[j].start),
                                                       abs(mid - w.syllables[j].end))))
        groups[best].append(k)
    return groups


def _pa(layout: str, target: dict, scores: dict) -> dict:
    scores = {k: v for k, v in scores.items() if v is not None}
    if layout == "rest":
        target.update(scores)
    else:
        target["PronunciationAssessment"] = scores
    return target


def to_azure(result, granularity: str = "Phoneme", enable_miscue: bool = True, phoneme_alphabet: str = "IPA",
             *, layout: str = "sdk", grading_system: str = "HundredMark", nbest_phoneme_count: int = 5,
             accuracy_from: str = "score", _miscues: list | None = None) -> dict:
    """A dict shaped like Azure Pronunciation Assessment's detailed result (see module docstring;
    the numbers are pronunciada's). layout "sdk": scores nested in "PronunciationAssessment"
    (the Speech SDK JSON); "rest": scores flat on NBest[0] / words / phonemes (the REST
    short-audio API). accuracy_from "score" (default): word, syllable and sound AccuracyScore are the
    0-1 ratings x 100, which sit closer to Azure's and to expert ratings than the probabilities do
    (docs/AZURE_COMPAT.md); "prob": the pass / fail probabilities x 100. ErrorType always follows the
    probabilities."""
    if accuracy_from not in ("score", "prob"):
        raise ValueError('accuracy_from must be "score" or "prob"')
    if granularity not in GRANULARITIES:
        raise ValueError(f"granularity must be one of {GRANULARITIES}")
    if layout not in ("sdk", "rest"):
        raise ValueError('layout must be "sdk" or "rest"')
    if str(phoneme_alphabet).upper() != "IPA":
        raise ValueError("only phoneme_alphabet='IPA' is available (pronunciada has no SAPI phone set)")
    if grading_system not in ("HundredMark", "FivePoint"):
        raise ValueError('grading_system must be "HundredMark" or "FivePoint"')
    f = 100.0 if grading_system == "HundredMark" else 5.0

    def rate(x):        # the rating of a word or sound; the probability when asked for or when there is none
        v = getattr(x, "score", None) if accuracy_from == "score" else None
        return x.prob if v is None else v
    words = list(result.words or [])
    sc = result.scores or {}
    items = _miscue_items(result, _miscues) if enable_miscue else None
    missing = {it["word_index"] for it in items or [] if it.get("kind") == "missing_word"}
    extra = [it for it in items or [] if it.get("kind") == "extra_speech"] if enable_miscue else []

    mean_word = sum(w.prob for w in words) / len(words) if words else None
    nb = {"Lexical": ("" if result.lang in NO_SPACE else " ").join(
              w.text.lower() for w in words if not (enable_miscue and w.omitted)),
          "Display": result.text}
    _pa(layout, nb, {
        "AccuracyScore": _scale(sc.get("accuracy", mean_word), f),
        "FluencyScore": _scale(sc.get("fluency", result.fluency), f),
        "CompletenessScore": _scale(result.completeness, f),
        "ProsodyScore": _scale(sc.get("prosodic"), f),
        "PronScore": _scale(sc.get("total", result.prob), f),
    })

    if granularity != "FullText":
        out_words = []
        inserts: dict[int, list] = {}
        for it in extra:
            inserts.setdefault(int(it.get("after_word", len(words) - 1)), []).append(it)

        def add_inserts(k):
            for it in inserts.get(k, []):
                st, en = float(it.get("start") or 0.0), float(it.get("end") or 0.0)
                d = {"Word": (it.get("heard") or it.get("heard_ipa") or "").strip(),
                     "Offset": _ticks(st), "Duration": _ticks(max(0.0, en - st))}
                out_words.append(_pa(layout, d, {"AccuracyScore": 0.0, "ErrorType": "Insertion"}))

        add_inserts(-1)
        for wi, w in enumerate(words):
            omitted = bool(w.omitted) or wi in missing and w.prob < 0.5
            if omitted and enable_miscue:
                et = "Omission"
            elif w.prob < 0.5 or omitted:
                et = "Mispronunciation"
            else:
                et = "None"
            d = {"Word": w.text, "Offset": _ticks(w.start), "Duration": _ticks(max(0.0, w.end - w.start))}
            _pa(layout, d, {"AccuracyScore": _scale(rate(w), f), "ErrorType": et})
            if granularity == "Phoneme" and not (omitted and enable_miscue):
                if w.syllables:
                    syls = []
                    for sy, ks in zip(w.syllables, _syllable_phones(result, wi, w)):
                        ps = [w.phones[k] for k in ks]
                        s = {"Syllable": "".join(p.ipa for p in ps), "Offset": _ticks(sy.start),
                             "Duration": _ticks(max(0.0, sy.end - sy.start))}
                        if sy.text:
                            s["Grapheme"] = sy.text
                        acc = sum(rate(p) for p in ps) / len(ps) if ps else None
                        syls.append(_pa(layout, s, {"AccuracyScore": _scale(acc, f)}))
                    d["Syllables"] = syls
                phs = []
                for p in w.phones:
                    q = {"Phoneme": p.ipa, "Offset": _ticks(p.start), "Duration": _ticks(max(0.0, p.end - p.start))}
                    cand = [{"Phoneme": p.ipa, "Score": _scale(rate(p), f)}]
                    scores = {"AccuracyScore": _scale(rate(p), f)}
                    if nbest_phoneme_count and nbest_phoneme_count > 0:
                        scores["NBestPhonemes"] = cand[:nbest_phoneme_count]
                    phs.append(_pa(layout, q, scores))
                d["Phonemes"] = phs
            out_words.append(d)
            add_inserts(wi)
        nb["Words"] = out_words

    spans = [(w.start, w.end) for w in words if w.end > w.start]
    t0 = min(a for a, _ in spans) if spans else 0.0
    t1 = max(b for _, b in spans) if spans else 0.0
    doc = {"RecognitionStatus": "Success", "Offset": _ticks(t0), "Duration": _ticks(max(0.0, t1 - t0)),
           "DisplayText": result.text}
    au = result.audio or {}
    if au.get("snr_db") is not None:
        doc["SNR"] = round(float(au["snr_db"]), 2)
    doc["NBest"] = [nb]
    return doc


def parse_header(value: str) -> dict:
    """Decode the `Pronunciation-Assessment` request header (base64 JSON) -> dict."""
    import base64
    import json

    raw = base64.b64decode(value.strip() + "=" * (-len(value.strip()) % 4))
    d = json.loads(raw.decode("utf-8"))
    if not isinstance(d, dict):
        raise ValueError("Pronunciation-Assessment header must be a JSON object")
    return d


def _bool(v, default: bool) -> bool:
    if v is None:
        return default
    if isinstance(v, bool):
        return v
    return str(v).strip().lower() in ("1", "true", "yes", "on")


def options_from_header(params: dict) -> dict:
    """to_azure keyword arguments from the decoded header (ReferenceText is read separately)."""
    gran = params.get("Granularity", "Phoneme")
    gran = {"phoneme": "Phoneme", "word": "Word", "fulltext": "FullText"}.get(str(gran).lower(), gran)
    return {"granularity": gran, "enable_miscue": _bool(params.get("EnableMiscue"), False),
            "phoneme_alphabet": params.get("PhonemeAlphabet", "IPA"),
            "grading_system": params.get("GradingSystem", "HundredMark"),
            "nbest_phoneme_count": int(params.get("NBestPhonemeCount", 5) or 0)}
