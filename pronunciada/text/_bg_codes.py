"""Codes and signs in a prompt, for the readers of Bulgarian, Croatian, Greek, Hungarian and Finnish.

H5N1, F-16, X-ray (letters by their names), 3/4, 2nd, www.google.com. The words come from the language.
"""
from __future__ import annotations

import re

_SITE = re.compile(r"(?<![\w.])(?:www\.[\w-]+(?:\.[\w-]+)*|[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|org|net|info|edu|gov|io|eu|bg|hr|gr|hu|fi))(?!\w)")
_VOWELS = set("aeiouyäöåáéíóúőűаеиоуъюяαεηιουωάέήίόύώ")


def _named(t: str, a: int, b: int, text: str, small: str) -> bool:
    """A single capital letter that is a letter and no word: beside a figure or a hyphen, an initial, any other consonant."""
    if re.match(r"\d|[-–]\w", text[b:]) or text[a - 1:a].isdigit() or re.search(r"\d-$", text[:a]):
        return True
    return t.lower() not in _VOWELS and (t.lower() not in small or bool(re.match(r"\. [^\W\d_a-zа-я]", text[b:])))


def codes(toks: list, text: str, names: dict[str, str], *, small: str = "", said: dict[str, str] | None = None, dot: str = "",
          fraction=None, ordinal=None, lone: bool = False) -> list:
    """`toks` with these read out. names: letter -> its name; small: consonants that are words (в, к); said: words with a
    reading of their own; dot: the "." of an address; fraction(n, d, after a whole number) and ordinal(n) give words;
    lone: "1." by itself is an ordinal."""
    said = said or {}
    sites = [m.span() for m in _SITE.finditer(text)]
    out, k = [], 0
    while k < len(toks):
        t, (a, b), parts = toks[k]
        nxt = toks[k + 1] if k + 1 < len(toks) else ("", (len(text), len(text)), None)
        n = int(t) if re.fullmatch(r"\d{1,3}", t) and parts else 0
        if n and fraction and text[b:nxt[1][0]] == "/" and re.fullmatch(r"\d\d?", nxt[0]) and n < int(nxt[0]) \
                and text[a - 1:a] not in ("/", "-") and not re.match(r"[/\d-]", text[nxt[1][1]:]):
            whole = bool(out) and out[-1][0].isdigit() and text[out[-1][1][1]:a] == " "
            words = fraction(n, int(nxt[0]), whole)
            if words:
                out.append((text[a:nxt[1][1]], (a, nxt[1][1]), words.split()))
                k += 2
                continue
        if n and ordinal and nxt[1][0] == b and nxt[0] == ("th" if n % 100 in (11, 12, 13) else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")):
            out.append((text[a:nxt[1][1]], (a, nxt[1][1]), ordinal(n)))
            k += 2
            continue
        if n and lone and ordinal and re.fullmatch(r"\s*\d+\.\s*", text):
            parts = ordinal(n)
        elif t.lower() in said:
            parts = said[t.lower()].split()
        elif t.lower() == "www" and "w" in names:
            parts = [names.get("www", names["w"])] * 3
        elif len(t) == 1 and t.isupper() and parts == [t.lower()] and t.lower() in names and _named(t, a, b, text, small):
            parts = names[t.lower()].split()
        elif re.fullmatch(r"[^\W\d_]-(?!mail)[^\W\d_A-Z]{2,}", t) and t[0].isupper() and t[0].lower() in names and parts:
            parts = names[t[0].lower()].split() + [t[2:].lower()]           # X-ray, B-vitamin
        if dot and out and parts and text[a - 1:a] == "." and out[-1][1][1] == a - 1 and any(s < a < e for s, e in sites):
            parts, a = dot.split() + parts, a - 1
        out.append((text[a:b], (a, b), parts))
        k += 1
    return out
