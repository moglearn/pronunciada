"""Codes, signs and short forms in a Spanish, French, Italian or Portuguese prompt.

H5N1, F-16, X-ray (letters by their names), 3/4, -5 °C, 2nd, 1.º, 5 m/s, www.google.com, siglos XIX y XX.
Each language module fills in the words; the general reader (_eu_base.py) does everything else.
"""
from __future__ import annotations

import re

from . import _eu_common as C
from ._eu_base import EuG2P, roman_value

_SURE = "com|org|net|edu|gov|gob|gouv|fr|br|mx|ar|eu|uk"
_SITE = re.compile(rf"(?<![\w.@])(?:(?:[\w.+-]+@|www\.)[\w-]+(?:\.[\w-]+)+|[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:{_SURE}))(?![\w@])")
_ENGLISH = {1: "st", 2: "nd", 3: "rd"}
_SMALL_FRACTIONS = {"½": (1, 2), "⅓": (1, 3), "⅔": (2, 3), "¼": (1, 4), "¾": (3, 4)}
_MARKS = ("º", "°", "o")
_ROMAN = re.compile(r"[IVX]+")
_VOWELS = set("AEIOUY")
_CLOCK = re.compile(r":\d\d|\s(?:de la|da) (?:mañana|tarde|noche|madrugada|manhã|noite)")


class CodeG2P(EuG2P):
    elided: tuple[str, ...] = ()            # l', dell' before a short form
    spelled: frozenset[str] = frozenset()   # capitals said letter by letter though they are also a word
    www = ""                                # it: vu vu vu (else the letter three times)
    plural_letter = ""                      # what CDs has after the letters
    minus = point = number = page = versus = per_second = ""
    fractions: dict[int, tuple[str, str]] = {}      # denominator -> (one, several)
    half: tuple[str, str] = ("", "")        # before a masculine and a feminine noun: medio litro, media hora
    and_half: tuple[str, str] = ("", "")    # after a whole number
    of = ""                                 # tres cuartos de litro
    day_words: frozenset[str] = frozenset()         # before 3/4 when it is a date: el 3/4
    masculine: frozenset[str] = frozenset()         # things that are counted, in the singular
    feminine: frozenset[str] = frozenset()
    more_units: dict[str, str] = {}         # units written exactly so after a number
    singular: dict[str, str] = {}           # words of units after 1, beside `one`
    square = cube = ""
    compass: dict[str, str] = {}            # the letter after 35°
    century: tuple[str, ...] = ()           # words for siglo, siglos
    century_links: frozenset[str] = frozenset()     # between two centuries: XIX y XX
    before_next: dict[tuple[str, str], tuple[str, str]] = {}    # two short forms in a row: p. ej.

    # ------------------------------------------------------------------ one word
    def name(self, letter: str) -> str:
        return self.letters.get(letter.lower(), letter.lower())

    def _spell(self, word: str) -> list[str]:
        return [x for c in word for x in self.name(c).split()]

    def _voiceless(self, low: str) -> bool:
        """The word list has it without a vowel (DVD as d v d), so it is said letter by letter."""
        prons = self.lookup(low)
        return bool(prons) and not any(C.is_nucleus_ipa(C.parse_phone(p)[0]) for p in prons[0])

    def expand_token(self, tok, warnings):
        if tok.kind != "word":
            return super().expand_token(tok, warnings)
        t = C.fold_apos(tok.text)
        head, apos, tail = t.partition("'")
        if apos and tail and head.lower() in self.elided and \
                (C.is_acronym(tail) and len(tail) < 4 or len(tail) == 1 and tail.isupper()):
            rest = self._spell(tail) if len(tail) == 1 else self.expand_token(C.Tok(tail, tok.span, "word"), warnings)
            return [head.lower() + "'"] + rest                                          # l'ADT, dell'FBI
        if "." not in t and t[:1].isupper():
            low = self.normalise_word(t)
            if C.is_acronym(t) and low not in self.abbrev:
                if self._voiceless(low):
                    return self._spell(t)
            if re.fullmatch("[A-Z]{2,5}s", t) and (self.lookup(low) is None or self._voiceless(low)):       # CDs
                out = self._spell(t[:-1])
                return out[:-1] + [out[-1] + self.plural_letter]
            parts = t.split("-")
            if len(parts) > 1 and all(parts) and not self.own.get(low) and self._coded(parts) and \
                    (self.lookup(low) is None or not parts[0][1:]):
                return [x for p in parts for x in (self._spell(p) if len(p) == 1 else
                                                   self.expand_token(C.Tok(p, tok.span, "word"), warnings) or [])]
        elif re.fullmatch(r"(?:[a-z]\.)+[a-z]\.?", t) and self.normalise_word(t.rstrip(".")) not in self.abbrev:    # a.m.
            return self._spell(t.replace(".", ""))
        return super().expand_token(tok, warnings)

    def _coded(self, parts: list[str]) -> bool:
        """X-ray, CD-ROM, Super-G: a part of the word is letters."""
        one = [p for p in parts if len(p) == 1]
        return any(C.is_acronym(p) for p in parts) and not one or \
            len(parts) == 2 and len(one) == 1 and one[0].isupper() and one[0] not in _VOWELS

    # ------------------------------------------------------------------ the sentence
    def in_context(self, toks, text):
        out = super().in_context(toks, text)
        n = len(toks)
        shouted = text.isupper() and len(re.findall(r"[^\W\d_]{2,}", text)) > 1
        sites = [m.span() for m in _SITE.finditer(text)]
        between = lambda i: text[toks[i].span[1]:toks[i + 1].span[0]] if 0 <= i < n - 1 else None  # noqa: E731
        low = [self.normalise_word(t.text.rstrip(".")) if t.kind == "word" else t.text for t in toks] + [""]

        def join(i: int, j: int, say: str) -> None:
            """Tokens i to j are one word, read as `say`."""
            a, b = toks[i].span[0], toks[j].span[1]
            toks[i] = C.Tok(text[a:b], (a, b), toks[i].kind, toks[i].ordinal, toks[i].num)
            out[i] = ("say", say)
            for k in range(i + 1, j + 1):
                out[k] = ("drop", "")

        for i, t in enumerate(toks):
            if out.get(i, ("",))[0] == "drop":
                continue
            a, b = t.span
            if any(s <= a and b <= e for s, e in sites):
                self._site(toks, text, i, out)
            elif t.kind == "num":
                self._number(toks, text, low, i, out, join, between)
            elif t.kind == "word" and (i not in out or out[i][0] == "word" or self._letter_code(toks, text, i)):
                self._word(toks, text, low, i, out, join, between, shouted)
        for i, t in enumerate(toks):
            if t.kind == "num" and out.get(i, ("",))[0] != "drop":
                self._agree(toks, text, low, i, out)
                self._negative(toks, text, i, out)
        return out

    def _site(self, toks, text, i, out) -> None:
        """www.google.com: the letters, and the full stops said."""
        t, (a, b) = toks[i], toks[i].span
        if t.kind != "word":
            return
        core = t.text.rstrip(".")
        low = self.normalise_word(core)
        if low == "www":
            said = [self.www or " ".join([self.name("w")] * 3)]
        elif len(core) > 1 and not set(core.upper()) & _VOWELS and low not in self.own and len(core) < 4:
            said = self._spell(core)                                            # .fr, .br
        else:
            said = self.expand_token(C.Tok(core, t.span, "word"), []) or []
        b = a + len(core)
        if text[a - 1:a] == "." and a > 1:
            said, a = [self.point] + list(said), a - 1
        toks[i] = C.Tok(text[a:b], (a, b), "word")
        out[i] = ("say", " ".join(said))

    def _number(self, toks, text, low, i, out, join, between) -> None:
        t, (a, b) = toks[i], toks[i].span
        nxt = toks[i + 1] if i + 1 < len(toks) else None
        if nxt is None:
            return
        if nxt.text == "°" and between(i) == "." and self.dotted_degree and re.match(r"\s[^\W\d_]{2}", text[nxt.span[1]:]):
            join(i, i + 1, self.nth(int(t.text)) if t.text.isdigit() else "")       # 1.° de mayo
            return
        gap, after = between(i), nxt.text
        value = int(t.text) if re.fullmatch(r"\d{1,3}", t.text) else 0
        if value and gap == "/" and nxt.kind == "num" and self._fraction(toks, text, low, i, value, after, out, join):
            return
        if value and gap == "" and nxt.kind == "word":
            end = after.rstrip(".")
            if end == ("th" if value % 100 in (11, 12, 13) else _ENGLISH.get(value % 10, "th")):
                join(i, i + 1, self.nth(value))                                 # 2nd
                return
        if value and gap == "." and after.rstrip(".") in ("º", "ª", *self.dotted):       # 1.º
            mark = after.rstrip(".")
            join(i, i + 1, " ".join(self.expand_token(C.Tok(t.text + mark, t.span, "num", mark, t.text), []) or []))
            return
        if t.ordinal in ("°", "º") and gap in ("", " ") and nxt.kind == "word" and len(after.rstrip(".")) == 1 and after[0].isupper() \
                and not re.match(r"\.? ?[^\W\d_]", text[nxt.span[0] + 1:]):
            word = {**{k.upper(): v for k, v in self.degrees.items()}, **self.compass}.get(after[0])
            if word:                                                            # 20° C, 35° O
                out[i], out[i + 1] = ("say", self._degrees(t)), ("say", word)
        elif t.ordinal == "°" and re.search(r"[.,]", t.num):
            out[i] = ("say", self._degrees(t))

    def nth(self, value: int) -> str:
        return " ".join(self.expand_token(C.Tok(f"{value}º", (0, 0), "num", "º", str(value)), []) or [])

    dotted: tuple[str, ...] = ()        # endings after a full stop: 1.er
    dotted_degree = True                # 1.° typed with a degree sign

    def _degrees(self, t) -> str:
        words = self.expand_token(C.Tok(t.num, t.span, "num", "", t.num), []) or []
        name = self.symbols["°"]
        if t.num == "1" and self.one:
            words, name = [self.one.get("1", "1")], self.singular.get(name, name)
        return " ".join([*words, name])

    def _one_of(self, unit: str) -> str:
        """A unit in the singular."""
        return " ".join(self.singular.get(x, self.one.get(x, x)) for x in unit.split())

    def _fraction(self, toks, text, low, i, top, under, out, join) -> bool:
        a, b = toks[i].span[0], toks[i + 1].span[1]
        if not re.fullmatch(r"[2-9]|10", under) or top >= int(under) or re.match(r"[/\d]|[-.,]\d", text[b:]) \
                or re.search(r"[/\-–.,:]$", text[:a]):
            return False
        if i and low[i - 1] in self.day_words and low[i + 2] not in (self.of, *self.of_forms):
            return False                                                        # el 3/4 is a date
        join(i, i + 1, "")
        self._say_fraction(toks, text, low, i, i + 2, top, int(under), out)
        return True

    of_forms: tuple[str, ...] = ()

    def _say_fraction(self, toks, text, low, i, k, top, under, out) -> None:
        """Fraction token i; token k is what comes after it."""
        whole = i > 0 and toks[i - 1].kind == "num" and re.fullmatch(r"\d+", toks[i - 1].text) \
            and not text[toks[i - 1].span[1]:toks[i].span[0]].strip(C.GAP)
        near = k < len(toks) and toks[k].kind == "word" and not text[toks[i].span[1]:toks[k].span[0]].strip(C.GAP)
        unit = self.more_units.get(toks[k].text) or self.units.get(low[k]) if near else None
        noun = self._one_of(unit) if unit else low[k] if near else ""
        noun = noun.split()[0] if noun else ""
        single = noun if unit else self._singular_noun(noun)
        fem = single in self.feminine
        counted = fem or bool(unit) or single in self.masculine
        one, more = self.fractions[under]
        said = one if top == 1 else f"{self._cardinal(top)} {more}"
        if under == 2:
            said = self.and_half[fem] if whole else self.half[fem] if counted else one
        elif whole:
            said = f"{self.link} {said}"
        if counted and under != 2 and not whole:
            said += f" {self.of}"
        out[i] = ("say", said)
        if unit:
            out[k] = ("say", unit if whole else self._one_of(unit))

    link = ""                           # dos y tres cuartos

    def _cardinal(self, n: int) -> str:
        return " ".join(self.expand_token(C.Tok(str(n), (0, 0), "num", "", str(n)), []) or [])

    def _singular_noun(self, w: str) -> str:
        return w if w in self.feminine or w in self.masculine else w[:-1] if w.endswith("s") else w

    def _letter_code(self, toks, text, i) -> bool:
        """A capital right before a figure is a letter of a code, whatever it stands for elsewhere: H2O, M4."""
        t, (a, b) = toks[i], toks[i].span
        return len(t.text) == 1 and t.text.isupper() and bool(re.match(r"-?\d", text[b:])) and not text[a - 1:a].isdigit()

    def _word(self, toks, text, low, i, out, join, between, shouted) -> None:
        t, (a, b) = toks[i], toks[i].span
        core, w, nxt = t.text.rstrip("."), low[i], toks[i + 1] if i + 1 < len(toks) else None
        before, after = text[a - 1:a] if a else "", text[b:]
        num_before = i > 0 and toks[i - 1].kind == "num" and not text[toks[i - 1].span[1]:a].strip(C.GAP)
        if core in _SMALL_FRACTIONS:
            self._say_fraction(toks, text, low, i, i + 1, *_SMALL_FRACTIONS[core], out)
        elif w == "n" and nxt and nxt.text.rstrip(".") in _MARKS and between(i) == "" and re.match(r"\.?\s*\d", text[nxt.span[1]:]):
            join(i, i + 1, self.number)                                         # n.º 5, n° 5
        elif w == "nº" and w not in self.abbrev or w == "n" and t.text.endswith(".") and nxt and nxt.kind == "num" and between(i) and not between(i).strip(C.GAP):
            out[i] = ("say", self.number)
        elif nxt and (w, low[i + 1]) in self.before_next and t.text.endswith((".", "d")):
            out[i], out[i + 1] = (("say", x) for x in self.before_next[w, low[i + 1]])
        elif w in ("p", "pp") and re.match(r"\.?\s?\d", text[a + len(core):]) and text[a + len(core)] == "." and core.islower():
            out[i] = ("say", self.page)
        elif w == "vs" or t.text == "v." and i and toks[i - 1].text[:1].isupper() and nxt and nxt.text[:1].isupper():
            out[i] = ("say", self.versus)
        elif before == "/" and w == "s" and i and low[i - 1] in ("m", "km", "kb", "mb", "gb"):
            out[i] = ("say", self.per_second)                                   # m/s
        elif before == "/" and w == "h" and i and toks[i - 1].kind == "word" and len(low[i - 1]) > 2:
            out[i] = ("say", self.after_km["h"])                                # miglia/h
        elif num_before and not (text[toks[i - 1].span[0] - 1:toks[i - 1].span[0]] == "-") and self._unit(toks, text, low, i, out, join, between):
            pass
        elif i and toks[i - 1].text == "°" and not between(i - 1).strip(C.GAP) and not re.match(r"\.? ?[^\W\d_]", after) \
                and (core in self.compass or core in ("C", "F")):
            out[i] = ("say", self.compass.get(core) or self.degrees[w])         # 35°W
        elif self._roman(toks, text, low, i, out):
            pass
        elif core in self.spelled and not shouted:
            out[i] = ("say", " ".join(self._spell(core)))
        elif re.fullmatch("[A-Z]{2,3}", core) and (re.match(r"\d", after) or len(core) == 2 and re.match(r"-\d", after)) and w not in self.own:
            out[i] = ("say", " ".join(self._spell(core)))                       # CO2, AK-47
        elif len(core) == 1 and w in self.letters and self._is_letter(t, text, i, toks):
            out[i] = ("say", self.name(w))

    def _is_letter(self, t, text, i, toks) -> bool:
        (a, b), core = t.span, t.text.rstrip(".")
        if self._letter_code(toks, text, i):
            return True
        if t.text.endswith(".") and core.lower() in self.abbrev:                # M. Dupont, S. Pietro
            return False
        if core.lower() == "m" and "m" in self.abbrev and re.match(r" [A-Z][a-zà-ÿ]", text[b:]):
            return False
        glued = text[a - 1:a].isdigit() if a else False
        if core.upper() in _VOWELS:
            return glued and core.isupper()
        if core.lower() not in self.abbrev and self.lookup(core.lower()) and not self._voiceless(core.lower()):
            return False                                                        # the word list has the name of the letter
        return not (glued and core == "s")                                      # the Il-76s

    def _unit(self, toks, text, low, i, out, join, between) -> bool:
        """10 min, 220 V, 5 cm², 3 m3."""
        t = toks[i]
        core = t.text.rstrip(".")
        nxt = toks[i + 1] if i + 1 < len(toks) else None
        unit = self.more_units.get(core)
        if nxt and nxt.text in ("2", "3") and between(i) == "" and core in ("mm", "cm", "m", "km"):
            join(i, i + 1, f"{self.units[core]} {self.square if nxt.text == '2' else self.cube}")
            unit = out[i][1]
        if not unit or core == "s" and toks[i - 1].ordinal:
            return False
        if toks[i - 1].text == "1" and self.one:
            out[i - 1] = ("say", self.one.get("1", "1"))
            unit = self._one_of(unit)
        out[i] = ("say", unit)
        return True

    def _roman(self, toks, text, low, i, out) -> bool:
        """siglos XIX y XX, tra il X e l'XI secolo, Apollo XI."""
        t = toks[i]
        head, _, tail = C.fold_apos(t.text).rpartition("'")
        n = roman_value(tail) if _ROMAN.fullmatch(tail) else 0
        if not n:
            return False
        if i and low[i - 1] in ("apollo", "apolo"):
            out[i] = ("say", self._cardinal(n))
            return True
        if not self.century or n > len(self._century):
            return False
        for step in (-1, 1):
            k = i + step
            while 0 <= k < len(toks) and abs(k - i) < 7:
                x = C.fold_apos(toks[k].text).rpartition("'")[2]
                if low[k] in self.century:
                    out[i] = ("say", (head.lower() + "' " if head else "") + self._century[n - 1])
                    return True
                if not (low[k] in self.century_links or _ROMAN.fullmatch(x)):
                    break
                k += step
        if len(tail) > 1 and any(x in self.century for x in low):
            out[i] = ("say", (head.lower() + "' " if head else "") + self._century[n - 1])
            return True
        return False

    _century: tuple[str, ...] = ()

    # ------------------------------------------------------------------ gender and sign
    def agree(self, words: list[str], noun: str, unit: bool, thousands: bool = False) -> list[str]:
        """The number words before this noun: veintiún días, doscientas personas."""
        return words

    def hour(self, words: list[str]) -> list[str]:
        """The number words as an hour of the day: la una."""
        return words

    hour_words: frozenset[str] = frozenset()        # before an hour: a las 2:30

    def _agree(self, toks, text, low, i, out) -> None:
        t, (a, b) = toks[i], toks[i].span
        if i in out and out[i][0] != "add" and out[i][1] != self.one.get("1") or t.ordinal or not re.fullmatch(r"[\d.,\s]+", t.text) \
                or re.search(r"[:/]$|(?<!\d)[-–]$", text[:a]):
            return
        words = self.expand_token(t, [])
        if not words:
            return
        k = i + 1
        noun, unit = "", False
        if out.get(i, ("",))[0] == "add":
            noun, unit = out[i][1].split()[0], True
        elif k < len(toks) and toks[k].kind == "word" and text[b:toks[k].span[0]].strip(C.GAP) == "":
            said = out.get(k)
            if said and said[0] == "say":
                noun, unit = said[1].split()[0], True
            elif toks[k].text.islower() and text[b:toks[k].span[0]]:
                noun = low[k]
        clock = i and low[i - 1] in self.hour_words and _CLOCK.match(text[b:])
        if noun == "mil":                                       # 200 mil personas
            after = low[k + 1] if k + 1 < len(toks) and toks[k + 1].text.islower() else ""
            new = self.agree(words, after, False, thousands=True)
        else:
            new = self.hour(words) if clock else self.agree(words, noun, unit) if noun else words
        if new != words and not (re.fullmatch(r"(?:19|20)\d\d", t.text) and not unit and not clock):
            out[i] = ("say", " ".join(new + ([out[i][1]] if out.get(i, ("",))[0] == "add" else [])))

    def _negative(self, toks, text, i, out) -> None:
        """-5 °C: a sign right before the figure, not the dash of a range, a name or a list."""
        t, (a, b) = toks[i], toks[i].span
        s = a
        if i and toks[i - 1].kind == "sym" and toks[i - 1].text in "$€£" and toks[i - 1].span[1] == a:      # -$5
            s = toks[i - 1].span[0]
        sign, lead = text[s - 1:s] if s else "", text[:max(0, s - 1)]
        if sign not in ("-", "−", "–"):
            return
        after = text[b:]
        measured = bool(re.match(r"\s?[°%]", after)) or t.ordinal == "°" or "," in t.text or "." in t.text or s < a
        if sign != "−":
            if lead and lead[-1] not in " (\n\"«“" or re.search(r"(?:\d|covid)\s*$", lead, re.I) or lead[-1:] == "." \
                    or sign == "–" and not measured:
                return
            if not lead.strip(" (\"«“") and not (measured or re.match(r"\s*(?:$|[.;:!?)])", after)):
                return                                                          # "-5 manzanas" may be a list
        how = out.get(i)
        if t.ordinal == "°":
            said = self._degrees(t)
        elif how and how[0] == "say":
            said = how[1]
        else:
            said = " ".join((self.expand_token(t, []) or []) + ([how[1]] if how else []))
        if s == a:
            toks[i] = C.Tok(text[a - 1:b], (a - 1, b), t.kind, t.ordinal, t.num)
        out[i] = ("say", f"{self.minus} {said}")
