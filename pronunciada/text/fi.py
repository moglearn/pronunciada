"""Standard Finnish, read aloud with care (yleiskieli).

One letter is one sound and a doubled letter is a long one; length tells words apart, so it is kept
everywhere. The rules add what the spelling leaves out: diphthongs against vowels that belong to two
syllables, nk and ng, the glide between i and a vowel, n before a lip consonant, the longer first
consonant after words that end in a lost consonant, and the letters of loanwords.
"""
from __future__ import annotations

import re

from ._bg_codes import codes
from ._loan import roman
from ._respelled import respelled
from ._rules import RuleG2P, shouted
from .ipa import VOWELS

VOWEL = "aeiouyäöå"
SOUND = {                       # the usual sound first, then what else natives say
    "a": ("ɑ", "a"), "e": ("e", "ɛ"), "i": ("i",), "o": ("o", "ɔ"), "u": ("u",), "y": ("y",), "ä": ("æ", "a"), "ö": ("ø", "œ"),
    "å": ("oː", "o"), "b": ("b", "p"), "d": ("d", "ɾ"), "f": ("f",), "g": ("g", "k"), "h": ("h",), "j": ("j",), "k": ("k",),
    "l": ("l",), "m": ("m",), "n": ("n",), "p": ("p",), "r": ("r",), "s": ("s",), "š": ("ʃ", "s"), "ž": ("ʒ", "ʃ"),
    "t": ("t",), "v": ("ʋ", "v"),
}
# the second half of a diphthong in i, u, y: heard as a vowel or a glide, often no higher than [e] or [o]
HALF = {"i": ("i", "j", "e"), "u": ("u", "w", "o"), "y": ("y", "w", "u")}
# these three start high and open; there is often a glide between the halves
OPENING = {"ie": (("i", "i͡j"), ("e", "ɛ")), "uo": (("u", "u͡w", "o"), ("o", "ɑ", "a")), "yö": (("y", "y͡j", "u", "j"), ("ø", "œ"))}
FOREIGN = [("sch", "š"), ("tch", "tš"), ("ch", "tš"), ("ck", "kk"), ("ph", "f"), ("th", "t"), ("qu", "kv"), ("q", "k"),
           ("x", "ks"), ("zz", "ts"), ("z", "ts"), ("w", "v"), ("ü", "y"), ("õ", "ö"), ("ø", "ö"), ("æ", "ä"), ("é", "e"), ("è", "e"),
           ("ê", "e"), ("ë", "e"), ("á", "a"), ("à", "a"), ("â", "a"), ("ã", "a"), ("í", "i"), ("î", "i"), ("ï", "i"), ("ó", "o"),
           ("ò", "o"), ("ô", "o"), ("ú", "u"), ("ñ", "nj"), ("ç", "s"), ("č", "tš"), ("ß", "ss"), ("ł", "l")]
# names and loans said their own way; also with an ending
NAMES = {
    "charles": "tšaarls", "chicago": "šikaago", "chile": "tšile", "disney": "disni", "facebook": "feisbuk",
    "e-mail": "iimeil", "email": "iimeil", "iphone": "aifoun", "jerry": "džerri", "york": "jork", "george": "džoodž", "google": "guugl", "james": "džeims", "joe": "džou", "john": "džon", "jon": "džon",
    "microsoft": "maikrosoft", "michael": "maikel", "mike": "maik", "new": "njuu", "online": "onlain", "peter": "piiter",
    "show": "šou", "smith": "smit", "steve": "stiiv", "twitter": "tvitter", "washington": "vošington", "youtube": "jutjuub",
    "zoom": "tsuum", "gourmet": "gurmee", "hershey": "herši",
}
UNITS = {"km/h": "kilometriä tunnissa", "km/s": "kilometriä sekunnissa", "m/s": "metriä sekunnissa",
         "km²": "neliö kilometriä", "km2": "neliö kilometriä", "m²": "neliö metriä", "m2": "neliö metriä",
         "cm²": "neliö senttimetriä", "cm2": "neliö senttimetriä", "mm²": "neliö millimetriä", "mm2": "neliö millimetriä", "km³": "kuutio kilometriä", "km3": "kuutio kilometriä",
         "m³": "kuutio metriä", "m3": "kuutio metriä", "cm³": "kuutio senttimetriä", "cm3": "kuutio senttimetriä"}
ORDINAL = {
    "nolla": "nollas", "yksi": "yhdes", "kaksi": "kahdes", "kolme": "kolmas", "neljä": "neljäs", "viisi": "viides",
    "kuusi": "kuudes", "seitsemän": "seitsemäs", "kahdeksan": "kahdeksas", "yhdeksän": "yhdeksäs", "kymmenen": "kymmenes",
    "kymmentä": "kymmenes", "sata": "sadas", "sataa": "sadas", "tuhat": "tuhannes", "tuhatta": "tuhannes",
}
# the numerals in the cases: weak stem, stem before -een and -na, ordinal stem
STEMS = {"nolla": ("nolla", "nolla"), "yksi": ("yhde", "yhte"), "kaksi": ("kahde", "kahte"), "kolme": ("kolme", "kolme"),
         "neljä": ("neljä", "neljä"), "viisi": ("viide", "viite"), "kuusi": ("kuude", "kuute"), "seitsemän": ("seitsemä", "seitsemä"),
         "kahdeksan": ("kahdeksa", "kahdeksa"), "yhdeksän": ("yhdeksä", "yhdeksä"), "kymmenen": ("kymmene", "kymmene"),
         "kymmentä": ("kymmene", "kymmene"), "sata": ("sada", "sata"), "sataa": ("sada", "sata"), "tuhat": ("tuhanne", "tuhante"),
         "tuhatta": ("tuhanne", "tuhante"), "miljoona": ("miljoona", "miljoona"), "miljoonaa": ("miljoona", "miljoona"),
         "miljardi": ("miljardi", "miljardi"), "miljardia": ("miljardi", "miljardi")}
PARTITIVE = {"yksi": "yhtä", "kaksi": "kahta", "kolme": "kolmea", "neljä": "neljää", "viisi": "viittä", "kuusi": "kuutta",
             "seitsemän": "seitsemää", "kahdeksan": "kahdeksaa", "yhdeksän": "yhdeksää", "kymmenen": "kymmentä", "sata": "sataa",
             "tuhat": "tuhatta", "miljoona": "miljoonaa", "miljardi": "miljardia"}
# the case of a noun after a number: the nouns that are counted most, then endings that are clear in any word
COUNTED = (r"(?:(?:kilo|milli|sentti|neliö|kuutio)*metri|maili|jala|jalka|tuuma|vuode|vuote|tunni|tunti|minuuti|minuutti|sekunni|"
           r"sekunti|kuukaude|kuukaute|päivä|viiko|viikko|prosenti|prosentti|astee|miljoona|miljardi|dollari|euro|henge|henke|ihmise|"
           r"hehtaari|barreli|litra|kilo|gramma|jaardi|maa|pistee|maali|punna|punta|naula|kerra|kerta|tuhanne|asukkaa|henkilö|"
           r"kruunu|markka|marka|osa|vuotiaa|sivu|kappalee|työntekijä|opiskelija|matkustaja)")
CASES = [(re.compile(a), b) for a, b in (
    (rf"(?!niin$)(?:{COUNTED}[aäe]?|\w+eesee|\w+uusee|\w*(?:ii|oo|uu|yy)|maaha)n$(?<!vuoden)(?<!tuhannen)", "?"),    # see case_of
    (r"(?:vuoden|tuhannen|\w+(?:isen|imman|immän))$", "n"), (r"\w+ss[aä]$", "ssa"), (r"\w+ll[aä]$", "lla"), (r"\w\w+lle$", "lle"),
    (r"(?!(?:kiel|tuul|puol|huul|miel|niel|nuol)t)\w+[aeiouyäö]lt[aä]$", "lta"), (r"(?!yksi$|kaksi$)\w+ksi$", "ksi"),
    (rf"{COUNTED}st[aä]$", "sta"), (rf"{COUNTED}n[aä]$", "na"))]
# a number after one of these is a year, a name or a label and stays as it is
LABEL = re.compile(r"vuo(nna|nn|den|desta|teen|sien|sina|sista|delta|delle|si)\w*$|(numero|nro|kello|klo|tyypin|luokan|kategorian|kanava|sivu|"
                   r"kohta|formula|apollo|versio|luku|luvun|artikla|huone|linja|bussi|covid)\w*$")
LETTER = dict(zip("abcdefghijklmnopqrstuvwxyzåäö",
                  "aa bee see dee ee äf gee hoo ii jii koo äl äm än oo pee kuu är äs tee uu vee vee äks yy tset ruotsalainenoo ää öö".split()))


class Finnish(RuleG2P):
    lang = "fi"
    COUNT = ("0 nolla;1 yksi;2 kaksi;3 kolme;4 neljä;5 viisi;6 kuusi;7 seitsemän;8 kahdeksan;9 yhdeksän;10 kymmenen, > toista;"
             "20 < kymmentä;100 sata;200 < sataa;1000 tuhat;2000 < tuhatta;1000000 miljoona;2000000 < miljoonaa;"
             "1000000000 miljardi;2000000000 < miljardia")
    SIGN = {"£": "puntaa", "¥": "jeniä", "+": "plus", "=": "on yhtä kuin", "&": "ja"}
    UNIT = {"g": "grammaa", "mg": "milligrammaa", "l": "litraa", "dl": "desilitraa", "ml": "millilitraa", "h": "tuntia",
            "min": "minuuttia", "s": "sekuntia", "kpl": "kappaletta", "v": "vuotta", "Hz": "hertsiä", "GHz": "gigahertsiä",
            "MHz": "megahertsiä", "GB": "gigatavua", "MB": "megatavua", "kW": "kilovattia", "mrd": "miljardia", "milj": "miljoonaa"}
    SHORT = {"esim": "esimerkiksi", "jne": "ja niin edelleen", "mm": "muun muassa", "ns": "niin sanottu", "klo": "kello",
             "ym": "ynnä muuta", "yms": "ynnä muuta sellaista", "tri": "tohtori", "prof": "professori", "ks": "katso",
             "vrt": "vertaa", "nro": "numero", "puh": "puhelin", "eaa": "ennen ajanlaskun alkua", "ts": "toisin sanoen",
             "st": "saint", "dr": "tohtori", "ekr": "ennen kristusta", "jkr": "jälkeen kristuksen",
             "vs": "vastaan"}
    WORDS = frozenset(("vs",))

    # ------------------------------------------------------------------ text
    def number(self, digits: str) -> list[str] | None:
        if re.fullmatch(r"([01]?\d|2[0-4])\.[0-5]\d", digits):          # 11.30 is a time
            h, m = digits.split(".")
            return super().number(h) + (super().number(m) if m != "00" else [])
        return super().number(digits)

    def _tokens(self, text):
        # units with a sign or a digit in them stand apart from the number and the words
        units = [(m.group(2), m.span(2)) for m in re.finditer(r"(\d ?)(k?m/[hs]|[kcm]?m[²2³3])(?!\w)", text)]
        for t, (a, b) in units:
            text = text[:a] + " " * (b - a) + text[b:]
        out, shout = [], shouted(text)
        # 18.3.1965 is the eighteenth of the third
        dates = {m.start(): m for m in re.finditer(r"(?<![\d.])([0-3]?\d)\.([01]?\d)\.(?!\d\d?\b)", text)
                 if 0 < int(m[1]) < 32 and 0 < int(m[2]) < 13}
        toks = super()._tokens(text)
        for k, (t, span, parts) in enumerate(toks):
            raw, rest = text[slice(*span)], text[span[1]:]
            before = out[-1][0].lower() if out and not text[out[-1][1][1]:span[0]].strip() else ""
            after = toks[k + 1][0].lower() if k + 1 < len(toks) and re.fullmatch(r"\s", text[span[1]:toks[k + 1][1][0]]) else ""
            if raw[0].isalpha() and parts == [t.lower()]:
                if out and text[span[0] - 1] == ":" and out[-1][1][1] == span[0] - 1 and out[-1][2]:
                    x, (a, _), said = out.pop()                         # EU:n, USA:ssa, 34:n
                    end = case_ending(t.lower()) if x[-1:].isdigit() or ROMAN.fullmatch(x) else ""
                    label = out[-1][0].lower() if out else ""
                    span = (a, span[1])
                    if x == "1" and end and label == "formula":
                        parts = [inflected("ykkönen", end)]
                    elif end and set(said) & ORDINALS:
                        parts = [in_case(p, end) for p in said]
                    else:
                        parts = [inflected(p, end) for p in said] if end else said[:-1] + [suffixed(said[-1], t.lower())]
                    t = text[slice(*span)]
                elif ROMAN.fullmatch(raw) and (len(raw) > 1 or after.startswith("maailmanso")):
                    parts = ordinal(super().number(str(roman(raw))))    # Elisabet II, II maailmansodan
                    case = case_of(after) if after.startswith("maailmanso") else ""
                    parts = [in_case(p, case) for p in parts] if case else parts
                else:
                    parts = parts if respelled("fi", t.lower()) else [
                        q for p in re.split("[-‐‑]", raw) if p for q in ([p.lower()] if shout else spelled(p))]
            elif raw[0].isdigit() and parts and span[0] in dates:
                m = dates[span[0]]
                out.append((m[1], (span[0], m.end(1)), ordinal(super().number(m[1]))))
                parts = ["kolmatta" if m[2] == "3" else "toista" if m[2] == "2" else "ensimmäistä" if m[2] == "1" else p
                         for p in [q.removesuffix("s") + "tta" if q != "toista" else q for q in ordinal(super().number(m[2]))]]
                parts = [p.translate(BACK) if not re.search("[aou]", p[:-3]) else p for p in parts]
                t, span = m[2], m.span(2)
            elif raw[0].isdigit() and parts and re.match(r"\. +[a-zäö]", rest):
                parts = ordinal(parts)                                  # 5. kesäkuuta
                word = re.match(r"\. +([a-zäö-]+)", rest)[1]
                case = "" if re.match(r"(ja|tai|sekä|on|oli|\w+kuuta)$", word) else case_of(word, True)
                parts = [in_case(p, case) for p in parts] if case else parts
            elif raw[0].isdigit() and parts and after and not re.search(r"[.,]\d{1,2}$", raw) and not LABEL.match(before) \
                    and not re.search(r"\w-$|[:/]$|[×x] ?$", text[:span[0]]) and not (
                        re.fullmatch(r"1\d{3}|20\d\d", raw) and not re.match(COUNTED, after)):
                case = case_of(after)                                   # 35 millimetrin, 49 ottelussa
                if case and out and re.fullmatch(r" ?[-–] ?", text[out[-1][1][1]:span[0]]) and out[-1][0].isdigit():
                    out[-1] = out[-1][:2] + ([inflected(p, case) for p in out[-1][2]],)                     # 4–6 hengen
                parts = [inflected(p, case) for p in parts] if case else parts
            elif raw in ("%", "$", "€", "£") and out and out[-1][2] == ["yksi"]:
                parts = [parts[0].removesuffix("a")]                    # 1 % is prosentti
            out.append((t, span, parts))
        out = sorted(out + [(t, s, UNITS[t].split()) for t, s in units], key=lambda z: z[1])
        for k in range(1, len(out)):
            t, span, parts = out[k]
            if out[k - 1][0] == "1" and parts and parts != [t.lower()]:             # 1 km: yksi kilometri
                out[k] = (t, span, [re.sub(r"(?<=[ts]i)[aä]$|(?<=ri)[aä]$|(?<=uro)a$|(?<=a)a$", "", p).replace("astetta", "aste") for p in parts])
            if re.fullmatch("0[1-9]", t) and text[span[0] - 1:span[0]] == ":" and parts and out[k - 1][0].isdigit():
                out[k] = (t, span, ["nolla"] + parts)                               # 10:05
        return codes(out, text, LETTER, said={"e-mail": "iimeil", "x-ray": "eks rei"}, dot="piste", fraction=self.fraction, lone=True,
                     ordinal=lambda n: ordinal(self.number(str(n))))

    @staticmethod
    def fraction(n: int, d: int, whole: bool) -> str | None:
        part = {3: "kolmas", 4: "neljäs", 5: "viides", 6: "kuudes", 7: "seitsemäs", 8: "kahdeksas", 9: "yhdeksäs", 10: "kymmenes"}.get(d)
        if d == 2 or not part or n > 9:
            return ("ja puoli" if whole else "puoli") if d == 2 else None
        count = (0, "yksi", "kaksi", "kolme", "neljä", "viisi", "kuusi", "seitsemän", "kahdeksan", "yhdeksän")
        return ("ja " if whole else "") + f"{count[n]} {part}osa{'a' if n > 1 else ''}"

    # ------------------------------------------------------------------ sounds

    def _word(self, parts, shown, span, before, after, dropped):
        """A diphthong is one syllable; between vowels of two syllables stands a glide or a break."""
        out = None
        for j, part in enumerate(parts):
            w = super()._word([part], shown, span, parts[j - 1] if j else before,
                              parts[j + 1] if j + 1 < len(parts) else after, dropped)
            if w is None:
                return None
            for k in range(len(w.phones) - 1, 0, -1):
                p, q = w.phones[k - 1], w.phones[k]
                if p.nucleus and q.nucleus and len(p.ipa) == 1 and (q.ipa in ("i", "u", "y") or p.ipa + q.ipa in ("ie", "uo", "yø")):
                    n = next(i for i, s in enumerate(w.syls) if s[0] == k)
                    w.syls[n - 1:n + 1] = [(w.syls[n - 1][0], w.syls[n][1], w.syls[n - 1][2])]
                    q.nucleus = False
            if out is None:
                out = w
            else:
                n = len(out.phones)
                out.phones += w.phones
                out.syls += [(x + n, y + n, s) for x, y, s in w.syls]
        return out

    def say(self, word: str, before: str = "", after: str = "") -> list[str]:
        w = re.sub("['’ʼ`´:]", "", word)
        for n in range(min(len(w), 10), 2, -1):
            if w[:n] in NAMES and re.fullmatch("|i?(n|lle|lta|lla|ssa|sta|in|a|ksi|na|t)", w[n:]):
                w = NAMES[w[:n]] + w[n:]
                break
        w = re.sub("c(?=[eiyäö])", "s", re.sub("cc(?=[aou])", "kk", w).replace("ch", "\0")).replace("c", "k").replace("\0", "ch")
        w = re.sub("^sh|sh$|(?<=[ai])sh(?=[bdkmnrt]|in?$)", "š", w)              # but mies-henkilö
        for a, b in FOREIGN:
            w = w.replace(a, b)
        return ways(self.sounds(w, before, after))

    def sounds(self, w: str, before: str, after: str) -> list:
        out, i, n = [], 0, len(w)
        while i < n:
            c, p, x = w[i], w[i - 1] if i else "", w[i + 1] if i + 1 < n else ""
            i += 1
            if c == "-":
                continue
            if c in VOWEL:
                o = SOUND[c]
                if x == c:                                      # long
                    o = tuple(v + "ː" for v in o)
                    i += 1
                elif c + x in OPENING and (not p or p not in VOWEL) and not (c + x == "ie" and re.fullmatch("[^aeiouyäö]", w[i + 1:])
                        and re.search(f"[{VOWEL}]", w[:i - 1])):            # but vesi-en, ai-emmin
                    out += OPENING[c + x]
                    i += 1
                    continue
                elif i > 1 and x != c and c in HALF and p in VOWEL and p != c and (i < 3 or w[i - 3] != p):
                    o = HALF[c]
                out.append(o)
                y = w[i] if i < n else ""
                if y and y in VOWEL and w[i - 1] == "i" and y not in "iuy":
                    out.append(("(j)",))                        # historia is often [historijɑ]
                elif y and y in VOWEL and w[i - 1] == "u" and y not in "ui":
                    out.append(("(w)",))
                continue
            o = SOUND.get(c)
            if o is None:
                if c.isalpha():
                    out.append((c,))
                continue
            if c == "n" and x == "k":
                o = ("ŋ",)
            elif c == "n" and x == "g":                         # kengät [keŋŋæt], but englanti [eŋlɑnti]
                out.append(("ŋ",))
                i += 1
                if i < n and w[i] in VOWEL:
                    out.append(("ŋ",))
                continue
            elif c == "g" and x == "n" and p:                   # magneetti [mɑŋneːtti]
                o = ("ŋ", "g")
            elif c == "n" and x == "p":
                o = ("m",)
            elif c == "n" and not x and after[:1] in ("p", "b", "m", "k", "g", "v") and after:
                o = ("n", "ŋ" if after[0] in "kg" else "m")
            elif not p and before.endswith("e") and len(o) == 1:  # tule tänne [tulettænne]
                o = (c if c != "š" else "ʃ", o[0] + "͡" + o[0])
            out.append(o)
        return out


def spelled(raw: str) -> list[str]:
    """An abbreviation as the names of its letters, any other word as it is."""
    low = raw.lower()
    if raw.isupper() and len(raw) > 1 and (
            len(raw) <= 3 and not re.fullmatch(f"[^{VOWEL}]?[{VOWEL}][^{VOWEL}][{VOWEL}]", low)
            or not re.search(f"[{VOWEL}]", low) or re.search(f"^(?!st|sp|sk)[^{VOWEL}]{{3}}|[^{VOWEL}]{{4}}", low)
            or low in ("usa", "who", "eu", "ucla")):
        return [LETTER.get(c, c) for c in low]
    return [low]


def case_ending(end: str) -> str:
    """The case written after a colon: 34:n, 53:ssa, 1:een."""
    end = end.replace("ä", "a").replace("ö", "o")
    return {"n": "n", "in": "n", "aan": "än", "een": "än", "iin": "än", "a": "a", "ta": "a", "tta": "a", "na": "na", "ksi": "ksi"}.get(
        end, end if end in ("ssa", "sta", "lla", "lta", "lle") else "")


def case_of(word: str, any_word: bool = False) -> str:
    """The case of the word after a number, "" when it is not clear or needs no change. "än" is into."""
    for rx, case in CASES:
        if rx.match(word):
            if case != "?":
                return case
            into = re.search(r"(?:vuote|kuukaute|tunti|minuutti|sekunti|viikko|prosentti|henke|punta|kerta|jalka)..?n$|[eu]{2}seen$|maahan$"
                             r"|(?:aa|ää|ii|oo|yy|\w\w\wuu)n$", word) and word != "maan"
            return "än" if into else "n"
    return "n" if any_word and re.search("[aeiouyäö]n$", word) else ""


def inflected(number: str, case: str) -> str:
    """viisi: viiden, viidessä, viiteen, viitenä, viittä. The second half of 11 to 19 stays."""
    if number == "ykkönen":
        return "ykkösen" if case == "n" else "ykköseen" if case == "än" else "ykköstä" if case == "a" else "ykköse" + case.replace("a", "ä")
    if number not in STEMS:
        return number
    if case == "a":
        return PARTITIVE.get(number, number)
    weak, strong = STEMS[number]
    out = strong + strong[-1] + "n" if case == "än" else strong + case if case == "na" else weak + case
    return out if re.search("[aou]", weak) else out.translate(BACK)


BACK = str.maketrans("a", "ä")
ROMAN = re.compile(r"(?=[XVI])X{0,2}(?:IX|IV|V?I{0,3})")
ORDINALS = frozenset(ORDINAL.values()) | {"ensimmäinen", "toinen"}


def ordinal(words: list[str]) -> list[str]:
    """kaksi kymmentä yksi: kahdes kymmenes ensimmäinen"""
    out = [ORDINAL.get(p, p) for p in words]
    if out[-1] in ("yhdes", "kahdes"):
        out[-1] = {"yhdes": "ensimmäinen", "kahdes": "toinen"}[out[-1]]
    return out


def in_case(ordinal: str, case: str) -> str:
    """kuudes: kuudennen, kuudenteen ("än", into), kuudentena; toinen: toisen, toiseen."""
    if ordinal == "toista" or not case or case == "a":
        return ordinal
    if ordinal.endswith("nen"):                                         # ensimmäinen, toinen
        weak = strong = ordinal[:-3] + "se"
    elif ordinal[-1] == "s":
        weak, strong = ordinal[:-1] + "nne", ordinal[:-1] + "nte"
    else:
        return ordinal
    out = strong + "en" if case == "än" else (strong if case == "na" else weak) + case
    return out if re.search("[aou]", ordinal) else out.translate(BACK)


def suffixed(word: str, end: str) -> str:
    return word + ("i" if word[-1] not in VOWEL else "") + end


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


def build() -> Finnish:
    return Finnish()
