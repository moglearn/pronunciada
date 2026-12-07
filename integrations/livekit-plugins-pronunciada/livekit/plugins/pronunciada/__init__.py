"""Pronunciada plugin for LiveKit Agents

On-device pronunciation scoring of the user's turn, with Pronunciada
(https://github.com/moglearn/pronunciada).
"""

from livekit.agents import Plugin

from .log import logger
from .scorer import TurnScorer
from .version import __version__

__all__ = ["TurnScorer", "__version__"]


class PronunciadaPlugin(Plugin):
    def __init__(self) -> None:
        super().__init__(__name__, __version__, __package__, logger)


Plugin.register_plugin(PronunciadaPlugin())
