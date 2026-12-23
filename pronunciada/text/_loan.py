"""Foreign words and names inside a language that is read by rules: shared by id, ms, sw and fil.

Names and English words keep their spelling in these languages, so the spelling rules of the language misread
them. A word whose letters do not fit the language is looked up in the English word list and said with the
sounds of the borrowing language; one that is not there is respelled first.
"""
from __future__ import annotations

import functools
import re
import unicodedata

from . import _eu_common as C
from ._rules import RuleG2P
from .ipa import VOWELS

_SOUND = {"ɹ": "r", "l̴": "l", "ɜ˞": "ər", "ə˞": "ər", "æ": "ɛ", "ʌ": "a", "eɪ": "e", "oʊ": "o", "ɔɪ": "o͡j", "aɪ": "a͡j",
          "aʊ": "a͡w", "tʃ": "t͡ʃ", "dʒ": "d͡ʒ", "θ": "t", "ð": "d", "ɪ": "i", "ʊ": "u"}
_LETTER = dict(zip("abcdefghijklmnopqrstuvwxyz", ("e bi si di i ɛf d͡ʒi et͡ʃ a͡j d͡ʒe ke ɛl ɛm ɛn o pi kju ar ɛs ti ju vi dabəlju ɛks wa͡j zɛt").split()))
_ROMAN = re.compile(r"(?=.)X{0,3}(?:IX|IV|V?I{0,3})")


@functools.lru_cache(maxsize=1)
def _en():
    from .en import build
    return build()


@functools.lru_cache(maxsize=20000)
def english(word: str) -> tuple[str, ...] | None:
    """The English sounds of a word, or None when the English word list does not have it."""
    prons, oov, how = _en()._cache(word)
    if not prons or oov or how != "lex":
        return None
    return tuple(C.parse_phone(x)[0] for x in prons[0])


def adapted(word: str, sound: dict[str, str]) -> str | None:
    """The English word said with the sounds of the borrowing language. The open vowel of "lot" follows the
    letter (o in "Scott", a in "Marta"), and so does the weak vowel, which speakers say as it is written."""
    s = english(word)
    if s is None:
        return None
    letters = [c for c in word if c in "aeiou"]
    same = len(letters) == sum(p[0] in VOWELS for p in s)
    out, k = [], 0
    for p in s:
        x = _SOUND.get(p, p)
        if p[0] in VOWELS:
            own = letters[k] if same else ""
            if p == "ɑ":
                x = "a" if own == "a" or not own and "o" not in word else "o"
            elif p == "ə":
                x = own or x
            k += 1
        out.append(x if "͡" in x else "".join(sound.get(c, c) for c in x))
    return "".join(out)


def plain(word: str) -> str:
    """Letters without their accents."""
    return "".join(c for c in unicodedata.normalize("NFD", word) if not unicodedata.combining(c))


def roman(s: str) -> int:
    v = [{"I": 1, "V": 5, "X": 10}[c] for c in s]
    return sum(-a if a < b else a for a, b in zip(v, v[1:] + [0]))


class LoanG2P(RuleG2P):
    SOUND: dict[str, str] = {}      # sounds of the adapted English word the language does not have
    MONEY: dict[str, str] = {}
    SPELL = ""                      # letter names of the language, a to z; "" when the English ones are used
    AS_WORD = frozenset("nato nasa unesco unicef fifa asean opec covid sars aids laser radar bafta fema".split())
    FOREIGN = re.compile("$^")      # letters that do not fit the language
    RESPELL: tuple[tuple[str, str], ...] = ()       # (pattern, letters) that make a foreign word regular

    def known(self, word: str) -> bool:
        """A word of the language whatever its letters look like."""
        return False

    def _tokens(self, text: str):
        """Capitals say more than letters: a short run of them is spelled out or a Roman number, and a word
        with one inside a sentence is a name. The base lower-cases; these keep their capitals."""
        out, start, shout = [], True, len(text) > 6 and text.isupper()
        for t, span, parts in super()._tokens(text):
            low = t.lower()
            if parts == [low] and t.isalpha() and t.isascii() and t[0].isupper() and not shout:
                if t.isupper() and 1 < len(t) < 6 and not self.known(low) and low not in self.AS_WORD:
                    if _ROMAN.fullmatch(t) and out:
                        parts = self.number(str(roman(t))) or parts
                    elif len(t) < 4 or not re.search("[AEIOU]", t):
                        parts = [t]
                elif not start and len(t) > 2:
                    parts = [t[0] + low[1:]]
            out.append((t, span, parts))
            start = text[span[1]: span[1] + 1] in tuple(".!?:")
        return self.money(out)

    def money(self, out: list) -> list:
        """A currency written before the number is said after it: "Rp5.000"."""
        for k in range(len(out) - 1):
            (t, sp, parts), (n, sq, num) = out[k], out[k + 1]
            if t.lower() in self.MONEY and n[:1].isdigit() and num:
                add = self.MONEY[t.lower()].split()
                out[k], out[k + 1] = (t, sp, None), (n, (sp[0], sq[1]), num if num[-1] == add[-1] else num + add)
        return [x for x in out if x[2] is not None or x[0].lower() not in self.MONEY]

    def number(self, digits: str) -> list[str] | None:
        m = re.fullmatch(r"([01]?\d|2[0-4])[.:]([0-5]\d)", digits)
        if m and digits[m.end(1)] != (",." if self.decimal_comma else ".,")[0]:           # a time: "08.46"
            return [w for g in m.groups() if int(g) or g == m.group(1) for w in super(LoanG2P, self).number(g)]
        whole, dot, rest = digits.partition("," if self.decimal_comma else ".")
        if dot and rest.isdigit() and self.POINT and len(rest) != 3:       # digit by digit after the point
            return super().number(whole) + self.POINT.split() + [w for d in rest for w in super(LoanG2P, self).number(d)]
        return super().number(digits)

    def spell(self, word: str) -> list[str]:
        own = dict(zip(_LETTER, self.SPELL.split()))
        en = "".join(_LETTER[c] for c in word)
        return ["".join(own[c] for c in word), en] if own else [en]

    def say(self, word: str, before: str = "", after: str = "") -> str | list[str]:
        name = word[:1].isupper()
        if name and word.isupper() and word.isascii() and word.isalpha() and len(word) > 1:
            return self.spell(word.lower())
        word = plain(word.lower())
        if self.known(word):
            return self.read(word, before.lower(), after.lower())
        odd = self.FOREIGN.search(word)
        e = adapted(word, self.SOUND) if name or odd else None
        if e or odd:
            for a, b in self.RESPELL:
                word = re.sub(a, b, word)
            own = self.read(word, "", "")
            return ([own[0], e, *own[1:]] if not odd else [e, *own]) if e else own
        return self.read(word, before.lower(), after.lower())

    def read(self, word: str, before: str, after: str) -> list[str]:
        """The word by the rules of the language."""
        raise NotImplementedError
