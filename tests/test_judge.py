"""The judge (pronunciada/judge.py): averaged into words, sounds, Mandarin tones and grades."""
import numpy as np
import pytest

import pronunciada
from pronunciada import judge as J

TEXT = "The quick brown fox jumps over the lazy dog"


def test_mix_is_the_mean_in_log_odds():
    assert float(J.mix(0.5, 0.0)) == pytest.approx(0.5)
    assert float(J.mix(0.9, np.log(9))) == pytest.approx(0.9)
    assert float(J.mix(0.9, -np.log(9))) == pytest.approx(0.5)
    a = J.mix(np.array([0.0, 1.0]), np.array([-99.0, 99.0]))
    assert 0 < a[0] < 0.01 and 0.99 < a[1] < 1


def test_character_needs_its_tone_and_every_sound():
    good = J.character(5.0, np.array([5.0, 5.0]))
    assert good > 3
    assert J.character(-5.0, np.array([5.0, 5.0])) < -4
    assert J.character(5.0, np.array([5.0, -5.0])) < -4


@pytest.mark.model
def test_words_and_sounds_are_mixed(tts):
    sc = pronunciada.Scorer("en", threads=2)
    res = sc.score(tts(TEXT), TEXT)
    c = res._pronunciada
    j = c["judge"]
    alone = sc._assemble(dict(c, judge=None), 0.5)
    assert len(j["word"]) == len(res.words) and len(j["sound"]) == len(c["ref"].phones)
    for a, b, z in zip(res.words, alone.words, j["word"]):
        assert a.prob == pytest.approx(b.prob if a.omitted else float(J.mix(b.prob, z - J.stricter("word", "en", "core"))))
    new = [p.prob for w in res.words for p in w.phones]
    old = [p.prob for w in alone.words for p in w.phones]
    assert np.allclose(new, J.mix(np.array(old), j["sound"] - J.stricter("sound", "en", "core")))
    assert "judge" in res.timing_ms


@pytest.mark.model
def test_stricter_is_never_higher(tts):
    sc = pronunciada.Scorer("en", threads=2)
    res = sc.score(tts(TEXT), TEXT)
    lo, hi = sc.rescore(res, 0.0), sc.rescore(res, 1.0)
    for a, b in zip(lo.words, hi.words):
        assert b.prob <= a.prob + 1e-9
        assert all(y.prob <= x.prob + 1e-9 for x, y in zip(a.phones, b.phones))


@pytest.mark.model
def test_one_sound_off_is_caught(tts):
    sc = pronunciada.Scorer("en", threads=2)
    wav = tts(TEXT)
    right = sc.score(wav, TEXT)
    wrong = sc.score(wav, TEXT.replace("fox", "box"))
    assert right.words[3].prob > 0.5 > wrong.words[3].prob
    assert min(p.prob for p in wrong.words[3].phones) < 0.5


@pytest.mark.model
def test_switch(tts, monkeypatch):
    monkeypatch.setenv("PRONUNCIADA_JUDGE", "0")
    sc = pronunciada.Scorer("en", threads=2)
    res = sc.score(tts(TEXT), TEXT)
    assert res._pronunciada.get("judge") is None and "judge" not in res.timing_ms


def test_prompts_of_one_word_have_a_network_of_their_own():
    for lang in J.SINGLE:
        assert J.network(lang, 1) == "single.onnx" != J.network(lang, 2)
        assert J.weight(lang, 1) == J.SINGLE[lang] and J.weight(lang, 2) == J.WEIGHT
        assert J.stricter("word", lang, "core", 1) == J.SINGLE_ONE_WORD[lang]
    assert J.network("zh", 1) == J.network("zh") and J.network("nl", 1) == J.network("nl")
    assert J.stricter("word", "zh", "core", 1) == J.ONE_WORD


@pytest.mark.model
def test_a_single_word_is_read_by_the_single_word_network(tts, monkeypatch):
    seen = []
    session = J.session
    monkeypatch.setattr(J, "session", lambda threads=1, name="judge.onnx": seen.append(name) or session(threads, name))
    sc = pronunciada.Scorer("en", threads=2)
    assert sc.score(tts("Water."), "Water").words[0].prob > 0.5
    assert sc.score(tts(TEXT), TEXT)
    assert seen == ["single.onnx", "judge.onnx"]
