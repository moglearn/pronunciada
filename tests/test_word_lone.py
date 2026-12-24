"""A prompt of one word has its own word model (pronunciada/word_lone.py): the sentence-trained one is
harsh on a word recorded alone (issue #15)."""
import numpy as np
import pytest

from pronunciada import word_lone as WL
from pronunciada.scorer import LONE_SCORE_FLOOR


def _table(**kw):
    base = {"wl_mean": 3.0, "wl_min": 2.0, "wl_min2": 2.5, "ws_mean": 2.0, "ws_min": 1.0, "ws_min2": 1.5,
            "wr_mean": 1.8, "wr_min": 1.6, "word_mean_llr_sub": 0.0, "word_min_llr_sub": -0.5,
            "word_mean_llr_del": 6.0, "word_min_llr_del": 4.0, "word_share_del": 0.0, "n_phones": 4.0,
            "word_frames": 20.0}
    base.update(kw)
    return {k: np.array([v]) for k, v in base.items()}


def test_file_and_languages():
    P = WL.params("en")
    assert P is not None and P["format"] == "pronunciada-word-lone"
    assert len(P["features"]) == len(P["mu"]) == len(P["sd"]) == len(P["len"]["w"]) == len(P["str"]["w"])
    assert all(WL.params(l) is not None for l in WL.LANGS)
    assert WL.params("ko") is None                       # not checked on real single words: not applied


def test_switch(monkeypatch):
    monkeypatch.setenv("PRONUNCIADA_WORD_LONE", "0")
    assert WL.params("en") is None


def test_strict_never_above_lenient_and_better_evidence_scores_higher():
    P = WL.params("en")
    good = WL.logits(P, WL.features(P, _table(), 3.0, 2.0, 9.6))
    bad = WL.logits(P, WL.features(P, _table(wl_mean=-2.0, wl_min=-4.0, wl_min2=-3.0, ws_mean=-3.0, ws_min=-5.0,
                                              ws_min2=-4.0, wr_mean=0.6, wr_min=0.2, word_mean_llr_sub=-6.0,
                                              word_min_llr_sub=-9.0), -3.0, -4.0, 4.0))
    for zl, zs in (good, bad):
        assert zs <= zl
    assert good[0] > 0 > bad[0] and good[1] > bad[1]


def test_missing_and_extreme_inputs_stay_finite():
    P = WL.params("en")
    x = WL.features(P, _table(wr_mean=np.nan, wl_min2=np.nan, word_frames=1e9), 2.0, np.nan, np.nan)
    zl, zs = WL.logits(P, x)
    assert np.isfinite(zl) and np.isfinite(zs)
    one = WL.features(P, _table(n_phones=1.0, wl_min2=np.nan, ws_min2=np.nan), 2.0, 1.0, 9.0)
    assert np.isfinite(one).all()                        # a one-sound word: second-lowest falls back to lowest


def test_score_cap_formula():
    """A failed lone word's 0-1 score is capped towards the raters' wrong-word level."""
    cap = lambda p: (LONE_SCORE_FLOOR + (10.0 - LONE_SCORE_FLOOR) * p / 0.5) / 10.0
    assert cap(0.0) == pytest.approx(0.3) and cap(0.5) == pytest.approx(1.0) and cap(0.25) == pytest.approx(0.65)


@pytest.mark.model
def test_lone_word_end_to_end(tts):
    """A clearly said word passes and gets a high score; another word fails and its score is capped;
    a two-word prompt does not use the lone-word model."""
    import pronunciada

    sc = pronunciada.Scorer("en")
    wav = tts("apples")
    ok, wrong = sc.score(wav, "apples"), sc.score(wav, "tomorrow")
    assert ok.words[0].prob > 0.5 and ok.words[0].score > 0.7 and ok.prob == ok.words[0].prob
    assert wrong.words[0].prob < 0.5 and wrong.words[0].score <= 0.3 + 1.4 * wrong.words[0].prob + 1e-9
    assert wrong.scores["accuracy"] < 0.35
    assert wrong.words[0].score == 0.0 or not wrong.words[0].omitted
    assert all(p.score is None or 0.0 <= p.score <= 1.0 for p in ok.words[0].phones)
    lone = sc.word_lone
    sc.word_lone = None
    try:
        sc._lp_cache.clear()
        old = sc.score(wav, "apples")
    finally:
        sc.word_lone = lone
    assert old.words[0].sounds_prob != ok.words[0].sounds_prob


def test_azure_accuracy_follows_the_scores():
    """Azure-format AccuracyScore of words and sounds is the 0-1 score; accuracy_from="prob" gives the
    probabilities; a result without scores falls back to the probabilities."""
    from pronunciada.compat.azure import to_azure
    from pronunciada.types import PhoneResult, SentenceResult, WordResult

    ph = [PhoneResult("h", 0.4, 0.0, 0.1, score=0.8), PhoneResult("i", 0.9, 0.1, 0.2, score=0.95)]
    res = SentenceResult("en", "hi", 0.45, 0.5, [WordResult("hi", 0.45, 0.0, 0.2, ph, score=0.85)],
                         scores={"accuracy": 0.8, "fluency": 0.9, "prosodic": 0.9, "total": 0.8})
    w = to_azure(res)["NBest"][0]["Words"][0]
    assert w["PronunciationAssessment"]["AccuracyScore"] == 85.0
    assert w["PronunciationAssessment"]["ErrorType"] == "Mispronunciation"       # still decided by prob
    assert [p["PronunciationAssessment"]["AccuracyScore"] for p in w["Phonemes"]] == [80.0, 95.0]
    w = to_azure(res, accuracy_from="prob")["NBest"][0]["Words"][0]
    assert w["PronunciationAssessment"]["AccuracyScore"] == 45.0
    assert [p["PronunciationAssessment"]["AccuracyScore"] for p in w["Phonemes"]] == [40.0, 90.0]
    res.words[0].score = None
    assert to_azure(res)["NBest"][0]["Words"][0]["PronunciationAssessment"]["AccuracyScore"] == 45.0
    with pytest.raises(ValueError):
        to_azure(res, accuracy_from="rating")
