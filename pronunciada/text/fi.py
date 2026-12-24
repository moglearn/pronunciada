"""Standard Finnish, read aloud with care (yleiskieli).

One letter is one sound and a doubled letter is a long one; length tells words apart, so it is kept
everywhere. The rules add what the spelling leaves out: diphthongs against vowels that belong to two
syllables, nk and ng, the glide between i and a vowel, n before a lip consonant, the longer first
consonant after words that end in a lost consonant, and the letters of loanwords.
"""
from __future__ import annotations

import re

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
    "george": "džoodž", "google": "guugl", "james": "džeims", "joe": "džou", "john": "džon", "jon": "džon",
    "microsoft": "maikrosoft", "michael": "maikel", "mike": "maik", "new": "njuu", "online": "onlain", "peter": "piiter",
    "show": "šou", "smith": "smit", "steve": "stiiv", "twitter": "tvitter", "washington": "vošington", "youtube": "jutjuub",
    "zoom": "tsuum", "gourmet": "gurmee", "hershey": "herši",
}
UNITS = {"km/h": "kilometriä tunnissa", "km/s": "kilometriä sekunnissa", "m/s": "metriä sekunnissa",
         "km²": "neliö kilometriä", "km2": "neliö kilometriä", "m²": "neliö metriä", "m2": "neliö metriä",
         "cm²": "neliö senttimetriä", "cm2": "neliö senttimetriä", "km³": "kuutio kilometriä", "km3": "kuutio kilometriä",
         "m³": "kuutio metriä", "m3": "kuutio metriä", "cm³": "kuutio senttimetriä", "cm3": "kuutio senttimetriä"}
ORDINAL = {
    "nolla": "nollas", "yksi": "yhdes", "kaksi": "kahdes", "kolme": "kolmas", "neljä": "neljäs", "viisi": "viides",
    "kuusi": "kuudes", "seitsemän": "seitsemäs", "kahdeksan": "kahdeksas", "yhdeksän": "yhdeksäs", "kymmenen": "kymmenes",
    "kymmentä": "kymmenes", "sata": "sadas", "sataa": "sadas", "tuhat": "tuhannes", "tuhatta": "tuhannes",
}
LETTER = dict(zip("abcdefghijklmnopqrstuvwxyzåäö",
                  "aa bee see dee ee äf gee hoo ii jii koo äl äm än oo pee kuu är äs tee uu vee kaksoisvee äks yy tset ruotsalainenoo ää öö".split()))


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
             "st": "saint", "dr": "tohtori"}

    # ------------------------------------------------------------------ text
    def number(self, digits: str) -> list[str] | None:
        if re.fullmatch(r"([01]?\d|2[0-4])\.[0-5]\d", digits):          # 11.30 is a time
            h, m = digits.split(".")
            return super().number(h) + (super().number(m) if m != "00" else [])
        return super().number(digits)

    def _tokens(self, text):
        # units with a sign or a digit in them stand apart from the number and the words
        units = [(m.group(2), m.span(2)) for m in re.finditer(r"(\d ?)(k?m/[hs]|[kc]?m[²2³3])(?!\w)", text)]
        for t, (a, b) in units:
            text = text[:a] + " " * (b - a) + text[b:]
        out, shout = [], shouted(text)
        for t, span, parts in super()._tokens(text):
            raw, rest = text[slice(*span)], text[span[1]:]
            if raw[0].isalpha() and parts == [t.lower()]:
                if out and text[span[0] - 1] == ":" and out[-1][1][1] == span[0] - 1 and out[-1][2]:
                    _, (a, _), before = out.pop()                       # EU:n, USA:ssa
                    span, parts = (a, span[1]), before[:-1] + [suffixed(before[-1], t.lower())]
                    t = text[slice(*span)]
                else:
                    parts = parts if respelled("fi", t.lower()) else [
                        q for p in re.split("[-‐‑]", raw) if p for q in ([p.lower()] if shout else spelled(p))]
            elif raw[0].isdigit() and parts and re.match(r"\. +[a-zäö]", rest):
                parts = [ORDINAL.get(p, p) for p in parts]              # 5. kesäkuuta
                if parts[-1] in ("yhdes", "kahdes"):                    # 21.: kahdeskymmenesensimmäinen
                    parts[-1] = {"yhdes": "ensimmäinen", "kahdes": "toinen"}[parts[-1]]
                day = re.match(r"\. +päivä(än|nä)\b", rest)             # 16. päivään: kuudenteentoista
                if day:
                    parts = [in_case(p, day[1]) for p in parts]
            elif raw in ("%", "$", "€", "£") and out and out[-1][2] == ["yksi"]:
                parts = [parts[0].removesuffix("a")]                    # 1 % is prosentti
            out.append((t, span, parts))
        return sorted(out + [(t, s, UNITS[t].split()) for t, s in units], key=lambda z: z[1])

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


def in_case(ordinal: str, case: str) -> str:
    """kuudes: kuudenteen ("än", into) or kuudentena ("nä", on)."""
    if ordinal == "toista":
        return ordinal
    front = not re.search("[aou]", ordinal)
    if ordinal.endswith("nen"):                                         # ensimmäinen, toinen
        return ordinal[:-3] + ("seen" if case == "än" else "senä" if front else "sena")
    return ordinal[:-1] + ("nteen" if case == "än" else "ntenä" if front else "ntena")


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
