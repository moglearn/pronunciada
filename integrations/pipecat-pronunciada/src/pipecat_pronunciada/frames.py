"""Frames of the Pronunciada integration."""

from dataclasses import dataclass
from typing import Any

from pipecat.frames.frames import DataFrame, SystemFrame


@dataclass
class PronunciadaReferenceFrame(SystemFrame):
    """Sets the text the user is expected to say in the next turn.

    A system frame, like the audio and speaking frames, so it takes effect before the
    audio that follows it.

    Parameters:
        text: The sentence or word the user will read. None clears it, and turns are
            passed through unscored until a new text is set.
        lang: Language code of the text ("en", "zh", "ja", "es", "fr", "de", "it",
            "pt", "ru", "ko"). None keeps the processor's language.
    """

    text: str | None = None
    lang: str | None = None


@dataclass
class PronunciationResultFrame(DataFrame):
    """The pronunciation scores of one user turn.

    Parameters:
        result: A ``pronunciada.SentenceResult``. ``result.prob`` is the sentence,
            ``result.words[i].prob`` a word and ``result.words[i].phones[j].prob`` a
            sound, each the probability from 0 to 1 that a human rater would accept it.
        text: The reference text the turn was scored against.
        lang: Language code used.
        duration: Length of the scored audio in seconds.
    """

    result: Any = None
    text: str = ""
    lang: str = "en"
    duration: float = 0.0
