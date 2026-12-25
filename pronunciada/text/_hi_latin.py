"""Names and words in Latin letters inside a Hindi or Thai text.

phones() gives the sounds of the name: from the English word list where it is there (also part by part: "SkyTeam",
"Oneworld"), else from the letters, read as in most languages of Europe. hindi() says them with the sounds of Hindi;
_th_latin.py does the same for Thai.
"""
from __future__ import annotations

import functools
import re
import unicodedata

from ._loan import english
from .ipa import VOWELS

# written in capitals and read as a word, not letter by letter
AS_WORD = frozenset(("nato nasa unesco unicef fifa uefa asean opec covid sars aids basic laser radar bafta fema saarc brics "
                     "latam acta meti palm rem isis minae acma fata").split())
# names that the English word list has as another word, or says as nobody outside America does; and small foreign words
OWN = {k: tuple(v.split()) for k, v in (x.split(":") for x in (
    "st:s eɪ n t;de:d eɪ;la:l ɑ;sul:s u l;el:ɛ l;il:i l;taj:t ɑ dʒ;iran:i ɹ ɑ n;iraq:i ɹ ɑ k;cirque:s ɪ ɹ k;du:d u;los:l ɔ s;"
    "república:ɹ ɛ p u b l i k ɑ;louis:l u i s;le:l ə;les:l e;von:f ɔ n;van:v æ n;hu:h u;jr:dʒ u n i ə ɹ;mr:m ɪ s t ə ɹ;"
    "dr:d ɔ k t ə ɹ;nato:n ɑ t oʊ;asean:ɑ s i ɑ n;fifa:f i f ɑ;uefa:u eɪ f ɑ;unicef:j u n i s ɛ f;adam:ə d ʌ m;natal:n ə t ɑ l;edinburgh:ɛ d ɪ n b ə ɹ ə;"
    "the:ð ə;new:n j u;news:n j u z").split(";"))}
_PAIRS = (("dz", "z"), ("tz", "t s"), ("sch", "ʃ"), ("tch", "tʃ"), ("sh", "ʃ"), ("ch", "tʃ"), ("th", "θ"), ("ph", "f"), ("ck", "k"), ("gh", "g"), ("kh", "k"), ("dh", "d"),
          ("zh", "ʒ"), ("ng", "ŋ"), ("nk", "ŋ k"), ("qu", "k w"), ("ee", "iː"), ("oo", "uː"), ("ou", "uː"), ("ei", "eɪ"), ("ai", "aɪ"),
          ("ay", "eɪ"), ("ey", "eɪ"), ("au", "aʊ"), ("aw", "ɔ"), ("ow", "oʊ"), ("ie", "iː"), ("oe", "oʊ"), ("aa", "ɑ"))
_ONE = dict(zip("abcdefghijklmnopqrstuvwxyz",
                "ɑ b k d ɛ f g h ɪ dʒ k l m n oʊ p k ɹ s t uː v w ks ɪ z".split()))


def _letters(word: str) -> tuple[str, ...]:
    """The sounds of a name that no list has."""
    s = "".join(c for c in unicodedata.normalize("NFD", word) if not unicodedata.combining(c)).translate(str.maketrans({"ł": "l", "ø": "o", "ß": "s", "ı": "i", "đ": "d"}))
    s = re.sub("^pf", "f", s)
    s = re.sub(r"([b-df-hj-np-tv-z])\1", r"\1", s)
    out: list[str] = []
    i = 0
    while i < len(s):
        pair = next(((a, b) for a, b in _PAIRS if s.startswith(a, i)), None)
        if pair and not (pair[0] == "ng" and s[i + 2:i + 3] and s[i + 2] in "aeiourlw"):
            out += pair[1].split()
            i += len(pair[0])
            continue
        c, nxt = s[i], s[i + 1:i + 2]
        if c == "c" and nxt and nxt in "eiy":
            out.append("s")
        elif c == "y" and nxt and nxt in "aeiou":
            out.append("j")
        elif c == "x":
            out += ["k", "s"]
        elif c == "n" and nxt == "g":
            out.append("ŋ")
        elif c == "h" and out and out[-1][0] in VOWELS and nxt not in tuple("aeiou"):       # Huhne: only lengthens
            pass
        elif c in _ONE:
            out.append(_ONE[c])
        i += 1
    if out and out[-1] == "ɪ":
        out[-1] = "iː"                                          # Sápmi, Shivaji
    return tuple(out)


@functools.lru_cache(maxsize=4096)
def phones(word: str) -> tuple[str, ...]:
    """The sounds of a word in Latin letters, in the notation of the English module."""
    low = word.lower()
    if low[-2:] in ("'s", "’s"):
        return phones(word[:-2]) + ("s",)
    if low in OWN:
        return OWN[low]
    if re.fullmatch(r"[A-Z]?[a-z]+(?:[A-Z][a-z]+)+", word) and not word.startswith(("Mc", "Mac")):      # SkyTeam
        return tuple(p for w in re.findall("[A-Z]?[a-z]+", word) for p in phones(w))
    known = english(low)
    if known:                                                   # an r before a vowel opens the next syllable: Parade
        return tuple(x for i, p in enumerate(known) for x in (("ə", "ɹ") if p == "ɜ˞" and known[i + 1:i + 2] and known[i + 1][0] in VOWELS else (p,)))
    for k in range(len(low) - 4, 2, -1):                        # Oneworld
        a, b = english(low[:k]), english(low[k:])
        if a and b and min(k, len(low) - k) > 2 and len(low) > 7:
            return a + b
    return _letters(low)


def spelled(word: str) -> bool:
    """A short form said letter by letter: GPS, USGS, and what has no vowel at all (plc)."""
    low = re.sub("['’]s$", "", word.lower())
    if low in AS_WORD or low in OWN:
        return False
    return word.isupper() and len(word) < 7 or len(word) > 1 and not re.search("[aeiouyà-ɏ]", low) or low in ("http", "mph")


_HI = {"æ": "ɛː", "ɛ": "ɛ", "ɑ": "aː", "ɔ": "ɔː", "ʌ": "ə", "ə": "ə", "ɪ": "ɪ", "i": "iː", "iː": "iː", "ʊ": "ʊ", "u": "uː", "uː": "uː", "eɪ": "eː",
       "oʊ": "oː", "aɪ": "aːɪ", "aʊ": "aːʊ", "ɔɪ": "ɔːɪ", "ɜ˞": "ər", "ə˞": "ər", "ɹ": "r", "l̴": "l", "t": "ʈ", "d": "ɖ", "θ": "t̪ʰ", "ð": "d̪",
       "v": "ʋ", "w": "ʋ", "h": "ɦ", "ʒ": "dʒ", "e": "eː"}


def hindi(word: str) -> str:
    """The name as a reader of Hindi says it."""
    ps = phones(word)
    own = [c for c in word.lower() if c in "aeiou"]
    same = len(own) == sum(p[0] in VOWELS for p in ps)
    out, k = [], 0
    for i, p in enumerate(ps):
        x = _HI.get(p, p)
        if p[0] in VOWELS:
            letter = own[k] if same else ""
            k += 1
            if p == "ɑ" and (letter == "o" or not letter and "o" in word.lower() and "a" not in word.lower()):
                x = "ɔː"                                        # Scott, Rock
            elif p == "ə" and i == len(ps) - 1 and k > 1:
                x = "aː"                                        # Anna, Kerala
        out.append(x)
    return "".join(out)
