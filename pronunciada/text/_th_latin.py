"""Names and words in Latin letters inside a Thai text, said with the syllables of Thai.

A Thai syllable opens with one consonant (or one and r, l, w) and closes with one, so "Bright" loses its last
consonant after the diphthong, "Stark" gets a short a after its s, and v, z, sh are said w, s, tɕʰ. In names s and l
are kept at the end by most readers, where older loans have t and n.
"""
from __future__ import annotations

import functools

from ._hi_latin import phones
from .ipa import VOWELS

_VOWEL = {"æ": "ɛː", "ɛ": "e", "ɑ": "aː", "ɔ": "ɔː", "ʌ": "a", "ə": "a", "ɪ": "i", "i": "iː", "iː": "iː", "ʊ": "u", "u": "uː", "uː": "uː", "eɪ": "eː",
          "e": "eː", "oʊ": "oː", "aɪ": "aj", "aʊ": "aw", "ɔɪ": "ɔːj", "ɜ˞": "ɤː", "ə˞": "ɤː"}
_OPEN = {"p": "pʰ", "t": "tʰ", "k": "kʰ", "g": "k", "v": "w", "θ": "tʰ", "ð": "d", "z": "s", "ʃ": "t͡ɕʰ", "ʒ": "t͡ɕʰ", "tʃ": "t͡ɕʰ", "dʒ": "t͡ɕ", "ɹ": "r", "l̴": "l"}
_CLOSE = {"p": "p̚", "b": "p̚", "f": "p̚", "v": "p̚", "t": "t̚", "d": "t̚", "s": "s", "z": "s", "θ": "t̚", "ð": "t̚", "ʃ": "t̚", "ʒ": "t̚", "tʃ": "t̚", "dʒ": "t̚",
          "k": "k̚", "g": "k̚", "m": "m", "n": "n", "ŋ": "ŋ", "l": "l", "l̴": "l", "w": "w", "j": "j"}
_KNOWN = {"the": "dɤ", "new": "niw", "news": "niws"}
_LONG = {"ɛ": "ɛː", "ɪ": "iə̯", "i": "iə̯", "ʊ": "uə̯", "u": "uə̯"}      # before an r that is not said: Pierre, Tours


@functools.lru_cache(maxsize=4096)
def thai(word: str) -> str:
    """The name as a reader of Thai says it."""
    if word.lower() in _KNOWN:
        return _KNOWN[word.lower()]
    ps = phones(word)
    own = [c for c in word.lower() if c in "aeiou"]
    peaks = [i for i, p in enumerate(ps) if p[0] in VOWELS]
    same = len(own) == len(peaks)
    out, at = [], 0
    for k, v in enumerate(peaks):
        head, after_s = ps[at:v], False
        while len(head) > 1 and head[0] == "s" or len(head) > 1 and not (len(head) == 2 and head[1] in ("ɹ", "l", "w", "j")):
            if head[0] == "s" or not out:                       # a consonant before the syllable: Stark, Mbit
                out.append(_OPEN.get(head[0], head[0]).replace("ʰ", "" if head[0] in "ptk" else "ʰ") + "a")
            after_s, head = head[0] == "s", head[1:]
        on = [_OPEN.get(c, c) for c in head]
        if on and head[0] in ("p", "t", "k") and (out or after_s):        # -ter, -ton, -ca: no breath
            on[0] = on[0][0]
        end = peaks[k + 1] if k + 1 < len(peaks) else len(ps)
        rest = list(ps[v + 1:end])
        if k + 1 < len(peaks) and rest:                         # what opens the next syllable stays with it
            keep = 2 if len(rest) > 1 and rest[-1] in ("ɹ", "l", "w", "j") and rest[-2] in ("p", "b", "t", "d", "k", "g", "f") else 1
            if len(rest) > keep and rest[-keep - 1] == "s" and len(rest) > keep + 1:
                keep += 1
            at = end - keep
            rest = rest[:-keep]
        else:
            at = end
        p, letter = ps[v], own[k] if same else ""
        x = _VOWEL.get(p, p)
        if p == "ɑ" and (letter == "o" or not letter and "o" in word.lower() and "a" not in word.lower()):
            x = "ɔ" if rest else "ɔː"
        elif p == "ə":
            x = {"e": "e", "i": "i"}.get(letter, "a")
            if rest and rest[0] in ("l", "l̴"):
                x = "ɤ"                                         # Google, Apple
            elif not rest:
                x = {"a": "aː", "e": "eː"}.get(letter, x) if k + 1 == len(peaks) else x
        if rest and rest[0] == "ɹ":
            x = _LONG.get(p, x)
            rest = rest[1:]
        elif x == "ɔː" and rest and rest[0] in ("k", "t", "p", "s", "tʃ") and p == "ɑ":
            x = "ɔ"
        if x == "e" and not rest:
            x = "ɛː" if ps[v + 1:v + 2] == ("ɹ",) else "eː"      # Harry, Ferry
        tail = "" if x[-1] in "jw" else next((_CLOSE[c] for c in rest if c in _CLOSE), "")
        if x == "ɤ" and tail == "l":                            # Google, Apple: as in old loans
            tail = "n"
        out.append("".join(on) + x + tail)
    if not peaks:
        return ""
    return "|".join(out)
