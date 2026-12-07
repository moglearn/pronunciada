"""The processor in a real Pipecat pipeline, with a recording of a learner."""

import os

import numpy as np
import pytest
import soundfile as sf
from pipecat.frames.frames import (
    InputAudioRawFrame,
    UserStartedSpeakingFrame,
    UserStoppedSpeakingFrame,
)
from pipecat.tests.utils import run_test

from pipecat_pronunciada import PronunciadaProcessor, PronunciadaReferenceFrame, PronunciationResultFrame

CLIP = os.environ.get("PRONUNCIADA_TEST_CLIP", "")
TEXT = "It was a beautiful day for a float"
pytestmark = pytest.mark.skipif(not os.path.exists(CLIP), reason="set PRONUNCIADA_TEST_CLIP to a recording of TEXT")


def turn(silence_before=0.0):
    wav, rate = sf.read(CLIP, dtype="int16", always_2d=True)
    pcm = wav.mean(axis=1).astype(np.int16).tobytes()
    step = 2 * rate // 50
    chunks = [InputAudioRawFrame(audio=pcm[i : i + step], sample_rate=rate, num_channels=1) for i in range(0, len(pcm), step)]
    quiet = [InputAudioRawFrame(audio=b"\0" * step, sample_rate=rate, num_channels=1) for _ in range(int(silence_before * 50))]
    return quiet + [UserStartedSpeakingFrame()] + chunks + [UserStoppedSpeakingFrame()], len(pcm) / (2 * rate)


async def test_scores_a_turn_and_passes_every_frame_on():
    frames, secs = turn()
    down, _ = await run_test(PronunciadaProcessor(reference=TEXT), frames_to_send=frames)
    results = [f for f in down if isinstance(f, PronunciationResultFrame)]
    assert len(results) == 1
    r = results[0]
    assert r.text == TEXT and abs(r.duration - secs) < 0.05
    assert [w.text.lower() for w in r.result.words] == TEXT.lower().split()
    assert 0.0 <= r.result.prob <= 1.0
    assert r.result.words[-1].prob < 0.5 < r.result.words[0].prob  # "float" is the word the learner got wrong
    assert sum(isinstance(f, InputAudioRawFrame) for f in down) == sum(isinstance(f, InputAudioRawFrame) for f in frames)


async def test_no_reference_means_no_score():
    frames, _ = turn()
    down, _ = await run_test(PronunciadaProcessor(), frames_to_send=frames)
    assert not [f for f in down if isinstance(f, PronunciationResultFrame)]


async def test_reference_is_used_for_one_turn_unless_kept():
    one, _ = turn()
    two, _ = turn()
    down, _ = await run_test(PronunciadaProcessor(reference=TEXT), frames_to_send=one + two)
    assert len([f for f in down if isinstance(f, PronunciationResultFrame)]) == 1
    one, _ = turn()
    two, _ = turn()
    down, _ = await run_test(PronunciadaProcessor(reference=TEXT, keep_reference=True), frames_to_send=one + two)
    assert len([f for f in down if isinstance(f, PronunciationResultFrame)]) == 2


async def test_reference_frame_and_pre_roll():
    frames, secs = turn(silence_before=1.0)
    p = PronunciadaProcessor(pre_roll_secs=0.3)
    p.set_reference(TEXT)
    down, _ = await run_test(p, frames_to_send=frames)
    r = next(f for f in down if isinstance(f, PronunciationResultFrame))
    assert 0.25 <= r.duration - secs <= 0.35
    frames, _ = turn()
    down, _ = await run_test(PronunciadaProcessor(), frames_to_send=[PronunciadaReferenceFrame(text=TEXT, lang="en")] + frames)
    assert len([f for f in down if isinstance(f, PronunciationResultFrame)]) == 1


async def test_a_failed_score_does_not_stop_the_pipeline():
    frames, _ = turn()
    errors = []
    p = PronunciadaProcessor(reference=TEXT, lang="xx")

    @p.event_handler("on_pronunciation_error")
    async def on_error(processor, error):
        errors.append(error)

    down, _ = await run_test(p, frames_to_send=frames)
    assert errors and not [f for f in down if isinstance(f, PronunciationResultFrame)]
    assert any(isinstance(f, UserStoppedSpeakingFrame) for f in down)


def quiet(secs, rate=16000):
    step = 2 * rate // 50
    return [InputAudioRawFrame(audio=b"\0" * step, sample_rate=rate, num_channels=1) for _ in range(int(secs * 50))]


async def test_silence_after_the_speech_is_left_out():
    from pipecat.frames.frames import VADUserStoppedSpeakingFrame

    frames, secs = turn()
    frames = frames[:-1] + [VADUserStoppedSpeakingFrame()] + quiet(3.0) + [UserStoppedSpeakingFrame()]
    down, _ = await run_test(PronunciadaProcessor(reference=TEXT), frames_to_send=frames)
    r = next(f for f in down if isinstance(f, PronunciationResultFrame))
    assert abs(r.duration - secs) < 0.05


async def test_a_noise_before_the_turn_is_left_out():
    from pipecat.frames.frames import VADUserStartedSpeakingFrame, VADUserStoppedSpeakingFrame

    frames, secs = turn()
    noise = [VADUserStartedSpeakingFrame()] + quiet(0.5) + [VADUserStoppedSpeakingFrame()] + quiet(4.0)
    frames = noise + [VADUserStartedSpeakingFrame()] + frames
    down, _ = await run_test(PronunciadaProcessor(reference=TEXT, pre_roll_secs=0.4), frames_to_send=frames)
    r = next(f for f in down if isinstance(f, PronunciationResultFrame))
    assert abs(r.duration - secs - 0.4) < 0.05
