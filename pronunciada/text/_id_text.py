"""Small steps of writing out a text in words, used by the readers for Indonesian, Malay, Swahili, Filipino and others."""
from __future__ import annotations

import re

from ._loan import _LETTER, adapted

# capitals that are letters although they could be read as a word
SPELLED = frozenset("usaf usgs ucla ussr wned wwii pdii oha".split())


def scaled(out: list, scale: frozenset[str], money: frozenset[str], link=lambda words: words) -> list:
    """"$2.3 million": the currency is said after the whole amount, not after the figure."""
    for k in range(len(out) - 1):
        t, s, a = out[k]
        if not a or len(a) < 2 or a[-1] not in money or not re.search(r"\d$", t):
            continue
        j = k
        while j + 1 < len(out) and out[j + 1][0].lower() in scale and out[j + 1][2]:
            j += 1
        if j > k:
            out[k] = (t, s, a[:-1])
            u, r, b = out[j]
            out[j] = (u, r, link(b) + a[-1:])
    return out


def times(out: list, words: list[str]) -> list:
    """36 x 24 and 4x4: the sign, or the letter that stands for it, between two numbers."""
    for k in range(1, len(out) - 1):
        t, s, _ = out[k]
        if t in ("x", "X", "×") and out[k - 1][0][-1:].isdigit() and out[k + 1][0][:1].isdigit():
            out[k] = (t, s, words)
    return out


def fractions(out: list, text: str, say) -> list:
    """1/2 and 3/4: a small number over a larger one up to ten, but no date (1/2/2020). say(n, m) gives the words."""
    k = 0
    while k + 1 < len(out):
        (t, s, a), (u, r, b) = out[k], out[k + 1]
        if a and b and t.isdigit() and u.isdigit() and text[s[1]:r[0]] == "/" and 0 < int(t) < int(u) <= 10 \
                and text[s[0] - 1:s[0]] != "/" and text[r[1]:r[1] + 1] != "/":
            out[k:k + 2] = [(text[s[0]:r[1]], (s[0], r[1]), say(int(t), int(u)))]
        k += 1
    return out


def early(out: list, text: str, before: list[str], after: list[str] = [], clock: str = "") -> list:
    """10:05: the first nine minutes of an hour need a word more than the two numbers; not when the word clock follows."""
    for k in range(1, len(out)):
        (h, s, a), (m, r, b) = out[k - 1], out[k]
        if a and b and h.isdigit() and int(h) < 25 and len(h) < 3 and re.fullmatch("0[1-9]", m) and text[s[1]:r[0]] == ":" and text[s[0] - 1:s[0]] != ":" \
                and text[r[1]:r[1] + 1] not in (":", ".") and not (clock and k + 1 < len(out) and out[k + 1][0] == clock):
            out[k] = (m, r, before + b + after)
    return out


_NTH = ("- first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth "
        "eighteenth nineteenth").split()
_TENS = "- - twenty thirty forty fifty sixty seventy eighty ninety".split()


def nth(out: list, text: str, say) -> list:
    """2nd and 19th stay English words; say(word) gives one as the token list wants it, or None."""
    k = 1
    while k < len(out):
        (t, s, _), (u, r, _) = out[k - 1], out[k]
        if u.lower() in ("st", "nd", "rd", "th") and t.isdigit() and 0 < int(t) < 100 and s[1] == r[0]:
            n = int(t)
            words = [_NTH[n]] if n < 20 else [_TENS[n // 10][:-1] + "ieth"] if n % 10 == 0 else [_TENS[n // 10], _NTH[n % 10]]
            said = [say(w) for w in words]
            if all(said):
                out[k - 1:k + 1] = [(text[s[0]:r[1]], (s[0], r[1]), said)]
                continue
        k += 1
    return out


_ADDRESS = re.compile(r"(?<![\w@.])(?:www(?:\.[a-z0-9-]+)+|[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|org|net|gov|edu|info))(?!\w)", re.I)


def address(out: list, text: str, dot: list[str], w: str = "") -> list:
    """www.google.com: the dots are said, and www letter by letter (w: the name of the letter)."""
    for m in _ADDRESS.finditer(text):
        for k, (t, s, p) in enumerate(out):
            if m.start() <= s[0] and s[1] <= m.end() and p:
                if w and t.lower() == "www":
                    p = [w] * 3
                out[k] = (t, s, dot + p if s[0] > m.start() and text[s[0] - 1] == "." else p)
    return out


def letters(out: list, text: str, names: dict[str, str], sound: dict[str, str] = {}) -> list:
    """Capitals that are said as letters: one alone (H5N1, George W. Bush), joined by dots (U.S.) or by a hyphen (XDR-TB).
    A letter is given by its sounds after "\\0"; a vowel alone may be a word, so it is left as it is."""
    one = [len(t) == 1 and "A" <= t <= "Z" for t, _, _ in out]
    near = lambda i, j: 0 <= i and j < len(out) and one[i] and one[j] and text[out[i][1][1]:out[j][1][0]] == "."
    name = lambda c: "\0" + "".join(sound.get(x, x) for x in names[c.lower()])
    for k, (t, s, p) in enumerate(out):
        if not p or p[0][:1] == "\0":
            continue
        code = re.match(r"-?\d", text[s[1]:])                    # A4, but not "A 4"
        if one[k] and p == [t.lower()] and (t not in "AEIOU" or code or near(k - 1, k) or near(k, k + 1)):
            out[k] = (t, s, [name(t)])
        elif t.isascii() and p[0].lower() == t.lower() and re.fullmatch(r"[A-Z]+(?:-[A-Z]+)*", t) \
                and (t.lower() in SPELLED or "-" in t and not any(re.search("[AEIOU]", b) for b in t.split("-"))):
            out[k] = (t, s, [name(c) for c in t if c != "-"])
    return out


def adapt(sound: dict[str, str]):
    """An English word in the sounds of the language, as a token part."""
    return lambda word: "\0" + x if (x := adapted(word, sound)) else None


def named(spell: str = "") -> dict[str, str]:
    """The letters a to z with their names in sounds; the English names when a language has none of its own."""
    return dict(zip(_LETTER, spell.split())) if spell else dict(_LETTER)
