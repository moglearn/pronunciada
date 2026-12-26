"""Base of the languages read by spelling rules alone: no dictionary, the rules are the project's own.

A language module gives a class with ``say(word, before, after)``: one word in, its pronunciation in
IPA out (or a list, the usual one first, when a word is commonly said in several ways). ``before``
and ``after`` are the neighbouring words in lower case, "" at the ends. In the IPA:

- "." and the stress marks open a syllable; without them syllables are found from the sounds;
- a tie bar (t͡ʃ) or a non-syllabic mark (aɪ̯) makes two symbols one sound;
- "(ə)" is a sound that may be left out.

When a stress mark or "." is written, two vowels side by side in one syllable become one sound, so
put "." between vowels that are two. Numbers, signs, units and short forms are written out in words
(_count.py, or the tables COUNT, SIGN, UNIT and SHORT of the class).
"""
from __future__ import annotations

import functools
import re
import unicodedata

from ..types import Reference
from . import _count
from . import _eu_common as C
from .base import G2P
from ._respelled import respelled
from .generic import word_from_ipa

_JOINERS = "'’ʼ`´ʻ‘-‐‑·״׳\u200c\u200d"
_NUM = re.compile(r"\d{1,3}(?:[.,\u00a0\u202f ]\d{3})+(?:[.,]\d+)?(?!\d)|\d+(?:[.,]\d+)?")
_SIGNS = frozenset("%°$€£¥₺₴₹₪₫฿&+=@§½×")
MINUS = {"nl": "min", "sv": "minus", "da": "minus", "nb": "minus", "pl": "minus", "cs": "minus", "sk": "mínus",
         "uk": "мінус", "bg": "минус", "hr": "minus", "ro": "minus", "ca": "menys", "el": "μείον", "hu": "mínusz",
         "fi": "miinus", "tr": "eksi", "ar": "ناقص", "he": "מינוס", "hi": "माइनस", "vi": "âm", "th": "ลบ",
         "id": "minus", "ms": "negatif", "sw": "hasi", "fil": "minus"}

PER_HOUR = {"nl": "per uur", "sv": "i timmen", "da": "i timen", "nb": "i timen", "pl": "na godzinę", "cs": "za hodinu",
            "sk": "za hodinu", "uk": "на годину", "bg": "в час", "hr": "na sat", "ro": "pe oră", "ca": "per hora",
            "el": "την ώρα", "tr": "", "hu": "per óra", "fi": "tunnissa", "id": "per jam", "ms": "sejam", "sw": "kwa saa",
            "fil": "bawat oras", "hi": "प्रति घंटा", "vi": "một giờ", "th": "ต่อ ชั่วโมง", "ar": "في الساعة", "he": "לשעה"}
SQUARE = {"bg": {"km2": "квадратни километра", "m2": "квадратни метра"}, "ar": {"km2": "كيلومتر مربع", "m2": "متر مربع"},
          "he": {"km2": "קילומטר רבוע", "m2": "מטר רבוע"}, "id": {"m2": "meter persegi"}, "ms": {"m2": "meter persegi"},
          "sw": {"m2": "mita za mraba"}, "fil": {"m2": "metro kuwadrado"}}
# The names of the letters a to z, where a single letter is not already read as its name.
LETTERS = {
    "nl": "aa bee cee dee ee ef gee haa ie jee kaa el em en oo pee kuu er es tee uu vee wee iks ij zet",
    "pl": "a be ce de e ef gie ha i jot ka el em en o pe ku er es te u fau wu iks igrek zet",
    "cs": "á bé cé dé é ef gé há í jé ká el em en ó pé kvé er es té ú vé vé iks ypsilon zet",
    "sk": "á bé cé dé é ef gé há í jé ká el em en ó pé kvé er es té ú vé vé iks ypsilon zet",
    "hr": "a be ce de e ef ge ha i jot ka el em en o pe ku er es te u ve ve iks ipsilon ze",
    "id": "a be ce de e ef ge ha i je ka el em en o pe ki er es te u ve we eks ye zet",
    "ms": "e bi si di i ef ji ec ai je ke el em en o pi kiu ar es ti yu vi dabelyu eks wai zet",
    "fil": "ey bi si di i ef dyi eyts ay dyey key el em en o pi kyu ar es ti yu vi dobolyu eks way zi"}
_CLUMP = re.compile("[B-DF-HJ-NP-TV-XZ]{3}|[A-Z]*[B-DF-HJ-NP-TV-XZ]{4}")
# A figure like 11.00 is a time beside one of these words.
_CLOCK_BEFORE = frozenset("kl klo klockan klokka klokken kello pukul jam godz godzina godzinie saat ora ore orele klukken στις часа".split())
_CLOCK_AFTER = frozenset("uur hod hodin hodín óra órakor gmt utc h sati часа часов година години годині годин බජේ बजे wib wita cet est pst".split())


_BIG = re.compile(r"mi[lłr]|m[lr][nd]|mi[ao]$|bi[lł]|tri|juta$|мил|міл|мл[нр]|мрд|мід|бил|біл|трил|εκατομ|δισεκ|triệu|tỷ$|tỉ$|מילי|مليو|مليا")


def shouted(text: str) -> bool:
    """The whole text is in capitals, so that capitals do not mark a short form ("USA" alone does)."""
    letters = [c for c in text if c.isalpha()]
    if not letters or not all(c.isupper() for c in letters):
        return False
    words = [w for w in re.findall(r"[^\W\d_]+", text) if len(w) > 1]
    return len(words) > 1 and sum(map(len, words)) > 6 or any(len(w) > 6 for w in words)


def _hours(toks: list, text: str) -> list:
    """The time of day said without its zeros: 11:00 is "eleven", 11.05 beside "o'clock" is "eleven five"."""
    out = []
    for k, (t, (a, b), kind) in enumerate(toks):
        if kind == "num":
            near = (k and toks[k - 1][0].lower() in _CLOCK_BEFORE
                    or k + 1 < len(toks) and toks[k + 1][0].lower() in _CLOCK_AFTER and text[b:toks[k + 1][1][0]].isspace())
            m = near and re.fullmatch(r"([01]?\d|2[0-4])\.([0-5]\d)", t)
            if m:
                out.append((m[1], (a, a + len(m[1])) if m[2] != "00" else (a, b), kind))
                if m[2] != "00":
                    out.append((m[2], (b - 2, b), kind))
                continue
            if t == "00" and text[a - 1:a] == ":" and text[b:b + 1] != ":" and out and out[-1][1][1] == a - 1 \
                    and re.fullmatch(r"[01]?\d|2[0-4]", out[-1][0]) and text[out[-1][1][0] - 1:out[-1][1][0]] != ":":
                out[-1] = (out[-1][0], (out[-1][1][0], b), kind)
                continue
        out.append((t, (a, b), kind))
    return out


def _letter(ch: str) -> bool:
    return unicodedata.category(ch)[0] in "LM"


_LOOK = str.maketrans("aeiopcxyABEIKMHOPCTX", "аеіорсхуАВЕІКМНОРСТХ")          # Latin letters typed for Cyrillic ones


def cyrillic(text: str, alone: str = "") -> str:
    """Latin letters inside Cyrillic words ("вiн"), and those of `alone` standing as a word between Cyrillic ones, made Cyrillic."""
    if not re.search("[a-zA-Z]", text) or not re.search("[а-яіїєґ]", text):
        return text

    def one(m):
        w = m[0]
        t = w.translate(_LOOK) if re.search("[Ѐ-ӿ]", w) else w
        return w if re.search("[A-Za-z]", t) else t

    text = re.sub(r"[^\W\d_]+", one, text)
    if alone:
        text = re.sub(rf"(?:(?<=[Ѐ-ӿ] )|(?<=[Ѐ-ӿ][,;:—–-] )|(?<=[—–] )|^|(?<=[.!?] ))[{alone}](?= [Ѐ-ӿ])", lambda m: m[0].translate(_LOOK), text)
    return text


def tokens(text: str) -> list[tuple[str, tuple[int, int], str]]:
    """(token, span, "word", "num" or "sign"). A joiner (apostrophe, hyphen) stays only between letters."""
    out, i, n = [], 0, len(text)
    while i < n:
        ch = text[i]
        if ch.isdecimal():
            m = _NUM.match(text, i)
            j = m.end() if m else i + 1
            out.append((text[i:j], (i, j), "num"))
        elif _letter(ch):
            j = i + 1
            while j < n and (_letter(text[j]) or (text[j] in _JOINERS and j + 1 < n and _letter(text[j + 1]))):
                j += 1
            if j < n and text[j] in "'’":       # a closing apostrophe belongs to the word in some spellings
                j += 1
            out.append((text[i:j].rstrip("'’") or text[i:j], (i, j), "word"))
        elif ch in _SIGNS:
            j = i + (2 if text[i:i + 2] in ("°C", "°F") else 1)
            out.append((text[i:j], (i, j), "sign"))
        elif ch in "-−" and text[i + 1:i + 2].isdecimal() and (i == 0 or text[i - 1] in " \u00a0("):
            j = i + 1
            out.append(("-", (i, j), "sign"))
        else:
            j = i + 1
        i = j
    return out


class RuleG2P(G2P):
    lang = ""
    decimal_comma = True
    COUNT = ""                      # how the language counts, when _count.COUNT does not have it
    POINT = ""                      # the decimal mark, read out
    SIGN: dict[str, str] = {}       # "%", "€", "°C" ... -> words
    UNIT: dict[str, str] = {}       # "km", "kg" ... -> words, read so only after a number
    SHORT: dict[str, str] = {}      # short forms -> words, without the final dot
    WORDS: frozenset[str] = frozenset()     # short forms that are also words: read as short only before a dot
    PARTS: dict[str, str] = {}      # "1/2", "3/4" ... -> words
    WAYS = 4                        # pronunciations kept per word
    HOURS = True                    # 11:00 is said without its zeros by the shared rule
    UNIT_HYPHEN = True              # "5-km": a unit may follow a hyphen (else what follows is an ending: 2-га)

    def __init__(self) -> None:
        if self.COUNT:
            _count.COUNT[self.lang] = self.COUNT
        a = _count.AROUND.get(self.lang, {})
        self.POINT = self.POINT or a.get("point", "")
        self.SIGN = {"-": MINUS.get(self.lang, ""), **a.get("sign", {}), **self.SIGN}
        self.UNIT = {**a.get("unit", {}), **SQUARE.get(self.lang, {}), **self.UNIT}
        self.SHORT = {**a.get("short", {}), **self.SHORT}

    def say(self, word: str, before: str = "", after: str = "") -> str | list[str]:
        raise NotImplementedError

    def number(self, digits: str) -> list[str] | None:
        """The words of a number written in digits ("1.234,5")."""
        if self.lang not in _count.COUNT:
            return None
        dec, grp = (",", ".") if self.decimal_comma else (".", ",")
        s = re.sub(r"[\u00a0\u202f ]", "", digits)
        m = re.fullmatch(r"\d{1,3}(?:([.,])\d{3})(?:\1\d{3})+", s)          # 1,000,000: the other country's sign too
        if m:
            s = s.replace(m[1], "")
        if re.fullmatch(rf"\d{{1,3}}(\{grp}\d{{3}})+", s) or (dec in s and grp in s):
            s = s.replace(grp, "")
        s = s.replace(grp, dec)
        whole, _, rest = s.partition(dec)
        if len(whole) > 12:                                     # a code, digit by digit
            return [w for d in whole for w in _count.count(int(d), self.lang)[0].split()]
        out = _count.count(int(whole), self.lang)[0].split()
        if rest:
            zeros = len(rest) - len(rest.lstrip("0"))
            out += self.POINT.split() + _count.count(0, self.lang)[0].split() * zeros
            if rest.strip("0"):
                out += [w for d in rest for w in _count.count(int(d), self.lang)[0].split()] if len(rest) > 2 \
                    else _count.count(int(rest), self.lang)[0].split()
        return out

    def _tokens(self, text: str) -> list[tuple[str, tuple[int, int], list[str] | None]]:
        """Every token with the words it is read as (None: cannot be read)."""
        toks, out, k = _hours(tokens(text), text) if self.HOURS else tokens(text), [], 0
        split = lambda s: [p for p in re.split(r"[\s-]+", s.lower()) if p]
        while k < len(toks):
            t, span, kind = toks[k]
            part = text[span[0]:toks[k + 1][1][1]] if kind == "num" and k + 1 < len(toks) else ""
            if part in self.PARTS and text[span[0] - 1:span[0]] != "/" and text[toks[k + 1][1][1]:][:1] != "/":
                out.append((part, (span[0], toks[k + 1][1][1]), split(self.PARTS[part])))
                k += 1
            elif kind == "num":
                try:
                    ws = self.number(t)
                except ValueError:                              # not a number after all ("1.234,567.8")
                    ws = None
                out.append((t, span, [p for w in ws for p in split(w)] if ws else None))
                if k + 1 < len(toks) and toks[k + 1][2] == "word" and toks[k + 1][0] in self.UNIT \
                        and "," not in text[span[1]:toks[k + 1][1][0]] \
                        and (self.UNIT_HYPHEN or text[span[1]:span[1] + 1] not in "-–‑" or span[1] == len(text)):
                    k += 1
                    t, span = toks[k][:2]
                    square = t + {"²": "2", "³": "3"}.get(text[span[1]:span[1] + 1], "")    # "km²"
                    said = self.UNIT.get(square, self.UNIT[t])
                    if k + 1 < len(toks) and toks[k + 1][1][0] == span[1] and t + toks[k + 1][0] in self.UNIT:     # "km2"
                        k += 1
                        said = self.UNIT[t + toks[k][0]]
                    elif t == "km" and text[span[1]:span[1] + 2] == "/h" and k + 1 < len(toks) and toks[k + 1][0] == "h":
                        k += 1
                        said += " " + PER_HOUR.get(self.lang, "")
                    out.append((t, (span[0], toks[k][1][1]), split(said)))
            elif kind == "sign":
                ws = split(self.SIGN.get(t, ""))
                if ws and t in "$€£¥₺₴₹₪₫฿" and k + 1 < len(toks) and toks[k + 1][2] == "num" \
                        and not (k and toks[k - 1][2] == "num"):                # "5 € 3 %": the euro is the 5's
                    n = self.number(toks[k + 1][0])             # "$5" is said "five dollars"
                    k += 1
                    big = toks[k + 1] if k + 1 < len(toks) and _BIG.match(toks[k + 1][0].lower()) and text[toks[k][1][1]:toks[k + 1][1][0]].isspace() else None
                    said = [p for w in n or () for p in split(w)]
                    out.append((toks[k][0], (span[0], toks[k][1][1]), said + (ws if not big else []) if n else None))
                    if big:                                     # "$2 million": two million dollars
                        k += 1
                        out.append((big[0], big[1], split(self.SHORT.get(big[0].lower(), big[0])) + ws))
                else:
                    out.append((t, span, ws or None))
            elif t.lower() in self.SHORT and (text[span[1]:span[1] + 1] == "." or t.lower() not in self.WORDS):
                out.append((t, span, split(self.SHORT[t.lower()])))
            else:
                out.append((t, span, [t.lower()]))
            k += 1
        return out

    def _said(self, word: str, before: str, after: str) -> list[str]:
        r = self.say(word, before, after)
        return [r] if isinstance(r, str) else list(r or ())

    @functools.lru_cache(maxsize=20000)
    def _ways(self, word: str, before: str, after: str) -> tuple[str, ...]:
        own = respelled(self.lang, word.lower().replace("’", "'"))
        r = [x for v in own for x in ([v[1:]] if v[0] == "/" else self._said(v, before, after))] or self._said(word, before, after)
        r = [r] if isinstance(r, str) else list(r or ())
        if not any(r):                      # a letter the language does not use ("õ"): without its accent
            plain = "".join(c for c in unicodedata.normalize("NFD", word) if unicodedata.category(c) != "Mn")
            if plain and plain not in (word, unicodedata.normalize("NFD", word)):
                return self._ways(plain, before, after)
        return tuple(x for x in r if x)[: self.WAYS]

    def _word(self, parts: list[str], shown: str, span, before: str, after: str, dropped: list[str]) -> C.W | None:
        words = []
        for k, p in enumerate(parts):
            ways = self._ways(p, parts[k - 1] if k else before, parts[k + 1] if k + 1 < len(parts) else after)
            if not ways:
                return None
            w = word_from_ipa(ways[0], shown, span, dotted=True, stress=False, dropped=dropped)
            if not w.phones:
                return None
            for v in ways[1:]:
                a = word_from_ipa(v, shown, span, dotted=True, stress=False, dropped=dropped)
                if a.phones:
                    C.add_word_variant(w, [q.ipa for q in a.phones], C.P_COMMON)
            words.append(w)
        out = words[0]
        for w in words[1:]:
            k = len(out.phones)
            out.phones += w.phones
            out.syls += [(a + k, b + k, s) for a, b, s in w.syls]
        return out

    def __call__(self, text: str) -> Reference:
        shown = unicodedata.normalize("NFC", text)
        warnings, dropped, items = [], [], []
        shout = shouted(shown)
        for t, span, parts in self._tokens(shown):
            if parts == [t.lower()] and not shout and len(t) < 7 and t.isascii() and t.isalpha() and t.isupper() \
                    and _CLUMP.match(t):                        # "RSPCA" is spelled
                own = LETTERS.get(self.lang, "a b c d e f g h i j k l m n o p q r s t u v w x y z").split()
                parts = [own[ord(c) - 65] for c in t]
            if parts:
                items.append((t if t.strip() else shown[span[0]:span[1]], span, parts))
            else:
                warnings.append(f"no_pron:{t}")
        words = []
        for k, (t, span, parts) in enumerate(items):
            before = items[k - 1][2][-1] if k else ""
            after = items[k + 1][2][0] if k + 1 < len(items) else ""
            w = self._word(parts, t, span, before, after, dropped)
            if w is None:
                warnings.append(f"no_pron:{t}")
            else:
                words.append(w)
        for c in dict.fromkeys(dropped):
            warnings.append(f"ipa_dropped:{c}")
        if not words:
            raise ValueError(f"no scorable word in {text[:60]!r}")
        ref = C.assemble(self.lang, shown, words, warnings)
        ref.validate()
        return ref
