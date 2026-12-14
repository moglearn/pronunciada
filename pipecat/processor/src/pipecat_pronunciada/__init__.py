"""Pronunciation scoring for Pipecat pipelines, with Pronunciada."""

from .frames import PronunciadaReferenceFrame, PronunciationResultFrame
from .processor import PronunciadaProcessor

__version__ = "0.1.0"
__all__ = ["PronunciadaProcessor", "PronunciadaReferenceFrame", "PronunciationResultFrame"]
