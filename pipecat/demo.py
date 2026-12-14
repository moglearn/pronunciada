"""Run a local repeat-after-me turn through a real Pipecat pipeline.

No microphone, server or credentials. The input is a licensed learner recording.
The two tutor lines are prerecorded. Silero detects speech, the example bot
requests interruption, and Pipecat's output transport cancels queued speech.
"""
import asyncio
import hashlib
import json
import time
from importlib.metadata import version
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from loguru import logger

from pipecat.audio.vad.silero import SileroVADAnalyzer
from pipecat.audio.vad.vad_analyzer import VADParams
from pipecat.frames.frames import (
    BotStartedSpeakingFrame, BotStoppedSpeakingFrame, EndFrame,
    InputAudioRawFrame, InterruptionFrame, TTSAudioRawFrame,
    TTSStoppedFrame, VADUserStartedSpeakingFrame, VADUserStoppedSpeakingFrame,
)
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.worker import PipelineWorker
from pipecat.processors.audio.vad_processor import VADProcessor
from pipecat.processors.frame_processor import FrameProcessor
from pipecat.transports.base_output import BaseOutputTransport
from pipecat.transports.base_transport import TransportParams
from pipecat.workers.runner import WorkerRunner
from pipecat_pronunciada import PronunciadaProcessor, PronunciationResultFrame

HERE = Path(__file__).resolve().parent
BUILD = HERE / 'build'
TARGET = "It was a beautiful day for a float"
IN_RATE, OUT_RATE = 16000, 24000


def load(name, rate):
    y, sr = sf.read(HERE / 'assets' / (name + '.wav'), dtype='float64')
    if sr != rate:
        y = resample_poly(y, rate, sr)
    return np.int16(np.clip(np.rint(y * 32768), -32768, 32767)).tobytes()


def tts(blob):
    return TTSAudioRawFrame(audio=blob, sample_rate=OUT_RATE, num_channels=1)


class Speaker(BaseOutputTransport):
    """Capture only the audio the Pipecat output transport actually plays."""
    def __init__(self, monitor=None):
        self.monitor = monitor
        super().__init__(TransportParams(audio_out_enabled=True,
                         audio_out_sample_rate=OUT_RATE,
                         audio_out_10ms_chunks=2, audio_out_end_silence_secs=0))
        self.audio = [bytearray(), bytearray()]
        self.index = 0
        self.clock = None
        self.first = asyncio.Event()
        self.time_origin = None
        self.ready = asyncio.Event()

    async def start(self, frame):
        await super().start(frame)
        await self.set_transport_ready(frame)
        self.ready.set()

    async def write_audio_frame(self, frame):
        if not isinstance(frame, TTSAudioRawFrame):
            return True
        if not self.audio[self.index]:
            self.clock = time.perf_counter()
            if not self.index:
                self.time_origin = self.clock
                self.first.set()
            log('prompt' if not self.index else 'reply')
        if self.monitor is not None:
            self.monitor.play(frame.audio)
        self.audio[self.index].extend(frame.audio)
        target_time = self.clock + len(self.audio[self.index]) / (2 * OUT_RATE)
        await asyncio.sleep(max(0, target_time - time.perf_counter()))
        return True


events = []
listener = None

def log(name, **kw):
    t = time.perf_counter()
    events.append(dict(event=name, clock=t, **kw))
    if listener is not None:
        listener.signal(name, t)



async def main(reference=TARGET, monitor=None):
    global listener
    events.clear()
    listener = monitor
    logger.remove()
    import sys
    logger.add(sys.stderr, level='WARNING')
    BUILD.mkdir(exist_ok=True)
    prompt, reply = load('tutor', OUT_RATE), load('tip', OUT_RATE)
    learner = load('learner', IN_RATE)
    learner = learner + b'\0' * (int(.36 * IN_RATE) * 2)
    speaker = Speaker(monitor)
    ready, got_reply = asyncio.Event(), asyncio.Event()
    arrivals, scores, fired = [], [], []
    vad = VADProcessor(vad_analyzer=SileroVADAnalyzer(
        params=VADParams(start_secs=.096, stop_secs=.35, min_volume=.43)))
    scorer = PronunciadaProcessor(lang="en", end_on_vad=True, pre_roll_secs=1.0)
    scorer.set_reference(reference)

    @scorer.event_handler("on_pronunciation_result")
    async def scored(processor, frame):
        fired.append(frame)
        log('on_pronunciation_result', sentence=round(float(frame.result.prob), 3))

    class Tutor(FrameProcessor):
        """App-specific policy. Cut off the tutor and choose a reply from the result."""
        async def process_frame(self, frame, direction):
            await super().process_frame(frame, direction)
            if isinstance(frame, InputAudioRawFrame):
                arrivals.append(frame.audio)
            if isinstance(frame, (VADUserStartedSpeakingFrame, VADUserStoppedSpeakingFrame,
                                  BotStartedSpeakingFrame, BotStoppedSpeakingFrame)):
                log(type(frame).__name__, inputs=len(arrivals))
            if isinstance(frame, VADUserStartedSpeakingFrame):
                await self.broadcast_interruption()
            if isinstance(frame, PronunciationResultFrame):
                scores.append(frame)
                word = min(frame.result.words, key=lambda w: w.prob)
                phone = min(word.phones, key=lambda p: p.prob)
                log(type(frame).__name__, word=word.text, word_score=round(float(word.prob), 3),
                    phone=phone.ipa, phone_score=round(float(phone.prob), 3))
                await self.push_frame(frame, direction)
                if word.text.lower() == 'float' and phone.ipa == 'l':
                    speaker.index = 1
                    await self.push_frame(tts(reply))
                    await self.push_frame(TTSStoppedFrame())
                    got_reply.set()
                return
            await self.push_frame(frame, direction)

    tutor = Tutor()

    @scorer.event_handler('on_before_push_frame')
    async def audit(processor, frame):
        if isinstance(frame, InterruptionFrame):
            log('InterruptionFrame')

    pipeline = Pipeline([vad, scorer, tutor, speaker])
    worker = PipelineWorker(pipeline, cancel_on_idle_timeout=False, enable_rtvi=False)
    runner = WorkerRunner()
    await runner.add_workers(worker)

    @worker.event_handler("on_pipeline_started")
    async def started(worker, frame):
        ready.set()

    async def stream():
        await ready.wait()
        await speaker.ready.wait()
        await worker.queue_frame(tts(prompt))
        await worker.queue_frame(TTSStoppedFrame())
        await speaker.first.wait()
        start = speaker.time_origin + 2.74
        step = 2 * IN_RATE // 50
        for i in range(0, len(learner), step):
            await asyncio.sleep(max(0, start + i / (2 * IN_RATE) - time.perf_counter()))
            if i == 0:
                log('input')
            await worker.queue_frame(InputAudioRawFrame(
                audio=learner[i:i+step], sample_rate=IN_RATE, num_channels=1))
        try:
            await asyncio.wait_for(got_reply.wait(), 15)
        except TimeoutError:
            log('no response')
        await worker.queue_frame(EndFrame())

    await asyncio.gather(runner.run(), stream())
    played, answer = map(bytes, speaker.audio)
    assert b''.join(arrivals) == learner
    assert prompt.startswith(played) and 0 < len(played) < len(prompt)
    assert answer.startswith(reply) and not any(answer[len(reply):])
    assert len(fired) == len(scores) == 1 and fired[0] is scores[0]
    assert scorer.reference is None
    assert any(e['event']=='InterruptionFrame' for e in events)
    assert scores[0].text == reference
    assert len(scores[0].result.words) == len(TARGET.split())
    for e in events:
        e['t'] = round(e.pop('clock') - speaker.time_origin, 6)
    details = dict(events=events, reference=TARGET, result=scores[0].result.to_dict(),
                   input_frames=len(arrivals), input_sha256=hashlib.sha256(learner).hexdigest(),
                   forwarded_sha256=hashlib.sha256(b''.join(arrivals)).hexdigest(),
                   prompt_seconds=len(prompt)/(2*OUT_RATE), played_seconds=len(played)/(2*OUT_RATE),
                   scored_seconds=scores[0].duration, results=len(scores),
                   versions={x:version(x) for x in ['pronunciada','pipecat-ai']})
    (BUILD / 'run.json').write_text(json.dumps(details, indent=2, ensure_ascii=False)+'\n')
    for name, pcm, rate in [('prompt-out', played, OUT_RATE), ('reply-out', answer, OUT_RATE),
                            ('learner-in', learner, IN_RATE)]:
        sf.write(BUILD/(name+'.wav'), np.frombuffer(pcm, np.int16), rate)
    if monitor is not None:
        return details
    for marker in ['InterruptionFrame', 'BotStoppedSpeakingFrame',
                   'VADUserStoppedSpeakingFrame', 'PronunciationResultFrame']:
        t = next(e['t'] for e in events if e['event'] == marker)
        print(f"{t:05.2f} s    {marker}")
    print(f"{len(arrivals)} input frames passed through unchanged. {len(scores)} result.")
    print(f'Tutor played {details["played_seconds"]:.2f} s of {details["prompt_seconds"]:.2f} s.')
    for word in scores[0].result.words:
        print(f"{word.text:10s} {word.prob:.2f}   " + "   ".join(f"{p.ipa} {p.prob:.2f}" for p in word.phones))

if __name__ == '__main__':
    asyncio.run(asyncio.wait_for(main(), timeout=45))
