"""Score a recording inside a real AgentSession, with no server, account or key.

    python examples/score_recording.py clip.wav "It was a beautiful day for a float"

The file is played into the session at real-time pace. Silero VAD finds the turn, a
stand-in STT returns the text, and the agent scores the turn in on_user_turn_completed.
In a real agent only the stand-in STT and the file input change (see the README).
Needs: pip install livekit-plugins-silero soundfile
"""

import asyncio
import sys
import time

import numpy as np
import soundfile as sf
from livekit.agents import Agent, AgentSession, stt
from livekit.agents.voice import io

from livekit import rtc
from livekit.plugins import pronunciada, silero


class FileInput(io.AudioInput):
    def __init__(self, pcm: np.ndarray, rate: int) -> None:
        super().__init__(label="file")
        self.pcm, self.rate, self.i, self.t0 = pcm, rate, 0, 0.0

    async def __anext__(self) -> rtc.AudioFrame:
        n = self.rate // 50
        self.t0 = self.t0 or time.time()
        await asyncio.sleep(max(0.0, self.t0 + (self.i + 1) * 0.02 - time.time()))
        x = self.pcm[self.i * n : (self.i + 1) * n]
        self.i += 1
        if len(x) < n:
            x = np.zeros(n, dtype=np.int16)  # silence after the recording, so the turn can end
        return rtc.AudioFrame(x.tobytes(), self.rate, 1, n)


class StandInSTT(stt.STT):
    def __init__(self, text: str) -> None:
        super().__init__(capabilities=stt.STTCapabilities(streaming=False, interim_results=False))
        self.text = text

    async def _recognize_impl(self, buffer, *, language=None, conn_options=None):
        data = stt.SpeechData(language="en", text=self.text, confidence=1.0)
        return stt.SpeechEvent(type=stt.SpeechEventType.FINAL_TRANSCRIPT, alternatives=[data])


class Tutor(Agent):
    def __init__(self, text: str, lang: str, done: asyncio.Event) -> None:
        super().__init__(instructions="You are a pronunciation tutor.")
        self.text, self.done = text, done
        self.scorer = pronunciada.TurnScorer(lang=lang)

    async def on_enter(self) -> None:
        self.scorer.attach(self.session)

    async def stt_node(self, audio, model_settings):
        return Agent.default.stt_node(self, self.scorer.listen(audio), model_settings)

    async def on_user_turn_completed(self, turn_ctx, new_message) -> None:
        result = await self.scorer.score(self.text)
        if result is not None:
            print(f"sentence {result.prob:.2f}")
            for w in result.words:
                print(f"  {w.text:12s} {w.prob:.2f}  " + "  ".join(f"{p.ipa} {p.prob:.2f}" for p in w.phones))
        self.done.set()


async def main() -> None:
    path, text = sys.argv[1], sys.argv[2]
    lang = sys.argv[3] if len(sys.argv) > 3 else "en"
    wav, rate = sf.read(path, dtype="int16", always_2d=True)
    pcm = np.concatenate([np.zeros(rate, dtype=np.int16), wav.mean(axis=1).astype(np.int16)])
    done = asyncio.Event()
    session = AgentSession(stt=StandInSTT(text), vad=silero.VAD.load())
    session.input.audio = FileInput(pcm, rate)
    await session.start(Tutor(text, lang, done))
    await asyncio.wait_for(done.wait(), 60)
    await session.aclose()


if __name__ == "__main__":
    asyncio.run(main())
