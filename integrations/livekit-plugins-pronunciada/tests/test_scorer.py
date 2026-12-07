"""TurnScorer with a recording of a learner and the user-state events a session sends."""

import os
from types import SimpleNamespace

import numpy as np
import pytest
import soundfile as sf

from livekit import rtc
from livekit.plugins.pronunciada import TurnScorer

CLIP = os.environ.get("PRONUNCIADA_TEST_CLIP", "")
TEXT = "It was a beautiful day for a float"
pytestmark = pytest.mark.skipif(not os.path.exists(CLIP), reason="set PRONUNCIADA_TEST_CLIP to a recording of TEXT")


class Session:
    def on(self, event, callback):
        assert event == "user_state_changed"
        self.callback = callback

    def state(self, old, new):
        self.callback(SimpleNamespace(old_state=old, new_state=new))


def frames(pcm, rate, channels=1):
    n = rate // 50
    for i in range(0, len(pcm) - n + 1, n):
        x = pcm[i : i + n]
        if channels == 2:
            x = np.repeat(x, 2)
        yield rtc.AudioFrame(x.tobytes(), rate, channels, n)


def clip():
    wav, rate = sf.read(CLIP, dtype="int16", always_2d=True)
    return wav.mean(axis=1).astype(np.int16), rate


async def test_listen_passes_the_audio_on_unchanged():
    pcm, rate = clip()
    sent = list(frames(pcm, rate))

    async def source():
        for f in sent:
            yield f

    got = [f async for f in TurnScorer().listen(source())]
    assert got == sent


async def test_scores_the_last_turn_only():
    pcm, rate = clip()
    s, session = TurnScorer(pre_roll_secs=0.3, tail_secs=0.2), Session()
    s.attach(session)
    silence = np.zeros(3 * rate, dtype=np.int16)
    for f in frames(silence, rate):
        s.push(f)
    session.state("listening", "speaking")
    for f in frames(pcm, rate):
        s.push(f)
    session.state("speaking", "listening")
    for f in frames(silence, rate):
        s.push(f)
    x, r = s.turn_audio()
    assert r == rate and abs(len(x) / rate - (len(pcm) / rate + 0.5)) < 0.05
    result = await s.score(TEXT)
    assert [w.text.lower() for w in result.words] == TEXT.lower().split()
    assert result.words[-1].prob < 0.5 < result.words[0].prob  # "float" is the word the learner got wrong


async def test_a_pause_inside_the_turn_keeps_its_start():
    pcm, rate = clip()
    s, session = TurnScorer(pre_roll_secs=0.0, tail_secs=0.0), Session()
    s.attach(session)
    half = len(pcm) // 2
    session.state("listening", "speaking")
    for f in frames(pcm[:half], rate):
        s.push(f)
    session.state("speaking", "listening")
    session.state("listening", "speaking")
    for f in frames(pcm[half:], rate):
        s.push(f)
    session.state("speaking", "listening")
    x, _ = s.turn_audio()
    assert abs(len(x) - len(pcm)) <= rate // 25


async def test_without_a_session_it_uses_the_audio_since_the_last_score():
    pcm, rate = clip()
    s = TurnScorer()
    for f in frames(pcm, rate, channels=2):
        s.push(f)
    result = await s.score(TEXT)
    assert 0.0 <= result.prob <= 1.0 and result.words[-1].prob < 0.5
    assert await s.score(TEXT) is None


async def test_too_little_audio_gives_none():
    s = TurnScorer()
    assert await s.score(TEXT) is None
    for f in frames(np.zeros(1600, dtype=np.int16), 16000):
        s.push(f)
    assert await s.score(TEXT) is None
