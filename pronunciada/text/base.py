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
# languages read by spelling rules (pronunciada/text/_rules.py), with no dictionary: the "extended" tier
RULES: dict[str, tuple[str, ...]] = {
    "nl": ("nl", "nl-nl", "nld", "dutch"),
    "ar": ("ar", "arb", "ar-001", "arabic"),
    "pl": ("pl", "pl-pl", "pol", "polish"),
    "cs": ("cs", "cs-cz", "ces", "czech"),
    "sk": ("sk", "sk-sk", "slk", "slovak"),
    "sv": ("sv", "sv-se", "swe", "swedish"),
    "da": ("da", "da-dk", "dan", "danish"),
    "nb": ("nb", "no", "nb-no", "nob", "nor", "norwegian"),
    "tr": ("tr", "tr-tr", "tur", "turkish"),
    "hu": ("hu", "hu-hu", "hun", "hungarian"),
    "fi": ("fi", "fi-fi", "fin", "finnish"),
    "uk": ("uk", "uk-ua", "ukr", "ukrainian"),
    "bg": ("bg", "bg-bg", "bul", "bulgarian"),
    "hr": ("hr", "hr-hr", "hrv", "croatian"),
    "ro": ("ro", "ro-ro", "ron", "romanian"),
    "ca": ("ca", "ca-es", "cat", "catalan"),
    "el": ("el", "el-gr", "ell", "greek"),
    "he": ("he", "iw", "he-il", "heb", "hebrew"),
    "hi": ("hi", "hi-in", "hin", "hindi"),
    "vi": ("vi", "vi-vn", "vie", "vietnamese"),
    "th": ("th", "th-th", "tha", "thai"),
    "id": ("id", "id-id", "ind", "indonesian"),
    "ms": ("ms", "ms-my", "zsm", "msa", "malay"),
    "sw": ("sw", "sw-ke", "swh", "swa", "swahili"),
    "fil": ("fil", "tl", "fil-ph", "tgl", "filipino", "tagalog"),
}
# of those, the ones that did not reach the pass mark on native recordings (results/extended_languages.md)
EXPERIMENTAL = frozenset({"ar", "da", "he", "ro", "vi"})
_ALIASES = {a: k for d in (LANGS, RULES) for k, v in d.items() for a in v}

# The IPA tier: the prompt is the pronunciation itself, in IPA. Any language, no data of its own
# (pronunciada/text/generic.py, docs/LANGUAGES.md).
IPA = "ipa"
_IPA_ALIASES = ("ipa", "und", "x-ipa", "und-fonipa")
# a region of a core language that is a different language to the ear
_NOT_CORE = {"zh-hk": "Cantonese", "zh-mo": "Cantonese", "zh-yue": "Cantonese", "yue": "Cantonese",
             "wuu": "Wu Chinese", "nan": "Min Nan"}


def tier(code: str) -> str:
    """"core", "extended", "experimental" or "ipa" for a language code (docs/LANGUAGES.md)."""
    code = normalize_lang(code)
    return ("ipa" if code == IPA else "core" if code in LANGS else "experimental" if code in EXPERIMENTAL
            else "extended")


# country codes and names people type instead of the language's code
_MEANT = {"jp": "ja", "cn": "zh", "ch": "zh", "tw": "zh", "kr": "ko", "gr": "el", "cz": "cs", "dk": "da", "se": "sv",
          "ua": "uk", "br": "pt", "us": "en", "gb": "en", "at": "de", "mx": "es", "in": "hi", "ph": "fil", "tl": "fil",
          "my": "ms", "il": "he", "no": "nb", "iw": "he", "vn": "vi"}


def _unsupported(code) -> ValueError:
    from ..languages import NAMES

    key = str(code).strip().lower()
    meant = _MEANT.get(key) or next((c for c, n in NAMES.items() if len(key) > 3 and n.lower().startswith(key)), None)
    hint = f" (did you mean {meant!r}?)" if meant else ""
    return ValueError(f"unsupported language {code!r}{hint}; supported: {', '.join(sorted([*LANGS, *RULES]))}; any other "
                      "language: lang='ipa' with the pronunciation written in IPA")


def normalize_lang(code: str) -> str:
    """The canonical code of a language, or "ipa". A region the table does not list falls back to
    its language ("es-ES" -> "es")."""
    if not isinstance(code, str):
        raise ValueError(f"lang must be a language code such as 'en', not {code!r}; supported: {sorted([*LANGS, *RULES])}")
    key = code.strip().lower().replace("_", "-")
    for k in (key, key.split("-")[0]):
        if k in _NOT_CORE:
            raise ValueError(f"unsupported language {code!r} ({_NOT_CORE[k]}): it is not Mandarin; "
                             "pass its pronunciation in IPA with lang='ipa'")
        if k in _ALIASES:
            return _ALIASES[k]
        if k in _IPA_ALIASES:
            return IPA
        if not k:
            break
    raise _unsupported(code)


MAX_TEXT_CHARS = 10000      # a prompt longer than this is refused (a page of text is about 3,000)
MAX_WORD_LETTERS = 100      # an unbroken run of letters longer than this is not a word
# languages that put spaces between words
_SPACED = frozenset(("en", "es", "fr", "de", "it", "pt", "ru", "ko", *RULES)) - {"th"}
# characters that are invisible in a text box but split or hide words: zero-width and direction
# marks, the soft hyphen, the byte-order mark
_INVISIBLE = dict.fromkeys([0x00AD, 0xFEFF, *range(0x200B, 0x2010), *range(0x202A, 0x202F),
                            *range(0x2060, 0x2065)])
# full-width letters and digits (typed with an East Asian keyboard) -> the plain ones
_FULLWIDTH = {c: c - 0xFEE0 for r in (range(0xFF10, 0xFF1A), range(0xFF21, 0xFF3B), range(0xFF41, 0xFF5B))
              for c in r}
_FULLWIDTH[0x3000] = 0x20
# joined letters (copied from PDFs) and the full-width apostrophe -> the letters they stand for
_JOINED = {0xFB00: "ff", 0xFB01: "fi", 0xFB02: "fl", 0xFB03: "ffi", 0xFB04: "ffl", 0xFB05: "st", 0xFB06: "st", 0xFF07: "'"}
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
        text = text.translate(_INVISIBLE).translate(_JOINED)
        text = "".join(" " if (c < " " or c == "\x7f" or "\x80" <= c <= "\x9f") else c for c in text)
        text = "".join(c for c in text if not "\ud800" <= c <= "\udfff")       # lone surrogates
        if lang in _SPACED:
            text = text.translate(_FULLWIDTH)
        if lang in ("ja", "ko"):
            # macOS and some editors store が as か + a mark and 한 as three letters; the dictionaries
            # hold the one-character forms (the other languages compose word by word)
            import unicodedata

            text = unicodedata.normalize("NFC", text)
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
    """A core language lives in pronunciada/text/<code>.py and exposes `build() -> G2P`; "ipa"
    is pronunciada/text/generic.py."""
    code = normalize_lang(lang)
    if code not in _CACHE:
        if code in LANGS or code in RULES:
            _CACHE[code] = importlib.import_module(f"pronunciada.text.{code}").build()
        else:
            from . import generic

            _CACHE[code] = generic.IpaG2P()
    return _CACHE[code]
