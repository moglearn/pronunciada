"""A Pipecat processor that scores the user's pronunciation with Pronunciada."""

import asyncio
from collections import deque

import numpy as np
from loguru import logger
from pipecat.frames.frames import (
    EndFrame,
    Frame,
    InputAudioRawFrame,
    UserStartedSpeakingFrame,
    UserStoppedSpeakingFrame,
    VADUserStartedSpeakingFrame,
    VADUserStoppedSpeakingFrame,
)
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

from .frames import PronunciadaReferenceFrame, PronunciationResultFrame


class PronunciadaProcessor(FrameProcessor):
    """Scores each user turn against a reference text, on the machine the bot runs on.

    Put it after the transport input (and after the VAD or turn processor, so the
    speaking frames reach it). It keeps the audio of the user's turn, and when the turn
    ends it scores that audio against the current reference text with Pronunciada and
    pushes a ``PronunciationResultFrame`` downstream. Every frame it receives is passed
    on unchanged, so speech recognition and the rest of the pipeline work as before.

    The reference text is set with ``set_reference()`` or by pushing a
    ``PronunciadaReferenceFrame``. With no reference text, turns are not scored.

    Event handlers:
        on_pronunciation_result(processor, frame): a turn was scored.
        on_pronunciation_error(processor, error): scoring a turn failed.
    """

    def __init__(
        self,
        *,
        lang: str = "en",
        reference: str | None = None,
        keep_reference: bool = False,
        end_on_vad: bool = False,
        pre_roll_secs: float = 0.5,
        min_secs: float = 0.2,
        max_secs: float = 30.0,
        strictness: float = 0.5,
        scorer_options: dict | None = None,
        **kwargs,
    ):
        """Initialize the processor.

        Args:
            lang: Language code of the reference text.
            reference: Text the user is expected to say in the next turn.
            keep_reference: Keep the reference text after a turn was scored. By default
                it is used for one turn and then cleared.
            end_on_vad: End the turn at the first pause the VAD reports. By default the
                turn ends with ``UserStoppedSpeakingFrame``.
            pre_roll_secs: Audio kept from before the speech began (the VAD's own start
                delay is added to it).
            min_secs: Turns shorter than this are not scored.
            max_secs: Longest turn kept. Audio past it is dropped.
            strictness: Pronunciada's strictness, 0 (lenient) to 1 (strict).
            scorer_options: Further keyword arguments for ``pronunciada.score``.
            **kwargs: Arguments of ``FrameProcessor``.
        """
        super().__init__(**kwargs)
        self._lang = lang
        self._reference = reference
        self._keep_reference = keep_reference
        self._end_on_vad = end_on_vad
        self._pre_roll_secs = pre_roll_secs
        self._min_secs = min_secs
        self._max_secs = max_secs
        self._strictness = strictness
        self._scorer_options = dict(scorer_options or {})
        self._pre_roll: deque[InputAudioRawFrame] = deque()
        self._pre_roll_len = 0.0
        self._turn: list[bytes] = []
        self._turn_len = 0.0
        self._speaking = False
        self._confirmed = False
        self._vad_stop_len = 0.0
        self._stale_secs = 2.0
        self._sample_rate = 0
        self._num_channels = 1
        self._pending: set[asyncio.Task] = set()
        self._register_event_handler("on_pronunciation_result")
        self._register_event_handler("on_pronunciation_error")

    @property
    def reference(self) -> str | None:
        """The text the next turn will be scored against."""
        return self._reference

    def set_reference(self, text: str | None, lang: str | None = None):
        """Set the text the user is expected to say next. None clears it."""
        self._reference = text.strip() if text and text.strip() else None
        if lang:
            self._lang = lang

    async def process_frame(self, frame: Frame, direction: FrameDirection):
        """Keep the audio of the user's turn and score it when the turn ends."""
        await super().process_frame(frame, direction)

        if isinstance(frame, PronunciadaReferenceFrame):
            self.set_reference(frame.text, frame.lang)
        elif isinstance(frame, InputAudioRawFrame):
            self._on_audio(frame)
        elif isinstance(frame, UserStartedSpeakingFrame):
            self._confirmed = True
            self._on_started()
        elif isinstance(frame, VADUserStartedSpeakingFrame):
            # The VAD reports the start start_secs after the speech began.
            self._on_started(extra=frame.start_secs)
        elif isinstance(frame, VADUserStoppedSpeakingFrame) and not self._end_on_vad:
            self._vad_stop_len = self._turn_len
        elif isinstance(frame, UserStoppedSpeakingFrame) or (
            self._end_on_vad and isinstance(frame, VADUserStoppedSpeakingFrame)
        ):
            await self._on_stopped()
        elif isinstance(frame, EndFrame) and self._pending:
            # A turn that is still being scored gets its result out before the pipeline ends.
            await asyncio.gather(*self._pending, return_exceptions=True)

        await self.push_frame(frame, direction)

    def _on_audio(self, frame: InputAudioRawFrame):
        secs = len(frame.audio) / (2 * frame.num_channels * frame.sample_rate)
        self._sample_rate, self._num_channels = frame.sample_rate, frame.num_channels
        if self._speaking:
            if self._turn_len < self._max_secs:
                self._turn.append(frame.audio)
                self._turn_len += secs
            return
        self._pre_roll.append(frame)
        self._pre_roll_len += secs
        while self._pre_roll and self._pre_roll_len - secs_of(self._pre_roll[0]) >= self._pre_roll_secs + 1.0:
            self._pre_roll_len -= secs_of(self._pre_roll.popleft())

    def _on_started(self, extra: float = 0.0):
        if self._speaking:
            # Speech the VAD heard earlier that never became a user turn (a cough, a noise)
            # is not part of this turn: keep only the pre-roll before the new start.
            if not self._confirmed and self._vad_stop_len and self._turn_len - self._vad_stop_len > self._stale_secs:
                keep = int(self._pre_roll_secs * self._sample_rate) * 2 * self._num_channels
                audio = b"".join(self._turn)[-keep:] if keep else b""
                self._turn, self._turn_len = [audio], len(audio) / (2 * self._num_channels * self._sample_rate)
            self._vad_stop_len = 0.0  # the user is speaking again, so the turn has not ended there
            return
        self._speaking = True
        while self._pre_roll and self._pre_roll_len - secs_of(self._pre_roll[0]) >= self._pre_roll_secs + extra:
            self._pre_roll_len -= secs_of(self._pre_roll.popleft())
        self._turn = [f.audio for f in self._pre_roll]
        self._turn_len = self._pre_roll_len
        self._pre_roll.clear()
        self._pre_roll_len = 0.0

    async def _on_stopped(self):
        if not self._speaking:
            return
        self._speaking = self._confirmed = False
        cut, self._vad_stop_len = self._vad_stop_len, 0.0
        audio, secs, text, lang = b"".join(self._turn), self._turn_len, self._reference, self._lang
        if cut and cut < secs:
            # The VAD heard the speech end before the turn was closed: leave the silence after it out.
            audio = audio[: int(cut * self._sample_rate) * 2 * self._num_channels]
            secs = cut
        self._turn, self._turn_len = [], 0.0
        if not text or secs < self._min_secs:
            return
        if not self._keep_reference:
            self._reference = None
        task = self.create_task(self._score(audio, self._sample_rate, self._num_channels, secs, text, lang))
        self._pending.add(task)
        task.add_done_callback(self._pending.discard)

    async def _score(self, audio: bytes, rate: int, channels: int, secs: float, text: str, lang: str):
        try:
            result = await asyncio.to_thread(self._run, audio, rate, channels, text, lang)
        except Exception as e:  # noqa: BLE001  (a failed score must not stop the pipeline)
            logger.warning(f"{self}: pronunciation scoring failed: {e}")
            await self._call_event_handler("on_pronunciation_error", e)
            return
        frame = PronunciationResultFrame(result=result, text=text, lang=lang, duration=secs)
        await self._call_event_handler("on_pronunciation_result", frame)
        await self.push_frame(frame)

    def _run(self, audio: bytes, rate: int, channels: int, text: str, lang: str):
        import pronunciada

        x = np.frombuffer(audio, dtype=np.int16).astype(np.float32) / 32768.0
        if channels > 1:
            x = x[: len(x) - len(x) % channels].reshape(-1, channels).mean(axis=1)
        return pronunciada.score((x, rate), text, lang=lang, strictness=self._strictness, **self._scorer_options)


def secs_of(frame: InputAudioRawFrame) -> float:
    """Length of an audio frame in seconds (16-bit samples)."""
    return len(frame.audio) / (2 * frame.num_channels * frame.sample_rate)
