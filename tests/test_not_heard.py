"""Issue #13: a recording that holds none of the text's sounds (noise, silence) scores 0 at every level and
is flagged, instead of getting the mid-range values the calibrators return on inputs they never saw."""
import numpy as np
import pytest

from pronunciada import quality as Q
from pronunciada.scorer import _not_heard

SR = 16000


def _lpa(n_frames, speech_frames=()):
    """Log-posteriors: blank everywhere, token 10 + k on the given frames."""
    lp = np.full((n_frames, 127), -20.0)
    lp[:, 0] = 0.0
    for k, f in enumerate(speech_frames):
        lp[f, 0], lp[f, 10 + k % 100] = -20.0, 0.0
    return lp


def test_rule_few_sounds():
    tab = {"peak_post": np.full(40, 0.9)}
    assert _not_heard(_lpa(200), tab, 40)                              # nothing decoded
    assert _not_heard(_lpa(200, range(0, 14, 2)), tab, 40)             # 7 sounds for a text of 40
    assert not _not_heard(_lpa(200, range(0, 80, 2)), tab, 40)         # 40 sounds, expected sounds found


def test_rule_expected_sounds_never_found():
    weak, one = {"peak_post": np.array([0.02, 0.003, 0.1, 0.05])}, {"peak_post": np.array([0.02, 0.6, 0.1, 0.05])}
    assert _not_heard(_lpa(90, (10, 40, 70)), weak, 4)                  # three stray sounds, none expected
    assert not _not_heard(_lpa(90, (10, 40, 70)), one, 4)               # one expected sound is there
    assert not _not_heard(_lpa(90, range(0, 20, 2)), weak, 4)           # more speech than the text: other words


def test_rule_switch(monkeypatch):
    monkeypatch.setenv("PRONUNCIADA_NOT_HEARD", "0")
    assert not _not_heard(_lpa(200), {"peak_post": np.zeros(40)}, 40)


def test_noise_floor_ignores_digital_silence():
    rng = np.random.default_rng(0)
    noise = (rng.standard_normal(int(1.7 * SR)) * 10 ** (-50 / 20)).astype(np.float32)
    x = np.concatenate([np.zeros(int(0.24 * SR), np.float32), noise])
    m = Q.measure(x, 1, "en")
    assert m["noise_db"] > -60 and m["snr_db"] < Q.THRESHOLDS["snr_db"]
    assert "too_noisy" in Q.issues(m)
    # all digital silence stays what it was
    z = Q.check(np.zeros(SR, np.float32), 3, "en")
    assert z["speech_s"] == 0.0 and "mostly_silence" in z["issues"]


@pytest.mark.model
@pytest.mark.parametrize("text", ["pets", "The quick brown fox jumps over the lazy dog"])
def test_noise_scores_zero(text):
    import pronunciada

    rng = np.random.default_rng(1)
    noise = (rng.standard_normal(3 * SR) * 10 ** (-40 / 20)).astype(np.float32)
    res = pronunciada.Scorer("en", threads=2).score(noise, text)
    assert res.prob < 0.001 and res.completeness == 0.0 and res.fluency == 0.0
    assert set(res.scores.values()) == {0.0}
    assert all(w.omitted and w.prob < 0.001 for w in res.words)
    assert "not_heard" in res.audio["issues"] and res.audio["retry_recommended"]
    assert any("none of the text's sounds" in w for w in res.warnings)
    res.to_json()
    from pronunciada.findings import coaching

    coaching(res)


@pytest.mark.model
def test_speech_is_not_touched(tts):
    import pronunciada

    text = "The quick brown fox jumps over the lazy dog"
    res = pronunciada.Scorer("en", threads=2).score(tts(text), text)
    assert "not_heard" not in res.audio["issues"] and res.prob > 0.5 and res.scores["total"] > 0.3
    assert not any(w.omitted for w in res.words)


@pytest.mark.model
def test_very_long_audio_is_refused_before_the_model_runs(monkeypatch):
    import numpy as np
    import pytest

    import pronunciada
    from pronunciada import scorer as S

    sc = pronunciada.Scorer("en")
    long = np.zeros(int((S.MAX_AUDIO_S + 1) * 16000), np.float32)
    called = []
    monkeypatch.setattr(sc, "_posteriors", lambda *a, **k: called.append(1))
    with pytest.raises(pronunciada.AudioError, match="limit is 120 s"):
        sc.score(long, "hello")
    assert not called
    monkeypatch.setenv("PRONUNCIADA_MAX_AUDIO_S", "5")
    with pytest.raises(pronunciada.AudioError, match="limit is 5 s"):
        sc.score(long[: 6 * 16000], "hello")


def test_a_lone_word_is_not_mostly_silence():
    """One word in a two-second take is mostly silence by share; the check goes by the speech the prompt needs."""
    from pronunciada import quality as Q

    rng = np.random.default_rng(0)
    sr = 16000
    room = lambda s: (rng.standard_normal(int(s * sr)) * 1e-4).astype(np.float32)        # noqa: E731
    tone = lambda s: (0.1 * np.sin(2 * np.pi * 180 * np.arange(int(s * sr)) / sr)).astype(np.float32)  # noqa: E731
    take = np.concatenate([room(1.0), tone(0.35), room(1.0)])
    word = Q.check(take, 1, "en")
    assert word["speech_share"] < Q.THRESHOLDS["speech_share"] and "mostly_silence" not in word["issues"]
    assert "mostly_silence" in Q.check(take, 20, "en")["issues"]                    # a sentence prompt: as before
    assert "mostly_silence" in Q.check(take)["issues"]                              # no prompt: as before
    assert "mostly_silence" in Q.check(np.zeros(2 * sr, np.float32), 1, "en")["issues"]            # nothing said
    assert "mostly_silence" in Q.check(np.concatenate([room(1.0), tone(0.2), room(1.0)]), 3, "en")["issues"]


def test_clear_speech_needs_a_clean_voiced_stretch():
    """The no-speech rule stands down only for a waveform with clean voiced sound in it."""
    import numpy as np

    from pronunciada.scorer import _clear_speech

    sr = 16000
    rng = np.random.default_rng(0)
    floor = (rng.standard_normal(2 * sr) * 10 ** (-70 / 20)).astype(np.float32)
    t = np.arange(int(0.4 * sr)) / sr
    vowel = sum(np.sin(2 * np.pi * 140 * k * t) / k for k in range(1, 9)) * np.hanning(len(t)) * 0.1
    spoken = floor.copy()
    spoken[sr // 2: sr // 2 + len(t)] += vowel.astype(np.float32)
    assert _clear_speech(spoken, None, 1, "zh")
    # stationary noise: the audio check objects
    assert not _clear_speech((rng.standard_normal(2 * sr) * 10 ** (-30 / 20)).astype(np.float32), None, 1, "zh")
    # clicks: loud enough, never voiced
    clicks = floor.copy()
    for i in (4000, 12000, 20000, 28000):
        clicks[i:i + 80] += (rng.standard_normal(80) * np.hanning(80) * 0.2).astype(np.float32)
    assert not _clear_speech(clicks, None, 1, "zh")
    assert not _clear_speech(np.zeros(2 * sr, np.float32), None, 1, "zh")
