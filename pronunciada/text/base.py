"""Text front-end registry: prompt text -> Reference (words, syllables, target sounds, tones, stress)."""
from __future__ import annotations

import importlib
from abc import ABC, abstractmethod

from ..types import Reference

# canonical code -> accepted aliases (lower-case, '-' or '_' both fine)
LANGS: dict[str, tuple[str, ...]] = {
    "en": ("en", "en-us", "en-gb", "eng", "english"),
    "zh": ("zh", "zh-cn", "zh-tw", "zh-hans", "zh-hant", "cmn", "cmn-hans-cn", "cmn-hant-tw", "mandarin"),
    "ja": ("ja", "ja-jp", "jpn", "japanese"),
    "es": ("es", "es-419", "es-mx", "es-us", "es-co", "es-ar", "spa", "spanish"),
    "fr": ("fr", "fr-fr", "fra", "french"),
    "de": ("de", "de-de", "deu", "german"),
    "it": ("it", "it-it", "ita", "italian"),
    "pt": ("pt", "pt-br", "por", "portuguese"),
    "ru": ("ru", "ru-ru", "rus", "russian"),
    "ko": ("ko", "ko-kr", "kor", "korean"),
}
_ALIASES = {a: k for k, v in LANGS.items() for a in v}


def normalize_lang(code: str) -> str:
    if not isinstance(code, str):
        raise ValueError(f"lang must be a language code such as 'en', not {code!r}; supported: {sorted(LANGS)}")
    key = code.strip().lower().replace("_", "-")
    if key not in _ALIASES:
        raise ValueError(f"unsupported language {code!r}; supported: {sorted(LANGS)}")
    return _ALIASES[key]


MAX_TEXT_CHARS = 10000      # a prompt longer than this is refused (a page of text is about 3,000)
MAX_WORD_LETTERS = 100      # an unbroken run of letters longer than this is not a word
_SPACED = ("en", "es", "fr", "de", "it", "pt", "ru", "ko")   # languages that put spaces between words
# characters that are invisible in a text box but split or hide words: zero-width and direction
# marks, the soft hyphen, the byte-order mark
_INVISIBLE = dict.fromkeys([0x00AD, 0xFEFF, *range(0x200B, 0x2010), *range(0x202A, 0x202F),
                            *range(0x2060, 0x2065)])
# full-width letters and digits (typed with an East Asian keyboard) -> the plain ones
_FULLWIDTH = {c: c - 0xFEE0 for r in (range(0xFF10, 0xFF1A), range(0xFF21, 0xFF3B), range(0xFF41, 0xFF5B))
              for c in r}
_FULLWIDTH[0x3000] = 0x20
_LONG_RUN = None


def prepare_text(text, lang: str) -> str:
    """The prompt as a clean str, or a clear error. Bytes are read as UTF-8 and numbers are written
    out; control characters become spaces and invisible characters are dropped; in languages written
    with spaces, full-width letters and digits become plain ones. Raises TypeError for something
    that is not text, ValueError for an empty prompt, one longer than MAX_TEXT_CHARS, or one with
    a run of more than MAX_WORD_LETTERS letters."""
    global _LONG_RUN
    if text is None:
        raise ValueError("text is empty")
    if isinstance(text, (bytes, bytearray, memoryview)):
        try:
            text = bytes(text).decode("utf-8")
        except UnicodeDecodeError:
            raise ValueError("text is bytes that are not valid UTF-8") from None
    elif isinstance(text, bool) or not isinstance(text, (str, int, float)):
        raise TypeError(f"text must be a str, got {type(text).__name__}")
    text = str(text)
    if len(text) > MAX_TEXT_CHARS:
        raise ValueError(f"text is {len(text)} characters long; the limit is {MAX_TEXT_CHARS}")
    if not text.isascii() or not text.isprintable():
        text = text.translate(_INVISIBLE)
        text = "".join(" " if (c < " " or c == "\x7f" or "\x80" <= c <= "\x9f") else c for c in text)
        text = "".join(c for c in text if not "\ud800" <= c <= "\udfff")       # lone surrogates
        if lang in _SPACED:
            text = text.translate(_FULLWIDTH)
    if not text.strip():
        raise ValueError("text is empty")
    if lang in _SPACED:
        if _LONG_RUN is None:
            import re

            _LONG_RUN = re.compile(r"[^\W\d_]{%d,}" % (MAX_WORD_LETTERS + 1))
        m = _LONG_RUN.search(text)
        if m:
            raise ValueError(f"text has a run of {len(m.group())} letters with no space, "
                             f"too long to be a word (limit {MAX_WORD_LETTERS})")
    return text


class G2P(ABC):
    """One instance per language. Must be cheap to call (<5 ms per sentence after warm-up),
    thread-safe after construction, and must return a Reference that passes .validate()."""

    lang: str

    @abstractmethod
    def __call__(self, text: str) -> Reference: ...


_CACHE: dict[str, G2P] = {}


def get_g2p(lang: str) -> G2P:
    """Each language lives in pronunciada/text/<code>.py and exposes `build() -> G2P`."""
    code = normalize_lang(lang)
    if code not in _CACHE:
        mod = importlib.import_module(f"pronunciada.text.{code}")
        _CACHE[code] = mod.build()
    return _CACHE[code]
