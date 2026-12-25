"""Numbers and codes inside a German sentence: ordinals, clock times, scores, fractions, units and web addresses.

in_context() of de.py calls counting(), which adds to the plan of the sentence. Tokens that are said in another order
than they are written (8:46 Uhr = "acht Uhr sechsundvierzig") become one token.
"""
from __future__ import annotations

import re

from . import _eu_common as C
from .numbers import num2words

MONTHS = "januar februar märz april mai juni juli august september oktober november dezember".split()
DATIVE = frozenset("am im zum zur vom beim dem den des einem einer meinem meiner seinem seiner ihrem ihrer unserem unserer diesem dieser "
                   "jedem jeder".split())
# feminine nouns behind "der": in der 3. Klasse
FEMININE = re.compile(r".*(?:ung|heit|keit|ion|tät|schaft|klasse|etage|runde|woche|stelle|auflage|liga|minute|stunde|reihe|seite|staffel|folge|szene|"
                      r"armee|kategorie|stufe|sinfonie|symphonie|nacht|periode|phase|hälfte)$")
FEM_COUNTED = frozenset("stunde minute sekunde woche million milliarde person tasse seite meile flasche nacht tonne unze".split())
COUNTED = frozenset("uhr tag monat jahr kilometer meter zentimeter millimeter kilogramm gramm liter euro dollar cent prozent kind mann punkt tor mal zoll "
                    "fuß grad pfund hektar satz spiel sieg buch".split())
PART = {3: "drittel", 7: "siebtel", 8: "achtel"}
SITE = re.compile(r"(?<![\w.])(?:www\.[\w-]+(?:\.[\w-]+)*|[\w-]+(?:\.[\w-]+)*\.(?:com|org|net|info|edu|gov|io|de|at|ch|eu))(?!\w)")
MINUTES = re.compile(r"[0-5]\d")


def number(n: int) -> str:
    return num2words(n, "de").lower()


def ordinal(n: int, end: str = "") -> str:
    """11, "n" -> elften."""
    return num2words(n, "de", "ordinal") + end


def hours(h: int, m: int) -> list[str]:
    return ["ein" if h == 1 else number(h), "uhr"] + ([number(m)] if m else [])


def _er(n: int, tail: str) -> list[str]:
    """1980er -> neunzehnhundert achtziger, 7er -> siebener."""
    head, low = [], n
    if n > 100 and n % 100:
        low = n % 100
        head = [number(n // 100) + "hundert" if 1100 <= n < 2000 else number(n - low)]
    return head + [("eins" if low == 1 else number(low)) + tail]


def counting(toks, text: str, out: dict) -> None:
    low = [t.text.lower().rstrip(".") for t in toks]
    num = [t.kind == "num" for t in toks]
    size = len(toks)

    def gap(i: int) -> str:
        return text[toks[i].span[1]:toks[i + 1].span[0]] if 0 <= i < size - 1 else "\n"

    def merge(i: int, j: int, words) -> None:
        a, b = toks[i].span[0], toks[j].span[1]
        toks[i].span, toks[i].text = (a, b), text[a:b]
        out[i] = ("say", " ".join(words))
        for k in range(i + 1, j + 1):
            out[k] = ("drop", "")

    def dotted(i: int, end: str) -> bool:
        """"3. Mai", "3. bis 5. Mai", "im 3. Stock": say the ordinal."""
        out[i] = ("say", ordinal(int(toks[i].text), end))
        return True

    for i, t in enumerate(toks):
        a, b = t.span
        nxt, then = low[i + 1] if i + 1 < size else "", gap(i)
        if t.kind == "word" and i and num[i - 1]:
            unit = {"mph": "meilen pro stunde", "s": "pro sekunde"}.get(low[i])
            if low[i] == "mph" and not gap(i - 1).strip():
                out[i] = ("say", unit)
            m = re.fullmatch(r"(m|km|cm|mm|kg|g|l)-(\w.*)", t.text)               # 800-m-Läufer
            if m and gap(i - 1) == "-":
                out[i] = ("say", {"m": "meter", "km": "kilometer", "cm": "zentimeter", "mm": "millimeter", "kg": "kilogramm", "g": "gramm",
                                  "l": "liter"}[m[1]] + " " + m[2].lower())
        if t.kind == "word" and low[i] == "s" and i > 1 and gap(i - 1) == "/" and num[i - 2] and low[i - 1] in ("m", "km"):
            out[i] = ("say", "pro sekunde")
        if t.kind == "word" and re.fullmatch("1st|2nd|3rd", text[a - 1:b]) and not text[a - 2:a - 1].isdigit():
            merge(i - 1, i, ["#" + text[a - 1:b]])
        if not num[i] or out.get(i, ("",))[0] == "drop" or t.ordinal:
            continue
        n = int(t.text) if t.text.isdigit() else -1
        prev = low[i - 1] if i and not gap(i - 1).strip() else ""
        before = text[a - 1:a]
        # clock: 8:46 Uhr, 11.29 Uhr, 02:30
        dot = re.fullmatch(r"([01]?\d|2[0-4])\.([0-5]\d)", t.text)
        if dot and nxt == "uhr" and not then.strip():
            merge(i, i + 1, hours(int(dot[1]), int(dot[2])))
            continue
        if 0 <= n <= 24 and then == ":" and i + 1 < size and num[i + 1] and before != ":":
            if MINUTES.fullmatch(toks[i + 1].text) and not re.match(r"[:\d]", text[toks[i + 1].span[1]:]):
                j = i + 2 if i + 2 < size and low[i + 2] == "uhr" and not gap(i + 1).strip() else i + 1
                merge(i, j, hours(n, int(toks[i + 1].text)))
                continue
            if re.fullmatch(r"\d", toks[i + 1].text):                               # 7:2
                k = toks[i + 1]
                k.span, k.text = (k.span[0] - 1, k.span[1]), ":" + k.text
                out[i + 1] = ("say", "zu " + number(int(k.text[1:])))
                continue
        # 24.12.2020
        day = re.fullmatch(r"(0?[1-9]|[12]\d|3[01])\.(0?[1-9]|1[0-2])", t.text)
        if day and re.match(r"\.(?:\d{4}|\d\d)?(?!\d)", text[b:]) and (re.match(r"\.\d", text[b:]) or prev in ("am", "vom", "zum", "bis")):
            end = "n" if prev in DATIVE or prev in ("seit", "ab", "bis", "nach", "vor") else "" if prev in ("der", "das", "die") else "r"
            out[i] = ("say", ordinal(int(day[1]), end) + " " + ordinal(int(day[2]), end))
            continue
        if n < 0:
            point = re.fullmatch(r"(\d+)([.,])(\d+)", t.text)
            if point and out.get(i, ("",))[0] != "say" and not re.fullmatch(r"[1-9]\d{0,2}\.\d{3}", t.text) and (point[2] == "." or len(point[3]) > 1):
                part = [number(int(d)) for d in point[3]] if point[2] == "," or point[3][0] == "0" else [number(int(point[3]))]     # 3,14 1.1
                words = [number(int(point[1])), "punkt" if point[2] == "." else "komma"] + part
                if out.get(i, ("",))[0] == "add":
                    words.append(out[i][1])
                out[i] = ("say", " ".join(words))
        # 3/4, 2 1/2
        elif then == "/" and i + 1 < size and toks[i + 1].text.isdigit() and 0 < n < int(toks[i + 1].text) and before not in ("/", "-") \
                and (int(toks[i + 1].text) <= 20 or toks[i + 1].text == "100") and (n, nxt) != (9, "11") and not re.match(r"[/\-]?\d|/", text[toks[i + 1].span[1]:]):
            d = int(nxt)
            whole = i > 0 and num[i - 1] and gap(i - 1) == " " and toks[i - 1].text.isdigit()
            count = "ein" if n == 1 else number(n)
            merge(i, i + 1, [count + "halb" if whole else count + " halb"] if d == 2 else
                  (["und"] if whole else []) + [count, PART.get(d) or ordinal(d)[:-2] + ("tel" if d < 20 else "stel")])
            if whole and d == 2 and toks[i - 1].text == "1":
                out[i - 1] = ("say", "ein")
        # 1980er, 7er-Rugby
        elif then == "" and re.match(r"er[ns]?(?![a-zäöüß])", nxt) and toks[i + 1].text[:2] == "er":
            tail = re.match("er[ns]?", nxt)[0]
            nx = toks[i + 1]
            rest = nx.text[len(tail):].lstrip("-")
            cut = nx.span[1] - len(rest)
            if rest:
                nx.text, nx.span, low[i + 1] = rest, (cut, nx.span[1]), rest.lower()
                t.span, t.text = (a, a + len(t.text) + len(tail)), t.text + tail
                out[i] = ("say", " ".join(_er(n, tail)))
            else:
                merge(i, i + 1, _er(n, tail))
        elif re.match(r"\.-(?:größt|höchst|längst|ältest|best|kleinst|schnellst)", text[b:]):                   # das 37.-größte Land
            out[i] = ("say", ordinal(n)[:-1])
        elif 0 < n < 1000 and re.fullmatch(rf"\.[{C.GAP}]*", then) and nxt and toks[i + 1].kind == "word" and i not in out:
            month = re.match(r"\.\s(?:bis|und|oder)\s(?:zum\s)?\d\d?\.\s(?:%s)" % "|".join(m.capitalize() for m in MONTHS), text[b:])
            name = toks[i + 1].text[:1].isupper()
            if month:
                dotted(i, "" if prev in ("der", "das", "die") else "n")
            elif name and prev in DATIVE and prev != "der":
                dotted(i, "n")
            elif name and prev in ("der", "das", "die", "eine", "diese", "jede"):
                dotted(i, "n" if prev == "der" and FEMININE.match(nxt) else "")
        elif n == 1 and not then.strip() and nxt in FEM_COUNTED | COUNTED and i not in out:
            out[i] = ("say", "eine" if nxt in FEM_COUNTED else "ein")
        elif n == 1 and i + 1 < size and toks[i + 1].text in ("%", "°") and not then.strip():
            out[i] = ("say", "ein")
        # a date with nothing before it: 1. Mai, "heute ist 1. Mai"
        if i in out and nxt in MONTHS and n > 0 and text[b:b + 1] == "." and (i == 0 or prev in ("ist", "war")):
            out[i] = ("say", ordinal(n, "r"))
    for i, t in enumerate(toks):                                    # -5 °C
        a = t.span[0]
        if num[i] and out.get(i, ("",))[0] != "drop" and re.search(r"(?:^|[\s(])[-–−]$", text[:a]) \
                and (text[a - 1] == "−" or re.match(r"\s?°|\sGrad", text[t.span[1]:])):
            said = out[i][1] if i in out else " ".join(C.number_words(t, "de", True, []) or [])
            t.span, t.text = (a - 1, t.span[1]), text[a - 1:t.span[1]]
            out[i] = ("say", "minus " + said)
    for m in SITE.finditer(text):                                   # www.zeit.de: the dots are said
        for i, t in enumerate(toks):
            a, b = t.span
            if t.kind == "word" and m.start() <= a and b <= m.end() and a > m.start() and text[a - 1] == ".":
                said = {"de": "#de #ee", "at": "#aa #te", "ch": "#ce #ha", "eu": "#ee #uu", "io": "#ii #oo"}.get(low[i], low[i])
                t.span, t.text = (a - 1, b), text[a - 1:b]
                out[i] = ("say", "punkt " + (said if b == m.end() else low[i]))
