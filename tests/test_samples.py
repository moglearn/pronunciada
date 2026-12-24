"""The product end to end on the committed sample recordings (site/samples): audio in, scores out.

These clips are real recordings, so the tests need no speech synthesiser and run on any system that
has the 52 MB model. Without the model in the cache they are skipped; with
PRONUNCIADA_REQUIRE_MODEL=1 (the CI job that caches the model) they run and fetch it if needed.

tests/data/samples_expected.json holds the values of a reference run; rewrite it with
PRONUNCIADA_UPDATE_SNAPSHOTS=1 after a deliberate scoring change."""
import json
import os
import threading
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SAMPLES = ROOT / "site" / "samples"
EXPECTED = Path(__file__).parent / "data" / "samples_expected.json"
UPDATE = bool(os.environ.get("PRONUNCIADA_UPDATE_SNAPSHOTS"))
TOL = 0.06            # the 8-bit products round differently on another CPU, thread count or ONNX Runtime build (docs/SETTINGS.md)
NAMES = sorted(p.stem for p in SAMPLES.glob("*.json"))


def _have_model() -> bool:
    if os.environ.get("PRONUNCIADA_REQUIRE_MODEL") == "1":
        return True
    from pronunciada.acoustic import model_cached

    return model_cached(precision="q4")


pytestmark = pytest.mark.skipif(not SAMPLES.is_dir() or not _have_model(),
                                reason="needs the sample clips and the cached 52 MB model")
_SCORERS: dict = {}


def _scorer(lang):
    from pronunciada import Scorer

    if lang not in _SCORERS:
        _SCORERS[lang] = Scorer(lang, threads=1)
    return _SCORERS[lang]


def _sample(name):
    meta = json.loads((SAMPLES / f"{name}.json").read_text(encoding="utf-8"))["meta"]
    return meta["lang"], meta["text"], str(SAMPLES / f"{name}.mp3")


def _summary(res) -> dict:
    return {"prob": res.prob, "scores": dict(res.scores), "words": [w.prob for w in res.words],
            "nativeness": res.nativeness, "n_phones": sum(len(w.phones) for w in res.words),
            "not_heard": bool(getattr(res, "not_heard", False))}


def _score(name):
    lang, text, path = _sample(name)
    return _scorer(lang).score(path, text)


def test_there_are_samples():
    assert len(NAMES) >= 8


@pytest.mark.parametrize("name", NAMES)
def test_sample_scores_match_the_reference_run(name):
    got = _summary(_score(name))
    if UPDATE:
        d = json.loads(EXPECTED.read_text(encoding="utf-8")) if EXPECTED.exists() else {}
        d[name] = got
        EXPECTED.write_text(json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    want = json.loads(EXPECTED.read_text(encoding="utf-8"))[name]
    assert got["n_phones"] == want["n_phones"] and got["not_heard"] == want["not_heard"]
    assert got["prob"] == pytest.approx(want["prob"], abs=TOL)
    assert set(got["scores"]) == set(want["scores"])
    for k, v in want["scores"].items():
        if v is None:
            assert got["scores"][k] is None, k
        else:
            assert got["scores"][k] == pytest.approx(v, abs=TOL), k
    assert got["words"] == pytest.approx(want["words"], abs=2 * TOL)
    if want["nativeness"] is None:
        assert got["nativeness"] is None
    else:
        assert got["nativeness"] == pytest.approx(want["nativeness"], abs=2 * TOL)


def test_a_clean_reading_scores_above_a_learner_with_marked_errors():
    assert _score("en-clean").prob > 0.9 > _score("en-learner-1").prob


def test_result_survives_json_and_every_number_is_in_range():
    import math

    from pronunciada.types import SentenceResult

    res = _score("en-clean")
    back = SentenceResult.from_dict(json.loads(res.to_json()))
    assert back.to_dict() == res.to_dict()
    assert 0.0 <= res.prob <= 1.0 and 0.0 <= res.nativeness <= 1.0
    for w in res.words:
        assert 0.0 <= w.prob <= 1.0 and w.start <= w.end
        for p in w.phones:
            assert math.isfinite(p.prob) and 0.0 <= p.prob <= 1.0 and p.start <= p.end


def test_contrast_on_a_live_result_and_not_on_a_rebuilt_one():
    from pronunciada.types import SentenceResult

    res = _score("en-clean")
    c = res.contrast(0, 0)
    assert {"expected", "against", "prob", "margin", "named"} <= set(c)
    assert c["expected"] == res.words[0].phones[0].ipa and c["against"] != c["expected"]
    assert 0.0 <= c["prob"] <= 1.0
    before = res.to_dict()
    res.contrast(0, 0, against="s")
    assert res.to_dict() == before                                # reading the evidence changed nothing
    with pytest.raises(IndexError):
        res.contrast(99, 0)
    with pytest.raises(ValueError):
        SentenceResult.from_dict(res.to_dict()).contrast(0, 0)


def test_rescore_is_monotone_in_strictness_and_matches_a_fresh_score():
    lang, text, path = _sample("en-learner-1")
    sc = _scorer(lang)
    res = sc.score(path, text)
    lo, hi = sc.rescore(res, 0.1), sc.rescore(res, 0.9)
    assert lo.prob >= res.prob >= hi.prob
    assert sc.score(path, text, strictness=0.9).prob == pytest.approx(hi.prob, abs=1e-9)


def test_azure_layout_from_a_live_result():
    from pronunciada.compat.azure import to_azure

    res = _score("en-learner-1")
    best = to_azure(res)["NBest"][0]
    assert len(best["Words"]) >= len(res.words)
    assert 0 <= best["PronunciationAssessment"]["AccuracyScore"] <= 100
    assert all("ErrorType" in w["PronunciationAssessment"] for w in best["Words"])


def test_one_scorer_from_several_threads_gives_the_same_results():
    from pronunciada import Scorer

    lang, text, path = _sample("en-clean")
    _, text2, path2 = _sample("en-learner-1")
    sc = Scorer(lang, threads=1, cache_size=1)        # a one-entry cache: every thread evicts the others
    want = {path: sc.score(path, text).to_dict(), path2: sc.score(path2, text2).to_dict()}
    for d in want.values():
        d.pop("timing_ms", None)
    bad: list = []

    def work(k):
        try:
            for i in range(4):
                p, t = (path, text) if (i + k) % 2 else (path2, text2)
                d = sc.score(p, t).to_dict()
                d.pop("timing_ms", None)
                if d != want[p]:
                    bad.append("different result")
        except Exception as e:  # noqa: BLE001
            bad.append(repr(e))

    ts = [threading.Thread(target=work, args=(k,)) for k in range(4)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert not bad, bad[:3]


def test_scorer_without_a_cache():
    from pronunciada import Scorer

    lang, text, path = _sample("en-clean")
    sc = Scorer(lang, threads=1, cache_size=0)
    assert sc.score(path, text).prob == pytest.approx(_score("en-clean").prob, abs=1e-9)
    assert len(sc._lp_cache) == 0  # noqa: SLF001
