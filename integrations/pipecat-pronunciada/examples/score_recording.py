"""Score a recording in a Pipecat pipeline, with no account or key.

    uv run examples/score_recording.py clip.wav "It was a beautiful day for a float" --lang en

The file is sent through the pipeline the way a transport would send live audio: 20 ms
frames between a UserStartedSpeakingFrame and a UserStoppedSpeakingFrame. In a real bot
the transport and the VAD produce those frames (see the README).
"""

import argparse
import asyncio

import numpy as np
import soundfile as sf
from pipecat.frames.frames import (
    EndFrame,
    InputAudioRawFrame,
    UserStartedSpeakingFrame,
    UserStoppedSpeakingFrame,
)
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.worker import PipelineWorker
from pipecat.workers.runner import WorkerRunner

from pipecat_pronunciada import PronunciadaProcessor


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("text")
    ap.add_argument("--lang", default="en")
    args = ap.parse_args()

    wav, rate = sf.read(args.audio, dtype="int16", always_2d=True)
    pcm = wav.mean(axis=1).astype(np.int16).tobytes()
    step = 2 * rate // 50  # 20 ms of 16-bit mono

    scorer = PronunciadaProcessor(lang=args.lang, reference=args.text)

    @scorer.event_handler("on_pronunciation_result")
    async def on_result(processor, frame):
        r = frame.result
        print(f"sentence {r.prob:.2f}  ({frame.duration:.1f} s)")
        for w in r.words:
            print(f"  {w.text:12s} {w.prob:.2f}  " + "  ".join(f"{p.ipa} {p.prob:.2f}" for p in w.phones))

    worker = PipelineWorker(Pipeline([scorer]), cancel_on_idle_timeout=False)
    started = asyncio.Event()

    @worker.event_handler("on_pipeline_started")
    async def on_started(worker, frame):
        started.set()

    async def send():
        await started.wait()
        await worker.queue_frame(UserStartedSpeakingFrame())
        for i in range(0, len(pcm), step):
            await worker.queue_frame(InputAudioRawFrame(audio=pcm[i : i + step], sample_rate=rate, num_channels=1))
        await worker.queue_frame(UserStoppedSpeakingFrame())
        await worker.queue_frame(EndFrame())

    runner = WorkerRunner()
    await runner.add_workers(worker)
    await asyncio.gather(runner.run(), send())


if __name__ == "__main__":
    asyncio.run(main())
