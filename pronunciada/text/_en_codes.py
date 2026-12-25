"""Codes, fractions, clock minutes and web addresses inside an English sentence.

codes() adds to the plan that in_context() of en.py makes. It looks only at tokens beside a figure or a sign and at
web addresses: the article "a" and every other word stay as they are.
"""
from __future__ import annotations

import re

from .numbers import num2words

SITE = re.compile(r"(?<![\w.@])(?:www\.[\w-]+(?:\.[\w-]+)*|[\w-]+(?:\.[\w-]+)*\.(?:com|org|net|edu|gov|io|co\.uk))(?![\w])|"
                  r"(?<=@)[\w-]+(?:\.[\w-]+)+")
SPELLED = {"edu": "e. d. u.", "io": "i. o.", "uk": "u. k.", "tv": "t. v.", "www": "w. w. w."}
MONTHS = {"jan": "january", "feb": "february", "mar": "march", "apr": "april", "aug": "august", "sep": "september", "sept": "september", "oct": "october",
          "nov": "november", "dec": "december"}
SQUARE = {"km": "square kilometers", "cm": "square centimeters", "mm": "square millimeters"}


def _part(n: int, d: int) -> list[str]:
    """3/4 -> three quarters."""
    word = {2: "half", 4: "quarter"}.get(d) or num2words(d, "en", "ordinal")
    many = {"half": "halves"}.get(word, word + "s")
    return [num2words(n, "en"), word if n == 1 else many]


def codes(toks, text: str, out: dict) -> None:
    size = len(toks)
    for i, t in enumerate(toks):
        a, b = t.span
        nxt = toks[i + 1] if i + 1 < size else None
        beside = nxt is not None and nxt.span[0] == b
        if t.kind == "word":
            if t.text == "A" and re.match(r"-?\d|\([A-Z]\d", text[b:]):                             # A4, not "A 4-year-old"
                out[i] = ("say", "a.")
            elif beside and nxt.text == "2" and t.text in SQUARE and i not in out:                  # 2 million km2
                out[i], out[i + 1] = ("say", SQUARE[t.text]), ("drop", "")
                t.span, t.text = (a, b + 1), text[a:b + 1]
            elif t.text == "s" and i > 1 and text[a - 1:a] == "/" and toks[i - 1].text in ("m", "km") and toks[i - 2].kind == "num":
                out[i] = ("say", "per second")
            elif t.text[:1].isupper() and t.text.rstrip(".").lower() in MONTHS and re.match(r"\.? \d", text[a + len(t.text.rstrip(".")):]) \
                    and text[a + len(t.text.rstrip(".")):][:1] == ".":                              # Feb. 3
                out[i] = ("say", MONTHS[t.text.rstrip(".").lower()])
            continue
        if t.kind == "sym":
            if t.text == "°" and i and toks[i - 1].text == "1":
                out[i] = ("say", "degree")
            continue
        if out.get(i, ("",))[0] == "drop":
            continue
        if re.fullmatch(r"[1-9]\d{0,2}(?:\.\d{3}){2,}", t.text):                                    # 1.000.000
            out[i] = ("say", num2words(int(t.text.replace(".", "")), "en").replace(",", ""))
        elif re.fullmatch("0[1-9]", t.text) and text[a - 1:a] == ":" and text[a - 2:a - 1].isdigit() and text[b:b + 1] != ":":      # 10:05
            out[i] = ("say", "oh " + num2words(int(t.text), "en"))
        elif beside is False and nxt and text[b:nxt.span[0]] == "/" and t.text.isdigit() and nxt.text.isdigit() and not nxt.ordinal:
            n, d, end = int(t.text), int(nxt.text), nxt.span[1]
            if 0 < n < d and (d <= 20 or d in (32, 64, 100)) and (n, d) not in ((9, 11), (7, 11)) and text[a - 1:a] not in ("/", "-", ":") \
                    and not re.match(r"[/\-:]?\d|/", text[end:]):
                whole = i > 0 and toks[i - 1].text.isdigit() and text[toks[i - 1].span[1]:a] == " " and len(toks[i - 1].text) < 4
                words = _part(n, d)
                if whole:                                                                           # 2 1/2
                    words = ["and"] + (["a", "half"] if (n, d) == (1, 2) else words)
                t.span, t.text = (a, end), text[a:end]
                out[i], out[i + 1] = ("say", " ".join(words)), ("drop", "")
    for i, t in enumerate(toks):                                    # -5 °C, #1
        a, b = t.span
        if t.kind != "num" or i in out or t.ordinal or not t.text.isdigit():
            continue
        minus = re.search(r"(?:^|[\s(])[-–−]$", text[:a]) and (text[a - 1] == "−" or re.match(r"\s?°|\sdegrees", text[b:]))
        if minus or re.search(r"(?:^|[\s(])#$", text[:a]):
            t.span, t.text = (a - 1, b), text[a - 1:b]
            out[i] = ("say", ("minus " if minus else "number ") + num2words(int(text[a:b]), "en").replace(",", ""))
    for m in SITE.finditer(text):                                   # www.google.com: the dots are said
        for i, t in enumerate(toks):
            a, b = t.span
            if t.kind != "word" or a < m.start() or b > m.end():
                continue
            said = SPELLED.get(t.text.lower(), t.text.lower())
            if a > m.start() and text[a - 1] == ".":
                t.span, t.text, said = (a - 1, b), text[a - 1:b], "dot " + said
            if said != t.text.lower():
                out[i] = ("say", said)
