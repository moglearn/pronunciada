"""Standard Hungarian of Budapest.

The spelling writes the sounds of each part of a word; speech joins them. The rules here read the
letter groups and their doubled forms (ssz, ggy), then do what speech does where consonants meet:
voicing follows the last one, t d n l melt with j, t d gy with s sz z, the hissing sounds become
alike, long consonants are short beside another consonant.
"""
from __future__ import annotations

import functools
import re

from ._bg_codes import codes
from ._loan import roman
from ._respelled import respelled
from ._rules import RuleG2P, shouted
from .ipa import VOWELS

VOWEL = "aáeéiíoóöőuúüű"
LETTERS = {
    "dzs": "d͡ʒ", "sz": "s", "zs": "ʒ", "cs": "t͡ʃ", "gy": "ɟ", "ny": "ɲ", "ty": "c", "ly": "j", "dz": "d͡z",
    "ch": "x", "a": "ɒ", "á": "aː", "e": "ɛ", "é": "eː", "i": "i", "í": "iː", "o": "o", "ó": "oː", "ö": "ø",
    "ő": "øː", "u": "u", "ú": "uː", "ü": "y", "ű": "yː", "b": "b", "c": "t͡s", "d": "d", "f": "f", "g": "g",
    "h": "h", "j": "j", "k": "k", "l": "l", "m": "m", "n": "n", "p": "p", "r": "r", "s": "ʃ", "t": "t", "v": "v",
    "z": "z", "y": "i",
}
DOUBLED = {"ddzs": "d͡ʒ", "ssz": "s", "zzs": "ʒ", "ccs": "t͡ʃ", "ggy": "ɟ", "nny": "ɲ", "tty": "c", "lly": "j"}
# "-" where two parts of a word meet and the letters across the seam are not one group
SEAM = [(r"z(?=sz|s[áé]g)", "z-"), (r"(?<=orszá)g(?=gy)", "g-"),
        (r"^((?:leg)?meg|leg)(?=gy[aáőuúü])", r"\1-"), (r"(?<=ví|há)z(?=s)", "z-"), (r"cs(?=z)", "c-s")]
FOREIGN = [("sch", "s"), ("tch", "cs"),
           ("qu", "kv"), ("q", "k"), ("x", "ksz"), ("w", "v"), ("ä", "e"), ("ß", "sz"), ("ã", "a"), ("à", "a"),
           ("è", "e"), ("ê", "e"), ("ë", "e"), ("ï", "i"), ("ì", "i"), ("ò", "o"), ("ô", "o"), ("õ", "ő"), ("û", "ű"),
           ("ñ", "ny"), ("š", "s"), ("ž", "zs"), ("č", "cs"), ("ć", "cs"), ("ç", "sz"), ("ø", "ö"), ("å", "o"), ("æ", "e"),
           ("ł", "l"), ("ț", "c"), ("ș", "s"), ("ă", "a"), ("â", "a"), ("î", "i")]
VOICED = {"p": "b", "t": "d", "k": "g", "c": "ɟ", "s": "z", "ʃ": "ʒ", "f": "v", "t͡s": "d͡z", "t͡ʃ": "d͡ʒ", "x": "x", "h": "h"}
VOICELESS = {b: a for a, b in VOICED.items() if a != b}
HISS = {"s", "z", "ʃ", "ʒ"}
MELT_J = {"t": "c", "c": "c", "d": "ɟ", "ɟ": "ɟ", "n": "ɲ", "ɲ": "ɲ", "l": "j"}
MELT_S = {"ʃ": ("t", "t͡ʃ"), "s": ("t", "t͡s"), "t͡s": ("t", "t͡s"), "t͡ʃ": ("t", "t͡ʃ"),
          "z": ("d", "d͡z"), "ʒ": ("d", "d͡ʒ"), "d͡z": ("d", "d͡z"), "d͡ʒ": ("d", "d͡ʒ")}
# the usual reading first, then what else natives say
SOUND = {
    "ɒ": ("ɒ", "ɔ", "ɑ", "a"), "ɛ": ("ɛ", "æ"), "ø": ("ø", "œ"), "iː": ("iː", "i"), "uː": ("uː", "u"), "yː": ("yː", "y"),
    "eː": ("eː", "e", "e͡j"), "øː": ("øː", "yː", "œ", "ø"), "oː": ("oː", "o"),
    "ɟ": ("ɟ", "d͡j", "j"), "c": ("c", "t͡j", "k"), "ɲ": ("ɲ", "n͡j"),
}
# names and loans said their own way; also with an ending
NAMES = {
    "alonso": "alonszó", "bowl": "ból", "bowling": "bóling", "casablanca": "kaszablanka", "choice": "csojsz", "city": "sziti", "daniel": "deniel", "drew": "drú", "excalibur": "ekszkalibur",
    "gettysburg": "getiszburg", "glück": "glükk", "jaime": "hájme", "lily": "lili", "nigel": "najdzsel", "philadelphia": "filadelfia", "shakespeare": "sékszpír",
    "teen": "tín", "team": "tím", "william": "viliam", "smart": "szmárt", "weekend": "víkend", "show": "só", "shop": "sop", "design": "dizájn", "email": "ímél", "e-mail": "ímél",
    "anderson": "enderszon", "angeles": "andzselesz", "arias": "áriász", "boston": "boszton",
    "chambers": "csémbersz", "charles": "csárlsz", "chicago": "csikágó", "chile": "csíle", "disney": "diznej", "facebook": "fészbuk",
    "francisco": "franciszkó", "george": "dzsordzs", "google": "gúgel", "iphone": "ájfon", "jack": "dzsek", "james": "dzsémsz",
    "jerry": "dzseri", "jobs": "dzsobsz", "joe": "dzsó", "john": "dzson", "jon": "dzson", "jones": "dzsónsz",
    "las": "lasz", "los": "losz", "louis": "luisz", "michael": "májkl", "microsoft": "májkroszoft", "new": "nyú",
    "nelson": "nelszon", "online": "onlájn", "peter": "píter", "san": "szan", "santa": "szanta", "service": "szörvisz", "services": "szörviszisz",
    "smith": "szmit", "star": "sztár", "steve": "sztív", "stewart": "sztúárt", "stone": "szton", "street": "sztrít",
    "sydney": "szidni", "texas": "tekszasz", "times": "tájmsz", "twitter": "tviter", "vilnius": "vilniusz",
    "washington": "vasington", "web": "veb", "wikipedia": "vikipédia", "youtube": "jutyúb", "zoom": "zúm",
}
# letter groups of names, only where Hungarian parts do not meet: láthat, meghal, kaphat, városháza keep their h
GROUPS = [(re.compile(a), b) for a, b in (
    ("^sh|sh$|(?<=[ai])sh(?=[bdfgklmnprt])", "s"), ("^ph|ph$|(?<=so|ra)ph(?=[aeio])", "f"), ("^th|th$|(?<=tó|vá|su)th(?=[bcfnr])", "t"),
    ("^gh|gh$", "g"), ("^cz|cz$", "c"), ("^ch(?=[aeiou])", "cs"), ("^ch", "k"), ("^wh", "v"), ("(?<=[aeiou])ck", "kk"))]
# c is [k] in foreign words: before t, at the end after i, and in names that begin so
HARD_C = re.compile("c(?=t)|(?<=i)c$|^c(?=[lr]|o(?!mb)|a[lnprst])|(?<=s)c(?=[ao])")

LETTER = dict(zip("aábcdeéfghiíjklmnoóöőpqrstuúüűvwxyz",
                  "a á bé cé dé e é ef gé há i í jé ká el em en o ó ö ő pé kú er es té u ú ü ű vé duplavé iksz ipszilon zé".split()))
SPELL = {"usa": "usa", "eu": "eu", "gps": "dzsí pí esz", "bbc": "bí bí szí", "cnn": "szí en en", "nba": "en bí éj",
         "fbi": "ef bí áj", "cia": "szí áj éj", "nato": "nátó", "nasa": "nasza", "ansa": "ansza", "unesco": "uneszkó",
         "usaf": "jú esz éj ef", "mr": "miszter", "mrs": "misziz", "hiv": "hiv", "abc": "ábécé"}
UNITS = {"km/h": "kilométer per óra", "km/s": "kilométer per másodperc", "m/s": "méter per másodperc",
         "km²": "négyzet kilométer", "km2": "négyzet kilométer", "m²": "négyzet méter", "m2": "négyzet méter",
         "cm²": "négyzet centiméter", "cm2": "négyzet centiméter", "km³": "köb kilométer", "km3": "köb kilométer",
         "m³": "köb méter", "m3": "köb méter", "cm³": "köb centiméter", "cm3": "köb centiméter"}
ORDINAL = {
    "nulla": "nulladik", "egy": "egyedik", "kettő": "kettedik", "két": "kettedik", "három": "harmadik", "négy": "negyedik",
    "öt": "ötödik", "hat": "hatodik", "hét": "hetedik", "nyolc": "nyolcadik", "kilenc": "kilencedik", "tíz": "tizedik",
    "húsz": "huszadik", "harminc": "harmincadik", "negyven": "negyvenedik", "ötven": "ötvenedik", "hatvan": "hatvanadik",
    "hetven": "hetvenedik", "nyolcvan": "nyolcvanadik", "kilencven": "kilencvenedik", "száz": "századik", "ezer": "ezredik",
    "millió": "milliomodik", "milliárd": "milliárdodik",
}
WITH_S = {"kettő": "kette", "három": "hárma", "négy": "négye", "hét": "hete", "ezer": "ezre", "tíz": "tíze", "húsz": "húsza"}    # 3-as, 1000-es
MONTH = "január február március április május június július augusztus szeptember október november december".split()


@functools.lru_cache(maxsize=20000)
def letters(word: str) -> tuple[str, ...]:
    """The sounds of the letters, a long consonant as two, "-" kept at a seam."""
    w = word
    for n in range(min(len(w), 12), 2, -1):
        if w[:n] in NAMES and (n == len(w) or n > 3):
            w = NAMES[w[:n]] + w[n:]
            break
    for a, b in GROUPS:
        w = a.sub(b, w)
    w = HARD_C.sub("k", w)
    for a, b in FOREIGN:
        w = w.replace(a, b)
    for a, b in SEAM:
        w = re.sub(a, b, w)
    out, i = [], 0
    while i < len(w):
        for n in (4, 3):
            if w[i:i + n] in DOUBLED:
                s = DOUBLED[w[i:i + n]]
                out += [s[0], s] if "͡" in s else [s, s]
                i += n
                break
        else:
            for n in (3, 2, 1):
                if w[i:i + n] in LETTERS:
                    s = LETTERS[w[i:i + n]]
                    if s == "d͡z" and 0 < i and i + n < len(w) and w[i - 1] in VOWEL and w[i + n] in VOWEL:
                        out.append("d")                 # edző, bodza: always long
                    if "͡" in s and out and out[-1] == s:
                        out[-1] = s[0]
                    out.append(s)
                    i += n
                    break
            else:
                if w[i] == "-":
                    out.append("-")
                i += 1
    return tuple(out)


def vowel(s: str) -> bool:
    return s[0] in "ɒaɛeioøuy"


def join(s: list[str]) -> list[str]:
    """What speech does where consonants meet."""
    s = [x for x in s if x != "-"]
    for i in range(len(s) - 2, -1, -1):                 # voicing follows the last consonant; v does not lead
        a, b = s[i], s[i + 1]
        if a in VOICED and a not in "hx" and b in VOICELESS and b != "v":
            s[i] = VOICED[a]
        elif a in VOICELESS and b in VOICED:
            s[i] = VOICELESS[a]
    s = [x for i, x in enumerate(s) if not (s[i + 1:i + 3] == [x, "j"] and x in MELT_J)]     # kelljen
    i = 0
    while i < len(s) - 1:
        a, b = s[i], s[i + 1]
        if b == "j" and a in MELT_J:
            s[i:i + 2] = [MELT_J[a]] * 2
        elif a in "tdcɟ" and b in MELT_S:
            s[i:i + 2] = MELT_S[b]
        elif a in HISS and b in HISS and a != b and (b in "ʃʒ" or a in "sz"):
            s[i] = b
        elif a in "td" and b in "cɟ" or a == "n" and b in "cɟɲ":
            s[i] = "ɲ" if a == "n" else b
        i += 1
    for i in range(len(s) - 2, -1, -1):
        if s[i] == "n" and s[i + 1] in ("c", "ɟ"):
            s[i] = "ɲ"
    out = []
    for i, x in enumerate(s):                           # a long consonant is short beside another
        if out and not vowel(x) and (out[-1] == x or "͡" in x and out[-1] == x[0]):
            before = len(out) > 1 and not vowel(out[-2])
            nxt = s[i + 1] if i + 1 < len(s) else "ɒ"
            if before or not vowel(nxt) and nxt != "h":
                out[-1] = x
                continue
        out.append(x)
    return out


class Hungarian(RuleG2P):
    lang = "hu"
    COUNT = ("0 nulla;1 egy;2 kettő;3 három;4 négy;5 öt;6 hat;7 hét;8 nyolc;9 kilenc;10 tíz, tizen >;20 húsz, huszon >;"
             "30 harminc;40 negyven;50 ötven;60 hatvan;70 hetven;80 nyolcvan;90 kilencven;100 száz;200 < száz;1000 ezer;"
             "2000 < ezer;1000000 egy millió;2000000 < millió;1000000000 egy milliárd;2000000000 < milliárd")
    SIGN = {"£": "font", "¥": "jen", "+": "plusz", "=": "egyenlő", "&": "és"}
    UNIT = {"g": "gramm", "mg": "milligramm", "l": "liter", "dl": "deciliter", "ml": "milliliter", "Ft": "forint",
            "perc": "perc", "mp": "másodperc", "Hz": "herc", "GHz": "gigaherc", "MHz": "megaherc", "GB": "gigabájt",
            "MB": "megabájt", "kW": "kilovatt", "db": "darab"}
    SHORT = {"db": "darab", "ill": "illetve", "ún": "úgynevezett", "kb": "körülbelül", "prof": "professzor", "id": "idősebb", "ifj": "ifjabb",
             "u": "utca", "sz": "század", "vö": "vesd össze", "max": "maximum", "min": "minimum", "st": "szent"}
    WORDS = frozenset(("id", "ill", "u", "sz", "max", "min"))

    # ------------------------------------------------------------------ text
    def number(self, digits: str) -> list[str] | None:
        if re.fullmatch(r"[1-9]\d{0,2},\d00", digits):                 # 100,000 with the English comma
            digits = digits.replace(",", "")
        if re.fullmatch(r"([01]?\d|2[0-4])\.[0-5]\d", digits):          # 11.30 is a time
            h, m = digits.split(".")
            return super().number(h) + (super().number(m) if m != "00" else [])
        out = super().number(digits)
        for i, w in enumerate(out[:-1]):
            if w == "kettő" and out[i + 1] != "egész":
                out[i] = "két"
        m = re.fullmatch(r"[^,]*,(\d{1,3})|\d+\.\d", digits)
        if m:                                                           # 3,5: három egész öt tized
            out.append(("tized", "század", "ezred")[len(m.group(1) or "5") - 1])
        return out

    def _tokens(self, text):
        # units with a sign or a digit in them stand apart from the number and the words
        units = [(m.group(2), m.span(2)) for m in re.finditer(r"(\d ?)(k?m/[hs]|[kc]?m[²2³3])(?!\w)", text)]
        for t, (a, b) in units:
            text = text[:a] + " " * (b - a) + text[b:]
        out, toks, k = [], super()._tokens(text), 0
        shout = shouted(text)
        while k < len(toks):
            t, span, parts = toks[k]
            raw, rest = text[slice(*span)], text[span[1]:]
            if raw[0].isalpha() and parts == [t.lower()]:
                one = {"I": "első", "V": "ötödik", "X": "tizedik"}.get(raw)
                before = out[-1][0].lower() if out else ""
                if re.fullmatch("[XVI]+", raw) and re.match(r"apoll[oó]$", before):
                    one = " ".join(self.number(str(roman(raw))))
                elif not (re.match(r"\. \w", rest) or re.match(r"\.,? ", rest) and re.search(r"\b[IVX]+\. \w", rest[:40])):
                    one = None
                parts = one.split() if one else parts if respelled("hu", t.lower()) else [
                    q for p in re.split("[-‐‑–]", raw) if p for q in ([p.lower()] if shout else spelled(p))]
            elif raw[0].isdigit() and parts and "," in raw and re.match(r" (?:millió|milliárd|billió|ezer)", rest):
                parts = [p for p in parts if p not in ("tized", "század", "ezred")]             # 2,3 milliárd
            elif raw[0].isdigit() and parts and "," not in raw:
                if parts[-1] == "tized" and rest.startswith("."):                                   # 1.1. ábra
                    parts = parts[:-1]
                end = re.match(r"-(j?e|a|j?[áé]n|[ae]i|i|j?[áé][a-zöő]+)\b", rest)
                if end and int(re.sub(r"\D", "", raw)) < 1000 or re.match(r"-?ik\b", rest):        # 5-én, 3-a
                    o = {"egy": "első", "kettő": "második"}.get(parts[0] if len(parts) == 1 else "") or ordinal(parts[-1])
                    e = end.group(1) if end else ""
                    parts = parts[:-1] + [("else" if o == "első" and e[:1] in "jeé" and e != "i" else o) + e.lstrip("j") if e else o]
                    if parts[-1].startswith("elsee"):
                        parts[-1] = "elseje"
                    elif parts[-1].startswith("elseé"):
                        parts[-1] = "elsej" + parts[-1][4:]
                    span, k = (span[0], toks[k + 1][1][1]), k + 1
                    t = text[slice(*span)]
                elif re.match(r"\. ?(?=$|[^\w\s]|[a-záéíóöőúüű])", rest) and int(re.sub(r"\D", "", raw)) < 1000 and \
                        (re.match(r"\. ?[a-z]", rest) or out and out[-1][2] and out[-1][2][-1] in MONTH):
                    if out and out[-1][2] and out[-1][2][-1] in MONTH:                              # május 5.
                        o = {"egy": "elsej", "kettő": "második"}.get(parts[0] if len(parts) == 1 else "") or ordinal(parts[-1])
                        parts = parts[:-1] + [o + ("a" if re.search("[ao]dik$", o) else "e")]
                    else:                                                                           # 19. század
                        parts = ["első"] if parts == ["egy"] else ["második"] if parts == ["kettő"] else parts[:-1] + [ordinal(parts[-1])]
                elif re.match(r"\.,? (?:és |vagy |illetve )?\d{1,2}\. ?[a-záéíóöőúüű]", rest) and len(raw) < 3:       # 1., 2. és 3. hely
                    parts = ["első"] if parts == ["egy"] else ["második"] if parts == ["kettő"] else parts[:-1] + [ordinal(parts[-1])]
                elif re.match(r"-[aeoö]s", rest) and parts[-1] in WITH_S:                           # 3-as, 1000-es
                    n = toks[k + 1]
                    parts = parts[:-1] + [WITH_S[parts[-1]] + n[0].lower()[1:]]
                    span, k = (span[0], n[1][1]), k + 1
                    t = text[slice(*span)]
                elif parts[-1] == "kettő" and re.match(r" (?!(?:és|a|az|között|óta|után|előtt|vagy|illetve|is|volt|de|ha|sem|meg|körül|felé|"
                                                       r"múlva|közül|ellen|százalék\w*)\b)[a-záéíóöőúüű]", rest) and not (
                        re.fullmatch(r"(?:1\d|20)\d\d", raw) and re.match(r" (?:nyar|tav|ősz|tel|elej|vég|köz|júl|jún|jan|feb|már|ápr|máj|aug|szep|okt|"
                                                                         r"nov|dec)", rest)):                # 2 ember, but 2012 nyarán
                    parts = parts[:-1] + ["két"]
            out.append((t, span, parts))
            k += 1
        out = sorted(out + [(t, s, UNITS[t].split()) for t, s in units], key=lambda z: z[1])
        return codes(out, text, LETTER | {"www": "vé"}, small="s", said={"x-ray": "eksz réj"}, dot="pont", fraction=self.fraction, lone=True,
                     ordinal=lambda n: ["első"] if n == 1 else ["második"] if n == 2 else (w := self.number(str(n)))[:-1] + [ordinal(w[-1])])

    @staticmethod
    def fraction(n: int, d: int, whole: bool) -> str | None:
        part = {3: "harmad", 4: "negyed", 5: "ötöd", 6: "hatod", 7: "heted", 8: "nyolcad", 9: "kilenced", 10: "tized"}.get(d)
        if d == 2 or not part or n > 9:
            return ("és fél" if whole else "fél") if d == 2 else None
        count = (0, "egy", "két", "három", "négy", "öt", "hat", "hét", "nyolc", "kilenc")
        return ("és " if whole else "") + f"{count[n]} {part}"

    # ------------------------------------------------------------------ sounds

    def say(self, word: str, before: str = "", after: str = "") -> list[str]:
        w = re.sub("['’ʼ`´]", "", word)
        nxt = (letters(after) or ("",))[0] if after else ""
        s = self.sounds(join(list(letters(w))), nxt)
        if w == "egy" and (not nxt or vowel(nxt)):      # long, but often said short
            s.append(("(ɟ)",))
        elif w.startswith("miért"):                     # often [meːrt]
            s[1] = ("(i)",)
        return ways(s)

    def sounds(self, s: list[str], nxt: str) -> list:
        out = []
        for i, x in enumerate(s):
            p, y = s[i - 1] if i else "", s[i + 1] if i + 1 < len(s) else ""
            o = SOUND.get(x, (x,))
            if x == "n" and y in ("k", "g"):
                o = ("ŋ", "n")
            elif x == "n" and y in ("b", "p", "m"):
                o = ("m", "n")
            elif x == "eː" and y in ("ʃ", "s"):         # és, -ség: close to [iː]
                o = ("eː", "iː", "e", "e͡j")
            elif x == "l" and y and p and vowel(p) and not vowel(y) and y != "l":
                o = ("(l)",)                            # volt, föld: often only a longer vowel
            elif x == "ɲ" and y and not vowel(y) and y != "ɲ":
                o = ("ɲ", "n")
            elif x == "h" and not y:
                o = ("(h)",)
            elif x == "ɟ" and not y:                    # egy tudós [ɛtː-], egy darab [ɛdː-]
                hard = nxt in VOICED and nxt != "h"
                o = ("ɟ", "c", "t", "d͡j") if hard else ("ɟ", "d͡j", "d", "j") if nxt in VOICELESS else ("ɟ", "d͡j", "j", "c")
            elif x == "ɛ" and y == "l":                 # the most open one: el-, -el
                o = ("ɛ", "æ", "a")
            elif not y and nxt:
                if x == "n" and nxt in "bpmkg":
                    o = ("n", "m" if nxt in "bpm" else "ŋ")
                elif x in VOICED and nxt in VOICELESS and nxt != "v":
                    o = (x, VOICED[x])
                elif x in VOICELESS and nxt in VOICED:
                    o = (x, VOICELESS[x])
            out.append(o)
            if x in ("i", "iː") and y and vowel(y):         # a glide between i and a vowel: fiú, miatt
                out.append(("(j)",))
        return out


def ordinal(word: str) -> str:
    return ORDINAL.get(word) or next((word[:-len(a)] + b for a, b in ORDINAL.items() if word.endswith(a)), word)


def spelled(raw: str) -> list[str]:
    """An abbreviation as the names of its letters, any other word as it is."""
    low = raw.lower()
    if low in SPELL and raw[0].isupper():
        return SPELL[low].split()
    if raw.isupper() and len(raw) > 1:
        if re.fullmatch("I{2,3}|IV|VI{0,3}|IX|XI{0,3}|XIV|XVI{0,3}|XIX|XXI?", raw):
            n = [dict(I=1, V=5, X=10)[c] for c in raw]
            v = sum(-a if a < b else a for a, b in zip(n, n[1:] + [0]))
            tens, one = ["", "tizen", "huszon"][v // 10], ["", *list(ORDINAL)[1:3], *list(ORDINAL)[4:11]][v % 10]
            return ["második"] if v == 2 else [tens + ordinal(one)] if one else [("tizedik", "huszadik")[v // 10 - 1]]
        if len(raw) <= 3 and not re.fullmatch(f"[^{VOWEL}]?[{VOWEL}][^{VOWEL}][{VOWEL}]", low) or not re.search(f"[{VOWEL}]", low) \
                or re.search(f"^(?!st|sp|sk)[^{VOWEL}]{{3}}|[^{VOWEL}]{{4}}|^[^{VOWEL}]?[{VOWEL}][^{VOWEL}]{{3}}(?<!sz)(?<!cs)(?<!gy)$", low):
            return [LETTER.get(c, c) for c in low]
    return [low]


def ways(sounds: list) -> list[str]:
    """The k-th choice of every sound, for k = 0, 1, ... A syllable starts at a vowel or the one consonant before it."""
    out = []
    first = [x[0].strip("(")[:1] in VOWELS for x in sounds]
    for k in range(max(map(len, sounds), default=0)):
        s = ""
        for i, x in enumerate(sounds):
            if any(first[:i]) and (first[i] and first[i - 1] or not first[i] and i + 1 < len(sounds) and first[i + 1]):
                s += "."
            s += x[k] if k < len(x) else x[0]
        out.append(s)
    return out


def build() -> Hungarian:
    return Hungarian()
